"""
WikiLoop — curate.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Quality gate before raw/. Score incoming material on relevance,
    novelty, and signal quality. Only high-scoring sources enter the pipeline.

WHY THIS EXISTS:
    Elvis (DAIR.AI) identified this gap explicitly:
    "The automations are only as good as what you feed them."
    Garbage in, garbage out. The autoresearch loop cannot fix bad inputs.
    Curation must happen BEFORE ingest, not after.

    Elvis spent months manually curating papers before automating it.
    curate.py is that automation — a tunable quality gate.

THREE SCORING DIMENSIONS:
    relevance  (40%): does this match canonical_concepts in config?
    novelty    (35%): is this meaningfully different from existing wiki content?
    quality    (25%): depth, citations, primary vs secondary source?

THRESHOLD (default 0.65):
    score >= threshold → pass to ingest → enters raw/ → inner loop fires
    score <  threshold → log to curate_rejected.md → human can override

SCORING TIERS:
    Tier 1 — Fast filter (no LLM): word count, duplicate URL, minimum length.
             Fails → reject immediately, no LLM call.
    Tier 2 — LLM judgment (one call per document): single prompt rates
             relevance, novelty, quality on 0-10 scale with reasons.
             Replaces three separate heuristic functions.
    Tier 3 — Heuristic fallback if LLM call fails.

WHAT CALLS THIS:
    User directly (python curate.py <file_or_url>)
    question.py (after generating research questions, searches for answers)
    Cron (can be set to scan an RSS feed or watch a folder)

BUILD NOTES FOR CLAUDE CODE:
    - score_relevance: check how many canonical_concepts appear in content
    - score_novelty: compare content against existing index.md summaries
      (keyword overlap — no LLM needed for v0)
    - score_quality: heuristics — word count, has citations, primary source flag
    - If score >= threshold: call ingest.py
    - Log all decisions to curate_rejected.md (rejected) and logs/curate.log
    - Human override: curate_rejected.md has a "force_ingest: true" flag
      that loop.py checks daily
═══════════════════════════════════════════════════════════════════════════════
"""

import re
import sys
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime, timezone
from dataclasses import dataclass

try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

from ingest import ingest, to_markdown
from llm import complete

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = WIKILOOP_ROOT / 'wiki'
INDEX_PATH = WIKILOOP_ROOT / 'index.md'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.curate')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'curate.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)

# Load config
with open(WIKILOOP_ROOT / 'wiki.config.json') as f:
    _config = json.load(f)

_CANONICAL = [c.lower() for c in _config.get('canonical_concepts', [])]
_DOMAIN = _config.get('domain', 'CCAF Exam Preparation')
_CURATE_WEIGHTS = _config.get('curate_weights', {'relevance': 0.40, 'novelty': 0.35, 'quality': 0.25})
_CURATE_THRESHOLD = _config.get('curate_threshold', 0.65)
_DOMAIN_ROUTING = _config.get('domain_routing', {})
_SCORE_JSON = WIKILOOP_ROOT / 'score.json'


@dataclass
class CurateResult:
    source: str
    action: str          # "accepted" | "rejected"
    total_score: float
    relevance: float
    novelty: float
    quality: float
    reason: str


# ── Tier 1: Fast pre-filter (no LLM) ────────────────────────────────────────

def fast_prefilter(content: str, source: str) -> str | None:
    """Quick rejection checks. Returns rejection reason or None if passes."""
    words = content.split()
    if len(words) < 200:
        return f'Too short: {len(words)} words (minimum 200)'
    # Check for 404 / error pages
    lower = content[:500].lower()
    if '404' in lower and ('not found' in lower or 'page not found' in lower):
        return '404 error page detected'
    return None


# ── Tier 2: LLM judgment (one call per document) ────────────────────────────

