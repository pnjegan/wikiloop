"""Test index.py — backlink graph maintainer"""
import sys
from pathlib import Path
sys.path.insert(0, '..')
from index import update_index, merge_delta, check_index_size, estimate_tokens, IndexDelta, INDEX_PATH, WIKILOOP_ROOT
from compile import compile, CompileResult

RAW_DIR = WIKILOOP_ROOT / 'raw'
RAW_DIR.mkdir(exist_ok=True)


def test_estimate_tokens():
    assert estimate_tokens("hello world") == 2  # 11 chars / 4
    assert estimate_tokens("a" * 400) == 100
    print("✓ estimate_tokens() works")


def test_merge_delta():
    """Test that merge_delta updates index.md without full rewrite."""
    # Save original
    original = INDEX_PATH.read_text(encoding='utf-8') if INDEX_PATH.exists() else None
    try:
        INDEX_PATH.write_text("# WikiLoop Index\n\n## Entries\n\n## Edges\n\n## Gaps\n", encoding='utf-8')
        delta = IndexDelta(
            updated_rows=[{
                'file': 'wiki/concepts/test-concept.md',
                'summary': 'A test concept for unit testing',
                'concepts': ['testing', 'validation'],
                'confidence': 0.85,
            }],
            new_edges=[['testing', 'validation', 'REQUIRES']],
            new_gaps=['test-coverage not yet covered'],
        )
        merge_delta(delta)
        text = INDEX_PATH.read_text(encoding='utf-8')
        assert 'test-concept.md' in text, "entry not added"
        assert 'testing → validation [REQUIRES]' in text, "edge not added"
        assert 'test-coverage not yet covered' in text, "gap not added"
        print("✓ merge_delta() updates index.md correctly")
    finally:
        if original is not None:
            INDEX_PATH.write_text(original, encoding='utf-8')


def test_check_index_size():
    assert check_index_size() is True, "empty index should be within limit"
    print("✓ check_index_size() works")


def test_update_index_e2e():
    """Full flow: compile a raw doc, then index it."""
    raw_path = RAW_DIR / '_test_index_source.md'
    raw_path.write_text(
        "---\n"
        "source: test-index-doc.txt\n"
        "ingested_at: 2025-01-01T00:00:00Z\n"
        "file_type: txt\n"
        "word_count: 60\n"
        "compiled: false\n"
        "---\n\n"
        "# The Agentic Loop\n\n"
        "The agentic loop is how Claude processes tool calls iteratively. "
        "Claude reads the user message, decides which tool to call, executes it, "
        "reads the result, and decides whether to call another tool or respond. "
        "This loop continues until Claude has enough information to answer. "
        "The agentic loop is central to tool-design and prompt-engineering."
    )
    wiki_path = None
    try:
        # Step 1: compile
        cr = compile(raw_path)
        wiki_path = WIKILOOP_ROOT / cr.file

        # Step 2: index
        delta = update_index(wiki_path, cr)

        # Verify delta structure
        assert len(delta.updated_rows) > 0, "no updated rows"
        assert isinstance(delta.new_edges, list), "edges must be list"
        assert isinstance(delta.new_gaps, list), "gaps must be list"

        # Verify index.md was updated
        index_text = INDEX_PATH.read_text(encoding='utf-8')
        assert cr.file in index_text, f"article {cr.file} not in index.md"

        print(f"✓ update_index() indexed: {cr.file}")
        print(f"  rows={len(delta.updated_rows)} edges={len(delta.new_edges)} gaps={len(delta.new_gaps)}")
        print(f"  index.md tokens: ~{estimate_tokens(index_text)}")
    finally:
        raw_path.unlink(missing_ok=True)
        if wiki_path and wiki_path.exists():
            wiki_path.unlink(missing_ok=True)


if __name__ == "__main__":
    test_estimate_tokens()
    test_merge_delta()
    test_check_index_size()
    test_update_index_e2e()
    print("\n✓ All index.py tests passed")
