# WikiLoop Memory

## CURRENT_STATE
- WikiScore: 0.8644 (coverage=0.96, consistency=0.95, gap=0.59)
- Articles: 63 (wiki/)
- Raw docs: 57 (raw/)
- Last loop: 2026-04-05 10:27 UTC — 2 compiled, 0 errored, 2 discarded, 0.8608 → 0.8644
- Cron: installed (loop daily 2am, heal Sun 3am, forget Sun 4am)
- Known gaps: What is Constitutional AI and  (0.0), What are slash commands in Cla (0.0), How do hooks work in Claude Co (0.2)

## ARCHITECTURE_DECISIONS
- score.py never imports compile.py — Goodhart's Law
- heal.py reads raw/ always — prevents hallucination compounding
- index.py separate from compile.py — token budget separation
- DuckDuckGo not Exa — zero external service dependencies
- Flat files not database — files are the database, agent is query engine
- MIT license — community moat beats product moat
- dry_run: false — flipped 2026-04-04, loop commits are real now

## NEXT_ACTIONS
1. Fill gap: What is Constitutional AI and how does it shape Claude values? (score 0.0)
2. Fill gap: What are slash commands in Claude Code and how do you create them? (score 0.0)
3. Fill gap: How do hooks work in Claude Code? (score 0.2)
4. Monitor WikiScore overnight after cron runs

This file is read by Claude Code at start of every session.
Update CURRENT_STATE after every loop run.
