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

import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime, timezone

from llm import complete

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
_PROMPTS_DIR = WIKILOOP_ROOT / 'src' / 'prompts'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.compile')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'compile.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)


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


def validate_write_target(file_path: str) -> None:
    """Raise CompileError if file_path is outside wiki/."""
    resolved = (WIKILOOP_ROOT / file_path).resolve()
    wiki_dir = (WIKILOOP_ROOT / 'wiki').resolve()
    if not str(resolved).startswith(str(wiki_dir)):
        raise CompileError(f"Write target outside wiki/: {file_path}")


def mark_compiled(raw_doc_path: Path) -> None:
    """Update frontmatter in raw doc: compiled: true, compiled_at: timestamp."""
    text = raw_doc_path.read_text(encoding='utf-8')
    if text.startswith('---'):
        parts = text.split('---', 2)
        if len(parts) >= 3:
            fm = parts[1]
            fm = fm.replace('compiled: false', 'compiled: true')
            timestamp = datetime.now(timezone.utc).isoformat()
            fm += f"compiled_at: {timestamp}\n"
            text = f"---{fm}---{parts[2]}"
            raw_doc_path.write_text(text, encoding='utf-8')


def compile(raw_doc_path: Path) -> CompileResult:
    """
    Read raw doc, write wiki article, return CompileResult.
    Does NOT update index — loop.py calls index.py after this returns.
    """
    raw_doc_path = Path(raw_doc_path)
    if not raw_doc_path.exists():
        raise CompileError(f"Raw doc not found: {raw_doc_path}")

    # Read inputs
    raw_content = raw_doc_path.read_text(encoding='utf-8')
    system_prompt = (_PROMPTS_DIR / 'AGENT.md').read_text(encoding='utf-8')
    index_path = WIKILOOP_ROOT / 'index.md'
    index_content = index_path.read_text(encoding='utf-8') if index_path.exists() else ''

    # Truncate raw content to cap input cost (huge docs like SDK refs)
    MAX_RAW_WORDS = 9000
    raw_words = raw_content.split()
    if len(raw_words) > MAX_RAW_WORDS:
        raw_content = ' '.join(raw_words[:MAX_RAW_WORDS])
        raw_content += '\n\n[Document truncated at 9000 words]'
        _logger.info('truncated raw | %s | %dw→%dw',
                     raw_doc_path.name, len(raw_words), MAX_RAW_WORDS)

    # Truncate index to avoid paying more for routing context than content
    # At 1500 words we still get ~50 article summaries for routing
    MAX_INDEX_WORDS = 1500
    index_words = index_content.split()
    if len(index_words) > MAX_INDEX_WORDS:
        index_content = ' '.join(index_words[:MAX_INDEX_WORDS])
        index_content += '\n[Index truncated]'

    # Extract domain context from raw doc frontmatter
    domain_ctx = ''
    if raw_content.startswith('---'):
        try:
            fm_end = raw_content.index('---', 3)
            fm_block = raw_content[3:fm_end]
            import re as _re
            dm = _re.search(r'domain:\s*(.+)', fm_block)
            su = _re.search(r'source_url:\s*(.+)', fm_block)
            if dm:
                domain_ctx += f"Domain: {dm.group(1).strip()}\n"
            if su:
                domain_ctx += f"Source: {su.group(1).strip()}\n"
        except ValueError:
            pass

    # Build the user prompt
    user_prompt = (
        f"{domain_ctx}"
        f"## Current Wiki Index\n{index_content}\n\n"
        f"## Raw Source Document\nPath: {raw_doc_path.name}\n\n{raw_content}"
    )

    # Call LLM — scale max_tokens for long source docs
    word_count = len(raw_content.split())
    if word_count > 5000:
        max_tokens = 8192
    elif word_count > 2000:
        max_tokens = 6144
    else:
        max_tokens = 4096
    _logger.info('compiling | raw=%s | words=%d | max_tokens=%d', raw_doc_path.name, word_count, max_tokens)
    response_text = complete(user_prompt, system=system_prompt, max_tokens=max_tokens)

    # Parse JSON — strip markdown fences if present
    text = response_text.strip()
    if text.startswith('```'):
        lines = text.split('\n')
        text = '\n'.join(lines[1:-1])
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise CompileError(f"LLM returned invalid JSON: {e}\nRaw output:\n{text}")

    # Validate required fields
    for field in ('file', 'action', 'content', 'index_delta'):
        if field not in data:
            raise CompileError(f"Missing required field '{field}' in LLM output")

    # Validate write target
    validate_write_target(data['file'])

    # Write the wiki article
    wiki_path = WIKILOOP_ROOT / data['file']
    wiki_path.parent.mkdir(parents=True, exist_ok=True)
    wiki_path.write_text(data['content'], encoding='utf-8')

    # Mark raw doc as compiled
    mark_compiled(raw_doc_path)

    result = CompileResult(
        file=data['file'],
        action=data['action'],
        content=data['content'],
        index_delta=data['index_delta'],
        new_directory_proposed=data.get('new_directory_proposed', False),
    )

    _logger.info('compiled | raw=%s | wiki=%s | action=%s',
                 raw_doc_path.name, result.file, result.action)
    return result
