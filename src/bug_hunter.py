"""
WikiLoop — bug_hunter.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Weekly automated code auditor.
    Reads src/*.py, asks LLM to find bugs across 6 dimensions,
    saves report to raw/ for the loop to compile into wiki.
    Closes the self-monitoring loop.

WHAT CALLS THIS:
    Cron (weekly, after heal and forget)
    User directly: python src/bug_hunter.py [--dry-run]

WHAT THIS CALLS:
    llm.py — one LLM call per audit run
    ingest.py — to save report to raw/

OUTPUT:
    raw/bug-audit-{date}.md — ingested for compilation
    logs/bug_hunter.log
═══════════════════════════════════════════════════════════════════════════════
"""

import sys
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import date, datetime, timezone

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = WIKILOOP_ROOT / 'src'
RAW_DIR = WIKILOOP_ROOT / 'raw'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.bug_hunter')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'bug_hunter.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)

AUDIT_DIMENSIONS = [
    "ARCHITECTURE: circular imports, module boundary violations, missing error handling, race conditions, git branch orphaning",
    "COST: unbounded LLM calls, missing caching, retry logic on terminal errors (402), score_fast vs score usage",
    "ACCURACY: scorer independence violations (score.py must never import compile.py), hallucination compounding risks (heal.py must read raw/), cache hash correctness",
    "SECURITY: hardcoded credentials, injection risks, missing timeouts on HTTP requests",
    "LAYOUT: orphaned wiki articles not in index, duplicate content, slug collisions, index/registry consistency",
    "WASTE: dead code, unused imports, unbounded log growth, duplicate raw/ files",
]

# Files to exclude from audit (not WikiLoop core)
_EXCLUDE = {'__init__.py'}


def read_sources() -> dict[str, str]:
    """Read all src/*.py files, capped at 4000 chars each to fit context.
    Total budget: ~60K chars (~15K tokens) for all source files."""
    sources = {}
    for f in sorted(SRC_DIR.glob('*.py')):
        if f.name.startswith('_') or f.name in _EXCLUDE:
            continue
        sources[f.name] = f.read_text(encoding='utf-8')[:4000]
    return sources


def build_prompt(sources: dict[str, str]) -> str:
    """Build the LLM audit prompt."""
    files_block = '\n'.join(
        f'### {name}\n```python\n{code}\n```\n'
        for name, code in sources.items()
    )

    dimensions_block = '\n'.join(f'- {d}' for d in AUDIT_DIMENSIONS)

    return f"""You are a senior code auditor reviewing WikiLoop, an autonomous knowledge base system.

## Source Files
{files_block}

## Audit Dimensions
{dimensions_block}

## Instructions
1. Review ALL source files above across ALL 6 audit dimensions.
2. For each bug found, report:
   - **File:line** — exact location
   - **Severity**: CRITICAL / HIGH / MEDIUM / LOW
   - **Category**: one of the 6 dimensions
   - **Description**: what is wrong (one sentence)
   - **Impact**: what breaks or costs money (one sentence)
   - **Fix**: how to fix it (one sentence)

3. At the end, produce a summary table:
   | # | Severity | Category | File | Issue | Fix |

4. End with a verdict: "SAFE FOR NIGHTLY CRON: YES / NO / CONDITIONAL"
   with specific conditions if CONDITIONAL.

Be brutal and honest. No sugarcoating. If you find zero bugs, say so — but that's unlikely in 13 modules."""


def hunt(dry_run: bool = False) -> str:
    """Run the audit. Returns the report markdown."""
    from llm import complete

    _logger.info('bug hunt started | dry_run=%s', dry_run)

    sources = read_sources()
    _logger.info('read %d source files (%d total chars)',
                 len(sources), sum(len(v) for v in sources.values()))

    prompt = build_prompt(sources)

    if dry_run:
        print(f"[DRY RUN] Would audit {len(sources)} files")
        print(f"[DRY RUN] Prompt length: {len(prompt)} chars")
        _logger.info('dry_run — skipping LLM call')
        return f"# Bug Audit (DRY RUN)\nWould audit {len(sources)} files."

    # Single LLM call — the entire audit in one pass
    print(f"Auditing {len(sources)} source files...")
    report = complete(
        prompt,
        system="You are an expert code auditor. Be thorough, precise, and brutal. Return a structured markdown report.",
        max_tokens=8192,
    )

    _logger.info('audit complete | report_length=%d chars', len(report))

    # Save to raw/ for compilation into wiki
    today = date.today().isoformat()
    slug = f'bug-audit-{today}'
    out_path = RAW_DIR / f'{slug}.md'

    now_iso = datetime.now(timezone.utc).isoformat()
    frontmatter = (
        f"---\n"
        f"source: bug_hunter.py\n"
        f"ingested_at: {now_iso}\n"
        f"file_type: md\n"
        f"word_count: {len(report.split())}\n"
        f"compiled: false\n"
        f"---\n\n"
    )
    full_content = frontmatter + f"# WikiLoop Bug Audit — {today}\n\n{report}"
    out_path.write_text(full_content, encoding='utf-8')

    print(f"Report saved: {out_path.relative_to(WIKILOOP_ROOT)}")
    print(f"  {len(report.split())} words, {len(sources)} files audited")
    _logger.info('saved | %s | %d words', out_path.name, len(report.split()))

    return report


if __name__ == "__main__":
    dry_run = "--dry-run" in sys.argv
    report = hunt(dry_run=dry_run)
    if not dry_run:
        # Print summary (last 20 lines of report)
        lines = report.strip().split('\n')
        print("\n--- Report Summary (last 20 lines) ---")
        for line in lines[-20:]:
            print(line)
