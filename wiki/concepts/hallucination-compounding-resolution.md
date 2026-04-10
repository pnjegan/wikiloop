---
explored: false
confidence: medium
wiki_role: article
---

# Hallucination Compounding Resolution

Any system where an LLM reads its own output and produces corrections faces a fundamental risk: hallucination compounding. If the correction process operates only on generated content without ground truth anchors, corrections to hallucinated content may introduce new hallucinations, and over many iterations, errors compound rather than diminish.

## The Thousand-Pass Problem

Consider a wiki that runs a heal loop nightly. After 10 passes, it might get sharper — early hallucinations are caught by cross-referencing other articles. After 100 passes, some corrections have been "corrected" multiple times, each pass drifting further from the source material. After 1,000 passes, the question becomes existential: is this wiki converging toward truth or toward a self-consistent fiction?

Self-consistency is not the same as correctness. A wiki can be internally consistent — all articles agree with each other — while being factually wrong. The heal loop, operating only on wiki content, optimizes for consistency, not accuracy. This is a form of Goodhart's Law applied to knowledge management.

## Architectural Solutions

### Ground Truth Anchoring

The most effective solution is to architecturally forbid correction processes from reading only generated content. Every healing operation must cross-reference against original source documents. This creates a hard invariant where ground truth is never contaminated by generated content.

The design requires:
- Write-protected source directory (only humans can add content)
- One-directional compilation flow from sources to generated content
- Healing processes that read both sources and generated content
- Clear separation between compilation and correction layers

### Nuclear Recompilation

For cases where incremental healing is insufficient, systems can support nuclear recompilation: rebuild the entire knowledge base from scratch. The process:

1. Create a clean environment
2. Delete all generated content
3. Recompile every article from original sources
4. Score the new version
5. Compare with the current version
6. Keep whichever scores higher

This is expensive but provides a definitive answer to drift detection. If the rebuilt version scores higher, the current system has drifted. If the current system scores higher, incremental healing has been working.

## The Broader Design Principle

Any AI system that iterates on its own output needs an external anchor:
- In RAG systems: the retrieval corpus
- In agent-built software: the specification file
- In self-healing wikis: the raw source directory
- In code generation: the test suite or requirements

Without an anchor, self-improvement becomes self-delusion.

The core principle is simple: **separate the surface the LLM writes from the surface it uses as ground truth. Never let the two converge into the same artifact.**

## Implications for System Design

This problem affects any system with:
- Iterative refinement loops
- Self-correcting mechanisms
- Content that references other content within the same system
- Multi-pass processing without external validation

The solution requires architectural discipline: designing immutable ground truth layers that cannot be modified by the same processes that consume them.