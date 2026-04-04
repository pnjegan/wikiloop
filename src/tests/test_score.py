"""Test score.py — independent wiki judge"""
import sys, json
from pathlib import Path
sys.path.insert(0, '..')
from score import (
    score_coverage, score_consistency, score_gap,
    score, write_score_json, write_gap_report,
    WikiScore, WIKILOOP_ROOT, RAW_DIR, WIKI_DIR,
)


def test_no_compile_import():
    """Verify score.py does not import compile.py — Goodhart's Law."""
    source = (WIKILOOP_ROOT / 'src' / 'score.py').read_text()
    assert 'import compile' not in source, "score.py must not import compile"
    assert 'from compile' not in source, "score.py must not import compile"
    print("✓ score.py does not import compile.py")


def test_score_coverage():
    """Coverage sub-scorer: pure file counting, no LLM."""
    # Create test raw files
    RAW_DIR.mkdir(exist_ok=True)
    r1 = RAW_DIR / '_test_cov_compiled.md'
    r2 = RAW_DIR / '_test_cov_uncompiled.md'
    r1.write_text("---\ncompiled: true\n---\nDone")
    r2.write_text("---\ncompiled: false\n---\nPending")
    try:
        cov = score_coverage()
        assert 0.0 <= cov <= 1.0, f"coverage out of range: {cov}"
        # At least 1 compiled, 1 not → not 0 and not 1
        # (other raw files may exist, so just check range)
        print(f"✓ score_coverage() = {cov:.2f} (no LLM used)")
    finally:
        r1.unlink(missing_ok=True)
        r2.unlink(missing_ok=True)


def test_score_consistency():
    """Consistency sub-scorer: string matching vs canonical list, no LLM."""
    # Create a test wiki article mentioning some canonical concepts
    test_dir = WIKI_DIR / 'concepts'
    test_dir.mkdir(parents=True, exist_ok=True)
    test_file = test_dir / '_test_consistency.md'
    test_file.write_text(
        "# Test Article\n\n"
        "This covers the agentic-loop and prompt-engineering concepts.\n"
        "It also discusses MCP and tool-design patterns."
    )
    try:
        con = score_consistency()
        assert 0.0 <= con <= 1.0, f"consistency out of range: {con}"
        assert con > 0.0, "should find at least some canonical concepts"
        print(f"✓ score_consistency() = {con:.2f} (no LLM used)")
    finally:
        test_file.unlink(missing_ok=True)


def test_score_gap():
    """Gap sub-scorer: uses LLM via rate_confidence."""
    # Create a wiki article so there's something to search
    test_dir = WIKI_DIR / 'concepts'
    test_dir.mkdir(parents=True, exist_ok=True)
    test_file = test_dir / '_test_gap.md'
    test_file.write_text(
        "# The Agentic Loop\n\n"
        "The agentic loop is how Claude processes tool calls iteratively.\n"
        "Claude reads the message, decides which tool to call, executes it,\n"
        "reads the result, and continues until it can answer."
    )
    try:
        gap_score, details = score_gap()
        assert 0.0 <= gap_score <= 1.0, f"gap score out of range: {gap_score}"
        assert len(details) > 0, "should have details for test queries"
        assert all('confidence' in d for d in details), "each detail needs confidence"
        print(f"✓ score_gap() = {gap_score:.2f} ({len(details)} queries tested)")
    finally:
        test_file.unlink(missing_ok=True)


def test_full_score():
    """Full score run: all three sub-scorers + output files."""
    # Setup minimal test data
    RAW_DIR.mkdir(exist_ok=True)
    test_dir = WIKI_DIR / 'concepts'
    test_dir.mkdir(parents=True, exist_ok=True)
    raw_file = RAW_DIR / '_test_full_score.md'
    wiki_file = test_dir / '_test_full_score.md'
    raw_file.write_text("---\ncompiled: true\n---\nSource")
    wiki_file.write_text("# Test\n\nAgentic loop and prompt-engineering content.")
    try:
        ws = score()
        assert isinstance(ws, WikiScore)
        assert 0.0 <= ws.total <= 1.0
        # Check score.json was written
        score_path = WIKILOOP_ROOT / 'score.json'
        assert score_path.exists(), "score.json not written"
        data = json.loads(score_path.read_text())
        assert 'total' in data
        # Check gap_report.md was written
        gap_path = WIKILOOP_ROOT / 'gap_report.md'
        assert gap_path.exists(), "gap_report.md not written"
        print(f"✓ score() total={ws.total:.2f} (cov={ws.coverage:.2f} con={ws.consistency:.2f} gap={ws.gap:.2f})")
        print(f"  score.json and gap_report.md written")
    finally:
        raw_file.unlink(missing_ok=True)
        wiki_file.unlink(missing_ok=True)


if __name__ == "__main__":
    test_no_compile_import()
    test_score_coverage()
    test_score_consistency()
    test_score_gap()
    test_full_score()
    print("\n✓ All score.py tests passed")
