# WikiLoop Memory

## CURRENT_STATE
- WikiScore: 0.7812 (coverage=1.00, consistency=0.79, gap=0.43)
- Articles: 10 (wiki/concepts/)
- Raw docs: 10 (raw/)
- Last loop: 2026-04-04 cleanup + re-score, deleted 5 garbage raw/wiki files, 0.7188 → 0.7812
- Known gaps: hooks (0.10), subagents (0.20), MCP (0.30), context mgmt (0.30)

## ARCHITECTURE_DECISIONS
- score.py never imports compile.py — Goodhart's Law
- heal.py reads raw/ always — prevents hallucination compounding
- index.py separate from compile.py — token budget separation
- DuckDuckGo not Exa — zero external service dependencies
- Flat files not database — files are the database, agent is query engine
- MIT license — community moat beats product moat
- dry_run: false — flipped 2026-04-04, loop commits are real now

## NEXT_ACTIONS
1. Add real CCAF prep content to raw/ (at least 10 documents)
2. Run loop.py --once on real content
3. Set up cron via setup_cron.sh
4. Review gap_report.md after first real loop
5. Wire questions.md → curate.py → DuckDuckGo → real content

This file is read by Claude Code at start of every session.
Update CURRENT_STATE after every loop run.
