# WikiLoop — Claude Code Instructions

Autonomous knowledge base: Karpathy autoresearch loop applied to knowledge.
Raw material goes in. A structured wiki comes out. The LLM writes everything.
Every loop that improves the WikiScore gets committed. Every loop that does not gets thrown away.

## The one design principle
Human reads. LLM writes. Never mix the surfaces.
- raw/  → human drops source material. LLM reads, never writes.
- wiki/ → LLM writes and maintains. Human reads, never writes directly.

## What not to touch — ever
- score.py NEVER imports compile.py (Goodhart's Law)
- compile.py NEVER writes to raw/
- heal.py MUST read raw/ source — prevents hallucination compounding
- index.py runs AFTER compile.py — never inside it
- curate.py runs BEFORE ingest.py

## Module build order
1. llm.py  2. ingest.py  3. compile.py  4. index.py  5. score.py  6. loop.py
7. cli.py  8. heal.py  9. forget.py  10. curate.py  11. output.py  12. question.py

## Module docs (read before editing)
For module-specific contracts, rules, and output formats:
Read `src/docs/{module}.md` before editing that module.
Available: compile.md, score.md, loop.md, curate.md

## Key paths
WIKILOOP_ROOT=/root/wikiloop | raw/ | wiki/ | src/ | src/prompts/ | src/tests/
index.md | score.json | gap_report.md | results.tsv (UNTRACKED)
wiki.config.json (domain config) | .env (GITIGNORED) | MEMORY.md (auto-updated)

## Environment
Python 3.11+ | ANTHROPIC_API_KEY in .env | dry_run: false in wiki.config.json

## What NOT to do
No RAG/vector DBs/embeddings. No databases — flat files only.
No deps not in requirements.txt. No modifying wiki.config.json during builds.
