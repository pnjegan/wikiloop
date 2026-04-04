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
import csv
import json
import logging
from pathlib import Path
from datetime import datetime, timezone, timedelta
from dataclasses import dataclass

import git

from compile import compile as compile_doc, CompileError
from index import update_index
from score import score as run_score, WikiScore
from output import promote_pending

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = WIKILOOP_ROOT / 'raw'
RESULTS_TSV = WIKILOOP_ROOT / 'results.tsv'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.loop')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = logging.FileHandler(_LOG_DIR / 'loop.log')
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)

# Load config
with open(WIKILOOP_ROOT / 'wiki.config.json') as f:
    _config = json.load(f)

_DRY_RUN = _config.get('dry_run', True)
_PLATEAU_DAYS = _config.get('thresholds', {}).get('plateau_days', 7)


@dataclass
class LoopResult:
    timestamp: str
    action: str        # "keep" | "discard" | "error" | "dry_run"
    file: str
    score_before: float
    score_after: float


def get_uncompiled() -> list[Path]:
    """Find all raw/ docs with frontmatter compiled: false."""
    uncompiled = []
    for f in sorted(RAW_DIR.glob('*.md')):
        text = f.read_text(encoding='utf-8')
        if text.startswith('---'):
            parts = text.split('---', 2)
            if len(parts) >= 3 and 'compiled: false' in parts[1]:
                uncompiled.append(f)
    return uncompiled


def detect_plateau(results_tsv: Path = None, days: int = None) -> bool:
    """Return True if WikiScore has not improved in {days} days."""
    if results_tsv is None:
        results_tsv = RESULTS_TSV
    if days is None:
        days = _PLATEAU_DAYS
    if not results_tsv.exists():
        return False

    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    best_before_cutoff = 0.0
    best_after_cutoff = 0.0

    with open(results_tsv, 'r') as f:
        reader = csv.DictReader(f, delimiter='\t')
        for row in reader:
            try:
                ts = datetime.fromisoformat(row['timestamp'])
                score_after = float(row['score_after'])
            except (ValueError, KeyError):
                continue
            if ts < cutoff:
                best_before_cutoff = max(best_before_cutoff, score_after)
            else:
                best_after_cutoff = max(best_after_cutoff, score_after)

    if best_after_cutoff <= best_before_cutoff and best_before_cutoff > 0:
        _logger.warning('plateau detected: no improvement in %d days (best=%.4f)', days, best_before_cutoff)
        return True
    return False


def append_results(results: list[LoopResult]) -> None:
    """Append loop iteration results to results.tsv (untracked file)."""
    write_header = not RESULTS_TSV.exists()
    with open(RESULTS_TSV, 'a', newline='') as f:
        writer = csv.writer(f, delimiter='\t')
        if write_header:
            writer.writerow(['timestamp', 'action', 'file', 'score_before', 'score_after'])
        for r in results:
            writer.writerow([r.timestamp, r.action, r.file, f'{r.score_before:.4f}', f'{r.score_after:.4f}'])


