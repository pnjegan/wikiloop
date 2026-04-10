# WikiLoop Memory

## CURRENT_STATE
- WikiScore: 0.4396 (coverage=0.73, consistency=0.80, gap=0.59)
- Articles: 181 (wiki/)
- Raw docs: 226 (raw/)
- Last loop: 2026-04-10 12:56 UTC — 1 compiled, 4 errored, 0 discarded, 0.4372 → 0.4396
- Cron: installed (loop daily 2am, heal Sun 3am, forget Sun 4am)
- Known gaps: Generated: 2026-04-10T10:05:21 (0.0), *This directly addresses the 0 (0.25), *This addresses the 0.15 score (0.35)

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
2. Fill gap: *This directly addresses the 0.30 and 0.50 scored queries about multi-agent MCP security, connecting isolated concepts (authentication, security-protocols, mcp-security-considerations, token-delegation, credential-translation) with the growing multi-agent orchestration patterns that currently lack security integration.* (score 0.25)
3. Fill gap: *This addresses the 0.15 scored query connecting isolated MCP concepts (runtime-capability-discovery, tool-discovery, n-m-integration-problem) to broader tool-design and agentic-workflow patterns that are currently underspecified.* (score 0.35)
4. Monitor WikiScore overnight after cron runs

This file is read by Claude Code at start of every session.
Update CURRENT_STATE after every loop run.