def _get_index_summary() -> str:
    """Get compact summary of existing wiki articles for novelty comparison."""
    if not INDEX_PATH.exists():
        return 'No wiki articles yet.'
    lines = []
    for line in INDEX_PATH.read_text(encoding='utf-8').split('\n'):
        if line.strip().startswith('- [wiki/'):
            # Extract: path — summary
            m = re.search(r'\[([^\]]+)\].*?— (.+?)(?:\s*\||$)', line)
            if m:
                lines.append(f'- {m.group(1)}: {m.group(2).strip()}')
    if not lines:
        # Fallback: list wiki files
        for f in WIKI_DIR.rglob('*.md'):
            lines.append(f'- {f.relative_to(WIKILOOP_ROOT)}')
    return '\n'.join(lines[:30]) if lines else 'No wiki articles yet.'


def llm_score_document(content: str, source_url: str, index_summary: str) -> dict:
    """Single LLM call to score a document on relevance, novelty, and quality.
    Returns dict with scores 0-10, reasons, and recommendation."""
    # Truncate content to first 1500 words to save tokens
    words = content.split()
    truncated = ' '.join(words[:1500])
    if len(words) > 1500:
        truncated += f'\n\n[... truncated, {len(words)} total words]'

    canonical_str = ', '.join(_CANONICAL)

    prompt = f"""You are a curation gate for a knowledge base focused on: {_DOMAIN}

The canonical concepts for this knowledge base are: {canonical_str}

## Existing wiki articles (for novelty assessment)
{index_summary}

## Incoming document
Source: {source_url}

{truncated}

## Task
Rate this document on three dimensions. Be strict — this is a quality gate.

1. RELEVANCE (0-10): Does this document directly teach concepts from the canonical list above?
   Score 0-3 if it merely mentions these terms in passing (e.g., a news article about AI that uses the word "agent").
   Score 4-6 if it covers some canonical concepts but is not focused on them.
   Score 7-10 if it is directly about canonical concepts and would help someone study for the {_DOMAIN} domain.

2. NOVELTY (0-10): Does this document cover ideas NOT already in the wiki articles listed above?
   Score 0-3 if the wiki already covers these concepts well.
   Score 4-6 if there is partial overlap but some new angles.
   Score 7-10 if this covers concepts the wiki lacks entirely.

3. QUALITY (0-10): Is this a credible, well-structured source for technical learning?
   Score 0-3 for news aggregations, opinion pieces, marketing content, or thin blog posts.
   Score 4-6 for decent articles with some depth but not authoritative.
   Score 7-10 for official documentation, technical guides, research papers, or in-depth tutorials.

Return ONLY valid JSON:
{{"relevance": 0, "relevance_reason": "one sentence", "novelty": 0, "novelty_reason": "one sentence", "quality": 0, "quality_reason": "one sentence", "recommendation": "accept or reject or borderline"}}"""

    try:
        response = complete(prompt, system="You are a strict content curation judge. Return only JSON.")
        text = response.strip()
        # Extract JSON from possible markdown code block
        if text.startswith('```'):
            lines = text.split('\n')
            text = '\n'.join(lines[1:-1])
        result = json.loads(text)
        # Validate and clamp scores
        for key in ('relevance', 'novelty', 'quality'):
            result[key] = max(0, min(10, int(result.get(key, 0))))
        for key in ('relevance_reason', 'novelty_reason', 'quality_reason'):
            result.setdefault(key, '')
        result.setdefault('recommendation', 'reject')
        _logger.info('llm_score | rel=%d nov=%d qual=%d rec=%s | %s',
                      result['relevance'], result['novelty'], result['quality'],
                      result['recommendation'], source_url[:60])
        return result
    except Exception as e:
        _logger.warning('llm_score failed for %s: %s — falling back to heuristics', source_url[:60], e)
        return None


# ── Tier 3: Heuristic fallback (original functions) ─────────────────────────

