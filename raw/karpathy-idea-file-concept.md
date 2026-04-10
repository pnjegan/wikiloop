---
source: raw/karpathy-idea-file-concept.md
ingested_at: 2026-04-05T06:17:15.751523+00:00
file_type: md
word_count: 449
compiled: true
compiled_at: 2026-04-05T06:18:01.445670+00:00
---

---
source: manual-entry
ingested_at: 2026-04-05T10:00:00+00:00
file_type: md
word_count: 420
compiled: false
---

# Karpathy's Idea File Concept

Andrej Karpathy introduced the concept of the "idea file" — a markdown document that describes what was built, why it was built, and how it works at a conceptual level, without being tied to any specific implementation. The idea file replaces the traditional repository as the primary unit of software distribution in the age of AI agents.

## The Core Mechanism

An idea file is a structured specification document, typically written in markdown, that captures:

1. **The problem being solved** — what pain point or opportunity motivated the project
2. **The design decisions** — why certain architectural choices were made over alternatives
3. **The key abstractions** — the mental model that makes the system work
4. **The constraints and trade-offs** — what was deliberately excluded and why

The critical insight is that an AI coding agent can take this specification and produce a working implementation tuned for the recipient's specific stack, environment, and preferences. The conversion from "I saw a cool project" to "I have my own running version" collapses from days of dependency wrangling to hours of agent-guided generation.

## Why This Works Now

Three capabilities converged to make idea files viable:

- **Long context windows** (100K-1M tokens): Agents can hold an entire spec plus a codebase in working memory simultaneously
- **Reliable code generation**: Modern LLMs produce working code from specifications, not just snippets
- **Agentic loops**: The agent can iterate — write code, run tests, fix errors, and converge on a working system without human intervention

## The Distribution Shift

The old model: share a repository. Users clone it, fight dependency conflicts, read through unfamiliar code, adapt it to their stack. Roughly 2% of people who star a repo actually get it running.

The new model: share an idea file. The recipient's agent reads the spec, understands the design intent, and produces a version native to their environment. The "working version" rate approaches 100% because the agent handles all adaptation.

This is not just a convenience improvement — it changes the economics of software sharing. When the cost of adapting someone else's idea drops to near zero, the bottleneck shifts from implementation to articulation. The people who can describe systems precisely become more valuable than the people who can implement them mechanically.

## WikiLoop as an Example

WikiLoop itself was built from Karpathy's idea file pattern. The concept — "apply the autoresearch loop to a knowledge base" — was described as a specification, and an AI agent produced the implementation. The spec (CLAUDE.md, wiki.config.json, MEMORY.md) continues to drive the system's behavior, making WikiLoop a living example of spec-first development.