# WikiLoop Memory

## CURRENT_STATE
- WikiScore: 0.4698 (coverage=0.75, consistency=0.80, gap=0.67)
- Articles: 184 (wiki/)
- Raw docs: 226 (raw/)
- Last loop: 2026-04-11 02:06 UTC — 3 compiled, 7 errored, 0 discarded, 0.4301 → 0.4698
- Cron: installed (loop daily 2am, heal Sun 3am, forget Sun 4am)
- Known gaps: Generated: 2026-04-10T10:05:21 (0.0), *This addresses the 0.15 score (0.15), How do MCP servers implement a (0.65)

## ARCHITECTURE_DECISIONS
- score.py never imports compile.py — Goodhart's Law
- heal.py reads raw/ always — prevents hallucination compounding
- index.py separate from compile.py — token budget separation
- DuckDuckGo not Exa — zero external service dependencies
- Flat files not database — files are the database, agent is query engine
- MIT license — community moat beats product moat
- dry_run: false — flipped 2026-04-04, loop commits are real now

## NEXT_ACTIONS
1. Fill gap: Generated: 2026-04-10T10:05:21.475953+00:00 (score 0.0)
2. Fill gap: *This addresses the 0.15 scored query connecting isolated MCP concepts (runtime-capability-discovery, tool-discovery, n-m-integration-problem) to broader tool-design and agentic-workflow patterns that are currently underspecified.* (score 0.15)
3. Fill gap: How do MCP servers implement authentication and authorization patterns for multi-agent systems in production environments, and what are the security considerations for token delegation and credential translation? (score 0.65)
4. Monitor WikiScore overnight after cron runs

This file is read by Claude Code at start of every session.
Update CURRENT_STATE after every loop run.
