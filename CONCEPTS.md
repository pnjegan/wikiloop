# WikiLoop — What It Is, Why It Exists, How It Works

## The Problem It Solves

You save things all day. Tweets, docs, articles, conference notes. You tell yourself you'll come back to them. You don't. A week later you vaguely remember reading something about streaming architectures, but you can't find it, and if you could, you'd have to re-read the whole thing to remember the important parts.

This isn't a search problem. You could grep your notes. It's a compounding problem. The knowledge you build doesn't stack. Every time you revisit a topic, you start from scratch because your past reading isn't organized into anything you can quickly consult and trust. You have a pile of bookmarks, not a knowledge base.

## The Original Idea — Karpathy's Tweet

In early 2025, Andrej Karpathy described a simple pattern: dump raw articles into a folder, have an LLM read them and compile structured wiki articles, and let the wiki grow over time. No vector database, no RAG pipeline — the LLM reads its own index to decide where new knowledge fits.

This was a good idea but not a product. Three things were missing. First, no quality gate — how do you know if the wiki got better or worse after adding an article? Second, no outer loop — the system waits for you to manually add documents. Third, no forcing function — the wiki exists but nothing reminds you to actually use it.

## What WikiLoop Adds — Three Ideas

### Idea 1: WikiScore — A Gate, Not A Grade

Most knowledge systems give you a number. RAG accuracy, recall percentage, whatever. WikiScore is different — it decides what gets kept.

After every article is compiled, WikiScore is recalculated. If it improved, the change is `git commit`-ed. If it dropped, the change is `git reset`. The wiki can only move forward. Bad articles are automatically rejected.

The scorer is independent from the compiler. The same LLM that writes wiki articles cannot judge them — that would be Goodhart's Law in action. `compile.py` and `score.py` never import each other.

The formula:

```
WikiScore = Signal Coverage(0.35) + Trust Rate(0.35) + Answer Quality(0.30)
```

**Signal Coverage** — are high-value sources compiled? An official Databricks doc weighs 3x more than a random tweet. Compiling important things matters more than compiling everything.

**Trust Rate** — have you, the human, actually read and validated the compiled articles? Only you can set `explored: true` in an article's frontmatter. This starts at zero and stays zero until you do the work.

**Answer Quality** — when you ask the wiki a question and rate the answer 1-5, those ratings feed directly into this score. Real human feedback, not LLM self-assessment.

Current numbers (real, as of today): Coverage 0.75, Trust 0.016, Quality 0.67. WikiScore: 0.47. Trust is nearly zero because only 2 of 184 articles have been human-validated. That's honest.

### Idea 2: The Outer Loop — Autonomous Gap Discovery

Most wikis only grow when you manually add content. WikiLoop generates its own research questions.

```
wiki gaps → question.py → research questions
         → curate.py   → authoritative sources
         → raw/        → loop.py → new articles
         → WikiScore gate → keep or reset → repeat
```

`question.py` reads the wiki, finds what it cannot answer, and writes questions. `curate.py` searches for authoritative sources to answer them. Sources land in `raw/`, the nightly loop compiles them, and WikiScore decides if they stay. The wiki tells you what it doesn't know.

### Idea 3: Domain-Agnostic — Any Knowledge Base

WikiLoop started as exam prep for one specific certification. It has been rewritten to work for any domain. One command:

```bash
python src/cli.py domain add --url https://docs.databricks.com/llms.txt
python src/crawl_sources.py databricks
python src/loop.py --once
```

Real test: we added Databricks with zero prior knowledge. After compiling 4 docs, the wiki correctly explained what Databricks is and how it differs from a traditional database. It failed on "what should I learn first" — not enough breadth yet. The wiki was honest about its own gaps.

## What Gets Built

**The Engine:** `compile.py` (raw → wiki article), `score.py` (WikiScore), `loop.py` (compile → score → commit/reset), `heal.py` (cross-reference checker), `forget.py` (pruner), `question.py` (gap discovery), `bug_hunter.py` (weekly self-audit).

**The CLI:** `ask`, `search`, `score`, `domain list`, `domain add`, `init.py` setup wizard. All working.

**The Web UI:** Dashboard with live WikiScore, Ask with cited answers and 1-5 rating, Search across wiki + bookmarks, Stats with signal distribution. Running on port 3001.

**BYOAI:** Groq (free, default), OpenRouter, AWS Bedrock, Google VertexAI, OpenAI. Change one line in `wiki.config.json`.

## What Makes It Different

| System | Compiles? | Quality gate? | Self-improving? |
|--------|-----------|---------------|-----------------|
| Karpathy's idea | Yes | No | No |
| FieldTheory | No (search only) | No | No |
| llm-wiki-expert | Yes | Advisory score | No |
| Obsidian + plugins | Manual | No | No |
| NotebookLM | Yes (black box) | No | No |
| **WikiLoop** | **Yes** | **Commit or reset** | **Yes (outer loop)** |

The one thing nobody else does: WikiScore is a gate. Every article earns its place or gets reset.

## Current State — Honest Numbers

| Metric | Value | What It Means |
|--------|-------|--------------|
| WikiScore | 0.47 | Below 0.5 — Trust Rate is dragging it down |
| Signal Coverage | 0.75 | 184 articles compiled, 37 docs waiting |
| Trust Rate | 0.016 | 2 of 184 articles explored by human |
| Consistency | 0.80 | 7 near-duplicate articles exist |
| Answer Quality | 0.67 | Based on cached LLM gap scores |

Path to 0.70: compile remaining 37 docs (+coverage), explore 20 articles (+trust), rate 10 answers (+quality).

## How To Start — 5 Minutes

```bash
git clone https://github.com/pnjegan/wikiloop
cd wikiloop
pip install -r requirements.txt
cp .env.example .env
# Add GROQ_API_KEY from console.groq.com (free)
python src/init.py
# Follow the wizard: name your wiki, add your domain, crawl docs
python src/loop.py --once
python src/cli.py ask "your question here"
```

## What Is Not Built Yet

- Web UI search uses keyword count, not BM25 (CLI search is better)
- Retroactive signal scoring on 2,700+ bookmarks needs ~$11 of LLM credits
- Weekly recommendation engine is spec'd but not implemented
- `knowl sync`, `knowl compile`, `knowl viz` CLI commands are missing
- Trust Rate requires manually reading articles — there is no shortcut
- Groq free tier compiles ~3 articles per day (100K daily token limit)
