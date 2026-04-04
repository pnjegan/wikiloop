# score.py — Contract

The locked independent judge. Produces WikiScore from three sub-scorers.

## THE RULE: score.py NEVER imports compile.py
This is the Goodhart's Law firewall. The same LLM cannot write the wiki and judge it.

## Three sub-scorers
- **coverage** (40%): % of raw/ docs compiled. Pure file counting, zero LLM.
- **consistency** (35%): concepts named consistently vs canonical list. Zero LLM.
- **gap** (25%): can wiki answer test queries? LLM used HERE ONLY via rate_confidence().

## Score caching
- `score_cache.json` caches gap results keyed by wiki content MD5 hash.
- 24-hour TTL. Any wiki article change invalidates entire cache.
- Avoids 8 redundant LLM calls when wiki hasn't changed.

## Output
- `score.json` — WikiScore with details
- `gap_report.md` — unanswered queries with confidence scores

## Imports allowed
json, re, hashlib, logging, pathlib, dataclasses, datetime, llm
NOTHING ELSE. Especially not compile.py or index.py.
