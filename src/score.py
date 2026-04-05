"""
WikiLoop — score.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    The locked independent judge. Produces WikiScore from three sub-scorers.
    This is the val_bpb equivalent from Karpathy's autoresearch loop.

WHY THIS EXISTS:
    Without an independent scorer the loop has no feedback signal.
    The autoresearch loop only works because prepare.py (the scorer)
    is completely separate from train.py (the experimenter).
    Same principle here: score.py never imports compile.py.
    The same LLM cannot write the wiki and judge it — Goodhart's Law.

CRITICAL RULES — NEVER VIOLATE:
    score.py NEVER imports compile.py
    score.py NEVER imports index.py
    score.py uses LLM ONLY for the gap sub-scorer
    coverage and consistency sub-scorers use NO LLM calls
    These rules make the scorer truly independent.

WHAT CALLS THIS:
    loop.py (called after index.py in every iteration)

WHAT THIS CALLS:
    llm.py — ONLY for gap sub-scorer (rate_confidence)
    cli.py — for search used in gap sub-scorer

THREE SUB-SCORERS:
    coverage    (40% default) — % of raw/ docs compiled into wiki
                               pure file counting, zero LLM
    consistency (35% default) — concepts named consistently
                               string matching vs canonical list, zero LLM
    gap         (25% default) — can wiki answer test queries?
                               LLM used here only, via cli.search

OUTPUT:
    WikiScore dataclass + writes score.json + writes gap_report.md

BUILD NOTES FOR CLAUDE CODE:
    - Load weights from wiki.config.json → scorer_weights
    - coverage: count files in raw/ with compiled: false vs total
    - consistency: extract all concept names from wiki/, compare to canonical list
      penalty = (synonyms + orphans) / canonical count
    - gap: for each test_query in config, call cli.search(q, top_k=3)
      then llm.rate_confidence(q, results) — returns 0.0-1.0
    - Write score.json after every run
    - Write gap_report.md listing unanswered test queries with scores
    - Log to logs/score.log
═══════════════════════════════════════════════════════════════════════════════
"""

import json
import re
import hashlib
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from dataclasses import dataclass, asdict
from datetime import datetime, timezone

from llm import rate_confidence

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = WIKILOOP_ROOT / 'raw'
WIKI_DIR = WIKILOOP_ROOT / 'wiki'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.score')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'score.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)

# Load config
with open(WIKILOOP_ROOT / 'wiki.config.json') as f:
    _config = json.load(f)

_WEIGHTS = _config.get('scorer_weights', {'coverage': 0.40, 'consistency': 0.35, 'gap': 0.25})
_CANONICAL = set(_config.get('canonical_concepts', []))
_TEST_QUERIES = _config.get('test_queries', [])
_SCORE_CACHE_PATH = WIKILOOP_ROOT / 'score_cache.json'
_CACHE_TTL_HOURS = 24


@dataclass
class WikiScore:
    coverage: float
    consistency: float
    gap: float
    total: float
    details: dict


def score_coverage() -> float:
    """Count raw/ docs with compiled:false vs total. No LLM. Returns 0.0-1.0."""
    raw_files = list(RAW_DIR.glob('*.md'))
    if not raw_files:
        return 1.0  # nothing to compile = perfect coverage

    compiled = 0
    for f in raw_files:
        text = f.read_text(encoding='utf-8')
        # Check frontmatter for compiled: true
        if text.startswith('---'):
            parts = text.split('---', 2)
            if len(parts) >= 3 and 'compiled: true' in parts[1]:
                compiled += 1

    return compiled / len(raw_files)


