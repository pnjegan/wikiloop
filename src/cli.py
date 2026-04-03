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

from pathlib import Path
from dataclasses import dataclass

WIKILOOP_ROOT = Path(__file__).parent.parent

@dataclass
class SearchResult:
    path: str
    snippet: str
    score: float

def search(query: str, top_k: int = 5) -> list[SearchResult]:
    """Search wiki/ articles. v0: grep. v1: vector. Interface never changes."""
    raise NotImplementedError("Claude Code builds this")

def search_raw(query: str, top_k: int = 3) -> list[SearchResult]:
    """Search raw/ source docs. Used by heal.py exclusively."""
    raise NotImplementedError("Claude Code builds this")

def fetch_article(path: str) -> str:
    """Read a single wiki article by path."""
    raise NotImplementedError("Claude Code builds this")

def list_concepts(prefix: str = '') -> list[str]:
    """List all concepts in the backlink graph from index.md."""
    raise NotImplementedError("Claude Code builds this")

def get_related(concept: str, depth: int = 1) -> list[str]:
    """Graph traversal. Returns articles N hops from concept via edges."""
    raise NotImplementedError("Claude Code builds this")

def get_edges(article_path: str) -> list[dict]:
    """All backlink edges for one article from index.md."""
    raise NotImplementedError("Claude Code builds this")

def get_gaps() -> list[str]:
    """Current known gaps from gap_report.md."""
    raise NotImplementedError("Claude Code builds this")

def get_uncompiled() -> list[Path]:
    """Raw docs not yet compiled. Used by loop.py."""
    raise NotImplementedError("Claude Code builds this")

def get_score() -> dict:
    """Latest WikiScore from score.json."""
    raise NotImplementedError("Claude Code builds this")
