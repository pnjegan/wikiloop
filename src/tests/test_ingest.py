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

def test_slugify():
    assert slugify("My Test File.pdf") == "my-test-file"
    assert slugify("https://example.com/article") == "article"
    print("✓ slugify() works correctly")

if __name__ == "__main__":
    test_ingest_txt()
    test_slugify()
    print("\n✓ All ingest.py tests passed")
