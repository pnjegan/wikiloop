# curate.py — Contract

Quality gate before raw/. Three-tier scoring system.

## Tier 1 — Fast pre-filter (no LLM)
- Word count < 200 → reject
- 404 error page → reject
- Saves LLM cost on obvious rejects

## Tier 2 — LLM judgment (one call per document)
Single prompt: rates relevance, novelty, quality on 0-10 scale.
Domain context: CCAF exam preparation + canonical concepts from config.
Wiki context: current index.md article list for novelty comparison.
Returns JSON with scores + one-sentence reasons + accept/reject/borderline.

## Tier 3 — Heuristic fallback
If LLM call fails, falls back to keyword-based scoring (original v0 logic).

## Threshold
Weighted total >= 0.65 → accept → call ingest.py → enters raw/.
Below → log to curate_rejected.md with force_ingest: false flag.

## curate_from_questions()
Reads questions.md, searches DuckDuckGo for each QUESTION LINE ONLY
(not justification text — fixed C1 bug). Curates each result.

## Cost
~$0.01 per LLM-scored document. ~$0.12 per outer loop run (9 docs).
