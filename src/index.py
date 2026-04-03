"""
WikiLoop — index.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Maintain the backlink graph in index.md.
    Runs AFTER compile.py in every loop iteration.
    Has full dedicated attention — does not compete with article writing.

WHY THIS EXISTS (why split from compile.py):
    When compile.py wrote articles AND maintained the index in one LLM call,
    the two jobs competed for token budget. The article got the attention.
    The index got leftover tokens. Index quality degraded invisibly.
    Splitting into two dedicated calls solved this completely.

    Karpathy's diagram shows Indexing as a SEPARATE box in the LLM Engine.
    That is a deliberate architectural choice, not an oversight.

CRITICAL RULE:
    index.py never writes article content.
    index.py only maintains index.md.
    These are completely separate concerns.

WHAT CALLS THIS:
    loop.py (called immediately after compile.py returns)

WHAT THIS CALLS:
    llm.py (with index_agent.md as system prompt, not AGENT.md)

INPUT:
    article_path: Path to wiki article just written by compile.py
    compile_result: CompileResult from compile.py (has index_delta hint)

OUTPUT:
    IndexDelta dataclass:
        updated_rows: list  — article registry entries to update
        new_edges: list     — concept graph edges to add
        new_gaps: list      — concepts mentioned but not yet covered

BUILD NOTES FOR CLAUDE CODE:
    - Use src/prompts/index_agent.md as system prompt (NOT AGENT.md)
    - Read the article compile.py just wrote
    - Read current index.md for context
    - Parse LLM JSON output strictly
    - merge_delta: update only changed rows — NEVER rewrite full index
    - Index must stay under 4000 tokens — check after every merge
    - If index exceeds 4000 tokens: split into index.md + registry.md
    - Log to logs/index.log: timestamp, article indexed, edges added, gaps found
═══════════════════════════════════════════════════════════════════════════════
"""

from pathlib import Path
from dataclasses import dataclass, field
from compile import CompileResult

WIKILOOP_ROOT = Path(__file__).parent.parent
INDEX_PATH = WIKILOOP_ROOT / "index.md"
MAX_INDEX_TOKENS = 4000

@dataclass
class IndexDelta:
    updated_rows: list = field(default_factory=list)
    new_edges: list = field(default_factory=list)
    new_gaps: list = field(default_factory=list)

def update_index(article_path: Path, compile_result: CompileResult) -> IndexDelta:
    """
    Read the compiled article. Update index.md backlink graph.
    Returns delta of what changed.
    """
    raise NotImplementedError("Claude Code builds this")

def merge_delta(delta: IndexDelta) -> None:
    """Merge IndexDelta into index.md. Never rewrites full index."""
    raise NotImplementedError("Claude Code builds this")

def estimate_tokens(text: str) -> int:
    """Rough token estimate: len(text) / 4"""
    return len(text) // 4

def check_index_size() -> bool:
    """Return True if index.md is within token limit."""
    raise NotImplementedError("Claude Code builds this")

def split_index_if_needed() -> None:
    """If index exceeds MAX_INDEX_TOKENS, split into index.md + registry.md."""
    raise NotImplementedError("Claude Code builds this")
