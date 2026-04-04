# WikiLoop — Claude Code Instructions

## What this project is
WikiLoop is an autonomous knowledge base that runs the Karpathy autoresearch
loop applied to knowledge instead of ML training code.
Raw material goes in. A structured wiki comes out. The LLM writes everything.
Every loop the wiki improves. Every query compounds.

## The one design principle
Human reads. LLM writes. Never mix the surfaces.
raw/  → human drops source material. LLM reads, never writes.
wiki/ → LLM writes and maintains. Human reads, never writes directly.

## Build order — follow this exactly
Build ONE module per session. Verify it works before moving to the next.

1. llm.py       — LLM interface (Anthropic SDK, retry, logging)
2. ingest.py    — file/URL to markdown converter with frontmatter
3. compile.py   — LLM writes wiki article from raw source
4. index.py     — dedicated LLM call to maintain backlink graph
5. score.py     — locked independent judge (three sub-scorers)
6. loop.py      — autoresearch orchestrator (commit or reset)
7. cli.py       — shared tool layer (search, fetch, graph, status)
8. heal.py      — cross-reference healer (wiki × raw/)
9. forget.py    — pruning engine with nuclear recompilation
10. curate.py   — quality gate before raw/
11. output.py   — output renderer with wiki filing
12. question.py — research question generator

## Critical rules — never violate
- score.py NEVER imports compile.py (Goodhart's Law)
- heal.py MUST read raw/ source — always, no exceptions
- compile.py NEVER writes to raw/
- index.py runs AFTER compile.py — never inside it
- output.py files to wiki/pending_review/ first, promoted to wiki/syntheses/ after 24h
- curate.py runs BEFORE ingest.py

## Every module has this structure
Each src/*.py file has a full docstring explaining:
- PURPOSE: what it does
- WHY IT EXISTS: the reason it was added
- WHAT CALLS THIS: its callers
- WHAT THIS CALLS: its dependencies
- BUILD NOTES FOR CLAUDE CODE: exactly how to implement

Read the docstring FULLY before writing any code.
Implement EXACTLY what the docstring says.
Do not add features not in the docstring.
Do not remove features in the docstring.

## After building each module
1. Run the test: python src/tests/test_{module}.py
2. If tests pass: git add src/{module}.py && git commit -m "build: {module}.py complete"
3. Tell the human: "Module complete. Tests passing. Ready for next module."
4. Do NOT start the next module until human confirms.

## Testing approach
Each module has a corresponding test file in src/tests/.
Tests use real files — no mocks for file operations.
Tests use real LLM calls for LLM-dependent functions.
Each test file tests the module in isolation.

## File locations
WIKILOOP_ROOT = /root/wikiloop
raw/           = source material (LLM reads, never writes)
wiki/          = compiled knowledge (LLM writes, human reads)
src/           = all Python modules
src/prompts/   = LLM prompt files (AGENT.md, index_agent.md)
src/tests/     = one test file per module
logs/          = one log file per module
index.md       = backlink graph (maintained by index.py)
score.json     = latest WikiScore (written by score.py)
results.tsv    = loop run history (UNTRACKED — autoresearch pattern)
wiki.config.json = domain config (CCAF prep)
.env           = API keys (GITIGNORED — never commit)

## Environment
Python 3.11+ on Ubuntu VPS
ANTHROPIC_API_KEY in .env
All deps installed: anthropic, python-frontmatter, watchdog, schedule, rich, gitpython

## What NOT to do
Do not use RAG, vector databases, or embeddings in v0
Do not use databases — flat files only
Do not add dependencies not in requirements.txt
Do not modify wiki.config.json during builds
Do not commit .env or results.tsv
