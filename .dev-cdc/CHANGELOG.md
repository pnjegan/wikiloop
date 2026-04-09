# CHANGELOG - wikiloop
Started: 2026-04-04

## 2026-04-04 04:57 - auto-stamp
File: /root/wikiloop/src/prompts/AGENT.md
---
## 2026-04-04 04:57 - auto-stamp
File: /root/wikiloop/index.md
---
## 2026-04-04 04:58 - auto-stamp
File: /root/wikiloop/src/tests/test_compile.py
---
## 2026-04-04 05:01 - auto-stamp
File: /root/wikiloop/src/tests/test_index.py
---
## 2026-04-04 05:13 - auto-stamp
File: /root/wikiloop/src/tests/test_score.py
---
## 2026-04-04 08:28 - auto-stamp
File: /root/wikiloop/raw/agentic-loop.md
---
## 2026-04-04 08:29 - auto-stamp
File: /root/wikiloop/src/tests/test_loop.py
---
## 2026-04-04 09:50 - auto-stamp
File: /root/wikiloop/src/tests/test_cli.py
---
## 2026-04-04 09:53 - auto-stamp
File: /root/wikiloop/src/tests/test_heal.py
---
## 2026-04-04 09:59 - auto-stamp
File: /root/wikiloop/src/tests/test_forget.py
---
## 2026-04-04 10:04 - auto-stamp
File: /root/wikiloop/src/tests/test_curate.py
---
## 2026-04-04 10:09 - auto-stamp
File: /root/wikiloop/src/tests/test_output.py
---
## 2026-04-04 10:43 - auto-stamp
File: /root/wikiloop/src/question.py
---
## 2026-04-04 10:44 - auto-stamp
File: /root/wikiloop/src/tests/test_question.py
---
## 2026-04-04 10:59 - auto-stamp
File: /root/wikiloop/.gitignore
---
## 2026-04-04 10:59 - auto-stamp
File: /root/wikiloop/MEMORY.md
---
## 2026-04-04 10:59 - auto-stamp
File: /root/wikiloop/setup_cron.sh
---
## 2026-04-04 10:59 - auto-stamp
File: /root/wikiloop/README.md
---
## 2026-04-04 11:02 - auto-stamp
File: /root/wikiloop/raw/ccaf-domain1-agentic-loop.md
---
## 2026-04-04 11:02 - auto-stamp
File: /root/wikiloop/raw/ccaf-domain2-tool-design.md
---
## 2026-04-04 11:02 - auto-stamp
File: /root/wikiloop/raw/ccaf-domain5-context-management.md
---

## [2026-04-04] Session 1

### Fixed
- `.gitignore` inline comments broke ignore patterns for `results.tsv` and `.env` -> comments moved to separate lines, all patterns now match
  Why: `results.tsv` and `.env` were being tracked despite appearing in `.gitignore`
  Files: `.gitignore`

### Added
- **question.py** (Module 12/12) — research question generator closing the outer loop
  Why: Generates top 5 questions from gap_report.md + index.md, feeds curate.py's next search cycle
  Files: `src/question.py`, `src/tests/test_question.py`
- **MEMORY.md** — Claude Code session state (WikiScore, architecture decisions, next actions)
  Files: `MEMORY.md`
- **Score caching** — MD5 hash of wiki content + 24h TTL skips redundant LLM gap scoring
  Files: `src/score.py` (added `score_cache.json`, in `.gitignore`)
- **Pending review staging** — output.py files to `wiki/pending_review/`, loop.py auto-promotes after 24h
  Why: Prevents bad Q&A answers from compounding immediately
  Files: `src/output.py`, `src/loop.py`
- **Question resolution tracking** — `resolved:true/false`, `runs:N`, `[ESCALATED]` after 3+ unresolved runs
  Files: `src/question.py`
- **setup_cron.sh** — installs loop (daily 2am), heal (weekly Sun 3am), forget (weekly Sun 4am)
  Files: `setup_cron.sh`
- **README.md** — project overview, quick start, design principles
  Files: `README.md`
- **3 CCAF seed documents** — Domain 1 (agentic loop), Domain 2 (tool design), Domain 5 (context management)
  Why: WikiScore 0.5875 -> 0.7188 after compiling all three
  Files: `raw/ccaf-domain1-agentic-loop.md`, `raw/ccaf-domain2-tool-design.md`, `raw/ccaf-domain5-context-management.md`

### Removed
- Root `AGENT.md` (stale duplicate) — compile.py reads `src/prompts/AGENT.md`
  Why: Root copy was outdated v1 with different schema; never referenced by any module
  Files: `AGENT.md`

