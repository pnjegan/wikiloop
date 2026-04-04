# WikiLoop Memory

## CURRENT_STATE
- WikiScore: 0.8050 (coverage=0.90, consistency=0.93, gap=0.47)
- Articles: 29 (wiki/)
- Raw docs: 31 (raw/)
- Last loop: 2026-04-04 16:13 UTC — 6 compiled, 0 errored, 3 discarded, 0.7245 → 0.8050
- Cron: installed (loop daily 2am, heal Sun 3am, forget Sun 4am)
- Known gaps: What are the five domains of t (0.1), What is the difference between (0.2), What is context management and (0.2)

## ARCHITECTURE_DECISIONS
- score.py never imports compile.py — Goodhart's Law
- heal.py reads raw/ always — prevents hallucination compounding
- index.py separate from compile.py — token budget separation
- DuckDuckGo not Exa — zero external service dependencies
- Flat files not database — files are the database, agent is query engine
- MIT license — community moat beats product moat
- dry_run: false — flipped 2026-04-04, loop commits are real now

## NEXT_ACTIONS
1. Fill gap: What are the five domains of the CCAF exam? (score 0.1)
2. Fill gap: What is the difference between subagents and orchestrators? (score 0.2)
3. Fill gap: What is context management and why does it matter at scale? (score 0.2)
4. Monitor WikiScore overnight after cron runs

This file is read by Claude Code at start of every session.
Update CURRENT_STATE after every loop run.
