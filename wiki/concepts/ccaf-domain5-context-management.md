---
explored: false
confidence: medium
wiki_role: article
---

# CCAF Domain 5: Context Management

CCAF exam domain covering context window resource management, prompt caching optimization, and strategic information disclosure patterns for efficient Claude usage at scale.

## Overview

Context management is the discipline of efficiently using Claude's finite context window. At scale, context becomes the most expensive resource — more costly than compute and more impactful than prompt engineering. This domain tests system design abilities for maximizing information density within context limits.

## Context Window as Resource

Claude's context window is a fixed-size buffer holding the entire conversation: system prompt, user messages, assistant responses, and tool results. Key characteristics:

- **Finite and shared**: Every token of tool output competes with instruction tokens
- **FIFO degradation**: As context fills, earlier messages are compressed or truncated
- **Cost-proportional**: Longer contexts cost more per request (100k tokens ≈ 10x cost of 10k tokens)

Context should be treated like memory in a constrained system — profiled, budgeted, and never wasted on retrievable information.

## Prompt Caching Mechanics

Prompt caching stores frequently-used prompt prefixes server-side, avoiding reprocessing on subsequent requests:

- **Qualification criteria**: Static system prompts, tool definitions, reference documents unchanged between requests
- **Cache invalidation**: Based on exact token sequence — single character changes invalidate cache
- **Cost optimization**: Cached prefixes charged at ~10% normal input rate (up to 90% savings)
- **TTL constraints**: Cache expires after provider-specific duration (typically 5 minutes inactivity)

**Optimization strategy**: Place static content at prompt beginning, dynamic content at end to maximize cache hit rates.

## Progressive Disclosure Pattern

Information retrieval strategy that loads context incrementally rather than upfront:

1. **Minimal start**: System prompt + task description only
2. **On-demand retrieval**: Tools fetch specific files/data/responses when needed
3. **Summarize and release**: Extract key information, store summary, discard full text

This pattern trades latency (extra tool calls) for capacity (more reasoning space), keeping context lean and relevant.

**Anti-pattern**: Loading multiple files "just in case" — wastes tokens and dilutes attention.

## Subagent Context Isolation

Subagents provide hard context boundaries for specific scenarios:

### Use Cases
- **Exploratory search**: Subagent reads many files to find relevant one, returns only answer
- **Parallel investigation**: Multiple subagents explore different hypotheses independently
- **Token-heavy operations**: Large file operations (code review) return structured summaries

### Trade-offs
- **Cost**: Coordination overhead and latency from additional API calls
- **Benefit**: Context protection for parent agent
- **Decision criteria**: Information need predictability vs. context consumption

## Exam Focus Areas

The domain tests judgment on choosing between:
- Inline context usage
- Progressive disclosure patterns
- Subagent isolation strategies

Decision factors include information predictability and context consumption requirements.