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

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime, timezone

from llm import complete
from cli import get_gaps, list_concepts

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
QUESTIONS_PATH = WIKILOOP_ROOT / "questions.md"
HISTORY_PATH = WIKILOOP_ROOT / "questions_history.md"
GAP_REPORT_PATH = WIKILOOP_ROOT / "gap_report.md"
INDEX_PATH = WIKILOOP_ROOT / "index.md"

_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.question')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'question.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)


def _read_gap_report() -> str:
    """Read gap_report.md contents. Returns empty string if missing."""
    if GAP_REPORT_PATH.exists():
        return GAP_REPORT_PATH.read_text()
    return ''


def _read_index() -> str:
    """Read index.md contents. Returns empty string if missing."""
    if INDEX_PATH.exists():
        return INDEX_PATH.read_text()
    return ''


def _read_history() -> set[str]:
    """Read questions_history.md and return set of past questions (lowercased)."""
    if not HISTORY_PATH.exists():
        return set()
    lines = HISTORY_PATH.read_text().splitlines()
    questions = set()
    for line in lines:
        line = line.strip()
        if line.startswith('- '):
            q = _extract_question_from_history_line(line)
            if q:
                questions.add(q.lower())
    return questions


def _extract_question_from_history_line(line: str) -> str:
    """Extract question text from a history line like '- [2026-04-04] resolved:false runs:2 Question?'"""
    q = line[2:].strip()
    # Remove timestamp prefix
    if q.startswith('[') and ']' in q:
        q = q[q.index(']') + 1:].strip()
    # Remove resolved: and runs: metadata
    for tag in ['resolved:true', 'resolved:false']:
        q = q.replace(tag, '').strip()
    import re
    q = re.sub(r'runs:\d+', '', q).strip()
    # Remove [ESCALATED] prefix
    q = q.replace('[ESCALATED]', '').strip()
    return q


def _read_history_entries() -> list[dict]:
    """Read questions_history.md into structured entries with metadata."""
    if not HISTORY_PATH.exists():
        return []
    entries = []
    for line in HISTORY_PATH.read_text().splitlines():
        line = line.strip()
        if not line.startswith('- '):
            continue
        text = line[2:].strip()
        # Parse date
        date = ''
        if text.startswith('[') and ']' in text:
            date = text[1:text.index(']')]
            text = text[text.index(']') + 1:].strip()
        # Parse resolved
        resolved = 'resolved:true' in text
        text = text.replace('resolved:true', '').replace('resolved:false', '').strip()
        # Parse runs
        import re
        runs_match = re.search(r'runs:(\d+)', text)
        runs = int(runs_match.group(1)) if runs_match else 1
        text = re.sub(r'runs:\d+', '', text).strip()
        # Remove ESCALATED tag for clean question text
        escalated = '[ESCALATED]' in text
        text = text.replace('[ESCALATED]', '').strip()
        entries.append({
            'date': date, 'resolved': resolved, 'runs': runs,
            'question': text, 'escalated': escalated,
        })
    return entries


def deduplicate(questions: list[str]) -> list[str]:
    """Remove questions already in questions_history.md."""
    history = _read_history()
    deduped = []
    for q in questions:
        if q.strip().lower() not in history:
            deduped.append(q)
    _logger.info(f"Deduplicated: {len(questions)} → {len(deduped)} questions")
    return deduped


def _parse_llm_questions(response: str) -> list[dict]:
    """Parse LLM response into list of {question, justification} dicts."""
    results = []
    lines = response.strip().splitlines()
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Expected format: "1. Question text — Justification"
        # Or: "- Question text — Justification"
        # Strip leading number/bullet
        for prefix in ['1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.']:
            if line.startswith(prefix):
                line = line[len(prefix):].strip()
                break
        if line.startswith('- '):
            line = line[2:].strip()

        # Split on em-dash or double-dash for justification
        parts = None
        for sep in [' — ', ' -- ', ' - ']:
            if sep in line:
                parts = line.split(sep, 1)
                break

        if parts and len(parts) == 2:
            results.append({'question': parts[0].strip(), 'justification': parts[1].strip()})
        elif line.endswith('?'):
            results.append({'question': line, 'justification': 'Addresses knowledge gap'})

    return results


