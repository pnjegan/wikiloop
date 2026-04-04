"""
WikiLoop — cli.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Shared tool layer for ALL LLM operations.
    Every module that needs to search, fetch, or query the wiki calls cli.py.
    No module reads wiki files directly.

WHY THIS EXISTS:
    In v0.3 cli.py was Q&A-only. Karpathy's diagram shows Extra Tools
    sitting between raw/ and the ENTIRE LLM Engine — not just Q&A.
    compile uses search before writing. heal uses it for cross-reference.
    score uses it for gap testing. All four LLM operations share one layer.

    This means: when we upgrade search from grep to vector,
    EVERY operation benefits instantly. One change, everywhere.

    "Files are the database. The agent is the query engine." — practitioner thread

WHAT CALLS THIS:
    compile.py, index.py, score.py, heal.py,
    output.py, question.py, curate.py

WHAT THIS CALLS:
    File system (read only for wiki/ and raw/)
    llm.py (never directly — cli.py does not call LLM)

BUILD NOTES FOR CLAUDE CODE:
    v0 implementation: grep-based search (no vector DB, no embeddings)
    v1 upgrade: swap search() backend to vector — interface stays identical
    - search(): grep wiki/ for query terms, rank by term frequency
    - search_raw(): grep raw/ — used by heal.py only
    - get_related(): parse concept graph edges from index.md
    - All functions read-only — cli.py never writes anything
    - Log searches to logs/cli.log for debugging retrieval quality
═══════════════════════════════════════════════════════════════════════════════
"""

import re
import json
import logging
from pathlib import Path
from dataclasses import dataclass

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = WIKILOOP_ROOT / 'wiki'
RAW_DIR = WIKILOOP_ROOT / 'raw'
INDEX_PATH = WIKILOOP_ROOT / 'index.md'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.cli')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = logging.FileHandler(_LOG_DIR / 'cli.log')
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)


@dataclass
class SearchResult:
    path: str
    snippet: str
    score: float


def _grep_search(directory: Path, query: str, top_k: int) -> list[SearchResult]:
    """Grep-based search: rank files by term frequency. Read-only."""
    terms = [t.lower() for t in query.split() if len(t) > 2]
    if not terms:
        return []

    results = []
    for md_file in directory.rglob('*.md'):
        text = md_file.read_text(encoding='utf-8')
        text_lower = text.lower()
        hits = sum(text_lower.count(t) for t in terms)
        if hits > 0:
            # Extract snippet: first paragraph with a hit, or first 300 chars
            snippet = ''
            for para in text.split('\n\n'):
                if any(t in para.lower() for t in terms):
                    snippet = para.strip()[:300]
                    break
            if not snippet:
                snippet = text[:300].strip()
            rel_path = str(md_file.relative_to(WIKILOOP_ROOT))
            results.append(SearchResult(path=rel_path, snippet=snippet, score=float(hits)))

    results.sort(key=lambda r: r.score, reverse=True)
    _logger.info('search | dir=%s | query=%s | results=%d', directory.name, query[:50], len(results))
    return results[:top_k]


def search(query: str, top_k: int = 5) -> list[SearchResult]:
    """Search wiki/ articles. v0: grep. v1: vector. Interface never changes."""
    return _grep_search(WIKI_DIR, query, top_k)


def search_raw(query: str, top_k: int = 3) -> list[SearchResult]:
    """Search raw/ source docs. Used by heal.py exclusively."""
    return _grep_search(RAW_DIR, query, top_k)


def fetch_article(path: str) -> str:
    """Read a single wiki article by path. Read-only."""
    full = WIKILOOP_ROOT / path
    if not full.exists():
        raise FileNotFoundError(f"Article not found: {path}")
    return full.read_text(encoding='utf-8')


