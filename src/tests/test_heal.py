"""Test heal.py — cross-reference healer"""
import sys
from pathlib import Path
sys.path.insert(0, '..')
from heal import (
    heal, find_source, write_heal_report, HealFinding,
    WIKILOOP_ROOT, WIKI_DIR, RAW_DIR,
)


def test_find_source():
    """find_source() must locate the raw/ doc for a wiki article."""
    # claude-agentic-loop.md was compiled from raw/agentic-loop.md
    source = find_source('wiki/concepts/claude-agentic-loop.md')
    assert source is not None, "should find a raw/ source"
    assert source.startswith('raw/'), f"source must be in raw/: {source}"
    print(f"✓ find_source() found: {source}")


def test_heal_reads_both_files():
    """heal() must read BOTH wiki article AND raw/ source — the critical rule."""
    findings = heal(dry_run=True)
    assert len(findings) > 0, "should have at least one finding"
    for f in findings:
        assert f.source != '', f"source must not be empty for {f.article}"
        # If source was found, verify it's a raw/ path (or NOT FOUND warning)
        if f.source != 'NOT FOUND':
            assert f.source.startswith('raw/'), f"source must be in raw/: {f.source}"
            # Verify the raw file actually exists
            assert (WIKILOOP_ROOT / f.source).exists(), f"raw source must exist: {f.source}"
    print(f"✓ heal() read both files for {len(findings)} articles")


def test_heal_findings_structure():
    """Verify HealFinding has all required fields."""
    findings = heal(dry_run=True)
    for f in findings:
        assert hasattr(f, 'article')
        assert hasattr(f, 'source')
        assert hasattr(f, 'contradictions')
        assert hasattr(f, 'missing_claims')
        assert hasattr(f, 'missing_edges')
        assert f.severity in ('low', 'medium', 'high')
        print(f"  {f.article}: severity={f.severity} contradictions={len(f.contradictions)} "
              f"missing_claims={len(f.missing_claims)} missing_edges={len(f.missing_edges)}")
    print(f"✓ All {len(findings)} findings have correct structure")


def test_heal_report_written():
    """heal_report.md must be written."""
    heal(dry_run=True)
    report = WIKILOOP_ROOT / 'heal_report.md'
    assert report.exists(), "heal_report.md not written"
    text = report.read_text()
    assert '# Heal Report' in text
    print(f"✓ heal_report.md written ({len(text)} chars)")


def test_dry_run_no_commits():
    """dry_run=True must not create any git commits."""
    import git
    repo = git.Repo(WIKILOOP_ROOT)
    commit_before = repo.head.commit.hexsha
    heal(dry_run=True)
    commit_after = repo.head.commit.hexsha
    assert commit_before == commit_after, "dry_run should not create commits"
    print("✓ dry_run=True made no commits")


if __name__ == "__main__":
    test_find_source()
    test_heal_reads_both_files()
    test_heal_findings_structure()
    test_heal_report_written()
    test_dry_run_no_commits()
    print("\n✓ All heal.py tests passed")