def score_relevance_heuristic(content: str) -> float:
    """Fallback: how relevant to canonical_concepts. No LLM. Returns 0.0-1.0."""
    if not _CANONICAL or not content:
        return 0.0
    text_lower = content.lower()
    hits = 0
    for concept in _CANONICAL:
        variants = [concept, concept.replace('-', ' '), concept.replace('-', '')]
        if any(v in text_lower for v in variants):
            hits += 1
    return min(1.0, hits / max(3, len(_CANONICAL) * 0.3))


def score_novelty_heuristic(content: str) -> float:
    """Fallback: how different from existing wiki content. No LLM. Returns 0.0-1.0."""
    existing_terms = set()
    if INDEX_PATH.exists():
        for line in INDEX_PATH.read_text(encoding='utf-8').split('\n'):
            if line.strip().startswith('- ['):
                m = re.search(r'— (.+?)(?:\s*\||$)', line)
                if m:
                    words = set(m.group(1).lower().split())
                    existing_terms.update(words)
    if not existing_terms:
        return 1.0
    content_words = set(content.lower().split())
    if not content_words:
        return 0.0
    overlap = len(content_words & existing_terms) / len(content_words)
    return max(0.0, 1.0 - overlap * 2)


def score_quality_heuristic(content: str, source: str) -> float:
    """Fallback: quality heuristics. No LLM. Returns 0.0-1.0."""
    score = 0.0
    words = content.split()
    word_count = len(words)
    if word_count >= 500:
        score += 0.35
    elif word_count >= 200:
        score += 0.25
    elif word_count >= 100:
        score += 0.15
    citation_patterns = [r'http[s]?://', r'\[\d+\]', r'et al\.', r'doi:', r'arxiv']
    citation_hits = sum(1 for p in citation_patterns if re.search(p, content, re.IGNORECASE))
    score += min(0.25, citation_hits * 0.08)
    structure_markers = [r'^#{1,3}\s', r'^[-*]\s', r'```']
    structure_hits = sum(1 for p in structure_markers if re.search(p, content, re.MULTILINE))
    score += min(0.20, structure_hits * 0.05)
    quality_domains = ['arxiv.org', 'docs.anthropic.com', 'github.com', 'openai.com',
                       'huggingface.co', 'research.google', 'proceedings.']
    if any(d in source.lower() for d in quality_domains):
        score += 0.20
    return min(1.0, score)


# ── Main curation function ──────────────────────────────────────────────────

def curate(source: str) -> CurateResult:
    """Score incoming material. Accept or reject. Log decision.
    Tier 1: fast pre-filter. Tier 2: LLM judgment. Tier 3: heuristic fallback."""
    # Get content
    try:
        content = to_markdown(source)
    except Exception as e:
        _logger.error('failed to read source: %s — %s', source, e)
        return CurateResult(
            source=source, action='rejected', total_score=0.0,
            relevance=0.0, novelty=0.0, quality=0.0,
            reason=f'Failed to read: {e}',
        )

    # Tier 1: fast pre-filter
    rejection = fast_prefilter(content, source)
    if rejection:
        _logger.info('tier1 reject | %s | %s', source[:60], rejection)
        _log_rejected(source, 0.0, 0.0, 0.0, 0.0, f'Pre-filter: {rejection}')
        return CurateResult(
            source=source, action='rejected', total_score=0.0,
            relevance=0.0, novelty=0.0, quality=0.0,
            reason=f'Pre-filter: {rejection}',
        )

    # Tier 2: LLM judgment
    index_summary = _get_index_summary()
    llm_result = llm_score_document(content, source, index_summary)

    if llm_result:
        # Convert 0-10 scores to 0-1 for weighted total
        rel = llm_result['relevance'] / 10.0
        nov = llm_result['novelty'] / 10.0
        qual = llm_result['quality'] / 10.0
        total = (
            rel * _CURATE_WEIGHTS['relevance'] +
            nov * _CURATE_WEIGHTS['novelty'] +
            qual * _CURATE_WEIGHTS['quality']
        )
        reason_parts = [
            f"rel={llm_result['relevance']}/10 ({llm_result['relevance_reason']})",
            f"nov={llm_result['novelty']}/10 ({llm_result['novelty_reason']})",
            f"qual={llm_result['quality']}/10 ({llm_result['quality_reason']})",
        ]
    else:
        # Tier 3: heuristic fallback
        _logger.info('tier3 fallback | %s', source[:60])
        rel = score_relevance_heuristic(content)
        nov = score_novelty_heuristic(content)
        qual = score_quality_heuristic(content, source)
        total = (
            rel * _CURATE_WEIGHTS['relevance'] +
            nov * _CURATE_WEIGHTS['novelty'] +
            qual * _CURATE_WEIGHTS['quality']
        )
        reason_parts = [f"heuristic fallback: rel={rel:.2f} nov={nov:.2f} qual={qual:.2f}"]

    if total >= _CURATE_THRESHOLD:
        action = 'accepted'
        reason = f'Score {total:.2f} >= {_CURATE_THRESHOLD} | {" | ".join(reason_parts)}'
        ingested_path = ingest(source)
        _logger.info('accepted | %s | score=%.2f → %s', source[:60], total, ingested_path)
    else:
        action = 'rejected'
        reason = f'Score {total:.2f} < {_CURATE_THRESHOLD} | {" | ".join(reason_parts)}'
        _log_rejected(source, total, rel, nov, qual, reason)
        _logger.info('rejected | %s | score=%.2f', source[:60], total)

    return CurateResult(
        source=source, action=action, total_score=round(total, 4),
        relevance=round(rel, 4), novelty=round(nov, 4), quality=round(qual, 4),
        reason=reason,
    )