### Architecture Decisions
- **Pending review pattern**: output.py no longer indexes/scores immediately. 24h cooling period in `wiki/pending_review/` before promotion to `wiki/syntheses/`.
  Why: Prevents low-quality Q&A answers from compounding into the score before review
  Impact: CLAUDE.md rule updated; loop.py checks pending on every run
- **Score caching by content hash**: Gap scorer caches per-query results keyed by wiki content MD5. Cache invalidates on any wiki article change.
  Why: Reduces 8 LLM calls per loop to only changed-content queries
  Impact: `score_cache.json` created at root (gitignored)

### Known Issues / Not Done
- `dry_run: true` still set in `wiki.config.json` — no real git commits from loop yet
  Why deferred: Intentional safety default; human flips when ready
- 3 unstaged files after loop run (`gap_report.md`, `index.md`, `score.json` updated by dry_run scoring)
  Why deferred: Expected behavior — dry_run doesn't commit
- Remaining weak gaps: MCP (0.20), prompt caching (0.20), hooks (0.10), subagents (0.10) — need more seed docs
  Why deferred: Next session work per MEMORY.md NEXT_ACTIONS

## [2026-04-04] Session 2

### Fixed
- `.gitignore` patterns for `results.tsv` and `.env` were silently broken (inline comments not supported by git) -> already fixed in Session 1 but deletions of garbage files happened this session
  Files: `.gitignore` (committed Session 1)

### Added
- 6 good raw docs + 6 wiki articles tracked in git (previously untracked from curate/compile runs)
  Why: These were compiled content that existed on disk but were never committed
  Files: `raw/{llm-gateway,prompt-caching,sdk-mcp,sub-agents,tool-use,writing-tools-for-agents}.md`, `wiki/concepts/{claude-code-subagents,llm-gateway,prompt-caching,sdk-mcp-integration,tool-use,writing-tools-for-agents}.md`
- First real compile commit: `wiki/concepts/claude-hooks.md` (+0.036 WikiScore)
  Why: `dry_run: false` enabled real loop — hooks article compiled from `raw/hooks.md`
  Files: `raw/hooks.md`, `wiki/concepts/claude-hooks.md`

### Removed
- 5 garbage raw files (404 pages, <100 words): `agents.md`, `introduction.md`, `mcp.md`, `overview.md`, `readme.md`
  Why: Contained no usable content (HTTP 404 scrapes, thin stubs)
  Files: `raw/{agents,introduction,mcp,overview,readme}.md`
- 5 wiki articles compiled from garbage sources: `anthropic-docs-404.md`, `model-context-protocol-definition.md`, `model-context-protocol.md`, `prompt-engineering-overview.md`, `mcp-repository.md`
  Why: Derived from garbage — removing them raised consistency from 0.64 to 0.79
  Files: `wiki/concepts/{anthropic-docs-404,model-context-protocol-definition,model-context-protocol,prompt-engineering-overview,mcp-repository}.md`

### Architecture Decisions
- **dry_run flipped to false**: Loop now creates real git commits on successful compiles
  Why: System is stable enough for autonomous operation
  Impact: Every loop.py run that improves WikiScore produces a real commit
- **Garbage-in-garbage-out confirmed**: Removing 5 bad raw files raised WikiScore by +0.0624 without adding any new content
  Why: Validates the design — quality of raw/ directly determines wiki quality
  Impact: Reinforces curate.py as critical gate

### Known Issues / Not Done
- Loop found 0 uncompiled docs on first run (all had `compiled: true` already) — no compile commits from this session's explicit loop run
  Why: The compile commit `9e2926a` came from a separate loop run between session actions
- Remaining weak gaps: hooks (0.10), subagents (0.20), MCP (0.30), context management (0.30)
  Why deferred: Need more seed content in raw/
- WikiScore: **0.7812** (coverage=1.00, consistency=0.79, gap=0.43)
## 2026-04-04 16:14 - auto-stamp
File: /root/wikiloop/CLAUDE.md
---
## 2026-04-09 06:28 - auto-stamp
File: /root/projects/brainworks/bookmarkbrain-mobile/lib/spaced-repetition.ts
---
## 2026-04-09 06:29 - auto-stamp
File: /root/projects/brainworks/bookmarkbrain-mobile/app/api/bookmarks/review/route.ts
---
## 2026-04-09 06:49 - auto-stamp
File: /root/projects/brainworks/bookmarkbrain-mobile/app/api/stats/route.ts
---
## 2026-04-09 06:49 - auto-stamp
File: /root/projects/brainworks/bookmarkbrain-mobile/app/review/page.tsx
---
## 2026-04-09 06:58 - auto-stamp
File: /root/projects/brainworks/bookmarkbrain-mobile/app/stats/page.tsx
---
