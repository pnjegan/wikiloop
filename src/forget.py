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

from pathlib import Path
from dataclasses import dataclass

WIKILOOP_ROOT = Path(__file__).parent.parent

@dataclass
class ForgetFinding:
    article: str
    staleness_score: float
    action: str    # "archive" | "review" | "retain"
    reason: str

def forget(dry_run: bool = True) -> list[ForgetFinding]:
    """Prune stale articles. Return findings."""
    raise NotImplementedError("Claude Code builds this")

def compute_staleness(article_path: str) -> float:
    """Compute staleness score 0.0-1.0 from age, confidence, reference count."""
    raise NotImplementedError("Claude Code builds this")

def archive(article_path: str) -> None:
    """git mv article to wiki/archive/. Remove from index.md."""
    raise NotImplementedError("Claude Code builds this")

def trigger_full_recompilation() -> bool:
    """Nuclear option. Rebuild wiki from raw/ on clean branch. Return True if new > old."""
    raise NotImplementedError("Claude Code builds this")

def write_forget_report(findings: list[ForgetFinding]) -> None:
    """Write forget_report.md before making any changes."""
    raise NotImplementedError("Claude Code builds this")
