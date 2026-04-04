"""Test ingest.py — file converter"""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, '..')
from ingest import ingest, slugify, add_frontmatter

def test_ingest_txt():
    # Create temp txt file
    with tempfile.NamedTemporaryFile(suffix='.txt', mode='w', delete=False) as f:
        f.write("This is a test document about the agentic loop in Claude.")
        tmp = f.name
    result = ingest(tmp)
    assert result.exists()
    assert result.suffix == '.md'
    content = result.read_text()
    assert 'compiled: false' in content
    print(f"✓ ingest() created: {result}")

def test_ingest_url():
    result = ingest("https://docs.anthropic.com/en/docs/about-claude/models")
    assert result.exists()
    assert result.suffix == '.md'
    content = result.read_text()
    assert 'compiled: false' in content
    assert 'file_type: url' in content
    word_count = len(content.split())
    assert word_count > 50, f"URL content too short ({word_count} words)"
    print(f"✓ ingest(URL) created: {result} ({word_count} words)")

def test_slugify():
    assert slugify("My Test File.pdf") == "my-test-file"
    assert slugify("https://example.com/article") == "article"
    print("✓ slugify() works correctly")

if __name__ == "__main__":
    test_ingest_txt()
    test_ingest_url()
    test_slugify()
    print("\n✓ All ingest.py tests passed")
