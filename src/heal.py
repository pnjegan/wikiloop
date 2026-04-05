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

import re
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime, timezone
from dataclasses import dataclass, field

from llm import cross_reference
from cli import search_raw, get_edges, fetch_article, WIKILOOP_ROOT

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = WIKILOOP_ROOT / 'wiki'
RAW_DIR = WIKILOOP_ROOT / 'raw'
INDEX_PATH = WIKILOOP_ROOT / 'index.md'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.heal')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'heal.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)


@dataclass
class HealFinding:
    article: str
    source: str
    contradictions: list = field(default_factory=list)
    missing_claims: list = field(default_factory=list)
    missing_edges: list = field(default_factory=list)
    severity: str = "low"    # low | medium | high


def find_source(article_path: str) -> str | None:
    """Look up original raw/ source for a wiki article.
    Strategy: extract article title, search raw/ for best match via cli.search_raw().
    TODO: Match by index source field instead of BM25 title search.
          Requires compile.py to write raw_source path to article frontmatter.
    """
    # Read the wiki article to get its title for searching
    full_path = WIKILOOP_ROOT / article_path
    if not full_path.exists():
        return None

    text = full_path.read_text(encoding='utf-8')
    # Extract title from first heading
    title = ''
    for line in text.split('\n'):
        if line.startswith('# '):
            title = line[2:].strip()
            break

    if not title:
        title = Path(article_path).stem.replace('-', ' ')

    # Search raw/ for matching source
    results = search_raw(title, top_k=1)
    if results:
        return results[0].path
    return None


def _classify_severity(finding: HealFinding) -> str:
    """Classify finding severity based on issue counts."""
    total = len(finding.contradictions) + len(finding.missing_claims) + len(finding.missing_edges)
    if len(finding.contradictions) > 0 or total >= 5:
        return 'high'
    if len(finding.missing_claims) > 0 or total >= 2:
        return 'medium'
    return 'low'


def _find_missing_edges(article_path: str, wiki_text: str) -> list[str]:
    """Check concept graph completeness for an article."""
    existing_edges = get_edges(article_path)
    existing_targets = {e['to'] for e in existing_edges} | {e['from'] for e in existing_edges}

    # Extract concept-like terms from the article (hyphenated or known patterns)
    text_lower = wiki_text.lower()
    # Look for canonical concepts mentioned but not in edges
    from cli import list_concepts
    all_concepts = list_concepts()

    missing = []
    for concept in all_concepts:
        variants = [concept.lower(), concept.replace('-', ' ').lower()]
        if any(v in text_lower for v in variants):
            if concept not in existing_targets:
                missing.append(f"Article mentions '{concept}' but no edge exists")

    return missing


def heal(dry_run: bool = True) -> list[HealFinding]:
    """
    Cross-reference wiki against raw/. Return findings.
    dry_run=True: report only. dry_run=False: apply fixes.
    """
    _logger.info('heal started | dry_run=%s', dry_run)
    findings = []

    # Find all wiki articles
    articles = list(WIKI_DIR.rglob('*.md'))
    if not articles:
        _logger.info('no wiki articles found')
        print("No wiki articles to heal.")
        return findings

    for article_path in articles:
        rel_path = str(article_path.relative_to(WIKILOOP_ROOT))
        _logger.info('healing | article=%s', rel_path)

        # Step 1: find raw/ source — MANDATORY
        source_path = find_source(rel_path)
        if source_path is None:
            _logger.warning('no raw/ source found for %s — skipping', rel_path)
            findings.append(HealFinding(
                article=rel_path,
                source='NOT FOUND',
                missing_claims=['No raw/ source document found — cannot verify'],
                severity='high',
            ))
            continue

        # Step 2: read BOTH files — wiki article AND raw/ source
        wiki_text = article_path.read_text(encoding='utf-8')
        source_full = WIKILOOP_ROOT / source_path
        if not source_full.exists():
            _logger.warning('source file missing: %s', source_path)
            continue
        raw_text = source_full.read_text(encoding='utf-8')
        # Strip frontmatter from raw
        if raw_text.startswith('---'):
            parts = raw_text.split('---', 2)
            if len(parts) >= 3:
                raw_text = parts[2].strip()

        print(f"Healing: {rel_path} ← {source_path}")

        # Step 3: LLM cross-reference
        xref = cross_reference(
            wiki=wiki_text,
            source=raw_text,
            prompt="Compare the wiki article against its original source. Find contradictions, missing claims from the source not in the wiki, and stale information.",
        )

        # Step 4: check concept graph edges
        missing_edges = _find_missing_edges(rel_path, wiki_text)

        # Build finding
        finding = HealFinding(
            article=rel_path,
            source=source_path,
            contradictions=xref.get('contradictions', []),
            missing_claims=xref.get('missing_claims', []),
            missing_edges=missing_edges,
        )
        finding.severity = _classify_severity(finding)
        findings.append(finding)

        _logger.info('finding | %s | contradictions=%d missing_claims=%d missing_edges=%d severity=%s',
                      rel_path, len(finding.contradictions), len(finding.missing_claims),
                      len(finding.missing_edges), finding.severity)

    # Write report
    write_heal_report(findings)

    # Apply if not dry run
    if not dry_run:
        apply_corrections(findings)

    _logger.info('heal complete | articles=%d findings=%d', len(articles), len(findings))
    return findings


def write_heal_report(findings: list[HealFinding]) -> None:
    """Write heal_report.md grouped by severity."""
    lines = ['# Heal Report\n']
    lines.append(f'Generated: {datetime.now(timezone.utc).isoformat()}\n')

    for severity in ('high', 'medium', 'low'):
        group = [f for f in findings if f.severity == severity]
        if not group:
            continue
        lines.append(f'\n## {severity.upper()} ({len(group)})\n')
        for f in group:
            lines.append(f'### {f.article}\n')
            lines.append(f'Source: {f.source}\n')
            if f.contradictions:
                lines.append('\n**Contradictions:**\n')
                for c in f.contradictions:
                    lines.append(f'- {c}\n')
            if f.missing_claims:
                lines.append('\n**Missing claims:**\n')
                for m in f.missing_claims:
                    lines.append(f'- {m}\n')
            if f.missing_edges:
                lines.append('\n**Missing edges:**\n')
                for e in f.missing_edges:
                    lines.append(f'- {e}\n')
            lines.append('\n')

    if not any(f.severity != 'low' for f in findings) and findings:
        lines.append('\nAll findings are low severity. Wiki is healthy.\n')

    report_path = WIKILOOP_ROOT / 'heal_report.md'
    report_path.write_text(''.join(lines), encoding='utf-8')
    print(f"Heal report written: {report_path.relative_to(WIKILOOP_ROOT)}")


def apply_corrections(findings: list[HealFinding]) -> None:
    """Apply corrections. One git commit per article fixed.
    TODO: In v1, use LLM to rewrite articles based on findings.
    For now, this is a placeholder — findings are logged but manual review is expected.
    """
    import git
    repo = git.Repo(WIKILOOP_ROOT)
    for f in findings:
        if f.severity == 'low':
            continue
        _logger.info('apply_corrections | %s (severity=%s) — manual review needed', f.article, f.severity)
        # v0: log only. v1: LLM rewrite + commit.
        print(f"  [APPLY] {f.article} — {f.severity} severity, {len(f.contradictions)} contradictions")


if __name__ == "__main__":
    import sys
    dry_run = "--dry-run" in sys.argv
    heal(dry_run=dry_run)
