"""
WikiLoop — question.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Read the current wiki state. Generate the top research questions
    the wiki cannot yet answer. Write to questions.md.
    These questions feed the next curation cycle — closing the outer loop.

WHY THIS EXISTS:
    Elvis's key observation:
    "The research questions are only as good as the insights the agents have access to."
    The wiki should not just answer questions. It should generate better ones.
    After each compile loop the wiki knows more. question.py turns that
    new knowledge into the next set of research questions.
    Better questions → better curation → better wiki → better questions.
    This is the outer loop. Without it, the system waits for humans.

WHAT CALLS THIS:
    loop.py (after every successful compile cycle)
    Cron (can run independently on schedule)

WHAT THIS CALLS:
    cli.py → get_gaps(), list_concepts()
    llm.py → complete()

OUTPUT:
    questions.md — top N research questions, ranked by expected WikiScore impact
    questions_history.md — all past questions for deduplication

BUILD NOTES FOR CLAUDE CODE:
    - Read gap_report.md from score.py
    - Read index.md concept graph for current knowledge state
    - LLM generates questions from gaps + current knowledge
    - Deduplicate against questions_history.md
    - Write top 5 to questions.md with brief justification for each
    - Append to questions_history.md
    - questions.md is read by curate.py on next run as search queries
    - Log to logs/question.log
═══════════════════════════════════════════════════════════════════════════════
"""

from pathlib import Path

WIKILOOP_ROOT = Path(__file__).parent.parent
QUESTIONS_PATH = WIKILOOP_ROOT / "questions.md"
HISTORY_PATH = WIKILOOP_ROOT / "questions_history.md"

def generate_questions(top_n: int = 5) -> list[str]:
    """
    Read wiki state. Generate top N research questions wiki cannot answer.
    Write to questions.md. Append to questions_history.md.
    """
    raise NotImplementedError("Claude Code builds this")

def deduplicate(questions: list[str]) -> list[str]:
    """Remove questions already in questions_history.md."""
    raise NotImplementedError("Claude Code builds this")

def write_questions(questions: list[str]) -> None:
    """Write questions.md with ranked questions + justifications."""
    raise NotImplementedError("Claude Code builds this")
