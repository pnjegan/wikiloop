"""Test llm.py — LLM interface"""
import sys
sys.path.insert(0, '..')
from llm import complete, rate_confidence, cross_reference

def test_complete():
    result = complete("Say hello in exactly 3 words.")
    assert isinstance(result, str)
    assert len(result) > 0
    print(f"✓ complete() returned: {result[:50]}")

def test_rate_confidence():
    result = rate_confidence(
        "What is the agentic loop?",
        ["The agentic loop is how Claude processes tool calls iteratively."]
    )
    assert 0.0 <= result <= 1.0
    print(f"✓ rate_confidence() returned: {result:.2f}")

def test_cross_reference():
    result = cross_reference(
        wiki="The agentic loop processes tool calls sequentially.",
        source="Claude uses an agentic loop to process tool calls in parallel.",
        prompt="Find contradictions."
    )
    assert "contradictions" in result
    print(f"✓ cross_reference() returned: {result}")

if __name__ == "__main__":
    test_complete()
    test_rate_confidence()
    test_cross_reference()
    print("\n✓ All llm.py tests passed")
