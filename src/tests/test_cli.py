"""Test cli.py — shared tool layer"""
import sys
from pathlib import Path
sys.path.insert(0, '..')
from cli import (
    search, search_raw, fetch_article, list_concepts,
    get_related, get_edges, get_gaps, get_uncompiled, get_score,
    SearchResult, WIKILOOP_ROOT, WIKI_DIR, RAW_DIR,
)


def test_search():
    """Search wiki/ for query terms."""
    results = search("agentic loop tool calls")
    assert isinstance(results, list)
    assert all(isinstance(r, SearchResult) for r in results)
    if results:
        assert results[0].score >= results[-1].score, "should be ranked by score"
        assert results[0].path.startswith('wiki/')
    print(f"✓ search() returned {len(results)} results")


def test_search_raw():
    """Search raw/ only."""
    results = search_raw("agentic loop")
    assert isinstance(results, list)
    if results:
        assert all(r.path.startswith('raw/') for r in results)
    print(f"✓ search_raw() returned {len(results)} results")


def test_fetch_article():
    """Read a wiki article by path."""
    # Find an existing article
    articles = list(WIKI_DIR.rglob('*.md'))
    if articles:
        rel = str(articles[0].relative_to(WIKILOOP_ROOT))
        content = fetch_article(rel)
        assert len(content) > 0
        print(f"✓ fetch_article('{rel}') returned {len(content)} chars")
    else:
        print("✓ fetch_article() skipped — no wiki articles exist")

    # Test missing article
    try:
        fetch_article('wiki/nonexistent.md')
        assert False, "should raise FileNotFoundError"
    except FileNotFoundError:
        pass
    print("✓ fetch_article() raises on missing file")


def test_list_concepts():
    """List concepts from index.md."""
    concepts = list_concepts()
    assert isinstance(concepts, list)
    assert len(concepts) > 0, "should find concepts in index.md"
    # Test prefix filter
    a_concepts = list_concepts(prefix='a')
    assert all(c.startswith('a') for c in a_concepts)
    print(f"✓ list_concepts() found {len(concepts)} concepts: {concepts[:5]}...")


def test_get_related():
    """Graph traversal from a concept."""
    related = get_related('agentic-loop', depth=1)
    assert isinstance(related, list)
    print(f"✓ get_related('agentic-loop', depth=1) → {len(related)} articles: {related}")


def test_get_edges():
    """Edges for a specific article."""
    edges = get_edges('wiki/concepts/claude-agentic-loop.md')
    assert isinstance(edges, list)
    if edges:
        assert 'from' in edges[0] and 'to' in edges[0] and 'type' in edges[0]
    print(f"✓ get_edges() found {len(edges)} edges")


def test_get_gaps():
    """Known gaps from index.md."""
    gaps = get_gaps()
    assert isinstance(gaps, list)
    print(f"✓ get_gaps() found {len(gaps)} gaps: {gaps[:5]}...")


def test_get_uncompiled():
    """Find uncompiled raw docs."""
    uncompiled = get_uncompiled()
    assert isinstance(uncompiled, list)
    assert all(isinstance(p, Path) for p in uncompiled)
    print(f"✓ get_uncompiled() found {len(uncompiled)} uncompiled docs")


def test_get_score():
    """Read latest WikiScore."""
    score_data = get_score()
    assert isinstance(score_data, dict)
    if score_data:
        assert 'total' in score_data
        print(f"✓ get_score() total={score_data['total']}")
    else:
        print("✓ get_score() returned empty (no score.json yet)")


def test_read_only():
    """Verify cli.py source has no write operations."""
    source = (WIKILOOP_ROOT / 'src' / 'cli.py').read_text()
    assert '.write_text(' not in source, "cli.py must not write files"
    assert 'open(' not in source or 'json.loads' in source, "cli.py should only read"
    print("✓ cli.py is read-only (no write operations)")


if __name__ == "__main__":
    test_search()
    test_search_raw()
    test_fetch_article()
    test_list_concepts()
    test_get_related()
    test_get_edges()
    test_get_gaps()
    test_get_uncompiled()
    test_get_score()
    test_read_only()
    print("\n✓ All cli.py tests passed")
