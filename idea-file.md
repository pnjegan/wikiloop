# WikiLoop — Idea File

Paste this into Claude Code. You'll have a working personal knowledge system in an afternoon.

## What This Is

A self-improving knowledge base that works for any domain. Point it at documentation (Databricks, Snowflake, AWS, whatever), and it compiles everything into a structured wiki. A scorer measures if the wiki is getting better. Articles that improve the score are git committed. Articles that don't are reset. The wiki only ever moves forward.

The key insight: the same LLM that writes the wiki cannot judge it. The scorer is completely independent. This is Karpathy's autoresearch loop applied to knowledge instead of ML training code.

## The Three Parts

1. **WikiLoop** — the engine. `compile.py` turns raw docs into wiki articles. `score.py` measures quality. `loop.py` orchestrates: compile, score, commit-or-reset. Runs nightly via cron.

2. **BookmarkBrain** (optional) — capture layer. Chrome extension that intercepts Twitter/LinkedIn/web bookmarks and pushes them to WikiLoop via API.

3. **Knowl CLI** (optional) — terminal commands: `knowl status`, `knowl search`, `knowl ask`, `knowl brief`.

## Architecture

```
raw/ ──── compile.py ──── wiki/
            │                │
            │            index.py
            │                │
            └──── score.py ──┘
                     │
                  loop.py (commit if improved, reset if not)
```

## WikiScore — The Differentiator

```
WikiScore = Signal Coverage(0.35) + Trust Rate(0.35) + Answer Quality(0.30)
```

**Signal Coverage** — are high-value sources compiled? A Databricks doc weighs 3x a random tweet.
**Trust Rate** — have you read and validated compiled articles? Only you can mark `explored: true`.
**Answer Quality** — rate answers after asking questions. Your 1-5 ratings feed the score.

Trust Rate starts at 0. The wiki isn't useful until you've verified it. That's honest.

## Quick Start

```bash
git clone https://github.com/pnjegan/wikiloop
cd wikiloop && bash setup.sh
# Add GROQ_API_KEY to .env (free at console.groq.com)
python src/init.py                    # wizard: name + domain + provider
python src/loop.py --once             # compile first batch
python src/cli.py ask "your question" # ask + rate
```

## Add Any Domain

```bash
python src/cli.py domain add --url https://docs.snowflake.com/llms.txt
python src/crawl_sources.py snowflake
python src/loop.py --once
```

## BYOAI — Change One Line

`wiki.config.json`: `{ "llm": { "provider": "groq" } }`

Supported: Groq (free) · OpenRouter · AWS Bedrock · VertexAI · OpenAI.

## What To Build Next

Three open problems for contributors:

1. **The outer loop** — `question.py` generates gap questions, `curate.py` searches the web for answers, then `compile.py` processes them. This makes the wiki self-expanding.

2. **Retroactive triage** — existing bookmarks have no quality score. Run the LLM tagger on them to separate gold from noise before compilation.

3. **Weekly recommendation engine** — use WikiScore gaps + unread bookmarks to generate one specific learning recommendation every week.

## Credits

[@karpathy](https://x.com/karpathy) for the autoresearch idea. [FieldTheory](https://fieldtheory.ai) for bookmark sync. [Arivu](https://github.com/glnarayanan/arivu) for spaced repetition.