def write_questions(questions: list[dict]) -> None:
    """Write questions.md with ranked questions + justifications.
    Includes [ESCALATED] prefix for questions unresolved 3+ runs."""
    now = datetime.now(timezone.utc).isoformat()
    # Check for escalated questions from history
    history_entries = _read_history_entries()
    escalated_qs = {e['question'].lower() for e in history_entries
                    if not e['resolved'] and e['runs'] >= 3}

    lines = [f"# Research Questions", f"Generated: {now}", ""]
    for i, q in enumerate(questions, 1):
        prefix = '[ESCALATED] ' if q['question'].lower() in escalated_qs else ''
        lines.append(f"{i}. {prefix}{q['question']}")
        lines.append(f"   *{q['justification']}*")
        lines.append("")
    QUESTIONS_PATH.write_text('\n'.join(lines) + '\n')
    _logger.info(f"Wrote {len(questions)} questions to {QUESTIONS_PATH}")


def _check_resolved(entries: list[dict]) -> list[dict]:
    """Check unresolved questions against wiki articles using LLM judgment.
    Asks the LLM whether the wiki can now answer each question with confidence >= 0.7.
    Falls back to keyword matching if LLM call fails."""
    import json as _json

    # Collect unresolved questions
    unresolved = [e for e in entries if not e['resolved']]
    if not unresolved:
        return entries

    # Build wiki article summaries for context
    wiki_dir = WIKILOOP_ROOT / 'wiki'
    article_summaries = []
    for md_file in sorted(wiki_dir.rglob('*.md')):
        text = md_file.read_text(encoding='utf-8')
        # Take title + first 200 chars
        title = ''
        for line in text.split('\n'):
            if line.startswith('# '):
                title = line[2:].strip()
                break
        snippet = text[:300].replace('\n', ' ')
        article_summaries.append(f"- {md_file.relative_to(WIKILOOP_ROOT)}: {title or 'Untitled'} — {snippet[:150]}")

    if not article_summaries:
        return entries

    wiki_context = '\n'.join(article_summaries[:25])
    questions_block = '\n'.join(
        f'{i+1}. {e["question"]}' for i, e in enumerate(unresolved)
    )

    prompt = f"""You are evaluating whether a knowledge base can answer research questions.

## Wiki articles available
{wiki_context}

## Questions to evaluate
{questions_block}

For each question, determine if the wiki articles above can answer it with confidence >= 0.7.
Return ONLY valid JSON — an array with one object per question:
[{{"question_number": 1, "resolved": true, "reason": "one sentence"}}]

Be strict: a question is only resolved if the wiki has substantive, specific content that directly answers it. Mentioning a topic in passing does not count."""

    try:
        response = complete(prompt, system="You are a strict knowledge base evaluator. Return only JSON.")
        text = response.strip()
        if text.startswith('```'):
            lines = text.split('\n')
            text = '\n'.join(lines[1:-1])
        results = _json.loads(text)

        # Apply results
        for r in results:
            idx = r.get('question_number', 0) - 1
            if 0 <= idx < len(unresolved):
                if r.get('resolved', False):
                    unresolved[idx]['resolved'] = True
                    reason = r.get('reason', '')
                    _logger.info(f"LLM resolved: {unresolved[idx]['question'][:60]}... — {reason}")
                else:
                    _logger.info(f"LLM unresolved: {unresolved[idx]['question'][:60]}... — {r.get('reason', '')}")
    except Exception as e:
        _logger.warning(f"LLM resolution check failed: {e} — skipping resolution updates")

    return entries


