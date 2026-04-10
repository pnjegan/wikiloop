---
source: CCAF Exam Study Guide - Domain 5
ingested_at: 2026-04-04T11:00:00+00:00
compiled: true
compiled_at: 2026-04-04T11:04:25.159768+00:00
---

# CCAF Domain 5: Context Management (15%)

Context management is the discipline of efficiently using Claude's finite context window. At scale, context is the most expensive resource — more costly than compute, more impactful than prompt engineering. The CCAF exam tests your ability to design systems that maximize information density within context limits.

## Context Window as a Resource

Claude's context window is a fixed-size buffer that holds the entire conversation: system prompt, user messages, assistant responses, and tool results. Key properties:

- **Finite and shared**: Every token of tool output competes with every token of instruction
- **FIFO degradation**: As context fills, earlier messages are compressed or truncated. Critical instructions placed only at the start may be lost.
- **Cost-proportional**: Longer contexts cost more per request. A 100k-token context costs roughly 10x a 10k-token context.

Treat context like memory in a constrained system. Profile it. Budget it. Never waste it on information that could be retrieved on demand.

## Prompt Caching

Prompt caching stores frequently-used prompt prefixes server-side so they don't need to be reprocessed on every request. This reduces both latency and cost:

- **What qualifies**: Static system prompts, tool definitions, and reference documents that don't change between requests
- **Cache key**: Based on the exact token sequence. Even a one-character change invalidates the cache.
- **Cost savings**: Cached prefixes are charged at roughly 10% of the normal input token rate — up to 90% savings on repeated prefixes
- **TTL**: Cache entries expire after a provider-specific duration (typically 5 minutes of inactivity for Anthropic)

To maximize caching: place static content at the beginning of your prompt. Dynamic content (user query, recent tool results) goes at the end. This ensures the static prefix matches across requests.

Prompt caching is most valuable for systems that make many requests with the same system prompt — exactly the pattern in agentic loops where each tool-call iteration resends the full context.

## Progressive Disclosure Pattern

Instead of loading all context upfront, progressive disclosure retrieves information only when needed:

1. **Start minimal**: System prompt + task description only
2. **Retrieve on demand**: Use tools to fetch specific files, database rows, or API responses
3. **Summarize and discard**: After extracting key information from a large document, store the summary and release the full text

This pattern keeps context lean and relevant. It trades latency (extra tool calls) for capacity (more room for actual reasoning).

Anti-pattern: loading 10 files into context "just in case." This wastes tokens and dilutes attention. Let Claude decide what to read.

## When to Use Subagents for Context Isolation

Subagents provide hard context boundaries. Use them when:

- **Exploratory search**: A subagent can read 20 files to find the right one, then return only the answer. The parent never sees the 19 irrelevant files.
- **Parallel investigation**: Three subagents can each investigate a different hypothesis. Only the successful one's result enters the parent context.
- **Token-heavy operations**: Code review of a large file can happen in a subagent. The parent receives a structured summary, not 2000 lines of code.

The cost is coordination overhead and latency. Each subagent is a new API call with its own context window. For simple, predictable tasks, inline tool calls are cheaper. For open-ended exploration, subagents pay for themselves by protecting the parent's context budget.

The exam tests judgment: given a scenario, should you use inline context, progressive disclosure, or subagent isolation? The answer depends on how predictable the information need is and how much context it would consume.
