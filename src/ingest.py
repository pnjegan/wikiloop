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
import re
import hashlib
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests
from markdownify import markdownify as md
from bs4 import BeautifulSoup
from readability import Document as ReadabilityDocument

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = WIKILOOP_ROOT / "raw"
RAW_DIR.mkdir(exist_ok=True)
_LOG_DIR = WIKILOOP_ROOT / "logs"
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.ingest')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'ingest.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)


def slugify(name: str) -> str:
    """Convert filename or URL to a clean slug for the raw/ filename."""
    # For URLs, use the last path segment
    if name.startswith(('http://', 'https://')):
        parsed = urlparse(name)
        name = parsed.path.rstrip('/').split('/')[-1] or parsed.netloc
    # Strip extension
    name = Path(name).stem if '.' in Path(name).name else name
    # Lowercase, replace non-alphanum with hyphens, collapse
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    return slug or 'untitled'


def add_frontmatter(content: str, source: str, word_count: int) -> str:
    """Add WikiLoop frontmatter to markdown content."""
    # Determine file_type
    if source.startswith(('http://', 'https://')):
        file_type = 'url'
    else:
        file_type = Path(source).suffix.lstrip('.') or 'unknown'
    fm = (
        "---\n"
        f"source: {source}\n"
        f"ingested_at: {datetime.now(timezone.utc).isoformat()}\n"
        f"file_type: {file_type}\n"
        f"word_count: {word_count}\n"
        "compiled: false\n"
        "---\n\n"
    )
    return fm + content


def to_markdown(source: str) -> str:
    """Convert source (file path or URL) to clean markdown string."""
    # URL — fetch, readability extract, then markdown convert
    if source.startswith(('http://', 'https://')):
        resp = requests.get(source, timeout=30, headers={
            'User-Agent': 'WikiLoop/1.0 (knowledge-base builder)',
        })
        resp.raise_for_status()
        # Readability extracts main content, strips nav/footer/boilerplate
        doc = ReadabilityDocument(resp.text)
        clean_html = doc.summary()
        title = doc.title()
        body = md(clean_html, strip=['script', 'style', 'img']).strip()
        # Prepend title if readability found one
        if title and not body.startswith(title):
            body = f"# {title}\n\n{body}"
        return body

    path = Path(source)
    if not path.exists():
        raise FileNotFoundError(f"Source not found: {source}")

    suffix = path.suffix.lower()

    if suffix in ('.md', '.txt'):
        return path.read_text(encoding='utf-8').strip()

    if suffix == '.pdf':
        from pdfminer.high_level import extract_text
        return extract_text(str(path)).strip()

    if suffix in ('.html', '.htm'):
        soup = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
        return md(str(soup), strip=['script', 'style']).strip()

    if suffix == '.docx':
        import docx
        doc = docx.Document(str(path))
        return '\n\n'.join(p.text for p in doc.paragraphs if p.text.strip()).strip()

    raise ValueError(f"Unsupported file type: {suffix}")


def ingest(source: str) -> Path:
    """
    Ingest a file or URL into raw/.
    Returns the path of the created .md file.
    """
    content = to_markdown(source)
    word_count = len(content.split())
    slug = slugify(source)
    out_path = RAW_DIR / f"{slug}.md"

    # Deduplicate by content hash
    content_hash = hashlib.sha256(content.encode()).hexdigest()
    if out_path.exists():
        existing = out_path.read_text(encoding='utf-8')
        # Extract body after frontmatter
        parts = existing.split('---', 2)
        existing_body = parts[2].strip() if len(parts) >= 3 else existing
        if hashlib.sha256(existing_body.encode()).hexdigest() == content_hash:
            print(f"Already ingested: {out_path.relative_to(WIKILOOP_ROOT)}")
            _logger.info('skip (duplicate) | %s', source)
            return out_path

    full = add_frontmatter(content, source, word_count)
    out_path.write_text(full, encoding='utf-8')
    print(f"Ingested: {out_path.relative_to(WIKILOOP_ROOT)} ({word_count} words)")
    _logger.info('ingested | %s | %d words | %s', source, word_count, out_path.name)
    return out_path

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingest.py <file_or_url>")
        sys.exit(1)
    result = ingest(sys.argv[1])
    print(f"Ingested: {result}")
