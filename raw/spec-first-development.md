---
source: manual-entry
ingested_at: 2026-04-05T10:00:00+00:00
file_type: md
word_count: 430
compiled: true
compiled_at: 2026-04-05T06:17:36.412907+00:00
---

# Spec-First Development: Articulation as the New Moat

The scarce resource in software engineering has shifted. For decades, the bottleneck was implementation — can you write the code, debug the edge cases, ship the feature? With AI coding agents that can produce working implementations from specifications, the bottleneck has moved upstream to articulation: can you describe what you want precisely enough that an agent reproduces it correctly for your stack?

## The Articulation Bottleneck

Spec quality is now the primary determinant of output quality. A vague spec produces vague code. A precise spec — one that captures not just what to build but why, what trade-offs were made, and what constraints apply — produces code that reflects genuine engineering judgment.

This creates a new skill hierarchy:

1. **Level 1**: Can describe what the UI should look like (surface spec)
2. **Level 2**: Can describe the data flow and state management (architectural spec)
3. **Level 3**: Can describe the failure modes, edge cases, and invariants (engineering spec)
4. **Level 4**: Can describe the system in a way that prevents the agent from making common mistakes (adversarial spec)

Most engineers today operate at Level 1-2. The competitive advantage belongs to those who can consistently produce Level 3-4 specifications.

## IDEAS.md as a First-Class Artifact

The idea file — typically an IDEAS.md or SPEC.md — becomes a first-class engineering artifact, as important as the code it generates. It should be version-controlled, reviewed, and iterated on with the same rigor as production code.

Key properties of a good spec file:

- **Declarative over procedural**: Describes what the system does, not step-by-step how to build it
- **Constraint-forward**: Leads with what the system must NOT do (these are harder for agents to infer)
- **Example-rich**: Includes concrete input/output examples that serve as implicit test cases
- **Decision-logged**: Records why alternatives were rejected, preventing agents from re-introducing discarded approaches

## WikiLoop's Spec-First Architecture

WikiLoop demonstrates spec-first development in practice:

- **wiki.config.json**: Declares the domain, canonical concepts, scoring weights, and thresholds. The entire system's behavior changes by editing this file — no code changes needed.
- **CLAUDE.md**: The instruction spec that controls how the AI agent interacts with the codebase. It encodes architectural invariants ("score.py NEVER imports compile.py") that prevent Goodhart's Law violations.
- **MEMORY.md**: A living spec that tracks current state, architecture decisions, and next actions. It bridges sessions, giving each new agent invocation the context it needs.

These three files — config, instructions, memory — form a complete specification layer that sits above the code. The code implements; the spec governs. When the spec changes, the code adapts. This inversion of control is the essence of spec-first development.
