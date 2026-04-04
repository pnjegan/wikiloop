"""Test curate.py — quality gate with DuckDuckGo search"""
import sys
from pathlib import Path
sys.path.insert(0, '..')
from curate import (
    curate, score_relevance, score_novelty, score_quality,
    search_web, CurateResult, WIKILOOP_ROOT,
    _CURATE_THRESHOLD, _CURATE_WEIGHTS, _CANONICAL,
)


def test_score_relevance():
    """Relevance: count canonical concept matches. No LLM."""
    high_rel = score_relevance(
        "The agentic loop uses tool-design and prompt-engineering with MCP integration "
        "and context-management for multi-agent systems with hooks and subagents."
    )
    low_rel = score_relevance("This is about cooking recipes and garden maintenance.")
    assert high_rel > low_rel, f"high={high_rel:.2f} should beat low={low_rel:.2f}"
    assert 0.0 <= high_rel <= 1.0
    assert 0.0 <= low_rel <= 1.0
    print(f"✓ score_relevance() high={high_rel:.2f} low={low_rel:.2f}")


def test_score_novelty():
    """Novelty: compare against existing wiki content. No LLM."""
    nov = score_novelty("A completely new topic about quantum error correction algorithms.")
    assert 0.0 <= nov <= 1.0
    assert nov > 0.3, "brand new topic should have some novelty"
    print(f"✓ score_novelty() = {nov:.2f}")


def test_score_quality():
    """Quality heuristics: word count, citations, structure."""
    good = (
        "# Deep Analysis of Agentic Systems\n\n"
        "## Introduction\n\n" + "word " * 300 + "\n\n"
        "## References\n"
        "- [1] Smith et al. https://arxiv.org/abs/2024.1234\n"
        "- [2] Jones doi:10.1234/test\n"
    )
    bad = "Short text with no structure."
    q_good = score_quality(good, "https://arxiv.org/abs/2024.1234")
    q_bad = score_quality(bad, "random-file.txt")
    assert q_good > q_bad, f"good={q_good:.2f} should beat bad={q_bad:.2f}"
    print(f"✓ score_quality() good={q_good:.2f} bad={q_bad:.2f}")


def test_curate_local_file():
    """Curate a local file through the quality gate."""
    # Create a test file with relevant content
    test_file = WIKILOOP_ROOT / '_test_curate_source.txt'
    test_file.write_text(
        "# Understanding the Agentic Loop\n\n"
        "The agentic loop is a core pattern in AI agent systems. "
        "It involves tool-design, prompt-engineering, and context-management. "
        "Claude uses this pattern for MCP integration and multi-agent coordination. "
        "Hooks and subagents enable autonomous operation. "
        "Streaming allows real-time output during long agentic loops.\n\n"
        "## Key Concepts\n\n"
        "- Tool design for effective agent interaction\n"
        "- Prompt engineering for loop convergence\n"
        "- Context management at scale\n" + "word " * 100
    )
    try:
        result = curate(str(test_file))
        assert isinstance(result, CurateResult)
        assert result.action in ('accepted', 'rejected')
        assert 0.0 <= result.total_score <= 1.0
        print(f"✓ curate(local_file) → {result.action} (score={result.total_score:.2f} "
              f"rel={result.relevance:.2f} nov={result.novelty:.2f} qual={result.quality:.2f})")
    finally:
        test_file.unlink(missing_ok=True)
        # Clean up any ingested file
        for f in (WIKILOOP_ROOT / 'raw').glob('_test_curate*'):
            f.unlink(missing_ok=True)


def test_search_web():
    """DuckDuckGo search works with no API key."""
    results = search_web("Claude AI agentic loop", max_results=3)
    assert isinstance(results, list)
    if results:
        assert 'href' in results[0], "results should have href"
        assert 'body' in results[0], "results should have body"
    print(f"✓ search_web() returned {len(results)} results")
    for r in results[:3]:
        print(f"  {r.get('href', 'no-url')[:70]}")


def test_config_loaded():
    """Verify config loaded from wiki.config.json."""
    assert _CURATE_THRESHOLD == 0.65
    assert len(_CANONICAL) > 0
    assert _CURATE_WEIGHTS['relevance'] == 0.40
    print(f"✓ config loaded: threshold={_CURATE_THRESHOLD} concepts={len(_CANONICAL)} weights={_CURATE_WEIGHTS}")


def test_no_external_api_keys():
    """Verify curate.py uses no external API keys — DuckDuckGo is free."""
    source = (WIKILOOP_ROOT / 'src' / 'curate.py').read_text()
    assert 'EXA_API_KEY' not in source, "no Exa dependency"
    assert 'TAVILY_API_KEY' not in source, "no Tavily dependency"
    assert 'BRAVE_API_KEY' not in source, "no Brave dependency"
    assert 'duckduckgo_search' in source, "should use duckduckgo-search"
    print("✓ Zero external API keys — DuckDuckGo only")


if __name__ == "__main__":
    test_config_loaded()
    test_no_external_api_keys()
    test_score_relevance()
    test_score_novelty()
    test_score_quality()
    test_curate_local_file()
    test_search_web()
    print("\n✓ All curate.py tests passed")
