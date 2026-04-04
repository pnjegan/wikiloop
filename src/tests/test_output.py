"""Test output.py — render and file back to wiki"""
import sys
from pathlib import Path
sys.path.insert(0, '..')
from output import render_and_file, render_markdown, slugify, WIKILOOP_ROOT, SYNTHESES_DIR


def test_slugify():
    assert slugify("What is the agentic loop?") == "what-is-the-agentic-loop"
    assert slugify("How does MCP work?") == "how-does-mcp-work"
    assert slugify("") == "untitled"
    # Long query truncation
    long_q = "a " * 100
    assert len(slugify(long_q)) <= 60
    print("✓ slugify() works correctly")


def test_render_markdown():
    """LLM renders structured wiki article from Q&A."""
    content = render_markdown(
        query="What is the agentic loop?",
        answer="The agentic loop is how Claude processes tool calls iteratively.",
    )
    assert isinstance(content, str)
    assert len(content) > 50
    assert '#' in content, "should have markdown headings"
    print(f"✓ render_markdown() returned {len(content)} chars")


def test_render_and_file():
    """Full flow: render, save, index, score."""
    path = render_and_file(
        query="How does prompt caching reduce costs?",
        answer=(
            "Prompt caching stores frequently used prompt prefixes server-side. "
            "When the same prefix appears in subsequent requests, the cached version "
            "is used instead of reprocessing. This can reduce costs by up to 90% "
            "for repeated prompt patterns and significantly reduce latency."
        ),
    )
    try:
        assert path.exists(), "output file not written"
        assert 'wiki/syntheses/' in str(path), f"wrong directory: {path}"
        content = path.read_text()
        assert len(content) > 50, "content too short"

        # Verify it's in index.md now
        index_text = (WIKILOOP_ROOT / 'index.md').read_text()
        rel = str(path.relative_to(WIKILOOP_ROOT))
        assert rel in index_text, f"filed output not in index.md: {rel}"

        print(f"✓ render_and_file() → {rel} ({len(content)} chars, indexed)")
    finally:
        path.unlink(missing_ok=True)


def test_compounding_loop_closes():
    """Verify the compounding loop: file → index → score all execute."""
    import io, logging

    # Capture log output
    log_capture = io.StringIO()
    handler = logging.StreamHandler(log_capture)
    handler.setLevel(logging.INFO)
    logger = logging.getLogger('wikiloop.output')
    logger.addHandler(handler)

    path = render_and_file(
        query="What are Claude hooks?",
        answer="Hooks are shell commands triggered by Claude Code events.",
    )
    try:
        log_output = log_capture.getvalue()
        assert 'filed' in log_output, "should log filing"
        assert 'indexed' in log_output, "should log indexing"
        assert 'scored' in log_output, "should log scoring"
        print("✓ Compounding loop closes: file → index → score")
    finally:
        logger.removeHandler(handler)
        path.unlink(missing_ok=True)


if __name__ == "__main__":
    test_slugify()
    test_render_markdown()
    test_render_and_file()
    test_compounding_loop_closes()
    print("\n✓ All output.py tests passed")