def _rewrite_history(entries: list[dict]) -> None:
    """Rewrite questions_history.md with updated metadata."""
    lines = ["# Questions History\n"]
    for e in entries:
        resolved_tag = 'resolved:true' if e['resolved'] else 'resolved:false'
        runs_tag = f"runs:{e['runs']}"
        escalated = '[ESCALATED] ' if e.get('escalated') or (not e['resolved'] and e['runs'] >= 3) else ''
        lines.append(f"- [{e['date']}] {resolved_tag} {runs_tag} {escalated}{e['question']}")
    HISTORY_PATH.write_text('\n'.join(lines) + '\n')


def _append_history(questions: list[dict]) -> None:
    """Append questions to questions_history.md for deduplication."""
    now = datetime.now(timezone.utc).strftime('%Y-%m-%d')

    # Read existing entries, check resolution, increment runs
    entries = _read_history_entries()
    entries = _check_resolved(entries)

    # Increment run count for unresolved entries
    for e in entries:
        if not e['resolved']:
            e['runs'] += 1

    # Add new questions
    for q in questions:
        entries.append({
            'date': now, 'resolved': False, 'runs': 1,
            'question': q['question'], 'escalated': False,
        })

    _rewrite_history(entries)
    _logger.info(f"Updated history: {len(entries)} total entries, {len(questions)} new")


def generate_questions(top_n: int = 5) -> list[str]:
    """
    Read wiki state. Generate top N research questions wiki cannot answer.
    Write to questions.md. Append to questions_history.md.
    Returns list of question strings.
    """
    _logger.info(f"Generating top {top_n} research questions")

    # Read inputs
    gap_report = _read_gap_report()
    index_content = _read_index()
    gaps = get_gaps()
    concepts = list_concepts()

    _logger.info(f"Inputs: {len(gaps)} gaps, {len(concepts)} concepts, "
                 f"gap_report={len(gap_report)} chars, index={len(index_content)} chars")

    # Build LLM prompt
    system = (
        "You are a research strategist for a knowledge base. "
        "Your job is to identify the most impactful research questions "
        "that would improve the wiki's coverage and depth."
    )

    prompt = f"""Analyze the current state of this knowledge base and generate exactly {top_n} research questions.

## Current Gap Report (from scoring)
{gap_report if gap_report else 'No gap report available.'}

## Current Knowledge Graph
{index_content if index_content else 'No index available.'}

## Known Concept Gaps
{chr(10).join(f'- {g}' for g in gaps) if gaps else 'No gaps identified.'}

## Existing Concepts
{chr(10).join(f'- {c}' for c in concepts) if concepts else 'No concepts yet.'}

Generate exactly {top_n} research questions that:
1. Target the weakest areas (lowest scores in gap report)
2. Would connect isolated concepts in the knowledge graph
3. Would fill the most impactful concept gaps
4. Are specific enough to search for and find answers
5. Would most improve the overall WikiScore

Format each as:
NUMBER. Question text — Brief justification for why this question matters

Return ONLY the numbered list, nothing else."""

    # Call LLM
    response = complete(prompt, system=system)
    _logger.info(f"LLM response: {len(response)} chars")

    # Parse response
    parsed = _parse_llm_questions(response)
    _logger.info(f"Parsed {len(parsed)} questions from LLM")

    # Extract just question strings for deduplication
    question_texts = [q['question'] for q in parsed]
    unique_texts = deduplicate(question_texts)

    # Filter parsed list to only unique questions
    unique_parsed = [q for q in parsed if q['question'] in unique_texts]

    # Trim to top_n
    unique_parsed = unique_parsed[:top_n]

    if not unique_parsed:
        _logger.warning("No new questions generated after deduplication")
        return []

    # Write outputs
    write_questions(unique_parsed)
    _append_history(unique_parsed)

    result = [q['question'] for q in unique_parsed]
    _logger.info(f"Generated {len(result)} questions: {result}")
    return result


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    qs = generate_questions()
    print(f"\n{'='*60}")
    print(f"Generated {len(qs)} research questions:")
    for q in qs:
        print(f"  → {q}")
    print(f"\nWritten to: {QUESTIONS_PATH}")
    print(f"History at: {HISTORY_PATH}")
