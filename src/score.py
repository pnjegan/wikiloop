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

import frontmatter as fm_lib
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

_SCORER_CFG = _config.get('scorer', {})
_SOURCE_WEIGHTS = _SCORER_CFG.get('source_weights', {
    'llms_txt': 3.0, 'sitemap': 2.0, 'manual': 2.5, 'field_note': 2.5,
    'bookmark': 1.0, 'bookmarkbrain-high': 2.0, 'bookmarkbrain-medium': 1.0,
    'bookmarkbrain-low': 0.2, 'default': 1.0
})
_TEST_QUERIES = _config.get('test_queries', [])
_SCORE_CACHE_PATH = WIKILOOP_ROOT / 'score_cache.json'
_CACHE_TTL_HOURS = 24


@dataclass
class WikiScore:
    coverage: float
    consistency: float
    trust_rate: float
    answer_quality: float
    total: float
    details: dict

    @property
    def gap(self) -> float:
        """Backward-compatible alias — loop.py and MEMORY.md reference .gap"""
        return self.answer_quality


def _classify_source(meta: dict) -> str:
    """Classify a raw doc into a source_weights key."""
    source = meta.get('source', '')
    signal = meta.get('signal_score', 0)
    file_type = meta.get('file_type', '')

    # Official docs (llms.txt crawl)
    if source and source.startswith('http') and any(d in source for d in [
        'anthropic.com', 'docs.confluent', 'apache.org', 'openai.com',
        'docs.aws', 'developer.mozilla', 'platform.claude'
    ]):
        return 'llms_txt'

    # Field notes
    if file_type in ('manual', 'field-note') or source in ('field-note', 'manual'):
        return 'field-note'

    # BookmarkBrain with signal tiers
    if source == 'bookmarkbrain':
        if isinstance(signal, (int, float)) and signal >= 7:
            return 'bookmarkbrain-high'
        elif isinstance(signal, (int, float)) and signal >= 4:
            return 'bookmarkbrain-medium'
        else:
            return 'bookmarkbrain-low'

    return 'default'


def score_coverage() -> float:
    """Signal-weighted coverage: high-value docs count more than low-signal tweets.
    No LLM. Returns 0.0-1.0."""
    raw_files = list(RAW_DIR.glob('*.md'))
    if not raw_files:
        return 1.0

    weighted_total = 0.0
    weighted_compiled = 0.0

    for f in raw_files:
        try:
            doc = fm_lib.load(f)
            meta = dict(doc.metadata)
        except:
            meta = {}

        source_key = _classify_source(meta)
        weight = _SOURCE_WEIGHTS.get(source_key, _SOURCE_WEIGHTS.get('default', 1.0))

        weighted_total += weight

        is_compiled = meta.get('compiled', False)
        if is_compiled:
            weighted_compiled += weight

    if weighted_total == 0:
        return 1.0

    score = weighted_compiled / weighted_total
    _logger.info('coverage(weighted) | compiled=%.1f/%.1f | score=%.4f',
                 weighted_compiled, weighted_total, score)
    return score


def score_consistency() -> float:
    """Domain-agnostic consistency check. No LLM. Returns 0.0-1.0.

    Check A — Duplicate titles: articles with >80% title word overlap → penalty
    Check B — Uncertain articles: confidence:uncertain → small penalty
    Check C — Orphan articles: articles with very short content (<100 chars) → penalty
    """
    penalty = 0.0
    duplicates_found = []
    uncertain_count = 0

    wiki_files = list(WIKI_DIR.rglob('*.md'))
    if not wiki_files:
        return 1.0

    # Extract titles
    titles: list[tuple[Path, set[str]]] = []
    for md_file in wiki_files:
        try:
            text = md_file.read_text(encoding='utf-8')
            # Skip frontmatter
            body = re.sub(r'^---[\s\S]*?---\s*', '', text)
            first_line = body.split('\n', 1)[0].lstrip('# ').strip().lower()
            title_words = set(first_line.split()) - {'the', 'a', 'an', 'in', 'of', 'and', 'for', 'to'}
            titles.append((md_file, title_words))

            # Check B: uncertain confidence
            if 'confidence: uncertain' in text:
                uncertain_count += 1
                penalty += 0.02
        except:
            pass

    # Check A: duplicate title detection
    # Require >= 3 overlapping words AND >= 90% overlap to avoid false positives
    # on short titles like "agentic loop" matching "claude agentic loop"
    for i in range(len(titles)):
        for j in range(i + 1, len(titles)):
            words_a = titles[i][1]
            words_b = titles[j][1]
            if not words_a or not words_b or min(len(words_a), len(words_b)) < 2:
                continue
            common = words_a & words_b
            overlap = len(common) / min(len(words_a), len(words_b))
            if overlap >= 0.9 and len(common) >= 3:
                penalty += 0.05
                duplicates_found.append(f"{titles[i][0].name} ≈ {titles[j][0].name}")

    if duplicates_found:
        _logger.info('consistency | duplicates: %s', duplicates_found[:5])
    if uncertain_count:
        _logger.info('consistency | uncertain articles: %d', uncertain_count)

    result = max(0.0, 1.0 - min(penalty, 0.20))
    _logger.info('consistency | penalty=%.3f | score=%.4f | duplicates=%d | uncertain=%d',
                 penalty, result, len(duplicates_found), uncertain_count)
    return result


