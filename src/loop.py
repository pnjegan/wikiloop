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

import re
import sys
import csv
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime, timezone, timedelta
from dataclasses import dataclass

import git

from compile import compile as compile_doc, CompileError
from index import update_index
from score import score as run_score, score_fast as run_score_fast, WikiScore
try:
    from output import promote_pending
except ImportError:
    def promote_pending(*args, **kwargs):
        return []  # no-op fallback if output.py missing

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = WIKILOOP_ROOT / 'raw'
WIKI_DIR = WIKILOOP_ROOT / 'wiki'
RESULTS_TSV = WIKILOOP_ROOT / 'results.tsv'
MEMORY_PATH = WIKILOOP_ROOT / 'MEMORY.md'
GAP_REPORT_PATH = WIKILOOP_ROOT / 'gap_report.md'
SAFE_STAGE_PATHS = ['wiki', 'raw', 'index.md', 'registry.md', 'score.json',
                    'gap_report.md', 'heal_report.md', 'forget_report.md',
                    'questions.md', 'questions_history.md', 'MEMORY.md',
                    'src', 'wiki.config.json', 'requirements.txt', '.gitignore']
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.loop')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'loop.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)

# Load config
with open(WIKILOOP_ROOT / 'wiki.config.json') as f:
    _config = json.load(f)

_DRY_RUN = _config.get('dry_run', True)
_PLATEAU_DAYS = _config.get('thresholds', {}).get('plateau_days', 7)
_MAX_ITERATIONS = _config.get('thresholds', {}).get('max_iterations', 0)  # 0 = unlimited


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


def _parse_gap_scores() -> list[tuple[str, float]]:
    """Parse gap_report.md into list of (query, score) tuples."""
    if not GAP_REPORT_PATH.exists():
        return []
    gaps = []
    for line in GAP_REPORT_PATH.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^- \*\*([0-9.]+)\*\* — (.+?)(?:\s*\(\d+ snippets?\))?$', line.strip())
        if m:
            gaps.append((m.group(2).strip(), float(m.group(1))))
    return gaps


def rank_by_expected_impact(docs: list[Path]) -> list[Path]:
    """KAIROS: rank uncompiled docs by expected WikiScore impact."""
    gaps = _parse_gap_scores()
    if not gaps:
        return docs
    scored = []
    for doc in docs:
        text = doc.read_text(encoding='utf-8').lower()
        impact = 0.0
        matched = []
        for query, gap_score in gaps:
            terms = [w.strip('?.,!') for w in query.lower().split()
                     if len(w) > 3 and w not in {'what','how','does','this','that','with','from','they','have','been','will','about'}]
            hits = sum(1 for t in terms if t in text)
            if hits >= 2:
                impact += (1.0 / max(0.05, gap_score)) * (hits / len(terms))
                matched.append(f'{query[:40]}({gap_score})')
        scored.append((doc, impact, matched))
    scored.sort(key=lambda x: x[1], reverse=True)
    print("\nKAIROS priority order:")
    for i, (doc, imp, m) in enumerate(scored, 1):
        print(f"  {i}. {doc.name} (impact={imp:.2f}, gaps={len(m)})")
        _logger.info('kairos | %.2f | %s', imp, doc.name)
    return [d for d, _, _ in scored]


def safe_stage(repo: git.Repo) -> None:
    """Stage only SAFE_STAGE_PATHS. Never stages .claude/, .dev-cdc/, .env, logs/."""
    for p in SAFE_STAGE_PATHS:
        if (WIKILOOP_ROOT / p).exists():
            try:
                repo.git.add(p)
            except Exception:
                repo.git.add('-f', p)  # fallback for gitignored paths like raw/


