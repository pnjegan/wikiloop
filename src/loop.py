"""
WikiLoop — loop.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    The autoresearch orchestrator. Runs the inner loop:
    compile → index → score → commit or reset.
    This is the direct implementation of Karpathy's autoresearch pattern
    applied to knowledge instead of ML training code.

WHY THIS EXISTS:
    Without the loop, you have a compile tool — not a self-improving system.
    The loop is what makes WikiLoop autonomous.
    Every good compile is committed. Every bad compile is reset.
    The wiki only ever moves toward higher quality.

HOW IT MIRRORS AUTORESEARCH:
    autoresearch: modify train.py → run 5 min → check val_bpb → commit or reset
    WikiLoop:     compile article → update index → check WikiScore → commit or reset

WHAT CALLS THIS:
    cron (scheduled via wiki.config.json → schedules → loop_cron)
    file watcher (on new file in raw/)
    user directly (python loop.py --once)

WHAT THIS CALLS:
    ingest.py, compile.py, index.py, score.py
    git operations via gitpython

LOOP SEQUENCE (one iteration):
    1. get_uncompiled() — find raw/ docs with compiled: false
    2. for each doc:
       a. compile(doc)         → CompileResult
       b. index.update(result) → IndexDelta
       c. score()              → WikiScore
       d. if improved: git commit, log keep
       e. if worse:   git reset, log discard
    3. append results to results.tsv (untracked)
    4. check for plateau → flag forget.py if needed

BUILD NOTES FOR CLAUDE CODE:
    - Create branch: wikiloop/{date}-loop{n} before starting
    - baseline = score() before first compile
    - Track current_best across iterations
    - git commit message format: "compile: {article_path} (+{score_delta:.3f})"
    - git reset --hard HEAD on discard (not just unstage)
    - results.tsv columns: timestamp, action, file, score_before, score_after
    - results.tsv is UNTRACKED (in .gitignore) — this follows autoresearch pattern
    - detect_plateau: if last 7 days show no WikiScore improvement → log warning
    - dry_run mode: compile and score but never commit — read from wiki.config.json
    - Log every iteration to logs/loop.log
═══════════════════════════════════════════════════════════════════════════════
"""

import sys
from pathlib import Path
from datetime import datetime

WIKILOOP_ROOT = Path(__file__).parent.parent

def run_loop(trigger: str = 'manual') -> list:
    """
    Run the full autoresearch loop.
    Returns list of LoopResult objects.
    """
    raise NotImplementedError("Claude Code builds this")

def get_uncompiled() -> list[Path]:
    """Find all raw/ docs with frontmatter compiled: false."""
    raise NotImplementedError("Claude Code builds this")

def detect_plateau(results_tsv: Path, days: int = 7) -> bool:
    """Return True if WikiScore has not improved in {days} days."""
    raise NotImplementedError("Claude Code builds this")

def append_results(results: list) -> None:
    """Append loop iteration results to results.tsv (untracked file)."""
    raise NotImplementedError("Claude Code builds this")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "--once"
    if mode == "--once":
        results = run_loop(trigger='manual')
        print(f"Loop complete: {len(results)} iterations")
    elif mode == "--watch":
        print("Starting file watcher on raw/...")
        # TODO: watchdog implementation
