---
explored: false
confidence: medium
wiki_role: article
---

# Spec-First Development

Spec-first development is a paradigm shift in software engineering where articulation becomes the primary bottleneck rather than implementation. With AI coding agents capable of generating working code from specifications, the competitive advantage moves from "can you code it?" to "can you specify it precisely?"

## The Articulation Bottleneck

The scarce resource in software engineering has shifted from implementation capability to specification quality. A vague specification produces vague code, while a precise specification that captures intent, trade-offs, and constraints produces code that reflects genuine engineering judgment.

### Specification Skill Hierarchy

1. **Level 1 (Surface)**: Can describe what the UI should look like
2. **Level 2 (Architectural)**: Can describe data flow and state management
3. **Level 3 (Engineering)**: Can describe failure modes, edge cases, and invariants
4. **Level 4 (Adversarial)**: Can describe the system to prevent common agent mistakes

Most engineers operate at Level 1-2. Competitive advantage belongs to those producing Level 3-4 specifications consistently.

## First-Class Specification Artifacts

Specification files (IDEAS.md, SPEC.md) become first-class engineering artifacts requiring the same rigor as production code:

- Version-controlled and peer-reviewed
- Iterated on with engineering discipline
- Treated as the authoritative source of truth

### Properties of Effective Specifications

**Declarative over Procedural**: Describes what the system does, not step-by-step implementation details.

**Constraint-Forward**: Leads with what the system must NOT do, as negative constraints are harder for AI agents to infer.

**Example-Rich**: Includes concrete input/output examples that serve as implicit test cases.

**Decision-Logged**: Records why alternatives were rejected, preventing agents from re-introducing discarded approaches.

## WikiLoop as Exemplar

WikiLoop demonstrates spec-first architecture through three governing files:

- **wiki.config.json**: Declares domain, canonical concepts, scoring weights, and thresholds
- **CLAUDE.md**: Instruction spec controlling AI agent behavior and architectural invariants
- **MEMORY.md**: Living spec tracking state, decisions, and context across sessions

This specification layer sits above the code, creating an inversion of control where specs govern and code adapts.

## Implications

**New Moat**: The ability to articulate precise specifications becomes a defensible competitive advantage.

**Quality Determinism**: Specification quality directly determines output quality in AI-assisted development.

**Architecture Inversion**: Specifications become the primary architectural artifact, with code as implementation detail.

Spec-first development represents a fundamental shift from implementation-centric to specification-centric software engineering, where the ability to think precisely about systems becomes more valuable than the ability to implement them.