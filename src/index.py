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

import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from dataclasses import dataclass, field

from llm import complete
from compile import CompileResult

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = WIKILOOP_ROOT / "index.md"
_PROMPTS_DIR = WIKILOOP_ROOT / 'src' / 'prompts'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)
MAX_INDEX_TOKENS = 4000

_logger = logging.getLogger('wikiloop.index')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'index.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)


@dataclass
class IndexDelta:
    updated_rows: list = field(default_factory=list)
    new_edges: list = field(default_factory=list)
    new_gaps: list = field(default_factory=list)


def estimate_tokens(text: str) -> int:
    """Rough token estimate: len(text) / 4"""
    return len(text) // 4


def check_index_size() -> bool:
    """Return True if index.md is within token limit."""
    if not INDEX_PATH.exists():
        return True
    tokens = estimate_tokens(INDEX_PATH.read_text(encoding='utf-8'))
    return tokens <= MAX_INDEX_TOKENS


def update_index(article_path: Path, compile_result: CompileResult) -> IndexDelta:
    """
    Read the compiled article. Update index.md backlink graph.
    Returns delta of what changed.
    """
    article_path = Path(article_path)
    if not article_path.exists():
        raise FileNotFoundError(f"Article not found: {article_path}")

    # Read inputs
    article_content = article_path.read_text(encoding='utf-8')
    system_prompt = (_PROMPTS_DIR / 'index_agent.md').read_text(encoding='utf-8')
    index_content = INDEX_PATH.read_text(encoding='utf-8') if INDEX_PATH.exists() else ''

    # Truncate for Groq free tier (12K TPM)
    article_words = article_content.split()
    if len(article_words) > 1500:
        article_content = ' '.join(article_words[:1500]) + '\n[Truncated]'
    index_words = index_content.split()
    if len(index_words) > 600:
        index_content = ' '.join(index_words[:600]) + '\n[Index truncated]'

    # Build user prompt with compile_result hint
    user_prompt = (
        f"## Article to index\nPath: {compile_result.file}\n\n{article_content}\n\n"
        f"## Compile hint (index_delta from compiler)\n{json.dumps(compile_result.index_delta, indent=2)}\n\n"
        f"## Current index.md\n{index_content}\n\n"
        "Produce your index entry JSON for this article."
    )

    _logger.info('indexing | article=%s', compile_result.file)
    response_text = complete(user_prompt, system=system_prompt)

    # Parse JSON
    text = response_text.strip()
    if text.startswith('```'):
        lines = text.split('\n')
        text = '\n'.join(lines[1:-1])
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        _logger.error('invalid JSON from LLM: %s', e)
        # Fall back to compile_result.index_delta
        data = {
            'file': compile_result.file,
            'summary': compile_result.index_delta.get('summary', ''),
            'concepts': compile_result.index_delta.get('concepts', []),
            'source': '',
            'confidence': 0.5,
            'edges': compile_result.index_delta.get('edges', []),
            'gaps': compile_result.index_delta.get('gaps', []),
        }

    # Build delta
    delta = IndexDelta(
        updated_rows=[{
            'file': data.get('file', compile_result.file),
            'summary': data.get('summary', ''),
            'concepts': data.get('concepts', []),
            'confidence': data.get('confidence', 0.5),
        }],
        new_edges=data.get('edges', []),
        new_gaps=data.get('gaps', []),
    )

    # Merge into index.md
    merge_delta(delta)

    # Check size
    if not check_index_size():
        tokens = estimate_tokens(INDEX_PATH.read_text(encoding='utf-8'))
        _logger.warning('index.md approaching token limit: ~%d tokens (max %d)', tokens, MAX_INDEX_TOKENS)
        split_index_if_needed()

    _logger.info('indexed | article=%s | edges=%d | gaps=%d',
                 compile_result.file, len(delta.new_edges), len(delta.new_gaps))
    return delta


def merge_delta(delta: IndexDelta) -> None:
    """Merge IndexDelta into index.md. Never rewrites full index — only updates changed rows."""
    if not INDEX_PATH.exists():
        INDEX_PATH.write_text("# WikiLoop Index\n\n## Entries\n\n## Edges\n\n## Gaps\n", encoding='utf-8')

    text = INDEX_PATH.read_text(encoding='utf-8')

    # --- Update/add entry rows ---
    for row in delta.updated_rows:
        file_path = row['file']
        summary = row.get('summary', '')
        concepts = ', '.join(row.get('concepts', []))
        confidence = row.get('confidence', 0.5)
        entry_line = f"- [{file_path}]({file_path}) — {summary} | concepts: {concepts} | confidence: {confidence:.2f}"

        # Check if entry already exists for this file
        existing_marker = f"[{file_path}]"
        lines = text.split('\n')
        replaced = False
        for i, line in enumerate(lines):
            if existing_marker in line:
                lines[i] = entry_line
                replaced = True
                break
        if replaced:
            text = '\n'.join(lines)
        else:
            # Insert before ## Edges or at end of ## Entries
            if '## Edges' in text:
                text = text.replace('## Edges', f"{entry_line}\n\n## Edges")
            elif '## Entries' in text:
                text = text.replace('## Entries\n', f"## Entries\n{entry_line}\n")
            else:
                text += f"\n{entry_line}\n"

    # --- Add new edges ---
    if delta.new_edges:
        edge_lines = []
        for edge in delta.new_edges:
            if len(edge) == 3:
                edge_lines.append(f"- {edge[0]} → {edge[1]} [{edge[2]}]")
        if edge_lines:
            edge_block = '\n'.join(edge_lines)
            if '## Edges' in text:
                # Append after ## Edges header
                text = text.replace('## Edges\n', f"## Edges\n{edge_block}\n")
            else:
                text += f"\n## Edges\n{edge_block}\n"

    # --- Add new gaps ---
    if delta.new_gaps:
        gap_lines = [f"- {gap}" for gap in delta.new_gaps]
        gap_block = '\n'.join(gap_lines)
        if '## Gaps' in text:
            text = text.replace('## Gaps\n', f"## Gaps\n{gap_block}\n")
        else:
            text += f"\n## Gaps\n{gap_block}\n"

    INDEX_PATH.write_text(text, encoding='utf-8')


def split_index_if_needed() -> None:
    """If index exceeds MAX_INDEX_TOKENS, split into index.md + registry.md."""
    if check_index_size():
        return

    text = INDEX_PATH.read_text(encoding='utf-8')
    registry_path = WIKILOOP_ROOT / 'registry.md'

    # Move entry rows to registry.md, keep edges and gaps in index.md
    lines = text.split('\n')
    index_lines = []
    registry_lines = ['# WikiLoop Registry\n', '## Article Entries\n']
    in_entries = False

    for line in lines:
        if line.strip() == '## Entries':
            in_entries = True
            index_lines.append(line)
            index_lines.append('<!-- See registry.md for full article list -->')
            continue
        if line.startswith('## ') and in_entries:
            in_entries = False
        if in_entries and line.startswith('- ['):
            registry_lines.append(line)
        else:
            index_lines.append(line)

    INDEX_PATH.write_text('\n'.join(index_lines), encoding='utf-8')
    registry_path.write_text('\n'.join(registry_lines), encoding='utf-8')
    _logger.info('split index → index.md + registry.md')