def _log_rejected(source: str, total: float, rel: float, nov: float, qual: float, reason: str) -> None:
    """Append to curate_rejected.md."""
    rejected_path = WIKILOOP_ROOT / 'curate_rejected.md'
    if not rejected_path.exists():
        rejected_path.write_text('# Curate — Rejected Sources\n\n', encoding='utf-8')
    with open(rejected_path, 'a', encoding='utf-8') as f:
        f.write(f"## {datetime.now(timezone.utc).isoformat()}\n")
        f.write(f"- Source: {source}\n")
        f.write(f"- Score: {total:.2f} (rel={rel:.2f} nov={nov:.2f} qual={qual:.2f})\n")
        f.write(f"- Reason: {reason}\n")
        f.write(f"- force_ingest: false\n\n")


# ── Domain routing ───────────────────────────────────────────────────────────

def match_domain_route(query: str) -> str | None:
    """Check if query keywords match a domain_routing entry.
    Returns the base docs URL if matched, None otherwise."""
    query_lower = query.lower()
    for keyword in sorted(_DOMAIN_ROUTING, key=len, reverse=True):
        if keyword.lower() in query_lower:
            url = _DOMAIN_ROUTING[keyword]
            _logger.info('domain_route | keyword=%s → %s | query=%s', keyword, url, query[:60])
            return url
    return None


def curate_from_domain(base_url: str, query: str) -> list[CurateResult]:
    """Ingest directly from a known domain docs URL."""
    results = []
    print(f"    Domain route → {base_url}")
    result = curate(base_url)
    results.append(result)
    print(f"    → {result.action} (score={result.total_score:.2f})")
    return results


# ── Gap saturation check ────────────────────────────────────────────────────

def _load_gap_confidences() -> dict[str, float]:
    """Read score.json gap_details into {query: confidence} map."""
    if not _SCORE_JSON.exists():
        return {}
    try:
        with open(_SCORE_JSON) as f:
            data = json.load(f)
        return {d['query']: d['confidence']
                for d in data.get('details', {}).get('gap_details', [])}
    except Exception:
        return {}