def score_trust_rate() -> float:
    """Trust Rate = (explored articles / total articles) x avg confidence.
    Only counts wiki_role=article. No LLM. Returns 0.0-1.0.

    explored=true AND high confidence → contributes 1.0
    unexplored AND uncertain → contributes 0.1
    """
    conf_weights = {'high': 1.0, 'medium': 0.6, 'low': 0.3, 'uncertain': 0.1}

    total_articles = 0
    explored_weighted = 0.0
    total_weighted = 0.0

    for md_file in WIKI_DIR.rglob('*.md'):
        try:
            doc = fm_lib.load(md_file)
            role = doc.get('wiki_role', 'article')
            if role != 'article':
                continue

            total_articles += 1
            conf = doc.get('confidence', 'medium')
            weight = conf_weights.get(conf, 0.6)
            total_weighted += weight

            if doc.get('explored', False):
                explored_weighted += weight
        except:
            pass

    if total_weighted == 0:
        return 0.0

    rate = explored_weighted / total_weighted
    _logger.info('trust_rate | articles=%d | explored=%.2f/%.2f | rate=%.4f',
                 total_articles, explored_weighted, total_weighted, rate)
    return rate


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
    """Answer quality scorer. Prefers user ratings when available (>= 5 ratings),
    falls back to LLM confidence on test queries otherwise.
    Uses score_cache.json with per-query content hashes to skip LLM calls."""

    # Primary signal: user ratings from ratings.json
    ratings_file = WIKILOOP_ROOT / 'ratings.json'
    if ratings_file.exists():
        try:
            data = json.loads(ratings_file.read_text(encoding='utf-8'))
            ratings = data.get('ratings', [])
            # Filter to valid ratings (must have query + rating 1-5)
            ratings = [r for r in ratings
                       if isinstance(r.get('rating'), (int, float))
                       and 1 <= r['rating'] <= 5
                       and r.get('query')]
            if len(ratings) >= 5:
                recent = ratings[-20:]
                avg = sum(r['rating'] for r in recent) / len(recent)
                quality = avg / 5.0  # normalize to 0.0-1.0
                details = [{
                    'query': r['query'],
                    'confidence': r['rating'] / 5.0,
                    'snippets_found': 1,
                    'source': 'user_rating',
                } for r in recent[-12:]]
                _logger.info('gap | using %d user ratings | avg=%.2f | quality=%.4f',
                             len(recent), avg, quality)
                return quality, details
        except Exception as e:
            _logger.warning('gap | ratings load failed: %s', e)

    # Fallback: LLM confidence on test queries (from config or questions.md)
    _logger.info('gap | using LLM fallback (ratings < 5)')

    # Try questions.md if test_queries is empty
    queries = list(_TEST_QUERIES)
    if not queries:
        questions_file = WIKILOOP_ROOT / 'questions.md'
        if questions_file.exists():
            for line in questions_file.read_text(encoding='utf-8').splitlines():
                line = re.sub(r'^\d+\.\s*', '', line.strip())
                if line and not line.startswith('#') and len(line) > 10:
                    queries.append(line)
            queries = queries[:12]

    if not queries:
        _logger.info('gap | no test queries and no questions.md — returning neutral 0.5')
        return 0.5, []

    cache = _load_score_cache()
    now = datetime.now(timezone.utc)
    cache_hit = 0

    details = []
    total_confidence = 0.0

    for query in queries:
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
    _logger.info('gap scoring | cache_hits=%d/%d', cache_hit, len(queries))

    avg = total_confidence / len(queries)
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
    """Fast scorer: all sub-scores without LLM calls.
    Uses cached gap/ratings. Used inside loop iterations for keep/discard."""
    _logger.info('score_fast started')

    cov = score_coverage()
    con = score_consistency()
    trust = score_trust_rate()

    # Answer quality: try user ratings, fallback to cached LLM scores
    aq_score = 0.0
    aq_details = []
    ratings_file = WIKILOOP_ROOT / 'ratings.json'
    ratings_used = False
    if ratings_file.exists():
        try:
            data = json.loads(ratings_file.read_text(encoding='utf-8'))
            ratings = data.get('ratings', [])
            if len(ratings) >= 5:
                recent = ratings[-20:]
                aq_score = sum(r['rating'] for r in recent) / len(recent) / 5.0
                aq_details = [{'query': r['query'], 'confidence': r['rating'] / 5.0,
                               'snippets_found': 1, 'source': 'user_rating'} for r in recent[-12:]]
                ratings_used = True
        except Exception:
            pass

    if not ratings_used:
        cache = _load_score_cache()
        cached_queries = [q for q in cache if isinstance(cache[q], dict) and 'confidence' in cache[q]]
        if cached_queries:
            total_conf = 0.0
            for query in cached_queries:
                entry = cache[query]
                confidence = entry.get('confidence', 0.0)
                snippets_found = entry.get('snippets_found', 0)
                aq_details.append({'query': query, 'confidence': confidence, 'snippets_found': snippets_found})
                total_conf += confidence
            aq_score = total_conf / len(cached_queries)
        else:
            aq_score = 0.5  # neutral when no ratings and no cache

    # WikiScore v2 formula: coverage*0.35 + trust_rate*0.35 + answer_quality*0.30
    total = cov * 0.35 + trust * 0.35 + aq_score * 0.30

    ws = WikiScore(
        coverage=round(cov, 4),
        consistency=round(con, 4),
        trust_rate=round(trust, 4),
        answer_quality=round(aq_score, 4),
        total=round(total, 4),
        details={
            'raw_files': len(list(RAW_DIR.glob('*.md'))),
            'answer_quality_details': aq_details,
        },
    )

    _logger.info('score_fast | cov=%.2f con=%.2f trust=%.2f aq=%.2f total=%.2f',
                 ws.coverage, ws.consistency, ws.trust_rate, ws.answer_quality, ws.total)
    return ws


