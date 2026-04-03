"""
WikiLoop — compile.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Read a raw/ source document and write a structured wiki article.
    This is the ONLY place new knowledge enters the wiki.

WHY THIS EXISTS:
    The core intelligence of WikiLoop. The LLM reads the source document
    and the current index, decides where the knowledge fits, and writes
    a clean wiki article. It never touches the index directly — that is
    index.py's job.

CRITICAL RULE — NEVER VIOLATE:
    compile.py NEVER writes to raw/
    compile.py NEVER imports score.py
    compile.py NEVER maintains the index (index.py does that)
    These rules enforce the human/LLM surface separation.

WHAT CALLS THIS:
    loop.py (primary caller in the autoresearch loop)

WHAT THIS CALLS:
    llm.py — to compile the article
    (index.py is called by loop.py AFTER compile returns, not by compile itself)

INPUT:
    raw_doc_path: Path to a .md file in raw/

OUTPUT:
    CompileResult dataclass:
        file: str           — path of wiki article written
        action: str         — "create" or "update"
        content: str        — the article markdown
        index_delta: dict   — changes to merge into index.md
        new_directory_proposed: bool

BUILD NOTES FOR CLAUDE CODE:
    - Read AGENT.md as the system prompt for the LLM call
    - Read index.md for routing context
    - Read the raw source document
    - Parse LLM JSON output strictly — if malformed, raise CompileError
    - Validate write target: file must be inside wiki/ — raise if not
    - Write the article file
    - Mark the raw doc as compiled: update frontmatter compiled: true
    - Log to logs/compile.log: timestamp, raw doc, article written, tokens used
    - Do NOT call index.py — loop.py does that after compile returns
═══════════════════════════════════════════════════════════════════════════════
"""

from pathlib import Path
from dataclasses import dataclass

WIKILOOP_ROOT = Path(__file__).parent.parent

@dataclass
class CompileResult:
    file: str
    action: str          # "create" or "update"
    content: str
    index_delta: dict
    new_directory_proposed: bool = False
    tokens_used: int = 0

class CompileError(Exception):
    pass

def compile(raw_doc_path: Path) -> CompileResult:
    """
    Read raw doc, write wiki article, return CompileResult.
    Does NOT update index — loop.py calls index.py after this returns.
    """
    raise NotImplementedError("Claude Code builds this")

def validate_write_target(file_path: str) -> None:
    """Raise CompileError if file_path is outside wiki/."""
    raise NotImplementedError("Claude Code builds this")

def mark_compiled(raw_doc_path: Path) -> None:
    """Update frontmatter in raw doc: compiled: true, compiled_at: timestamp."""
    raise NotImplementedError("Claude Code builds this")
