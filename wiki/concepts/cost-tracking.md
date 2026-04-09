---
explored: false
confidence: high
wiki_role: article
---

# Cost Tracking

Cost tracking in the Claude Agent SDK enables developers to monitor token usage, calculate costs, and understand resource consumption across single queries and multi-step conversations.

## Overview

The Claude Agent SDK provides detailed token usage information for each interaction with Claude. Cost tracking operates at three distinct scopes:

- **Query call**: One invocation of the SDK's `query()` function, potentially involving multiple steps
- **Step**: A single request/response cycle within a query call
- **Session**: A series of query calls linked by session ID using the `resume` option

## Token Usage Patterns

The SDK reports usage differently across TypeScript and Python implementations but exposes identical underlying data:

### TypeScript
- Per-step breakdowns on assistant messages (`message.message.id`, `message.message.usage`)
- Per-model cost via `modelUsage` on result messages
- Cumulative totals on result messages

### Python
- Per-step breakdowns on assistant messages (`message.usage`, `message.message_id`)
- Per-model cost via `model_usage` on result messages
- Accumulated totals on result messages (`total_cost_usd` and `usage` dict)

## Parallel Tool Usage Deduplication

When Claude uses multiple tools in parallel, all messages in that turn share the same ID. This creates duplicate usage reports that must be deduplicated by message ID to avoid inflated cost calculations.

```typescript
const seenIds = new Set();
let totalInputTokens = 0;
let totalOutputTokens = 0;

for await (const message of query({ prompt: "Summarize this project" })) {
  if (message.type === "assistant") {
    const msgId = message.message.id;
    if (!seenIds.has(msgId)) {
      seenIds.add(msgId);
      totalInputTokens += message.message.usage.input_tokens;
      totalOutputTokens += message.message.usage.output_tokens;
    }
  }
}
```

## Cache Token Accounting

The Agent SDK automatically implements prompt caching to reduce costs. Usage objects include cache-specific fields:

- `cache_creation_input_tokens`: Tokens used to create new cache entries (higher rate)
- `cache_read_input_tokens`: Tokens read from existing cache entries (reduced rate)

These cache tokens are charged at different rates than standard input tokens and should be tracked separately for accurate cost analysis.

## Multi-Query Cost Accumulation

Each `query()` call returns its own `total_cost_usd`. The SDK does not provide session-level totals, requiring applications to manually accumulate costs across multiple calls.

## Error Handling and Edge Cases

### Failed Conversations
Both success and error result messages include usage data. Failed conversations still consume tokens up to the point of failure.

### Output Token Discrepancies
Rare inconsistencies in `output_tokens` values for messages with the same ID should be resolved by:
1. Using the highest value (typically from the final message)
2. Verifying against the authoritative `total_cost_usd` in result messages
3. Reporting inconsistencies to the development team

## Cost Optimization Strategies

- Monitor per-model usage to identify expensive operations
- Leverage automatic prompt caching for repeated content
- Track cache hit rates to understand caching effectiveness
- Accumulate session-level costs for budget management
- Deduplicate parallel tool usage to avoid double-counting