def _question_already_satisfied(question: str, gap_map: dict[str, float], threshold: float = 0.7) -> bool:
    """Return True if this question's gap is already satisfied (confidence >= threshold).
    Matches by checking if gap query terms overlap substantially with the question."""
    q_lower = question.lower()
    for gap_query, confidence in gap_map.items():
        gq_lower = gap_query.lower()
        gap_terms = [w for w in gq_lower.split() if len(w) > 3]
        hits = sum(1 for t in gap_terms if t in q_lower)
        if hits >= len(gap_terms) * 0.6 and confidence >= threshold:
            return True
    return False


# ── Web search via DuckDuckGo ─────────────────────────────────────────────────

def search_web(query: str, max_results: int = 5) -> list[dict]:
    """Search DuckDuckGo. Returns list of {title, href, body}. No API key needed."""
    try:
        results = list(DDGS().text(query, max_results=max_results))
        _logger.info('web_search | query=%s | results=%d', query[:60], len(results))
        return results
    except Exception as e:
        _logger.error('web_search failed: %s', e)
        return []


def curate_from_questions(questions_path: Path = None, max_per_question: int = 3) -> list[CurateResult]:
    """Read questions.md, search DuckDuckGo for each question, curate results.
    This closes the outer loop: question → search → curate → ingest → compile.
    Only searches actual questions (lines starting with NUMBER.), not justifications.
    """
    if questions_path is None:
        questions_path = WIKILOOP_ROOT / 'questions.md'
    if not questions_path.exists():
        _logger.info('no questions.md found')
        print("No questions.md found. Generate with question.py first.")
        return []

    # Parse only numbered question lines (not justification lines starting with *)
    questions = []
    for line in questions_path.read_text(encoding='utf-8').split('\n'):
        line = line.strip()
        # Match numbered questions: "1. Question text" or "2. Question text"
        m = re.match(r'^\d+\.\s+(.+)', line)
        if m:
            q = m.group(1).strip()
            # Skip if it looks like a justification (starts with * or internal language)
            if q.startswith('*') or q.startswith('[ESCALATED]'):
                q = q.lstrip('*[] ').replace('ESCALATED', '').strip()
            # Must end with ? to be a question
            if q.endswith('?') and len(q) > 20:
                questions.append(q)

    # Load gap confidences for saturation check
    gap_map = _load_gap_confidences()
    if gap_map:
        print(f"Loaded {len(gap_map)} gap scores from score.json")

    print(f"Curating {len(questions)} research questions...")
    all_results = []

    for q in questions:
        print(f"\n  Searching: {q[:70]}...")

        # Gap saturation check: skip if wiki already answers this well
        if _question_already_satisfied(q, gap_map):
            print(f"    SKIP: already satisfied (confidence >= 0.7)")
            _logger.info('gap_saturated | %s', q[:60])
            continue

        # Domain routing: check if query matches a known docs domain
        domain_url = match_domain_route(q)
        if domain_url:
            print(f"    Domain match → {domain_url}")
            domain_results = curate_from_domain(domain_url, q)
            all_results.extend(domain_results)
            if any(r.action == 'accepted' for r in domain_results):
                continue
            print(f"    Domain route yielded no accepts, falling back to DuckDuckGo...")

        # Fallback: DuckDuckGo search
        web_results = search_web(q, max_results=max_per_question)
        for wr in web_results:
            url = wr.get('href', '')
            if not url:
                continue
            print(f"    Evaluating: {url[:70]}")
            result = curate(url)
            all_results.append(result)
            print(f"    → {result.action} (score={result.total_score:.2f})")
            if result.reason:
                short_reason = result.reason[:120]
                print(f"      {short_reason}")

    accepted = sum(1 for r in all_results if r.action == 'accepted')
    print(f"\nCuration complete: {accepted}/{len(all_results)} accepted")
    return all_results

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python curate.py <file_or_url>")
        print("       python curate.py --from-questions")
        sys.exit(1)
    if sys.argv[1] == '--from-questions':
        curate_from_questions()
    else:
        result = curate(sys.argv[1])
        print(f"{result.action.upper()} (score: {result.total_score:.2f}): {result.source}")
        print(f"  {result.reason}")
