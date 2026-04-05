"""
WikiLoop — forget.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Prune stale knowledge. Archive articles that no longer reflect
    current sources. Trigger full recompilation if wiki has plateaued.

WHY THIS EXISTS:
    A wiki that only grows becomes a liability.
    Stale knowledge misleads more than no knowledge.
    Without forget.py the system rots under its own weight.

    The thousand-pass entropy problem: after enough loops,
    does the wiki converge to quality or diverge to noise?
    forget.py is the first line of defence against divergence.

STALENESS SCORE:
    computed from three factors:
    - age_days: days since source raw/ doc was last updated
    - confidence: from index.md confidence field (set by index.py)
    - reference_count: how many other articles link to this one

    HIGH staleness (> archive_staleness threshold): move to wiki/archive/
    MEDIUM staleness (> review_staleness threshold): flag in forget_report.md
    LOW staleness: retain

NUCLEAR OPTION (full recompilation):
    If WikiScore has not improved for plateau_days:
    - Create fresh branch
    - Clear wiki/ on that branch
    - Recompile all raw/ docs from scratch
    - Score new vs current
    - Keep whichever branch scores higher
    This is git rebase for knowledge.

BUILD NOTES FOR CLAUDE CODE:
    - Load thresholds from wiki.config.json → thresholds
    - Read index.md for confidence scores and reference counts
    - compute_staleness: weighted formula, returns 0.0-1.0
    - archive: git mv wiki/article.md wiki/archive/article.md
    - Write forget_report.md before making any changes
    - trigger_full_recompilation: use gitpython, score both branches
    - Log to logs/forget.log
═══════════════════════════════════════════════════════════════════════════════
"""

import re
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime, timezone
from dataclasses import dataclass

import git

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = WIKILOOP_ROOT / 'wiki'
RAW_DIR = WIKILOOP_ROOT / 'raw'
ARCHIVE_DIR = WIKI_DIR / 'archive'
INDEX_PATH = WIKILOOP_ROOT / 'index.md'
REGISTRY_PATH = WIKILOOP_ROOT / 'registry.md'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.forget')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'forget.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)

# Load config
with open(WIKILOOP_ROOT / 'wiki.config.json') as f:
    _config = json.load(f)

_thresholds = _config.get('thresholds', {})
_ARCHIVE_STALENESS = _thresholds.get('archive_staleness', 0.75)
_REVIEW_STALENESS = _thresholds.get('review_staleness', 0.50)
_PLATEAU_DAYS = _thresholds.get('plateau_days', 7)


@dataclass
class ForgetFinding:
    article: str
    staleness_score: float
    action: str    # "archive" | "review" | "retain"
    reason: str


def _parse_index_entries() -> list[dict]:
    """Parse index.md + registry.md entries for confidence and concept data."""
    if not INDEX_PATH.exists():
        return []
    text = INDEX_PATH.read_text(encoding='utf-8')
    if REGISTRY_PATH.exists():
        text += '\n' + REGISTRY_PATH.read_text(encoding='utf-8')
    entries = []
    for line in text.split('\n'):
        m = re.match(r'^- \[(.+?)\]\(.+?\) — (.+?)$', line.strip())
        if m:
            path = m.group(1)
            rest = m.group(2)
            confidence = 0.5
            cfm = re.search(r'confidence:\s*([\d.]+)', rest)
            if cfm:
                confidence = float(cfm.group(1))
            entries.append({'file': path, 'confidence': confidence})
    return entries


def _count_references(article_path: str) -> int:
    """Count how many edges reference this article's concepts in index.md + registry.md."""
    if not INDEX_PATH.exists():
        return 0
    text = INDEX_PATH.read_text(encoding='utf-8')
    if REGISTRY_PATH.exists():
        text += '\n' + REGISTRY_PATH.read_text(encoding='utf-8')
    # Find concepts for this article
    concepts = set()
    for line in text.split('\n'):
        m = re.match(r'^- \[(.+?)\]', line.strip())
        if m and m.group(1) == article_path:
            cm = re.search(r'concepts:\s*(.+?)(?:\s*\||$)', line)
            if cm:
                concepts = {c.strip() for c in cm.group(1).split(',')}
            break

    # Count edge references to these concepts
    count = 0
    for line in text.split('\n'):
        em = re.match(r'^- (.+?) → (.+?) \[(.+?)\]$', line.strip())
        if em:
            if em.group(1) in concepts or em.group(2) in concepts:
                count += 1
    return count


