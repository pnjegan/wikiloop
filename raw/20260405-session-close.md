---
source: session-notes
compiled: true
date: 2026-04-05
compiled_at: 2026-04-08T02:00:47.812126+00:00
---
# WikiLoop Session — April 5 2026 — Full Day Summary

## What Was Built Today
- BM25 search replacing broken TF — correct articles every time
- score_fast() — 90% cost reduction in scoring calls  
- crawl_anthropic.py — systematic llms.txt crawler
- 94 official Anthropic docs ingested
- Domain routing in curate.py
- Collision detection in loop.py
- Gap saturation check in curate.py
- bug_hunter.py — weekly self-monitoring

## Bugs Fixed
20 bugs audited. 16 fixed. 4 deferred.
Critical fixes: loop crash recovery, heal/forget __main__,
slugify collisions, cron race condition.
Cost fix: score_fast() cuts per-loop LLM calls from 240 to 24.

## Key Architecture Decisions
BM25 + structural boost beats TF for document search.
score_fast() uses cached gap scores for keep/discard decisions.
Only run full LLM score twice per loop: baseline + final.
Per-query cache hash replaces global wiki hash.
SAFE_STAGE_PATHS includes src/ — code changes survive loop merge.

## Sunday Autonomous Schedule
2am loop, 3am heal, 4am loop2, 5am forget, 6am audit.
Full autonomous maintenance cycle. No human intervention.

## Numbers
WikiScore morning: 0.8941
WikiScore now: 0.7396 (temporary — 77 docs uncompiled)
Gap score: 0.8875 (highest ever)
Raw docs: 144
Wiki articles: 78
Backlog: 77 docs — clears in 4 nights at 20/night

## Cost Reality
Spent $13.56 today. Root cause: score() ran 242 times per loop.
Fix: score_fast() reduces to 24 LLM calls per loop.
Expected going forward: ~$1.10 per loop run (was ~$2.00+)
