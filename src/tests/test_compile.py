"""Test compile.py — wiki article compiler"""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, '..')
from compile import compile, validate_write_target, mark_compiled, CompileError, WIKILOOP_ROOT

RAW_DIR = WIKILOOP_ROOT / 'raw'
RAW_DIR.mkdir(exist_ok=True)


def test_compile():
    """End-to-end: create raw doc, compile it, check result."""
    raw_path = RAW_DIR / '_test_compile_source.md'
    raw_path.write_text(
        "---\n"
        "source: test-document.txt\n"
        "ingested_at: 2025-01-01T00:00:00Z\n"
        "file_type: txt\n"
        "word_count: 50\n"
        "compiled: false\n"
        "---\n\n"
        "# The Agentic Loop\n\n"
        "The agentic loop is how Claude processes tool calls iteratively. "
        "Claude reads the user message, decides which tool to call, executes it, "
        "reads the result, and decides whether to call another tool or respond. "
        "This loop continues until Claude has enough information to answer. "
        "The loop is the core of how Claude Code works."
    )
    try:
        result = compile(raw_path)
        assert result.file.startswith('wiki/'), f"file must start with wiki/: {result.file}"
        assert result.action in ('create', 'update'), f"bad action: {result.action}"
        assert len(result.content) > 0, "content must not be empty"
        assert isinstance(result.index_delta, dict), "index_delta must be dict"

        # Check wiki file was written
        wiki_path = WIKILOOP_ROOT / result.file
        assert wiki_path.exists(), f"wiki file not written: {wiki_path}"

        # Check raw doc marked compiled
        raw_text = raw_path.read_text()
        assert 'compiled: true' in raw_text, "raw doc not marked compiled"

        print(f"✓ compile() wrote: {result.file} (action={result.action})")
        print(f"  index_delta keys: {list(result.index_delta.keys())}")
    finally:
        # Cleanup
        raw_path.unlink(missing_ok=True)
        if 'result' in dir():
            wiki_file = WIKILOOP_ROOT / result.file
            wiki_file.unlink(missing_ok=True)


def test_validate_write_target():
    """Ensure paths outside wiki/ are rejected."""
    validate_write_target('wiki/concepts/test.md')  # should pass
    try:
        validate_write_target('raw/evil.md')
        assert False, "should have raised CompileError"
    except CompileError:
        pass
    try:
        validate_write_target('../etc/passwd')
        assert False, "should have raised CompileError"
    except CompileError:
        pass
    print("✓ validate_write_target() rejects paths outside wiki/")


def test_mark_compiled():
    """Check frontmatter update."""
    tmp = RAW_DIR / '_test_mark_compiled.md'
    tmp.write_text("---\ncompiled: false\n---\n\nBody text")
    try:
        mark_compiled(tmp)
        text = tmp.read_text()
        assert 'compiled: true' in text
        assert 'compiled_at:' in text
        print("✓ mark_compiled() updates frontmatter correctly")
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    test_validate_write_target()
    test_mark_compiled()
    test_compile()
    print("\n✓ All compile.py tests passed")