def _get_source_age_days(article_path: str) -> float:
    """Get age in days since the raw/ source was last modified."""
    # Find source via search
    from cli import search_raw
    stem = Path(article_path).stem.replace('-', ' ')
    results = search_raw(stem, top_k=1)
    if not results:
        return 365.0  # No source found → treat as very old

    source_path = WIKILOOP_ROOT / results[0].path
    if not source_path.exists():
        return 365.0

    # Check ingested_at from frontmatter
    text = source_path.read_text(encoding='utf-8')
    if text.startswith('---'):
        parts = text.split('---', 2)
        if len(parts) >= 3:
            im = re.search(r'ingested_at:\s*(.+)', parts[1])
            if im:
                try:
                    ingested = datetime.fromisoformat(im.group(1).strip())
                    if ingested.tzinfo is None:
                        ingested = ingested.replace(tzinfo=timezone.utc)
                    age = (datetime.now(timezone.utc) - ingested).days
                    return float(age)
                except ValueError:
                    pass

    # Fall back to file mtime
    mtime = datetime.fromtimestamp(source_path.stat().st_mtime, tz=timezone.utc)
    return float((datetime.now(timezone.utc) - mtime).days)


def compute_staleness(article_path: str) -> float:
    """Compute staleness score 0.0-1.0 from age, confidence, reference count.

    Formula (weighted):
      age_factor = min(age_days / 365, 1.0)      — older = more stale
      conf_factor = 1.0 - confidence              — low confidence = more stale
      ref_factor = 1.0 / (1 + reference_count)    — fewer refs = more stale

      staleness = 0.4 * age_factor + 0.35 * conf_factor + 0.25 * ref_factor
    """
    entries = _parse_index_entries()
    confidence = 0.5
    for e in entries:
        if e['file'] == article_path:
            confidence = e['confidence']
            break

    age_days = _get_source_age_days(article_path)
    ref_count = _count_references(article_path)

    age_factor = min(age_days / 365.0, 1.0)
    conf_factor = 1.0 - confidence
    ref_factor = 1.0 / (1.0 + ref_count)

    staleness = 0.4 * age_factor + 0.35 * conf_factor + 0.25 * ref_factor

    _logger.info('staleness | %s | age=%.0fd confidence=%.2f refs=%d → %.3f',
                 article_path, age_days, confidence, ref_count, staleness)
    return round(min(1.0, max(0.0, staleness)), 4)


def archive(article_path: str) -> None:
    """git mv article to wiki/archive/. Remove entry from index.md."""
    repo = git.Repo(WIKILOOP_ROOT)
    src = WIKILOOP_ROOT / article_path
    if not src.exists():
        _logger.warning('cannot archive — file not found: %s', article_path)
        return

    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    dest = ARCHIVE_DIR / src.name
    repo.git.mv(str(src), str(dest))

    # Remove from index.md
    if INDEX_PATH.exists():
        text = INDEX_PATH.read_text(encoding='utf-8')
        lines = text.split('\n')
        filtered = [l for l in lines if f'[{article_path}]' not in l]
        INDEX_PATH.write_text('\n'.join(filtered), encoding='utf-8')

    _logger.info('archived | %s → wiki/archive/%s', article_path, src.name)


def write_forget_report(findings: list[ForgetFinding]) -> None:
    """Write forget_report.md BEFORE making any changes."""
    lines = ['# Forget Report\n']
    lines.append(f'Generated: {datetime.now(timezone.utc).isoformat()}\n')
    lines.append(f'Thresholds: archive={_ARCHIVE_STALENESS} review={_REVIEW_STALENESS}\n')

    for action in ('archive', 'review', 'retain'):
        group = [f for f in findings if f.action == action]
        if not group:
            continue
        lines.append(f'\n## {action.upper()} ({len(group)})\n')
        for f in sorted(group, key=lambda x: x.staleness_score, reverse=True):
            lines.append(f'- **{f.staleness_score:.3f}** — {f.article}\n')
            lines.append(f'  Reason: {f.reason}\n')

    report_path = WIKILOOP_ROOT / 'forget_report.md'
    report_path.write_text(''.join(lines), encoding='utf-8')
    print(f"Forget report written: {report_path.relative_to(WIKILOOP_ROOT)}")


