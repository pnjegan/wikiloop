# WikiLoop

> A self-improving knowledge base for any domain.
> WikiScore: not a grade — a gate.
> Every article either earns its place or gets reset.

## How It Works

1. Point it at your docs (any llms.txt or sitemap)
2. It compiles them into a structured wiki overnight
3. WikiScore measures if the wiki is getting better
4. Articles that improve the score are kept. Others are reset.

No other personal knowledge base has a quality gate.

## Quick Start (5 minutes)

```bash
git clone https://github.com/pnjegan/wikiloop
cd wikiloop
bash setup.sh               # install deps + create .env
# Add one API key to .env (Groq is free: console.groq.com)
python src/init.py           # setup wizard
```

The wizard asks what docs you want, picks a provider, and optionally crawls your first domain.

## Add Any Domain

```bash
python src/cli.py domain add --url https://docs.databricks.com/llms.txt
python src/crawl_sources.py databricks
python src/loop.py --once
```

Works with any site that has `/llms.txt` or `sitemap.xml`.

## WikiScore

```
WikiScore = Signal Coverage(0.35) + Trust Rate(0.35) + Answer Quality(0.30)
```

| Metric | Weight | Meaning | How To Improve |
|--------|--------|---------|---------------|
| Signal Coverage | 35% | High-value sources compiled | Compile official docs |
| Trust Rate | 35% | Articles you've validated | Read + mark `explored: true` |
| Answer Quality | 30% | Your answers rated useful | Rate answers after `cli.py ask` |

## BYOAI — Bring Your Own AI

```json
{ "llm": { "provider": "groq" } }
```

Groq (free) · OpenRouter · AWS Bedrock · Google VertexAI · OpenAI

Switch with one line in `wiki.config.json`. Automatic fallback if primary fails.

## Architecture

```
raw/ ──── compile.py ──── wiki/
            │                │
            │            index.py (backlinks)
            │                │
            └──── score.py ──┘ (WikiScore gate)
                     │
                  loop.py (commit if improved, reset if not)
```

Nightly cron compiles, heals, audits, and prunes. The wiki only moves forward.

## Commands

```bash
python src/cli.py score               # WikiScore breakdown
python src/cli.py ask "your question" # wiki answer + rate
python src/cli.py search "topic"      # BM25 search
python src/cli.py domain list         # show domains
python src/cli.py domain add --url URL # add documentation
python src/cli.py config --show       # LLM provider status
```

## Credits

Inspired by [@karpathy](https://x.com/karpathy)'s autoresearch loop.
[FieldTheory](https://fieldtheory.ai) by Andrew Farah.
[Arivu](https://github.com/glnarayanan/arivu) for spaced repetition.

## License

MIT
