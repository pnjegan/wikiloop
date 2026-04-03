"""
WikiLoop — llm.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    The swappable LLM interface. Every module imports llm.py.
    No module imports the Anthropic SDK directly.
    When the community wants Gemini or Ollama support, they change ONE file.

WHY THIS EXISTS:
    Provider lock-in is a community adoption killer.
    By wrapping everything behind three functions, the entire provider
    can be swapped without touching any other module.

WHAT CALLS THIS:
    compile.py, index.py, score.py, heal.py, curate.py,
    question.py, output.py

WHAT THIS CALLS:
    Anthropic SDK (default). Swappable via wiki.config.json → llm_provider.

CONTRACT (never change these signatures):
    complete(prompt, system) -> str
    rate_confidence(question, context_list) -> float   (0.0 to 1.0)
    cross_reference(wiki, source, prompt) -> dict

BUILD NOTES FOR CLAUDE CODE:
    - Load ANTHROPIC_API_KEY from .env
    - Use model from wiki.config.json → llm_model
    - Default: claude-sonnet-4-20250514
    - Add basic retry logic (3 attempts, exponential backoff)
    - Log every call to logs/llm.log with timestamp, tokens used, cost estimate
    - rate_confidence must return float between 0.0 and 1.0 — clamp if needed
    - cross_reference returns: {"contradictions": [], "missing_claims": [], "stale": []}
═══════════════════════════════════════════════════════════════════════════════
"""

import os
import json
import time
import logging
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / '.env')

# TODO: Claude Code builds this module
# Follow the contract above exactly
# One function per responsibility
# Log every API call

def complete(prompt: str, system: str = '') -> str:
    """Call LLM and return text response."""
    raise NotImplementedError("Claude Code builds this")

def rate_confidence(question: str, context: list[str]) -> float:
    """Rate how confidently the wiki can answer a question. Returns 0.0-1.0."""
    raise NotImplementedError("Claude Code builds this")

def cross_reference(wiki: str, source: str, prompt: str) -> dict:
    """Cross-reference a wiki article against its source document."""
    raise NotImplementedError("Claude Code builds this")
