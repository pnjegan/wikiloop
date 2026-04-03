"""
WikiLoop — curate.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Quality gate before raw/. Score incoming material on relevance,
    novelty, and signal quality. Only high-scoring sources enter the pipeline.

WHY THIS EXISTS:
    Elvis (DAIR.AI) identified this gap explicitly:
    "The automations are only as good as what you feed them."
    Garbage in, garbage out. The autoresearch loop cannot fix bad inputs.
    Curation must happen BEFORE ingest, not after.

    Elvis spent months manually curating papers before automating it.
    curate.py is that automation — a tunable quality gate.

THREE SCORING DIMENSIONS:
    relevance  (40%): does this match canonical_concepts in config?
    novelty    (35%): is this meaningfully different from existing wiki content?
    quality    (25%): depth, citations, primary vs secondary source?

THRESHOLD (default 0.65):
    score >= threshold → pass to ingest → enters raw/ → inner loop fires
    score <  threshold → log to curate_rejected.md → human can override

WHAT CALLS THIS:
    User directly (python curate.py <file_or_url>)
    question.py (after generating research questions, searches for answers)
    Cron (can be set to scan an RSS feed or watch a folder)

BUILD NOTES FOR CLAUDE CODE:
    - score_relevance: check how many canonical_concepts appear in content
    - score_novelty: compare content against existing index.md summaries
      (keyword overlap — no LLM needed for v0)
    - score_quality: heuristics — word count, has citations, primary source flag
    - If score >= threshold: call ingest.py
    - Log all decisions to curate_rejected.md (rejected) and logs/curate.log
    - Human override: curate_rejected.md has a "force_ingest: true" flag
      that loop.py checks daily
═══════════════════════════════════════════════════════════════════════════════
"""

import sys
from pathlib import Path
from dataclasses import dataclass

WIKILOOP_ROOT = Path(__file__).parent.parent

@dataclass
class CurateResult:
    source: str
    action: str          # "accepted" | "rejected"
    total_score: float
    relevance: float
    novelty: float
    quality: float
    reason: str

def curate(source: str) -> CurateResult:
    """Score incoming material. Accept or reject. Log decision."""
    raise NotImplementedError("Claude Code builds this")

def score_relevance(content: str) -> float:
    """How relevant to canonical_concepts. No LLM. Returns 0.0-1.0."""
    raise NotImplementedError("Claude Code builds this")

def score_novelty(content: str) -> float:
    """How different from existing wiki content. No LLM. Returns 0.0-1.0."""
    raise NotImplementedError("Claude Code builds this")

def score_quality(content: str, source: str) -> float:
    """Quality heuristics: depth, citations, source type. No LLM. Returns 0.0-1.0."""
    raise NotImplementedError("Claude Code builds this")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python curate.py <file_or_url>")
        sys.exit(1)
    result = curate(sys.argv[1])
    print(f"{result.action.upper()} (score: {result.total_score:.2f}): {result.source}")