def forget(dry_run: bool = True) -> list[ForgetFinding]:
    """Prune stale articles. Return findings."""
    _logger.info('forget started | dry_run=%s', dry_run)
    findings = []

    # Scan all wiki articles (exclude archive/)
    for article_path in WIKI_DIR.rglob('*.md'):
        if 'archive' in article_path.parts:
            continue
        rel = str(article_path.relative_to(WIKILOOP_ROOT))
        staleness = compute_staleness(rel)

        if staleness >= _ARCHIVE_STALENESS:
            action = 'archive'
            reason = f'Staleness {staleness:.3f} >= archive threshold {_ARCHIVE_STALENESS}'
        elif staleness >= _REVIEW_STALENESS:
            action = 'review'
            reason = f'Staleness {staleness:.3f} >= review threshold {_REVIEW_STALENESS}'
        else:
            action = 'retain'
            reason = f'Staleness {staleness:.3f} below thresholds'

        findings.append(ForgetFinding(
            article=rel, staleness_score=staleness,
            action=action, reason=reason,
        ))

    # Write report BEFORE making changes
    write_forget_report(findings)

    # Apply if not dry run
    if not dry_run:
        repo = git.Repo(WIKILOOP_ROOT)
        for f in findings:
            if f.action == 'archive':
                archive(f.article)
                repo.git.add(A=True)
                repo.index.commit(f"forget: archive {f.article} (staleness={f.staleness_score:.3f})")
                print(f"  Archived: {f.article}")

    _logger.info('forget complete | findings=%d archives=%d reviews=%d',
                 len(findings),
                 sum(1 for f in findings if f.action == 'archive'),
                 sum(1 for f in findings if f.action == 'review'))
    return findings


def trigger_full_recompilation() -> bool:
    """Nuclear option. Rebuild wiki from raw/ on clean branch.
    Score both branches. Keep whichever scores higher. Return True if new > old.
    """
    from compile import compile as compile_doc
    from index import update_index
    from score import score as run_score

    repo = git.Repo(WIKILOOP_ROOT)
    original_branch = repo.active_branch.name

    _logger.info('full recompilation triggered')
    print("=== FULL RECOMPILATION — Nuclear Option ===")

    # Score current state
    current_score = run_score()
    print(f"Current WikiScore: {current_score.total:.4f}")

    # Create fresh branch
    date_str = datetime.now(timezone.utc).strftime('%Y%m%d')
    recomp_branch = f'wikiloop/{date_str}-recompile'
    repo.create_head(recomp_branch)
    repo.heads[recomp_branch].checkout()

    # Clear wiki/ (except archive/)
    for article in WIKI_DIR.rglob('*.md'):
        if 'archive' not in article.parts:
            article.unlink()
    # Clear index.md
    INDEX_PATH.write_text("# WikiLoop Index\n\n## Entries\n\n## Edges\n\n## Gaps\n", encoding='utf-8')

    # Reset raw/ docs to compiled: false
    for raw_file in RAW_DIR.glob('*.md'):
        text = raw_file.read_text(encoding='utf-8')
        if 'compiled: true' in text:
            text = text.replace('compiled: true', 'compiled: false')
            # Remove compiled_at line
            lines = text.split('\n')
            lines = [l for l in lines if not l.startswith('compiled_at:')]
            raw_file.write_text('\n'.join(lines), encoding='utf-8')

    # Recompile all raw/ docs
    recompiled = 0
    for raw_file in sorted(RAW_DIR.glob('*.md')):
        text = raw_file.read_text(encoding='utf-8')
        if 'compiled: false' not in text:
            continue
        try:
            cr = compile_doc(raw_file)
            wiki_path = WIKILOOP_ROOT / cr.file
            update_index(wiki_path, cr)
            recompiled += 1
            print(f"  Recompiled: {cr.file}")
        except Exception as e:
            _logger.error('recompile error | %s | %s', raw_file.name, e)
            print(f"  Error: {raw_file.name} — {e}")

    # Score new state
    new_score = run_score()
    print(f"\nRecompiled WikiScore: {new_score.total:.4f} (was {current_score.total:.4f})")

    new_wins = new_score.total > current_score.total

    if new_wins:
        # Keep new branch, commit
        repo.git.add(A=True)
        repo.index.commit(f"recompile: full rebuild ({recompiled} articles, score {new_score.total:.4f})")
        print(f"✓ New branch wins. Keeping recompilation.")
        _logger.info('recompile wins | new=%.4f > old=%.4f', new_score.total, current_score.total)
    else:
        # Discard new branch, go back
        repo.git.checkout(original_branch)
        repo.git.branch('-D', recomp_branch)
        print(f"✗ Current branch wins. Discarding recompilation.")
        _logger.info('recompile loses | new=%.4f <= old=%.4f', new_score.total, current_score.total)

    return new_wins


if __name__ == "__main__":
    import sys
    dry_run = "--dry-run" in sys.argv or "--apply" not in sys.argv
    forget(dry_run=dry_run)
