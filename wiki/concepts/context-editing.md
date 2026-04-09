---
explored: false
confidence: high
wiki_role: article
---

# Context Editing

Context editing is a suite of features that automatically manages conversation context as it grows, allowing for selective clearing of specific content from conversation history. This approach goes beyond simple cost optimization—it's about actively curating what Claude sees to maintain model focus, as context is a finite resource with diminishing returns.

## Overview

Context editing enables fine-grained runtime control over conversation curation. While [server-side compaction](server-side-compaction.md) is the primary strategy for most context management use cases, context editing is useful for scenarios requiring more specific control over what content is cleared.

## Core Strategies

### Tool Result Clearing

The `clear_tool_uses_20250919` strategy automatically clears tool results when conversation context grows beyond configured thresholds. This is particularly effective for agentic workflows with heavy tool use where older tool results (file contents, search results) are no longer needed once Claude has processed them.

**Key features:**
- Clears oldest tool results chronologically
- Replaces cleared results with placeholder text
- Optional clearing of both tool results and tool calls
- Configurable exclusion of specific tools
- Minimum clearing thresholds for cache efficiency

### Thinking Block Clearing

The `clear_thinking_20251015` strategy manages thinking blocks when [extended thinking](extended-thinking.md) is enabled. This provides control over thinking preservation—maintaining reasoning continuity versus saving context space.

**Default behavior:** When extended thinking is enabled without explicit configuration, the API automatically keeps only thinking blocks from the last assistant turn.

**Cache optimization:** To maximize cache hits, preserve all thinking blocks by setting `keep: "all"`.

## Technical Architecture

### Server-side Processing

Context editing is applied server-side before the prompt reaches Claude. Client applications maintain the full, unmodified conversation history and do not need to sync with the edited version. This design pattern ensures:

- No client state management complexity
- Consistent conversation history handling
- Transparent operation from client perspective

### Prompt Caching Interaction

Context editing's interaction with [prompt caching](prompt-caching.md) varies by strategy:

- **Tool result clearing**: Invalidates cached prompt prefixes when content is cleared, requiring new cache writes but enabling subsequent cache reuse
- **Thinking block clearing**: Preserves cache when thinking blocks are kept, invalidates when cleared

## Configuration Options

### Tool Result Clearing Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `trigger` | 100,000 input tokens | Threshold for activation |
| `keep` | 3 tool uses | Recent tool use/result pairs to preserve |
| `clear_at_least` | None | Minimum tokens to clear per activation |
| `exclude_tools` | None | Tool names to never clear |
| `clear_tool_inputs` | false | Whether to clear tool call parameters |

### Thinking Block Clearing Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `keep` | `{type: "thinking_turns", value: 1}` | Number of recent assistant turns with thinking blocks to preserve, or `"all"` |

## Model Support

Context editing is available on:
- Claude Opus 4.6, 4.5, 4.1, 4
- Claude Sonnet 4.6, 4.5, 4
- Claude Haiku 4.5

## Integration with Memory Tool

Context editing can be combined with the [memory tool](memory-tool.md) to preserve important information before clearing. When approaching clearing thresholds, Claude receives automatic warnings to save essential information to memory files, enabling:

- Preservation of important context before clearing
- Long-running workflows that exceed context limits
- On-demand access to previously cleared information

## Client-side Compaction (Legacy)

The SDKs provide client-side compaction through the `tool_runner` method, but [server-side compaction](server-side-compaction.md) is recommended for most use cases due to better integration complexity, token calculation accuracy, and no client-side limitations.

Client-side compaction works by:
1. Monitoring token usage after each response
2. Injecting summary prompts when thresholds are exceeded
3. Replacing full conversation history with generated summaries
4. Continuing from the summarized context

## Best Practices

### Trigger Configuration
- Set triggers based on your specific context requirements
- Use `clear_at_least` parameters to ensure cache invalidation is worthwhile
- Configure exclusions for tools containing critical persistent state

### Strategy Combination
- Thinking block clearing must be listed first when combining strategies
- Consider cache performance vs. context availability trade-offs
- Use token counting endpoint to preview clearing effects

### Memory Integration
- Enable memory tool before context limits are reached
- Design workflows that anticipate clearing and preserve state
- Use memory for information that spans beyond individual conversations

## Monitoring and Debugging

Context editing responses include `context_management` fields showing:
- Which edits were applied
- Number of items cleared (tool uses, thinking turns)
- Token savings achieved

The [token counting](token-counting.md) endpoint supports context management configuration for previewing clearing effects before execution.