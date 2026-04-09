# WikiLoop

> You save 30 things a day and forget most of them.
> WikiLoop compiles them into a wiki that knows if it's getting better.

WikiLoop is a self-improving knowledge base. You drop documents into `raw/`. An LLM compiles them into structured wiki articles. A scorer measures if the wiki actually improved. If it did, the change is committed. If it didn't, it's reset. The wiki only ever moves toward higher quality.

This is Karpathy's autoresearch loop applied to knowledge instead of ML training code.

## What Makes It Different

**WikiScore** is the moat. A quality gate that measures if your wiki is actually improving. No other personal knowledge base has this.

```
WikiScore = Signal Coverage(0.35) + Trust Rate(0.35) + Answer Quality(0.30)
```

| Component | What It Measures | How To Improve It |
|-----------|-----------------|-------------------|
| Signal Coverage | Are high-value sources compiled? (weighted by source quality) | Compile official docs and high-signal bookmarks |
| Trust Rate | Have you validated the compiled articles? | Read articles and mark `explored: true` |
| Answer Quality | Are your answers actually good? | Rate answers after `cli.py ask` |

Every compile runs on a git branch. Score improves? Commit. Score drops? `git reset`. The wiki only keeps improvements.

## Quick Start

```bash
git clone https://github.com/pnjegan/wikiloop
cd wikiloop
pip install -r requirements.txt
cp .env.example .env
# Add your API key to .env

# Create directories
mkdir -p raw wiki logs

# Drop a document into raw/
cat > raw/test-doc.md << 'EOF'
---
compiled: false
---
# My First Document

Something I want to remember about a topic.
EOF

# Run one compile loop
python src/loop.py --once

# Check the score
python src/cli.py score

# Ask a question
python src/cli.py ask "what do I know?"
```

## BYOAI — Bring Your Own AI

Change one line in `wiki.config.json` to switch providers:

```json
{
  "llm": {
    "provider": "groq"
  }
}
```

| Provider | Model | Cost | Setup |
|----------|-------|------|-------|
| OpenRouter | claude-sonnet-4-5 | Pay per token | `OPENROUTER_API_KEY` in .env |
| Groq | llama-3.3-70b | Free tier | `GROQ_API_KEY` in .env |
| OpenAI | gpt-4o-mini | Pay per token | `OPENAI_API_KEY` in .env |
| AWS Bedrock | claude-3.5-sonnet | AWS pricing | `aws configure` |
| Google VertexAI | claude-3.5-sonnet | GCP pricing | `GCP_PROJECT_ID` in .env |

Automatic fallback: if primary provider fails, tries `fallback_provider` from config.

## Architecture

```
raw/ ──── compile.py ──── wiki/ (structured articles)
            │                │
            │            index.py (backlink graph)
            │                │
            └──── score.py ──┘ (WikiScore gate)
                     │
                  loop.py (commit if improved, reset if not)
                     │
                 git branch workflow
```

**The Loop** (runs nightly via cron):
1. `loop.py` picks the highest-impact uncompiled doc (KAIROS ranking)
2. `compile.py` sends it to the LLM with the current index for context
3. `index.py` updates the backlink graph
4. `score.py` measures WikiScore
5. If improved: `git commit`. If not: `git reset --hard HEAD`
6. Repeat until budget exhausted or all docs compiled

**Supporting Tools:**
- `heal.py` — cross-references wiki against raw sources, fixes inconsistencies
- `forget.py` — prunes stale articles
- `bug_hunter.py` — weekly self-audit
- `cli.py` — BM25 search, ask, score, config

## The Trust Layer

Every compiled article gets frontmatter:

```yaml
explored: false          # only YOU can set to true
confidence: high         # LLM self-rates: high/medium/low
wiki_role: article       # article/source_summary/index
```

WikiScore only counts articles with `confidence: medium or high`. Noise gets compiled but never pollutes the score.

## Integration with BookmarkBrain

WikiLoop can pull bookmarks from [BookmarkBrain](https://github.com/pnjegan/brainworks) via API:

```bash
python src/ingest_from_bb.py --min-signal 6 --limit 100
```

This fetches your Twitter, LinkedIn, and web bookmarks, converts them to markdown with frontmatter, and drops them into `raw/` for compilation.

## Cron Setup

```bash
# Compile twice daily
0 2 * * * cd /path/to/wikiloop && python3 src/loop.py --once >> logs/loop.log 2>&1
0 4 * * * cd /path/to/wikiloop && python3 src/loop.py --once >> logs/loop.log 2>&1

# Weekly maintenance (Sundays)
0 3 * * 0 cd /path/to/wikiloop && python3 src/heal.py >> logs/heal.log 2>&1
0 5 * * 0 cd /path/to/wikiloop && python3 src/forget.py >> logs/forget.log 2>&1
0 6 * * 0 cd /path/to/wikiloop && python3 src/bug_hunter.py >> logs/bug_hunter.log 2>&1
```

## File Structure

```
wikiloop/
  src/
    loop.py          # autoresearch orchestrator
    compile.py       # raw doc -> wiki article (LLM)
    score.py         # WikiScore v2 calculator
    index.py         # backlink graph maintenance
    heal.py          # cross-reference healer
    forget.py        # stale article pruner
    cli.py           # search + ask + score CLI
    llm.py           # BYOAI provider router
    bug_hunter.py    # weekly self-audit
  raw/               # your source documents (gitignored)
  wiki/              # compiled articles (gitignored)
  wiki.config.json   # all configuration
  .env.example       # API key template
```

## Credits

Inspired by [@karpathy](https://x.com/karpathy)'s autoresearch and LLM wiki ideas.
[FieldTheory](https://fieldtheory.ai) by Andrew Farah for the bookmark sync concept.
[Arivu](https://github.com/glnarayanan/arivu) for spaced repetition and knowledge graph inspiration.

## License

MIT