def _parse_index() -> dict:
    """Parse index.md into structured data. Cached per call."""
    if not INDEX_PATH.exists():
        return {'entries': [], 'edges': [], 'gaps': []}

    text = INDEX_PATH.read_text(encoding='utf-8')
    entries = []
    edges = []
    gaps = []

    for line in text.split('\n'):
        line = line.strip()
        # Entry: - [wiki/path](wiki/path) — summary | concepts: a, b | confidence: 0.9
        m = re.match(r'^- \[(.+?)\]\(.+?\) — (.+?)$', line)
        if m:
            path = m.group(1)
            rest = m.group(2)
            concepts = []
            confidence = 0.0
            cm = re.search(r'concepts:\s*(.+?)(?:\s*\||$)', rest)
            if cm:
                concepts = [c.strip() for c in cm.group(1).split(',')]
            cfm = re.search(r'confidence:\s*([\d.]+)', rest)
            if cfm:
                confidence = float(cfm.group(1))
            summary = rest.split('|')[0].strip()
            entries.append({'file': path, 'summary': summary, 'concepts': concepts, 'confidence': confidence})
            continue

        # Edge: - concept_a → concept_b [TYPE]
        em = re.match(r'^- (.+?) → (.+?) \[(.+?)\]$', line)
        if em:
            edges.append({'from': em.group(1), 'to': em.group(2), 'type': em.group(3)})
            continue

        # Gap: - gap_name
        if line.startswith('- ') and '→' not in line and '[' not in line:
            # Only in Gaps section
            gap_text = line[2:].strip()
            if gap_text and not gap_text.startswith('['):
                gaps.append(gap_text)

    return {'entries': entries, 'edges': edges, 'gaps': gaps}


def list_concepts(prefix: str = '') -> list[str]:
    """List all concepts in the backlink graph from index.md. Read-only."""
    idx = _parse_index()
    concepts = set()
    for entry in idx['entries']:
        for c in entry.get('concepts', []):
            concepts.add(c)
    # Also collect from edges
    for edge in idx['edges']:
        concepts.add(edge['from'])
        concepts.add(edge['to'])

    if prefix:
        concepts = {c for c in concepts if c.startswith(prefix)}
    return sorted(concepts)


def get_related(concept: str, depth: int = 1) -> list[str]:
    """Graph traversal. Returns articles N hops from concept via edges. Read-only."""
    idx = _parse_index()

    # Build adjacency from edges
    adj: dict[str, set[str]] = {}
    for edge in idx['edges']:
        adj.setdefault(edge['from'], set()).add(edge['to'])
        adj.setdefault(edge['to'], set()).add(edge['from'])

    # BFS to depth N
    visited = set()
    frontier = {concept}
    for _ in range(depth):
        next_frontier = set()
        for c in frontier:
            visited.add(c)
            for neighbor in adj.get(c, set()):
                if neighbor not in visited:
                    next_frontier.add(neighbor)
        frontier = next_frontier
    visited.update(frontier)
    visited.discard(concept)

    # Map concepts back to article paths
    concept_to_file = {}
    for entry in idx['entries']:
        for c in entry.get('concepts', []):
            concept_to_file[c] = entry['file']

    articles = set()
    for c in visited:
        if c in concept_to_file:
            articles.add(concept_to_file[c])

    return sorted(articles)


def get_edges(article_path: str) -> list[dict]:
    """All backlink edges for one article from index.md. Read-only."""
    idx = _parse_index()

    # Find concepts for this article
    article_concepts = set()
    for entry in idx['entries']:
        if entry['file'] == article_path:
            article_concepts.update(entry.get('concepts', []))

    # Find edges involving those concepts
    matching = []
    for edge in idx['edges']:
        if edge['from'] in article_concepts or edge['to'] in article_concepts:
            matching.append(edge)

    return matching


def get_gaps() -> list[str]:
    """Current known gaps from index.md Gaps section. Read-only."""
    idx = _parse_index()
    # Deduplicate
    return sorted(set(idx['gaps']))


def get_uncompiled() -> list[Path]:
    """Raw docs not yet compiled. Used by loop.py. Read-only."""
    uncompiled = []
    for f in sorted(RAW_DIR.glob('*.md')):
        text = f.read_text(encoding='utf-8')
        if text.startswith('---'):
            parts = text.split('---', 2)
            if len(parts) >= 3 and 'compiled: false' in parts[1]:
                uncompiled.append(f)
    return uncompiled


def get_score() -> dict:
    """Latest WikiScore from score.json. Read-only."""
    score_path = WIKILOOP_ROOT / 'score.json'
    if not score_path.exists():
        return {}
    return json.loads(score_path.read_text(encoding='utf-8'))
