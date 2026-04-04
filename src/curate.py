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
from pathlib import Path
from datetime import datetime, timezone
from dataclasses import dataclass

try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

from ingest import ingest, to_markdown

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = WIKILOOP_ROOT / 'wiki'
INDEX_PATH = WIKILOOP_ROOT / 'index.md'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.curate')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = logging.FileHandler(_LOG_DIR / 'curate.log')
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)

# Load config
with open(WIKILOOP_ROOT / 'wiki.config.json') as f:
    _config = json.load(f)

_CANONICAL = [c.lower() for c in _config.get('canonical_concepts', [])]
_CURATE_WEIGHTS = _config.get('curate_weights', {'relevance': 0.40, 'novelty': 0.35, 'quality': 0.25})
_CURATE_THRESHOLD = _config.get('curate_threshold', 0.65)


@dataclass
class CurateResult:
    source: str
    action: str          # "accepted" | "rejected"
    total_score: float
    relevance: float
    novelty: float
    quality: float
    reason: str


def score_relevance(content: str) -> float:
    """How relevant to canonical_concepts. No LLM. Returns 0.0-1.0."""
    if not _CANONICAL or not content:
        return 0.0
    text_lower = content.lower()
    hits = 0
    for concept in _CANONICAL:
        variants = [concept, concept.replace('-', ' '), concept.replace('-', '')]
        if any(v in text_lower for v in variants):
            hits += 1
    return min(1.0, hits / max(3, len(_CANONICAL) * 0.3))


def score_novelty(content: str) -> float:
    """How different from existing wiki content. No LLM. Returns 0.0-1.0."""
    # Collect existing wiki summaries from index.md
    existing_terms = set()
    if INDEX_PATH.exists():
        for line in INDEX_PATH.read_text(encoding='utf-8').split('\n'):
            if line.strip().startswith('- ['):
                # Extract summary text
                m = re.search(r'— (.+?)(?:\s*\||$)', line)
                if m:
                    words = set(m.group(1).lower().split())
                    existing_terms.update(words)

    if not existing_terms:
        return 1.0  # Nothing in wiki yet → everything is novel

    # Measure overlap: more overlap = less novelty
    content_words = set(content.lower().split())
    if not content_words:
        return 0.0
    overlap = len(content_words & existing_terms) / len(content_words)
    return max(0.0, 1.0 - overlap * 2)  # Scale: 50% overlap = 0 novelty


def score_quality(content: str, source: str) -> float:
    """Quality heuristics: depth, citations, source type. No LLM. Returns 0.0-1.0."""
    score = 0.0
    words = content.split()
    word_count = len(words)

    # Depth: word count (200+ is substantive)
    if word_count >= 500:
        score += 0.35
    elif word_count >= 200:
        score += 0.25
    elif word_count >= 100:
        score += 0.15

    # Citations: URLs, references, paper-like markers
    citation_patterns = [r'http[s]?://', r'\[\d+\]', r'et al\.', r'doi:', r'arxiv']
    citation_hits = sum(1 for p in citation_patterns if re.search(p, content, re.IGNORECASE))
    score += min(0.25, citation_hits * 0.08)

    # Structure: headings, lists, code blocks
    structure_markers = [r'^#{1,3}\s', r'^[-*]\s', r'```']
    structure_hits = sum(1 for p in structure_markers if re.search(p, content, re.MULTILINE))
    score += min(0.20, structure_hits * 0.05)

    # Source type bonus: URLs from known quality domains
    quality_domains = ['arxiv.org', 'docs.anthropic.com', 'github.com', 'openai.com',
                       'huggingface.co', 'research.google', 'proceedings.']
    if any(d in source.lower() for d in quality_domains):
        score += 0.20

    return min(1.0, score)


def curate(source: str) -> CurateResult:
    """Score incoming material. Accept or reject. Log decision."""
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

    # Score
    rel = score_relevance(content)
    nov = score_novelty(content)
    qual = score_quality(content, source)
    total = (
        rel * _CURATE_WEIGHTS['relevance'] +
        nov * _CURATE_WEIGHTS['novelty'] +
        qual * _CURATE_WEIGHTS['quality']
    )

    if total >= _CURATE_THRESHOLD:
        action = 'accepted'
        reason = f'Score {total:.2f} >= threshold {_CURATE_THRESHOLD}'
        # Pass to ingest
        ingested_path = ingest(source)
        _logger.info('accepted | %s | score=%.2f (rel=%.2f nov=%.2f qual=%.2f) → %s',
                      source, total, rel, nov, qual, ingested_path)
    else:
        action = 'rejected'
        reason = f'Score {total:.2f} < threshold {_CURATE_THRESHOLD}'
        _log_rejected(source, total, rel, nov, qual, reason)
        _logger.info('rejected | %s | score=%.2f (rel=%.2f nov=%.2f qual=%.2f)',
                      source, total, rel, nov, qual)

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
    """Read questions.md, search DuckDuckGo for each, curate results.
    This closes the outer loop: question → search → curate → ingest → compile.
    """
    if questions_path is None:
        questions_path = WIKILOOP_ROOT / 'questions.md'
    if not questions_path.exists():
        _logger.info('no questions.md found')
        print("No questions.md found. Generate with question.py first.")
        return []

    # Parse questions (lines starting with - or numbered)
    questions = []
    for line in questions_path.read_text(encoding='utf-8').split('\n'):
        line = line.strip()
        m = re.match(r'^[-*\d.]+\s*(.+)', line)
        if m and len(m.group(1)) > 10:
            questions.append(m.group(1))

    print(f"Curating {len(questions)} research questions via DuckDuckGo...")
    all_results = []

    for q in questions:
        print(f"\n  Searching: {q[:60]}...")
        web_results = search_web(q, max_results=max_per_question)
        for wr in web_results:
            url = wr.get('href', '')
            if not url:
                continue
            print(f"    Evaluating: {url[:70]}")
            result = curate(url)
            all_results.append(result)
            print(f"    → {result.action} (score={result.total_score:.2f})")

    accepted = sum(1 for r in all_results if r.action == 'accepted')
    print(f"\nCuration complete: {accepted}/{len(all_results)} accepted")
    return all_results

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python curate.py <file_or_url>")
        sys.exit(1)
    result = curate(sys.argv[1])
    print(f"{result.action.upper()} (score: {result.total_score:.2f}): {result.source}")
