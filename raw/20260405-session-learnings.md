---
source: session-notes
compiled: true
date: 2026-04-05
compiled_at: 2026-04-05T11:06:58.669658+00:00
---
# WikiLoop Session Learnings — April 5 2026

## Search Architecture
BM25 beats raw TF for document search. rank-bm25 library.
Filename naming is first-class — renamed claude-code-skills.md 
to slash-commands-claude-code.md. Structural boost only works 
when filename matches content.

## Loop Safety
Collision detection: compiled_this_session prevents overwriting 
good articles in same loop run.
Gap saturation: skip curate for gaps already scoring >= 0.7.
Both bugs caused regression before fix.

## Source Quality = Article Quality
Hooks article (10/10) — from 14480-word official doc.
Subagents article (6/10) — from summary article.
Rule: always ingest from docs.anthropic.com directly.

## SAG vs RAG
WikiLoop is SAG — Synthesis-Augmented Generation.
Synthesizes new structured knowledge. RAG retrieves existing chunks.

## The Real Test
CLI returning correct articles is more important than WikiScore.
WikiScore 0.9+ with wrong CLI results = lying scorer.
WikiScore 0.93 with correct CLI results = working product.
