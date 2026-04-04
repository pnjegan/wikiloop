# loop.py — Contract

The autoresearch orchestrator: compile → index → score → commit or reset.

## KAIROS priority queue
Before compiling, ranks docs by expected gap impact:
- Reads gap_report.md for lowest-scoring queries
- Scores each doc by how many gap terms it contains, weighted by 1/gap_score
- Highest-impact docs compile first
- If credits run out mid-loop, most valuable docs already compiled

## Sequence per iteration
1. compile(doc) → CompileResult
2. index.update(result) → IndexDelta
3. score() → WikiScore
4. if improved: git add + commit
5. if worse: git reset --hard HEAD

## Branch strategy
Creates `wikiloop/{date}-loop{N}` branch. Commits go there.
NOTE: does NOT auto-merge back to main (known issue C2 from audit).

## Auto MEMORY.md
After loop completes, auto-updates MEMORY.md CURRENT_STATE section
with WikiScore, article count, gap status. No human needed.

## results.tsv
Appended after every run. UNTRACKED (in .gitignore). Columns:
timestamp, action, file, score_before, score_after

## dry_run
Read from wiki.config.json at import time. If true: compile and score
but never commit. Set to false for real autonomous operation.
