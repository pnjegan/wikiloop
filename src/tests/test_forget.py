"""Test forget.py — pruning engine"""
import sys
from pathlib import Path
sys.path.insert(0, '..')
from forget import (
    forget, compute_staleness, write_forget_report, archive,
    ForgetFinding, WIKILOOP_ROOT, WIKI_DIR, ARCHIVE_DIR, INDEX_PATH,
    _ARCHIVE_STALENESS, _REVIEW_STALENESS,
)


def test_compute_staleness():
    """Staleness score from age, confidence, reference count."""
    # Use the existing article
    staleness = compute_staleness('wiki/concepts/claude-agentic-loop.md')
    assert 0.0 <= staleness <= 1.0, f"staleness out of range: {staleness}"
    print(f"✓ compute_staleness('wiki/concepts/claude-agentic-loop.md') = {staleness:.3f}")


def test_compute_staleness_missing():
    """Missing article should get high staleness."""
    staleness = compute_staleness('wiki/concepts/nonexistent.md')
    assert 0.0 <= staleness <= 1.0
    assert staleness > 0.3, "missing article should be somewhat stale"
    print(f"✓ compute_staleness(missing) = {staleness:.3f}")


def test_forget_dry_run():
    """forget(dry_run=True) reports but makes no changes."""
    import git
    repo = git.Repo(WIKILOOP_ROOT)
    commit_before = repo.head.commit.hexsha

    findings = forget(dry_run=True)
    assert isinstance(findings, list)
    assert len(findings) > 0, "should have findings for existing articles"
    for f in findings:
        assert f.action in ('archive', 'review', 'retain')
        assert 0.0 <= f.staleness_score <= 1.0
        print(f"  {f.article}: {f.action} (staleness={f.staleness_score:.3f})")

    commit_after = repo.head.commit.hexsha
    assert commit_before == commit_after, "dry_run should not commit"
    print(f"✓ forget(dry_run=True) returned {len(findings)} findings, no commits")


def test_forget_report_written():
    """forget_report.md must be written BEFORE any changes."""
    forget(dry_run=True)
    report = WIKILOOP_ROOT / 'forget_report.md'
    assert report.exists(), "forget_report.md not written"
    text = report.read_text()
    assert '# Forget Report' in text
    assert str(_ARCHIVE_STALENESS) in text, "thresholds should be in report"
    print(f"✓ forget_report.md written ({len(text)} chars)")


def test_thresholds_loaded():
    """Verify thresholds loaded from wiki.config.json."""
    assert _ARCHIVE_STALENESS == 0.75, f"archive threshold wrong: {_ARCHIVE_STALENESS}"
    assert _REVIEW_STALENESS == 0.50, f"review threshold wrong: {_REVIEW_STALENESS}"
    print(f"✓ thresholds loaded: archive={_ARCHIVE_STALENESS} review={_REVIEW_STALENESS}")


if __name__ == "__main__":
    test_compute_staleness()
    test_compute_staleness_missing()
    test_thresholds_loaded()
    test_forget_dry_run()
    test_forget_report_written()
    print("\n✓ All forget.py tests passed")