def score_consistency() -> float:
    """Compare wiki concepts against canonical list. No LLM. Returns 0.0-1.0."""
    if not _CANONICAL:
        return 1.0

    # Extract concept names referenced in wiki articles
    wiki_concepts = set()
    for md_file in WIKI_DIR.rglob('*.md'):
        text = md_file.read_text(encoding='utf-8').lower()
        for concept in _CANONICAL:
            # Check for concept name (with hyphens or spaces)
            variants = [concept.lower(), concept.lower().replace('-', ' '), concept.lower().replace('-', '')]
            for v in variants:
                if v in text:
                    wiki_concepts.add(concept)
                    break

    # Also scan index.md for concept references
    index_path = WIKILOOP_ROOT / 'index.md'
    if index_path.exists():
        index_text = index_path.read_text(encoding='utf-8').lower()
        for concept in _CANONICAL:
            if concept.lower() in index_text:
                wiki_concepts.add(concept)

    # Consistency = fraction of canonical concepts found in wiki
    # Orphans = concepts in wiki not in canonical (found via concept-like patterns)
    covered = len(wiki_concepts & _CANONICAL)
    return covered / len(_CANONICAL)


def _search_wiki(query: str, top_k: int = 3) -> list[str]:
    """Search wiki articles via BM25 + structural boost.
    Returns best 1000-char snippet per article."""
    from cli import search as cli_search
    results = cli_search(query, top_k=top_k)
    snippets = []
    for r in results:
        full_path = WIKILOOP_ROOT / r.path
        if full_path.exists():
            snippets.append(full_path.read_text(encoding='utf-8')[:1000])
    return snippets


def _load_score_cache() -> dict:
    """Load score_cache.json. Returns empty dict if missing."""
    if _SCORE_CACHE_PATH.exists():
        try:
            return json.loads(_SCORE_CACHE_PATH.read_text(encoding='utf-8'))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def _save_score_cache(cache: dict) -> None:
    """Write score_cache.json."""
    _SCORE_CACHE_PATH.write_text(json.dumps(cache, indent=2), encoding='utf-8')


def _query_content_hash(query: str, snippets: list[str]) -> str:
    """Per-query hash: query + actual snippets returned. Changes only when
    the search results for THIS query change, not when any wiki article changes."""
    h = hashlib.md5()
    h.update(query.encode())
    for s in snippets:
        h.update(s.encode())
    return h.hexdigest()


def score_gap() -> tuple[float, list]:
    """Test queries against wiki via search + llm.rate_confidence. Returns (score, details).
    Uses score_cache.json with per-query content hashes to skip LLM calls."""
    if not _TEST_QUERIES:
        return 1.0, []

    cache = _load_score_cache()
    now = datetime.now(timezone.utc)
    cache_hit = 0

    details = []
    total_confidence = 0.0

    for query in _TEST_QUERIES:
        # Always run search to get current snippets (cheap, no LLM)
        snippets = _search_wiki(query, top_k=5)
        query_hash = _query_content_hash(query, snippets)

        # Check cache: same per-query hash and < 24 hours old
        cached = cache.get(query)
        if cached and cached.get('content_hash') == query_hash:
            cached_time = datetime.fromisoformat(cached['scored_at'])
            age_hours = (now - cached_time).total_seconds() / 3600
            if age_hours < _CACHE_TTL_HOURS:
                confidence = cached['confidence']
                cache_hit += 1
                _logger.info('gap | CACHED | query=%s | confidence=%.2f', query, confidence)
                details.append({'query': query, 'confidence': confidence, 'snippets_found': len(snippets)})
                total_confidence += confidence
                continue

        # Cache miss — call LLM
        if snippets:
            confidence = rate_confidence(query, snippets)
        else:
            confidence = 0.0
        details.append({'query': query, 'confidence': confidence, 'snippets_found': len(snippets)})
        total_confidence += confidence
        _logger.info('gap | query=%s | confidence=%.2f | snippets=%d', query, confidence, len(snippets))

        # Update cache with per-query hash
        cache[query] = {
            'confidence': confidence,
            'snippets_found': len(snippets),
            'content_hash': query_hash,
            'scored_at': now.isoformat(),
        }

    _save_score_cache(cache)
    _logger.info('gap scoring | cache_hits=%d/%d', cache_hit, len(_TEST_QUERIES))

    avg = total_confidence / len(_TEST_QUERIES)
    return avg, details


