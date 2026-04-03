"""
WikiLoop — output.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Render Q&A answers and insights as formatted outputs.
    File everything back into wiki/syntheses/ automatically.
    Every exploration adds up — nothing is thrown away.

WHY THIS EXISTS:
    Karpathy's diagram is explicit: Outputs are first-class.
    The right arrow is labelled "Explorations add up."
    In v0.3 answers appeared and disappeared. That is wasted compounding.
    Every Q&A answer is new knowledge. Every visualisation is a synthesis.
    output.py captures that and files it back so the next loop benefits.

THREE OUTPUT FORMATS (v0 ships markdown only):
    md      → wiki article in wiki/syntheses/
    slides  → Marp format .md in wiki/syntheses/
    chart   → matplotlib image + caption article (v1)

FILING BACK:
    After writing output, output.py calls:
    1. index.update(output_path)  — update backlink graph
    2. score()                    — re-score (wiki just got richer)

    This closes the compounding loop.

WHAT CALLS THIS:
    User (question → answer → file back)
    question.py (auto-file research question answers)

BUILD NOTES FOR CLAUDE CODE:
    v0: implement md format only
    - render_markdown: LLM writes wiki article from query+answer
    - slugify query for filename
    - Save to wiki/syntheses/{slug}.md
    - Call index.update() and score() after saving
    - Print: "Filed: wiki/syntheses/{slug}.md"
    v1: add Marp slides format
    v2: add matplotlib charts
═══════════════════════════════════════════════════════════════════════════════
"""

from pathlib import Path

WIKILOOP_ROOT = Path(__file__).parent.parent

def render_and_file(query: str, answer: str, format: str = 'md') -> Path:
    """
    Render Q&A as formatted output. File back into wiki/syntheses/.
    Returns path of filed output.
    """
    raise NotImplementedError("Claude Code builds this")

def render_markdown(query: str, answer: str) -> str:
    """LLM writes structured wiki article from Q&A. Returns markdown string."""
    raise NotImplementedError("Claude Code builds this")

def render_marp(query: str, answer: str) -> str:
    """LLM writes Marp slide deck from Q&A. Returns Marp markdown string."""
    raise NotImplementedError("Claude Code builds this")

def slugify(query: str) -> str:
    """Convert query to clean filename slug."""
    raise NotImplementedError("Claude Code builds this")