def update_memory(final_score: WikiScore, baseline_total: float, results: list[LoopResult]) -> None:
    """Auto-update MEMORY.md CURRENT_STATE and NEXT_ACTIONS after each loop run."""
    if not MEMORY_PATH.exists():
        return
    now = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    article_count = len(list(WIKI_DIR.rglob('*.md')))
    raw_count = len(list(RAW_DIR.glob('*.md')))
    compiled = sum(1 for r in results if r.action in ('keep', 'dry_run'))
    errored = sum(1 for r in results if r.action == 'error')
    discarded = sum(1 for r in results if r.action == 'discard')
    gaps = _parse_gap_scores()
    gap_lines = ', '.join(f'{q[:30]} ({s})' for q, s in gaps[:3]) if gaps else 'none'
    new_state = f"""## CURRENT_STATE
- WikiScore: {final_score.total:.4f} (coverage={final_score.coverage:.2f}, consistency={final_score.consistency:.2f}, gap={final_score.gap:.2f})
- Articles: {article_count} (wiki/)
- Raw docs: {raw_count} (raw/)
- Last loop: {now} — {compiled} compiled, {errored} errored, {discarded} discarded, {baseline_total:.4f} → {final_score.total:.4f}
- Cron: installed (loop daily 2am, heal Sun 3am, forget Sun 4am)
- Known gaps: {gap_lines}"""
    next_lines = []
    for i, (q, s) in enumerate(gaps[:3], 1):
        next_lines.append(f"{i}. Fill gap: {q} (score {s})")
    next_lines.append(f"{len(next_lines)+1}. Monitor WikiScore overnight after cron runs")
    new_actions = "## NEXT_ACTIONS\n" + '\n'.join(next_lines)
    text = MEMORY_PATH.read_text(encoding='utf-8')
    text = re.sub(r'## CURRENT_STATE\n.*?(?=\n## |\Z)', new_state + '\n', text, flags=re.DOTALL)
    text = re.sub(r'## NEXT_ACTIONS\n.*?(?=\n## |\nThis file|\Z)', new_actions + '\n', text, flags=re.DOTALL)
    MEMORY_PATH.write_text(text, encoding='utf-8')
    print(f"MEMORY.md auto-updated (WikiScore: {final_score.total:.4f})")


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

    promoted = promote_pending(dry_run=_DRY_RUN)
    if promoted:
        _logger.info('promoted %d pending files before loop', len(promoted))

    # KAIROS: rank by expected impact
    uncompiled = rank_by_expected_impact(uncompiled)

    # Respect max_iterations cap
    if _MAX_ITERATIONS > 0 and len(uncompiled) > _MAX_ITERATIONS:
        _logger.info('capping iterations: %d → %d', len(uncompiled), _MAX_ITERATIONS)
        print(f"Capping at {_MAX_ITERATIONS} iterations (of {len(uncompiled)} uncompiled)")
        uncompiled = uncompiled[:_MAX_ITERATIONS]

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
    try:
        baseline = run_score()
    except Exception as e:
        _logger.warning('baseline score failed (%s), using score_fast', e)
        baseline = run_score_fast()
    current_best = baseline.total
    print(f"Baseline WikiScore: {baseline.total:.4f} (cov={baseline.coverage:.2f} con={baseline.consistency:.2f} gap={baseline.gap:.2f})")
    _logger.info('baseline | total=%.4f', baseline.total)

    # Track wiki paths compiled this session to prevent overwrites
    compiled_this_session: set[str] = set()

    # Process each uncompiled doc
    for raw_path in uncompiled:
        ts = datetime.now(timezone.utc).isoformat()
        # Rate limit: 30s between iterations for Groq free tier (12K TPM)
        if results:
            import time as _time
            _time.sleep(30)

        print(f"\n--- Compiling: {raw_path.name} ---")
        _logger.info('iteration | doc=%s', raw_path.name)

        # Atomic compile + index (M1 fix)
        article_path = None
        cr = None
        try:
            cr = compile_doc(raw_path)
            # Collision detection: skip if another doc already wrote this path
            if cr.file in compiled_this_session:
                _logger.warning('collision skip | %s → %s (already written this session)', raw_path.name, cr.file)
                print(f"  SKIP: {cr.file} already written this session by another doc")
                results.append(LoopResult(ts, 'discard', raw_path.name, current_best, current_best))
                continue
            compiled_this_session.add(cr.file)
            print(f"  Compiled → {cr.file} ({cr.action})")
            article_path = WIKILOOP_ROOT / cr.file
            delta = update_index(article_path, cr)
            print(f"  Indexed: {len(delta.new_edges)} edges, {len(delta.new_gaps)} gaps")
        except Exception as e:
            if article_path and article_path.exists() and cr and cr.action == 'create':
                article_path.unlink()
                _logger.warning('rolled back article: %s', article_path)
            repo.git.checkout('--', '.')
            _logger.error('atomic op failed | doc=%s | %s', raw_path.name, e)
            print(f"  ERROR (atomic rollback): {e}")
            results.append(LoopResult(ts, 'error', raw_path.name, current_best, current_best))
            continue

        try:
            new_score = run_score_fast()
            print(f"  Score: {new_score.total:.4f} (was {current_best:.4f}, delta={new_score.total - current_best:+.4f})")

            if new_score.total >= current_best:
                if not _DRY_RUN:
                    safe_stage(repo)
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

            results.append(LoopResult(ts, action, cr.file, baseline.total, new_score.total))

        except Exception as e:
            _logger.error('error | doc=%s | %s', raw_path.name, e)
            print(f"  ERROR: {e}")
            results.append(LoopResult(ts, 'error', raw_path.name, current_best, current_best))

    # Write results.tsv
    append_results(results)

    # Check for plateau
    if detect_plateau():
        print("\n⚠ Plateau detected — consider running forget.py")

    # Auto-update MEMORY.md
    try:
        final_score = run_score()
    except Exception as e:
        _logger.warning('final score failed (%s), using score_fast', e)
        final_score = run_score_fast()
    update_memory(final_score, baseline.total, results)

    # Append to score_history.json for trend sparkline
    history_file = WIKILOOP_ROOT / 'score_history.json'
    try:
        history = json.loads(history_file.read_text()) if history_file.exists() else []
    except Exception:
        history = []
    from datetime import date as _date
    history.append({
        'date': _date.today().isoformat(),
        'total': round(final_score.total, 4),
        'coverage': round(final_score.coverage, 4),
        'trust_rate': round(final_score.trust_rate, 4),
        'answer_quality': round(final_score.answer_quality, 4),
    })
    history = history[-90:]  # keep last 90 days
    history_file.write_text(json.dumps(history, indent=2))
    _logger.info('score_history | appended | total=%.4f', final_score.total)

    # Regenerate gap questions from current wiki state
    if final_score.answer_quality < 0.8:
        try:
            from question import generate_questions
            generate_questions()
            _logger.info('gap questions regenerated')
        except Exception as e:
            _logger.warning('question.py failed: %s', e)

    # Merge back to main (C2 fix)
    if not _DRY_RUN:
        any_kept = any(r.action == 'keep' for r in results)
        if any_kept and current_best > baseline.total:
            safe_stage(repo)
            try:
                repo.index.commit("loop: post-loop state update")
            except Exception:
                pass
            repo.git.checkout('main')
            repo.git.merge(branch_name, '--no-ff',
                           '-m', f'loop: merge {branch_name} WikiScore {baseline.total:.4f}→{current_best:.4f}')
            repo.git.branch('-d', branch_name)
            _logger.info('merged %s to main', branch_name)
            print(f"Merged {branch_name} to main")
        else:
            try:
                repo.git.stash()
            except Exception:
                pass
            repo.git.checkout('main')
            repo.git.branch('-D', branch_name)
            try:
                repo.git.stash('pop')
            except Exception:
                pass
            _logger.info('deleted %s (no improvement)', branch_name)
            print(f"Deleted {branch_name} (no improvement)")

    # Summary
    print(f"\nLoop complete: {len(results)} iterations")
    print(f"Final WikiScore: {final_score.total:.4f} (started at {baseline.total:.4f})")
    _logger.info('loop complete | iterations=%d | final=%.4f | baseline=%.4f', len(results), final_score.total, baseline.total)

    return results

if __name__ == "__main__":
    _args = sys.argv[1:]
    if '--dry-run' in _args:
        print("DRY RUN MODE — showing what would be compiled\n")
        _uncompiled = get_uncompiled()
        print(f"Uncompiled docs: {len(_uncompiled)}")
        for i, f in enumerate(_uncompiled[:20], 1):
            w = len(f.read_text().split())
            print(f"  {i}. {f.name} ({w} words)")
        if len(_uncompiled) > 20:
            print(f"  ... and {len(_uncompiled) - 20} more")
        print(f"\nTo compile: python src/loop.py --once")
    elif '--once' in _args or not _args:
        results = run_loop(trigger='manual')
        print(f"Loop complete: {len(results)} iterations")
    elif '--watch' in _args:
        print("Starting file watcher on raw/...")
