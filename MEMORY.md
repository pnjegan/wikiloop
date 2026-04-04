# WikiLoop Memory

## CURRENT_STATE
- WikiScore: 0.6751 (coverage=0.65, consistency=0.79, gap=0.42)
- Articles: 17 (wiki/concepts/ + papers/ + syntheses/)
- Raw docs: 23 (7 uncompiled — OpenRouter credits ran out mid-loop)
- Last loop: 2026-04-04 real commits, 4 compiled, 7 errored (402 credits), 0.5899 → 0.6751
- Cron: installed (loop daily 2am, heal Sun 3am, forget Sun 4am)
- Known gaps: subagents (0.10), context mgmt (0.20), MCP (0.30), agentic loop (0.30)

## ARCHITECTURE_DECISIONS
- score.py never imports compile.py — Goodhart's Law
- heal.py reads raw/ always — prevents hallucination compounding
- index.py separate from compile.py — token budget separation
- DuckDuckGo not Exa — zero external service dependencies
- Flat files not database — files are the database, agent is query engine
- MIT license — community moat beats product moat
- dry_run: false — flipped 2026-04-04, loop commits are real now

## NEXT_ACTIONS
1. Add OpenRouter credits — 7 uncompiled raw docs waiting
2. Create GitHub repo and push
3. Publish LinkedIn post
4. Monitor WikiScore overnight after cron runs
5. Review gap_report.md after uncompiled docs finish

This file is read by Claude Code at start of every session.
Update CURRENT_STATE after every loop run.
