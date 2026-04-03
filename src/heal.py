"""
WikiLoop — heal.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Cross-reference wiki articles against their raw/ source documents.
    Find contradictions, missing claims, stale info, missing graph edges.
    Fix them (or report them in dry_run mode).

WHY raw/ IS MANDATORY:
    The practitioner thread exposed this failure mode explicitly:
    "Doesn't this loop back also compounding hallucinations?"
    Answer: only if heal reads wiki in isolation.
    An LLM healing its own wiki without source documents is correcting
    its own hallucinations with more hallucinations.
    Ground truth is ALWAYS raw/. Always. No exceptions.

    heal.py without raw/ cross-reference = hallucination amplifier.
    heal.py with raw/ cross-reference = quality enforcer.

WHAT CALLS THIS:
    Cron schedule (weekly by default: wiki.config.json → heal_cron)
    loop.py (if WikiScore consistency drops below 0.5)

WHAT THIS CALLS:
    llm.py → cross_reference()
    cli.py → search_raw(), get_edges()

DRY RUN (default):
    Write heal_report.md. Do not commit any changes.
    Human reviews report. Flips dry_run: false to apply.

BUILD NOTES FOR CLAUDE CODE:
    - For EACH wiki article:
      1. Find source in index.md (source field)
      2. Read BOTH wiki article AND raw/ source — mandatory
      3. llm.cross_reference(wiki, source, prompt)
      4. Check concept graph edges: are all expected edges present?
      5. Append finding to HealFinding list
    - Write heal_report.md with all findings grouped by severity
    - In non-dry-run: apply corrections, one git commit per article fixed
    - Log to logs/heal.log
═══════════════════════════════════════════════════════════════════════════════
"""

from pathlib import Path
from dataclasses import dataclass, field

WIKILOOP_ROOT = Path(__file__).parent.parent

@dataclass
class HealFinding:
    article: str
    source: str
    contradictions: list = field(default_factory=list)
    missing_claims: list = field(default_factory=list)
    missing_edges: list = field(default_factory=list)
    severity: str = "low"    # low | medium | high

def heal(dry_run: bool = True) -> list[HealFinding]:
    """
    Cross-reference wiki against raw/. Return findings.
    dry_run=True: report only. dry_run=False: apply fixes.
    """
    raise NotImplementedError("Claude Code builds this")

def find_source(article_path: str) -> str | None:
    """Look up original raw/ source for a wiki article from index.md."""
    raise NotImplementedError("Claude Code builds this")

def write_heal_report(findings: list[HealFinding]) -> None:
    """Write heal_report.md grouped by severity."""
    raise NotImplementedError("Claude Code builds this")

def apply_corrections(findings: list[HealFinding]) -> None:
    """Apply corrections. One git commit per article fixed."""
    raise NotImplementedError("Claude Code builds this")
