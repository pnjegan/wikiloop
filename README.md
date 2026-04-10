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

## Real Example — Databricks (tested April 10, 2026)

We tested WikiLoop on Databricks — a domain with zero prior knowledge in the wiki.

**Setup:** Added domain and ingested 5 docs from docs.databricks.com/llms.txt (introduction, ETL quickstart, data pipeline, GenAI agent guide). Compiled 4 articles.

**Q: "What is Databricks and what problem does it solve?"**

WikiLoop returned a structured article explaining that Databricks is "a unified, open analytics platform" integrating Apache Spark, Delta Lake, MLflow, and Lakeflow. It listed 7 specific use cases (lakehouse, ETL, ML/AI, warehousing, governance, DevOps, streaming) with concrete technical details for each.

**Verdict: USEFUL.** A newcomer gets a real overview with specific technologies and use cases. Not vague marketing — actual architecture.

**Q: "How is Databricks different from a regular database?"**

Same article hit. Explained the lakehouse concept (combines data warehouse reliability with data lake flexibility), open-source foundations, and specific differentiators (Unity Catalog governance, Auto Loader ingestion, Delta Sharing).

**Verdict: USEFUL.** Answers the question directly with architectural specifics.

**Q: "What should I learn first if I'm new to Databricks?"**

BM25 search returned a non-Databricks article (idea-file-concept.md) because only 4 Databricks articles existed. The search couldn't find a good match.

**Verdict: USELESS for this query.** WikiLoop needs more Databricks docs compiled to answer beginner questions well. With 4 articles it can explain what Databricks IS but can't provide a learning path.

### What we learned

| Metric | Before | After | Change |
|--------|--------|-------|--------|
| WikiScore | 0.4678 | 0.4549 | -0.013 (more uncompiled docs = lower coverage) |
| Databricks articles | 0 | 4 | From nothing to real knowledge |
| Answer quality | n/a | 2 of 3 useful | Good for "what is it" questions, weak for guidance |

**Honest conclusion:** WikiLoop works for explaining a new domain from official docs. 4 compiled articles were enough to answer "what is X" and "how is X different" questions with real specifics. It failed on "what should I learn first" because that requires a breadth of content the wiki didn't have yet. Crawling 50+ docs and compiling overnight would likely fix this. The system does what it promises — but it needs enough source material to be genuinely useful.

## Credits

Inspired by [@karpathy](https://x.com/karpathy)'s autoresearch loop.
[FieldTheory](https://fieldtheory.ai) by Andrew Farah.
[Arivu](https://github.com/glnarayanan/arivu) for spaced repetition.

## License

MIT