def write_score_json(wiki_score: WikiScore) -> None:
    """Write score.json to wikiloop root."""
    data = asdict(wiki_score)
    data['scored_at'] = datetime.now(timezone.utc).isoformat()
    (WIKILOOP_ROOT / 'score.json').write_text(json.dumps(data, indent=2), encoding='utf-8')


def write_gap_report(details: list) -> None:
    """Write gap_report.md with unanswered queries and their confidence scores."""
    lines = ['# Gap Report\n']
    lines.append(f'Generated: {datetime.now(timezone.utc).isoformat()}\n')
    lines.append('## Unanswered or Weak Queries\n')

    weak = [d for d in details if d['confidence'] < 0.7]
    if not weak:
        lines.append('All test queries are well-covered.\n')
    else:
        for d in sorted(weak, key=lambda x: x['confidence']):
            lines.append(f"- **{d['confidence']:.2f}** — {d['query']} ({d['snippets_found']} snippets)\n")

    lines.append('\n## All Queries\n')
    for d in details:
        status = '✓' if d['confidence'] >= 0.7 else '✗'
        lines.append(f"- {status} {d['confidence']:.2f} — {d['query']}\n")

    (WIKILOOP_ROOT / 'gap_report.md').write_text(''.join(lines), encoding='utf-8')


def score_fast() -> WikiScore:
    """Fast scorer: coverage + consistency (no LLM) + cached gap score.
    Never calls LLM. Used inside loop iterations for keep/discard decisions."""
    _logger.info('score_fast started')

    cov = score_coverage()
    con = score_consistency()

    # Read cached gap score from score_cache.json — never call LLM
    cache = _load_score_cache()
    if cache and _TEST_QUERIES:
        total_conf = 0.0
        gap_details = []
        for query in _TEST_QUERIES:
            cached = cache.get(query, {})
            confidence = cached.get('confidence', 0.0)
            snippets_found = cached.get('snippets_found', 0)
            gap_details.append({'query': query, 'confidence': confidence, 'snippets_found': snippets_found})
            total_conf += confidence
        gap_score = total_conf / len(_TEST_QUERIES)
    else:
        gap_score = 0.0
        gap_details = []

    total = (
        cov * _WEIGHTS['coverage'] +
        con * _WEIGHTS['consistency'] +
        gap_score * _WEIGHTS['gap']
    )

    ws = WikiScore(
        coverage=round(cov, 4),
        consistency=round(con, 4),
        gap=round(gap_score, 4),
        total=round(total, 4),
        details={
            'raw_files': len(list(RAW_DIR.glob('*.md'))),
            'canonical_concepts': len(_CANONICAL),
            'test_queries': len(_TEST_QUERIES),
            'gap_details': gap_details,
        },
    )

    _logger.info('score_fast | coverage=%.2f consistency=%.2f gap=%.2f(cached) total=%.2f',
                 ws.coverage, ws.consistency, ws.gap, ws.total)
    return ws


def score() -> WikiScore:
    """Run all three sub-scorers. Write score.json. Return WikiScore."""
    _logger.info('scoring started')

    cov = score_coverage()
    con = score_consistency()
    gap_score, gap_details = score_gap()

    total = (
        cov * _WEIGHTS['coverage'] +
        con * _WEIGHTS['consistency'] +
        gap_score * _WEIGHTS['gap']
    )

    ws = WikiScore(
        coverage=round(cov, 4),
        consistency=round(con, 4),
        gap=round(gap_score, 4),
        total=round(total, 4),
        details={
            'raw_files': len(list(RAW_DIR.glob('*.md'))),
            'canonical_concepts': len(_CANONICAL),
            'test_queries': len(_TEST_QUERIES),
            'gap_details': gap_details,
        },
    )

    write_score_json(ws)
    write_gap_report(gap_details)
    _logger.info('scored | coverage=%.2f consistency=%.2f gap=%.2f total=%.2f',
                 ws.coverage, ws.consistency, ws.gap, ws.total)
    return ws
