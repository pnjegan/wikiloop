"""
WikiLoop — ingest.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Convert any source file into clean markdown and save to raw/.
    This is the ONLY entry point for new material into the system.

WHY THIS EXISTS:
    The rest of the pipeline expects clean markdown in raw/.
    ingest.py is the normalisation layer that makes that guarantee.
    If a file type is not supported, it fails loudly — no silent skips.

WHAT CALLS THIS:
    loop.py (on file watcher trigger)
    curate.py (after a source passes quality gate)
    User directly (command line: python ingest.py <file>)

WHAT THIS CALLS:
    Nothing. ingest.py has zero dependencies on other WikiLoop modules.
    This is intentional — it is the first module in the chain.

SUPPORTED INPUT FORMATS:
    .md, .txt          → copy as-is with frontmatter added
    .pdf               → extract text (use pdfminer.six)
    .html, .htm        → strip tags, extract content
    .docx              → extract text (use python-docx)
    URLs               → fetch and convert (use requests + markdownify)

OUTPUT FORMAT:
    Every file saved to raw/ gets this frontmatter:
    ---
    source: original filename or URL
    ingested_at: ISO timestamp
    file_type: original extension
    word_count: integer
    compiled: false
    ---

BUILD NOTES FOR CLAUDE CODE:
    - pip install pdfminer.six python-docx markdownify requests
    - Always add frontmatter — score.py needs compiled: false to find uncompiled docs
    - File saved to raw/{slug}.md where slug is derived from original filename
    - Print confirmation: "Ingested: raw/{slug}.md ({word_count} words)"
    - If file already exists in raw/ with same content hash → skip, print "Already ingested"
    - Log to logs/ingest.log
═══════════════════════════════════════════════════════════════════════════════
"""

import sys
import hashlib
from pathlib import Path
from datetime import datetime

WIKILOOP_ROOT = Path(__file__).parent.parent
RAW_DIR = WIKILOOP_ROOT / "raw"

def ingest(source: str) -> Path:
    """
    Ingest a file or URL into raw/.
    Returns the path of the created .md file.
    """
    raise NotImplementedError("Claude Code builds this")

def to_markdown(source: str) -> str:
    """Convert source (file path or URL) to clean markdown string."""
    raise NotImplementedError("Claude Code builds this")

def add_frontmatter(content: str, source: str, word_count: int) -> str:
    """Add WikiLoop frontmatter to markdown content."""
    raise NotImplementedError("Claude Code builds this")

def slugify(name: str) -> str:
    """Convert filename or URL to a clean slug for the raw/ filename."""
    raise NotImplementedError("Claude Code builds this")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingest.py <file_or_url>")
        sys.exit(1)
    result = ingest(sys.argv[1])
    print(f"Ingested: {result}")
