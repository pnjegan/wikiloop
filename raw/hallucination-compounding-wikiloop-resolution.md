---
source: manual-entry
ingested_at: 2026-04-05T10:00:00+00:00
file_type: md
word_count: 450
compiled: true
compiled_at: 2026-04-05T06:18:32.756603+00:00
---

# The Hallucination Compounding Problem in Self-Healing Wikis

Any system where an LLM reads its own output and produces corrections faces a fundamental risk: hallucination compounding. If the correction process operates only on the wiki layer — reading articles to find inconsistencies and rewriting them — it has no ground truth anchor. Corrections to hallucinated content may introduce new hallucinations, and over many iterations, errors compound rather than diminish.

## The Thousand-Pass Problem

Consider a wiki that runs a heal loop nightly. After 10 passes, it might get sharper — early hallucinations are caught by cross-referencing other articles. After 100 passes, some corrections have been "corrected" multiple times, each pass drifting further from the source material. After 1,000 passes, the question becomes existential: is this wiki converging toward truth or toward a self-consistent fiction?

Self-consistency is not the same as correctness. A wiki can be internally consistent — all articles agree with each other — while being factually wrong. The heal loop, operating only on wiki content, optimizes for consistency, not accuracy. This is a form of Goodhart's Law applied to knowledge management.

## WikiLoop's Architectural Resolution

WikiLoop solves hallucination compounding through two mechanisms:

### 1. Ground Truth Anchoring (heal.py reads raw/)

The heal module is architecturally forbidden from reading only the wiki. Every healing operation must cross-reference against the raw/ directory, which contains the original source documents. This is enforced as a hard invariant in CLAUDE.md:

> heal.py MUST read raw/ source — prevents hallucination compounding

The raw/ directory is write-protected from the LLM perspective: only humans and ingest.py can add content to raw/. The compile pipeline (compile.py) reads from raw/ and writes to wiki/. The heal pipeline reads from both raw/ and wiki/, but only writes to wiki/. This one-directional flow ensures that ground truth is never contaminated by generated content.

### 2. Nuclear Recompilation (rebuild from scratch)

For cases where incremental healing is insufficient, WikiLoop supports nuclear recompilation: rebuild the entire wiki from scratch on a clean branch. The process:

1. Create a new branch
2. Delete all wiki/ content
3. Recompile every article from raw/ sources
4. Score the new wiki
5. Compare WikiScore with the current wiki
6. Keep whichever scores higher

This is expensive (recompiling 40+ articles costs significant API tokens) but provides a definitive answer to the thousand-pass problem. If the rebuilt wiki scores higher, the current wiki has drifted. If the current wiki scores higher, incremental healing has been working.

## The Broader Lesson

Any AI system that iterates on its own output needs an external anchor. In RAG systems, that anchor is the retrieval corpus. In WikiLoop, it is the raw/ directory. In agent-built software, it is the specification file. Without an anchor, self-improvement becomes self-delusion.

The design principle is simple: separate the surface the LLM writes from the surface it uses as ground truth. Never let the two converge into the same artifact.