def run_loop(trigger: str = 'manual') -> list[LoopResult]:
    """
    Run the full autoresearch loop.
    Returns list of LoopResult objects.
    """
    repo = git.Repo(WIKILOOP_ROOT)
    now = datetime.now(timezone.utc)
    results = []

    # Find uncompiled docs
    uncompiled = get_uncompiled()
    if not uncompiled:
        _logger.info('no uncompiled docs found — nothing to do')
        print("No uncompiled docs in raw/. Nothing to do.")
        return results

    _logger.info('loop started | trigger=%s | docs=%d | dry_run=%s', trigger, len(uncompiled), _DRY_RUN)

    # Check pending review files before starting
    promoted = promote_pending(dry_run=_DRY_RUN)
    if promoted:
        _logger.info('promoted %d pending files before loop', len(promoted))

    # Create branch
    date_str = now.strftime('%Y%m%d')
    existing_branches = [b.name for b in repo.branches]
    n = 1
    while f'wikiloop/{date_str}-loop{n}' in existing_branches:
        n += 1
    branch_name = f'wikiloop/{date_str}-loop{n}'

    if not _DRY_RUN:
        repo.create_head(branch_name)
        repo.heads[branch_name].checkout()
        _logger.info('created branch: %s', branch_name)
    else:
        _logger.info('dry_run — skipping branch creation (%s)', branch_name)

    # Baseline score
    print("Recording baseline score...")
    baseline = run_score()
    current_best = baseline.total
    print(f"Baseline WikiScore: {baseline.total:.4f} (cov={baseline.coverage:.2f} con={baseline.consistency:.2f} gap={baseline.gap:.2f})")
    _logger.info('baseline | total=%.4f', baseline.total)

    # Process each uncompiled doc
    for raw_path in uncompiled:
        ts = datetime.now(timezone.utc).isoformat()
        print(f"\n--- Compiling: {raw_path.name} ---")
        _logger.info('iteration | doc=%s', raw_path.name)

        try:
            # Step 1: compile
            cr = compile_doc(raw_path)
            print(f"  Compiled → {cr.file} ({cr.action})")

            # Step 2: index
            wiki_path = WIKILOOP_ROOT / cr.file
            delta = update_index(wiki_path, cr)
            print(f"  Indexed: {len(delta.new_edges)} edges, {len(delta.new_gaps)} gaps")

            # Step 3: score
            new_score = run_score()
            print(f"  Score: {new_score.total:.4f} (was {current_best:.4f}, delta={new_score.total - current_best:+.4f})")

            # Step 4: commit or reset
            if new_score.total >= current_best:
                if not _DRY_RUN:
                    repo.git.add(A=True)
                    repo.index.commit(f"compile: {cr.file} (+{new_score.total - current_best:.3f})")
                    _logger.info('keep | %s | score=%.4f (+%.4f)', cr.file, new_score.total, new_score.total - current_best)
                    action = 'keep'
                else:
                    _logger.info('dry_run keep | %s | score=%.4f (+%.4f)', cr.file, new_score.total, new_score.total - current_best)
                    action = 'dry_run'
                    print(f"  [DRY RUN] Would commit: {cr.file}")
                current_best = new_score.total
            else:
                if not _DRY_RUN:
                    repo.git.reset('--hard', 'HEAD')
                    _logger.info('discard | %s | score=%.4f (%.4f)', cr.file, new_score.total, new_score.total - current_best)
                    action = 'discard'
                else:
                    _logger.info('dry_run discard | %s | score=%.4f (%.4f)', cr.file, new_score.total, new_score.total - current_best)
                    action = 'dry_run'
                    print(f"  [DRY RUN] Would discard: {cr.file} (score dropped)")

            results.append(LoopResult(
                timestamp=ts, action=action, file=cr.file,
                score_before=baseline.total, score_after=new_score.total,
            ))

        except (CompileError, Exception) as e:
            _logger.error('error | doc=%s | %s', raw_path.name, e)
            print(f"  ERROR: {e}")
            results.append(LoopResult(
                timestamp=ts, action='error', file=raw_path.name,
                score_before=current_best, score_after=current_best,
            ))

    # Write results.tsv
    append_results(results)

    # Check for plateau
    if detect_plateau():
        print("\n⚠ Plateau detected — consider running forget.py")

    # Summary
    print(f"\nLoop complete: {len(results)} iterations")
    print(f"Final WikiScore: {current_best:.4f} (started at {baseline.total:.4f})")
    _logger.info('loop complete | iterations=%d | final=%.4f | baseline=%.4f', len(results), current_best, baseline.total)

    return results

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "--once"
    if mode == "--once":
        results = run_loop(trigger='manual')
        print(f"Loop complete: {len(results)} iterations")
    elif mode == "--watch":
        print("Starting file watcher on raw/...")
        # TODO: watchdog implementation