def score() -> WikiScore:
    """Run all sub-scorers. Write score.json. Return WikiScore."""
    _logger.info('scoring started')

    cov = score_coverage()
    con = score_consistency()
    trust = score_trust_rate()
    aq_score, aq_details = score_gap()

    # WikiScore v2 formula: coverage*0.35 + trust_rate*0.35 + answer_quality*0.30
    total = cov * 0.35 + trust * 0.35 + aq_score * 0.30

    ws = WikiScore(
        coverage=round(cov, 4),
        consistency=round(con, 4),
        trust_rate=round(trust, 4),
        answer_quality=round(aq_score, 4),
        total=round(total, 4),
        details={
            'raw_files': len(list(RAW_DIR.glob('*.md'))),
            'test_queries': len(_TEST_QUERIES) or 'auto',
            'answer_quality_details': aq_details,
        },
    )

    write_score_json(ws)
    write_gap_report(aq_details)
    _logger.info('scored | cov=%.2f con=%.2f trust=%.2f aq=%.2f total=%.2f',
                 ws.coverage, ws.consistency, ws.trust_rate, ws.answer_quality, ws.total)
    return ws


if __name__ == '__main__':
    ws = score()
    print(f'WikiScore: {ws.total:.4f}')
    print(f'  Signal Coverage:  {ws.coverage:.4f}  (x0.35)')
    print(f'  Consistency:      {ws.consistency:.4f}  (diagnostic)')
    print(f'  Trust Rate:       {ws.trust_rate:.4f}  (x0.35)')
    print(f'  Answer Quality:   {ws.answer_quality:.4f}  (x0.30)')
