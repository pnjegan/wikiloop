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

import re
import logging
from pathlib import Path
from datetime import datetime, timezone

from llm import complete
from compile import CompileResult
from index import update_index
from score import score as run_score

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = WIKILOOP_ROOT / 'raw'
PENDING_DIR = WIKILOOP_ROOT / 'wiki' / 'pending_review'
PENDING_DIR.mkdir(parents=True, exist_ok=True)
SYNTHESES_DIR = WIKILOOP_ROOT / 'wiki' / 'syntheses'
SYNTHESES_DIR.mkdir(parents=True, exist_ok=True)
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.output')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = logging.FileHandler(_LOG_DIR / 'output.log')
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)


def slugify(query: str) -> str:
    """Convert query to clean filename slug."""
    slug = re.sub(r'[^a-z0-9]+', '-', query.lower()).strip('-')
    # Truncate to reasonable length
    if len(slug) > 60:
        slug = slug[:60].rsplit('-', 1)[0]
    return slug or 'untitled'


def render_markdown(query: str, answer: str) -> str:
    """LLM writes structured wiki article from Q&A. Returns markdown string."""
    prompt = (
        f"Write a structured wiki article based on this question and answer.\n\n"
        f"Question: {query}\n\n"
        f"Answer: {answer}\n\n"
        "Format as clean markdown with:\n"
        "- A # title (not the raw question — a proper article title)\n"
        "- Clear sections with ## headings\n"
        "- Key takeaways or summary at the end\n"
        "Return ONLY the markdown article, no preamble."
    )
    return complete(prompt, system="You are a wiki writer. Write concise, structured articles.")


def render_marp(query: str, answer: str) -> str:
    """LLM writes Marp slide deck from Q&A. Returns Marp markdown string. (v1 — placeholder)"""
    raise NotImplementedError("Marp format ships in v1")


def render_and_file(query: str, answer: str, format: str = 'md') -> Path:
    """
    Render Q&A as formatted output. File back into wiki/syntheses/.
    Returns path of filed output.
    """
    _logger.info('rendering | query=%s | format=%s', query[:60], format)

    # Render
    if format == 'md':
        content = render_markdown(query, answer)
    else:
        raise ValueError(f"Unsupported format: {format}. v0 supports 'md' only.")

    # Save to wiki/pending_review/ (not directly to syntheses)
    slug = slugify(query)
    out_path = PENDING_DIR / f'{slug}.md'
    out_path.write_text(content, encoding='utf-8')
    rel_path = str(out_path.relative_to(WIKILOOP_ROOT))
    print(f"Filed to pending review: {rel_path}")
    _logger.info('filed pending | %s', rel_path)

    return out_path


def promote_pending(dry_run: bool = True) -> list[Path]:
    """Check wiki/pending_review/ for files older than 24 hours.
    If dry_run=False: move to wiki/syntheses/, call index.update() and score().
    If dry_run=True: log pending files, do not promote.
    Returns list of promoted paths."""
    now = datetime.now(timezone.utc).timestamp()
    promoted = []

    for f in PENDING_DIR.glob('*.md'):
        age_hours = (now - f.stat().st_mtime) / 3600
        if age_hours < 24:
            _logger.info('pending | %s | %.1f hours old — not yet mature', f.name, age_hours)
            continue

        if dry_run:
            _logger.info('pending | DRY RUN | would promote %s (%.1f hours old)', f.name, age_hours)
            print(f"  [PENDING] {f.name} ({age_hours:.0f}h old) — would promote if dry_run=false")
            continue

        # Promote: move to syntheses
        dest = SYNTHESES_DIR / f.name
        content = f.read_text(encoding='utf-8')
        dest.write_text(content, encoding='utf-8')
        f.unlink()
        rel_path = str(dest.relative_to(WIKILOOP_ROOT))

        # Index and score
        cr = CompileResult(
            file=rel_path,
            action='create',
            content=content,
            index_delta={
                'summary': f'Synthesis: {dest.stem}',
                'concepts': [],
                'edges': [],
                'gaps': [],
            },
        )
        update_index(dest, cr)
        ws = run_score()
        _logger.info('promoted | %s | score=%.4f', rel_path, ws.total)
        print(f"Promoted: {rel_path} (WikiScore: {ws.total:.4f})")

        # Also file to raw/ as new source material for next compile cycle
        raw_path = RAW_DIR / f'synthesis-{dest.stem}.md'
        now_iso = datetime.now(timezone.utc).isoformat()
        raw_content = f"---\nsource: {rel_path}\ningested_at: {now_iso}\ncompiled: false\n---\n\n{content}"
        raw_path.write_text(raw_content, encoding='utf-8')
        _logger.info('Also filed to raw/ for next compile cycle: %s', raw_path.name)
        print(f"Also filed to raw/ for next compile cycle: {raw_path.name}")

        promoted.append(dest)

    return promoted
