# WikiLoop Memory

## CURRENT_STATE
- WikiScore: 0.8406 (coverage=1.00, consistency=0.93, gap=0.46)
- Articles: 30 (wiki/)
- Raw docs: 31 (raw/)
- Last loop: 2026-04-04 16:43 UTC — 3 compiled, 0 errored, 0 discarded, 0.7988 → 0.8406
- Cron: installed (loop daily 2am, heal Sun 3am, forget Sun 4am)
- Known gaps: What are the five domains of t (0.0), What is MCP and how does it di (0.2), How does prompt caching reduce (0.3)

## ARCHITECTURE_DECISIONS
- score.py never imports compile.py — Goodhart's Law
- heal.py reads raw/ always — prevents hallucination compounding
- index.py separate from compile.py — token budget separation
- DuckDuckGo not Exa — zero external service dependencies
- Flat files not database — files are the database, agent is query engine
- MIT license — community moat beats product moat
- dry_run: false — flipped 2026-04-04, loop commits are real now

## NEXT_ACTIONS
1. Fill gap: What are the five domains of the CCAF exam? (score 0.0)
2. Fill gap: What is MCP and how does it differ from regular tool use? (score 0.2)
3. Fill gap: How does prompt caching reduce costs in production systems? (score 0.3)
4. Monitor WikiScore overnight after cron runs

This file is read by Claude Code at start of every session.
Update CURRENT_STATE after every loop run.
