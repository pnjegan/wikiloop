# WikiLoop Memory

## CURRENT_STATE
- WikiScore: 0.9155 (coverage=0.96, consistency=0.95, gap=0.79)
- Articles: 63 (wiki/)
- Raw docs: 57 (raw/)
- Last score: 2026-04-05 ~10:45 UTC — after restore + search fix
- Cron: installed (loop daily 2am, heal Sun 3am, forget Sun 4am)
- Known gaps: What is Constitutional AI and  (0.1)

## ARCHITECTURE_DECISIONS
- score.py never imports compile.py — Goodhart's Law
- heal.py reads raw/ always — prevents hallucination compounding
- index.py separate from compile.py — token budget separation
- DuckDuckGo not Exa — zero external service dependencies
- Flat files not database — files are the database, agent is query engine
- MIT license — community moat beats product moat
- dry_run: false — flipped 2026-04-04, loop commits are real now

## NEXT_ACTIONS
1. Fill gap: What is Constitutional AI and how does it shape Claude values? (score 0.1)
2. Get coverage to 1.0 — 2 uncompiled raw files remain
3. Monitor WikiScore overnight after cron runs

This file is read by Claude Code at start of every session.
Update CURRENT_STATE after every loop run.
