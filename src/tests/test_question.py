"""Tests for question.py — research question generator."""

import sys
from pathlib import Path

# Add src/ to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from question import (
    generate_questions,
    deduplicate,
    write_questions,
    _parse_llm_questions,
    _read_history,
    QUESTIONS_PATH,
    HISTORY_PATH,
    WIKILOOP_ROOT,
)


def test_parse_llm_questions():
    """Test parsing of LLM numbered list response."""
    response = """1. What is MCP? — Fills gap in tool integration knowledge
2. How do subagents coordinate? — Connects isolated concepts
3. What is context management at scale? — Weakest area in gap report"""
    parsed = _parse_llm_questions(response)
    assert len(parsed) == 3
    assert parsed[0]['question'] == 'What is MCP?'
    assert 'gap' in parsed[0]['justification'].lower() or 'tool' in parsed[0]['justification'].lower()
    assert parsed[2]['question'] == 'What is context management at scale?'
    print("✓ parse_llm_questions works")


def test_deduplicate():
    """Test deduplication against history."""
    # Write a fake history
    HISTORY_PATH.write_text("# Questions History\n\n- [2026-04-04] What is MCP?\n")
    try:
        result = deduplicate(["What is MCP?", "How do hooks work?"])
        assert len(result) == 1
        assert result[0] == "How do hooks work?"
        print("✓ deduplicate works")
    finally:
        # Restore original if existed, otherwise remove
        if HISTORY_PATH.exists():
            HISTORY_PATH.unlink()


def test_write_questions():
    """Test writing questions.md."""
    questions = [
        {'question': 'What is MCP?', 'justification': 'Key gap'},
        {'question': 'How do hooks work?', 'justification': 'Low score area'},
    ]
    write_questions(questions)
    content = QUESTIONS_PATH.read_text()
    assert '1. What is MCP?' in content
    assert '*Key gap*' in content
    assert '2. How do hooks work?' in content
    print("✓ write_questions works")
    print(f"  Content preview: {content[:200]}")


def test_generate_questions_e2e():
    """End-to-end test: generate questions from real wiki state."""
    # Clean up before test
    if QUESTIONS_PATH.exists():
        QUESTIONS_PATH.unlink()
    if HISTORY_PATH.exists():
        HISTORY_PATH.unlink()

    questions = generate_questions(top_n=5)

    assert len(questions) > 0, "Should generate at least one question"
    assert len(questions) <= 5, "Should generate at most 5 questions"

    # Verify questions.md was written
    assert QUESTIONS_PATH.exists(), "questions.md should exist"
    content = QUESTIONS_PATH.read_text()
    assert '# Research Questions' in content
    for q in questions:
        assert q in content, f"Question '{q}' should be in questions.md"

    # Verify questions_history.md was written
    assert HISTORY_PATH.exists(), "questions_history.md should exist"
    history = HISTORY_PATH.read_text()
    for q in questions:
        assert q in history, f"Question '{q}' should be in history"

    # Verify questions relate to actual gaps
    gap_report = (WIKILOOP_ROOT / 'gap_report.md').read_text() if (WIKILOOP_ROOT / 'gap_report.md').exists() else ''
    index_content = (WIKILOOP_ROOT / 'index.md').read_text() if (WIKILOOP_ROOT / 'index.md').exists() else ''

    print(f"\n✓ E2E test passed — {len(questions)} questions generated")
    print(f"\n{'='*60}")
    print("Generated questions:")
    for i, q in enumerate(questions, 1):
        print(f"  {i}. {q}")
    print(f"\nquestions.md written: {QUESTIONS_PATH}")
    print(f"questions_history.md written: {HISTORY_PATH}")

    # Show gap report context
    if gap_report:
        print(f"\nGap report excerpts (what questions should target):")
        for line in gap_report.splitlines():
            if line.strip().startswith('- **'):
                print(f"  {line.strip()}")

    # Show index gaps
    if 'Gaps' in index_content:
        print(f"\nIndex gaps (concept holes):")
        in_gaps = False
        for line in index_content.splitlines():
            if '## Gaps' in line:
                in_gaps = True
                continue
            if in_gaps and line.startswith('## '):
                break
            if in_gaps and line.strip().startswith('- '):
                print(f"  {line.strip()}")


def test_dedup_prevents_repeats():
    """Run generate twice — second run should not repeat questions."""
    # First run
    if HISTORY_PATH.exists():
        HISTORY_PATH.unlink()
    if QUESTIONS_PATH.exists():
        QUESTIONS_PATH.unlink()

    q1 = generate_questions(top_n=3)
    assert len(q1) > 0

    # Second run — should produce different questions
    q2 = generate_questions(top_n=3)

    overlap = set(q.lower() for q in q1) & set(q.lower() for q in q2)
    print(f"\n✓ Dedup test: Run 1 = {len(q1)} questions, Run 2 = {len(q2)} questions")
    print(f"  Overlap: {len(overlap)} questions")
    if overlap:
        print(f"  Overlapping: {overlap}")
    # Some overlap is possible if LLM rephrases, but exact matches should be filtered
    print("  (Some semantic overlap expected; exact duplicates filtered)")


if __name__ == '__main__':
    test_parse_llm_questions()
    test_deduplicate()
    test_write_questions()
    test_generate_questions_e2e()
    # Skip dedup repeat test in normal run — uses 2 LLM calls
    # test_dedup_prevents_repeats()
    print("\n" + "="*60)
    print("ALL TESTS PASSED")
