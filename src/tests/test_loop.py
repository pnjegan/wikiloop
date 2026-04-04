"""Test loop.py — autoresearch orchestrator"""
import sys, csv
from pathlib import Path
sys.path.insert(0, '..')
from loop import (
    get_uncompiled, detect_plateau, append_results, run_loop,
    LoopResult, WIKILOOP_ROOT, RAW_DIR, RESULTS_TSV,
)


def test_get_uncompiled():
    """Find raw docs with compiled: false."""
    # Create test files
    r1 = RAW_DIR / '_test_uncompiled.md'
    r2 = RAW_DIR / '_test_compiled.md'
    r1.write_text("---\ncompiled: false\n---\nPending")
    r2.write_text("---\ncompiled: true\n---\nDone")
    try:
        uncompiled = get_uncompiled()
        names = [p.name for p in uncompiled]
        assert '_test_uncompiled.md' in names, "should find uncompiled doc"
        assert '_test_compiled.md' not in names, "should skip compiled doc"
        print(f"✓ get_uncompiled() found {len(uncompiled)} uncompiled docs")
    finally:
        r1.unlink(missing_ok=True)
        r2.unlink(missing_ok=True)


def test_detect_plateau():
    """Plateau detection from results.tsv."""
    # No results file → no plateau
    fake_tsv = WIKILOOP_ROOT / '_test_plateau.tsv'
    assert detect_plateau(fake_tsv, 7) is False, "no file = no plateau"

    # Write results with no improvement
    with open(fake_tsv, 'w', newline='') as f:
        writer = csv.writer(f, delimiter='\t')
        writer.writerow(['timestamp', 'action', 'file', 'score_before', 'score_after'])
        writer.writerow(['2025-01-01T00:00:00+00:00', 'keep', 'test.md', '0.5', '0.6'])
        writer.writerow(['2026-04-03T00:00:00+00:00', 'keep', 'test2.md', '0.5', '0.55'])
    try:
        result = detect_plateau(fake_tsv, 7)
        # Old best (0.6) > recent best (0.55) → plateau
        assert result is True, "should detect plateau"
        print("✓ detect_plateau() detects stagnation")
    finally:
        fake_tsv.unlink(missing_ok=True)


def test_append_results():
    """Results written to TSV correctly."""
    test_tsv = WIKILOOP_ROOT / '_test_results.tsv'
    # Clean up first
    test_tsv.unlink(missing_ok=True)
    # Monkey-patch RESULTS_TSV temporarily
    import loop
    orig = loop.RESULTS_TSV
    loop.RESULTS_TSV = test_tsv
    try:
        results = [LoopResult(
            timestamp='2025-01-01T00:00:00Z',
            action='keep',
            file='wiki/concepts/test.md',
            score_before=0.5,
            score_after=0.6,
        )]
        append_results(results)
        assert test_tsv.exists(), "TSV file not created"
        text = test_tsv.read_text()
        assert 'timestamp' in text, "header missing"
        assert 'wiki/concepts/test.md' in text, "result row missing"
        print("✓ append_results() writes TSV correctly")
    finally:
        loop.RESULTS_TSV = orig
        test_tsv.unlink(missing_ok=True)


def test_results_tsv_untracked():
    """results.tsv must stay untracked (in .gitignore)."""
    gitignore = (WIKILOOP_ROOT / '.gitignore').read_text()
    assert 'results.tsv' in gitignore, "results.tsv not in .gitignore"
    print("✓ results.tsv is in .gitignore (untracked)")


if __name__ == "__main__":
    test_get_uncompiled()
    test_detect_plateau()
    test_append_results()
    test_results_tsv_untracked()
    print("\n✓ All loop.py tests passed")
