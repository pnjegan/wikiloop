# Knowl — Idea File

Paste this into Claude Code. You'll have a working personal knowledge system in an afternoon.

## What This Is

A self-improving knowledge base. You drop documents — tweets, articles, docs, notes — into a `raw/` folder. An LLM compiles them into structured wiki articles. A scorer (WikiScore) measures if the wiki actually improved. If it did, the change is git committed. If it didn't, it's reset. The wiki only ever moves toward higher quality.

The key insight: the same LLM that writes the wiki cannot judge it. The scorer is completely independent. This is Karpathy's autoresearch loop applied to knowledge instead of ML training code.

## The Three Parts

1. **WikiLoop** — the engine. `compile.py` turns raw docs into wiki articles. `score.py` measures quality. `loop.py` orchestrates: compile, score, commit-or-reset. Runs nightly via cron.

2. **BookmarkBrain** — the capture layer. Chrome extension that intercepts Twitter/LinkedIn/web bookmarks. Tags them with AI (signalScore 1-10, keyInsight, action). Auto-pushes to WikiLoop via API.

3. **Knowl CLI** — the interface. `knowl status`, `knowl search`, `knowl ask`, `knowl brief`. One terminal command for everything.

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

## WikiScore — The Key Idea

```
WikiScore = Signal Coverage(0.35) + Trust Rate(0.35) + Answer Quality(0.30)
```

**Signal Coverage** — are high-value sources compiled? An Anthropic doc weighs 3x a random tweet.
**Trust Rate** — have you read and validated compiled articles? Only you can mark `explored: true`.
**Answer Quality** — rate answers after `knowl ask`. Your 1-5 ratings feed the score directly.

Trust Rate starts at 0. This is honest. The wiki isn't useful until you've verified it.

## Quick Start

```bash
git clone https://github.com/pnjegan/wikiloop
cd wikiloop
pip install -r requirements.txt
cp .env.example .env       # add your API key
mkdir -p raw wiki logs
echo -e "---\ncompiled: false\n---\n# Test\nSomething to remember." > raw/test.md
python src/loop.py --once  # compile, score, commit-or-reset
python src/cli.py ask "what do I know?"
python src/cli.py score    # see WikiScore
```

## BYOAI — Change One Line

```json
{ "llm": { "provider": "groq" } }
```

Supported: OpenRouter, Groq (free), AWS Bedrock, Google VertexAI, OpenAI.

## What To Build Next

Three open problems for contributors:

1. **Retroactive triage** — 2,729 bookmarks with signalScore=0. Run the LLM tagger on existing bookmarks to separate gold from noise.

2. **Autonomous gap filling** — `curate.py` and `question.py` exist but aren't wired into the loop. The system should discover its own gaps and search for sources to fill them.

3. **Weekly recommendation engine** — use WikiScore gaps + unread bookmarks + SM-2 review history to generate one specific learning recommendation every Sunday.

## Credits

Inspired by [@karpathy](https://x.com/karpathy)'s autoresearch and LLM wiki ideas.
[FieldTheory](https://fieldtheory.ai) by Andrew Farah for bookmark sync.
[Arivu](https://github.com/glnarayanan/arivu) for spaced repetition inspiration.
