# WikiLoop Memory

## CURRENT_STATE
- WikiScore: 0.7396 (coverage=0.47, consistency=0.95, gap=0.89)
- Articles: 78 (wiki/)
- Raw docs: 144 (raw/)
- Last loop: 2026-04-05 11:18 UTC — 11 compiled, 5 errored, 4 discarded, 0.6996 → 0.7396
- Cron: installed (loop daily 2am, heal Sun 3am, forget Sun 4am)
- Known gaps: none

## ARCHITECTURE_DECISIONS
- score.py never imports compile.py — Goodhart's Law
- heal.py reads raw/ always — prevents hallucination compounding
- index.py separate from compile.py — token budget separation
- DuckDuckGo not Exa — zero external service dependencies
- Flat files not database — files are the database, agent is query engine
- MIT license — community moat beats product moat
- dry_run: false — flipped 2026-04-04, loop commits are real now

## NEXT_ACTIONS
1. Monitor WikiScore overnight after cron runs

This file is read by Claude Code at start of every session.
Update CURRENT_STATE after every loop run.
