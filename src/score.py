"""
WikiLoop — score.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    The locked independent judge. Produces WikiScore from three sub-scorers.
    This is the val_bpb equivalent from Karpathy's autoresearch loop.

WHY THIS EXISTS:
    Without an independent scorer the loop has no feedback signal.
    The autoresearch loop only works because prepare.py (the scorer)
    is completely separate from train.py (the experimenter).
    Same principle here: score.py never imports compile.py.
    The same LLM cannot write the wiki and judge it — Goodhart's Law.

CRITICAL RULES — NEVER VIOLATE:
    score.py NEVER imports compile.py
    score.py NEVER imports index.py
    score.py uses LLM ONLY for the gap sub-scorer
    coverage and consistency sub-scorers use NO LLM calls
    These rules make the scorer truly independent.

WHAT CALLS THIS:
    loop.py (called after index.py in every iteration)

WHAT THIS CALLS:
    llm.py — ONLY for gap sub-scorer (rate_confidence)
    cli.py — for search used in gap sub-scorer

THREE SUB-SCORERS:
    coverage    (40% default) — % of raw/ docs compiled into wiki
                               pure file counting, zero LLM
    consistency (35% default) — concepts named consistently
                               string matching vs canonical list, zero LLM
    gap         (25% default) — can wiki answer test queries?
                               LLM used here only, via cli.search

OUTPUT:
    WikiScore dataclass + writes score.json + writes gap_report.md

BUILD NOTES FOR CLAUDE CODE:
    - Load weights from wiki.config.json → scorer_weights
    - coverage: count files in raw/ with compiled: false vs total
    - consistency: extract all concept names from wiki/, compare to canonical list
      penalty = (synonyms + orphans) / canonical count
    - gap: for each test_query in config, call cli.search(q, top_k=3)
      then llm.rate_confidence(q, results) — returns 0.0-1.0
    - Write score.json after every run
    - Write gap_report.md listing unanswered test queries with scores
    - Log to logs/score.log
═══════════════════════════════════════════════════════════════════════════════
"""

import json
from pathlib import Path
from dataclasses import dataclass

WIKILOOP_ROOT = Path(__file__).parent.parent

@dataclass
class WikiScore:
    coverage: float
    consistency: float
    gap: float
    total: float
    details: dict

def score() -> WikiScore:
    """Run all three sub-scorers. Write score.json. Return WikiScore."""
    raise NotImplementedError("Claude Code builds this")

def score_coverage() -> float:
    """Count raw/ docs with compiled:false vs total. No LLM. Returns 0.0-1.0."""
    raise NotImplementedError("Claude Code builds this")

def score_consistency() -> float:
    """Compare wiki concepts against canonical list. No LLM. Returns 0.0-1.0."""
    raise NotImplementedError("Claude Code builds this")

def score_gap() -> tuple[float, list]:
    """Test queries against wiki via cli.search + llm.rate_confidence. Returns (score, details)."""
    raise NotImplementedError("Claude Code builds this")

def write_score_json(wiki_score: WikiScore) -> None:
    """Write score.json to wikiloop root."""
    raise NotImplementedError("Claude Code builds this")

def write_gap_report(details: list) -> None:
    """Write gap_report.md with unanswered queries and their confidence scores."""
    raise NotImplementedError("Claude Code builds this")
