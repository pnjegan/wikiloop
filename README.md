# WikiLoop

An autonomous knowledge base that runs the Karpathy autoresearch loop applied to knowledge.

Raw material goes in. A structured wiki comes out. The LLM writes everything.
A locked scorer measures if it is getting better. Every loop that improves the score
gets committed. Every loop that does not gets thrown away.

**Files are the database. The agent is the query engine.**

## The One Design Principle
Human reads. LLM writes. Never mix the surfaces.
- `raw/` -- human drops source material. LLM reads, never writes.
- `wiki/` -- LLM writes and maintains. Human reads, never writes directly.

## WikiScore
WikiScore = (Coverage x 0.40) + (Consistency x 0.35) + (Gap x 0.25)

The loop keeps a compile run if WikiScore improves. Discards if not.
score.py never imports compile.py. Independence is the whole insight.

## Quick Start
```bash
git clone https://github.com/[your-handle]/wikiloop
cd wikiloop
cp .env.template .env
# Add ANTHROPIC_API_KEY (or OpenRouter key) to .env
pip install -r requirements.txt
# Drop markdown files into raw/
python3 src/loop.py --once
# Check WikiScore:
cat score.json
```

## Automate overnight
```bash
bash setup_cron.sh
```

## Module Build Order (for contributors)
llm -> ingest -> compile -> index -> score -> loop -> cli -> heal -> forget -> curate -> output -> question

## The Open Problem
After many loops does the wiki converge to quality or diverge to noise?
forget.py + nuclear recompilation are mitigations not solutions.
First person to solve this with a PR gets credited in README.

## Inspired by
- Karpathy's wiki tweet (April 2026) -- the wiki pattern
- Karpathy's autoresearch repo -- the scored loop pattern
- Elvis (DAIR.AI) -- curation before ingest, question generation
- Practitioner thread -- heal must read raw/, forgetting is a feature

## License
MIT
