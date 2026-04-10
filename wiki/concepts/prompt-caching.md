---
explored: false
confidence: high
wiki_role: article
---

# Prompt Caching

Prompt caching optimizes API usage by allowing resuming from specific prefixes in prompts, significantly reducing processing time and costs for repetitive tasks or prompts with consistent elements.

## Overview

When you send a request with prompt caching enabled:

1. The system checks if a prompt prefix, up to a specified cache breakpoint, is already cached from a recent query
2. If found, it uses the cached version, reducing processing time and costs
3. Otherwise, it processes the full prompt and caches the prefix once the response begins

Prompt caching references the entire prompt - `tools`, `system`, and `messages` (in that order) up to and including the block designated with `cache_control`.

## Implementation Approaches

There are two ways to enable prompt caching:

### Automatic Caching

Add a single `cache_control` field at the top level of your request. The system automatically applies the cache breakpoint to the last cacheable block and moves it forward as conversations grow. Best for multi-turn conversations where the growing message history should be cached automatically.

```json
{
  "model": "claude-opus-4-6",
  "max_tokens": 1024,
  "cache_control": {"type": "ephemeral"},
  "system": "You are a helpful assistant that remembers our conversation.",
  "messages": [
    {"role": "user", "content": "My name is Alex. I work on machine learning."},
    {"role": "assistant", "content": "Nice to meet you, Alex! How can I help with your ML work today?"},
    {"role": "user", "content": "What did I say I work on?"}
  ]
}
```

### Explicit Cache Breakpoints

Place `cache_control` directly on individual content blocks for fine-grained control over exactly what gets cached. Useful when you need to cache different sections that change at different frequencies.

## Cache Mechanics

### Prefix Checking Algorithm

1. **Cache writes happen only at your breakpoint** - Marking a block with `cache_control` writes exactly one cache entry: a hash of the prefix ending at that block
2. **Cache reads look backward for entries** - The system computes the prefix hash at your breakpoint and checks for a matching cache entry. If none exists, it walks backward one block at a time
3. **The lookback window is 20 blocks** - The system checks at most 20 positions per breakpoint

### Cache Invalidation

The cache follows the hierarchy: `tools` → `system` → `messages`. Changes at each level invalidate that level and all subsequent levels:

- **Tool definitions** - Invalidates entire cache
- **Web search/Citations toggle** - Invalidates system and message caches
- **Speed setting changes** - Invalidates system and message caches
- **Tool choice changes** - Invalidates only message blocks
- **Images** - Invalidates message blocks
- **Thinking parameters** - Invalidates message blocks

## Pricing Structure

Prompt caching introduces a tiered pricing model with these multipliers:

- **5-minute cache write tokens**: 1.25x base input token price
- **1-hour cache write tokens**: 2x base input token price
- **Cache read tokens**: 0.1x base input token price

Example for Claude Opus 4.6:
- Base Input: $5/MTok
- 5m Cache Writes: $6.25/MTok
- 1h Cache Writes: $10/MTok
- Cache Hits: $0.50/MTok

## Cache Limitations

Minimum cacheable prompt lengths vary by model:
- Claude Opus 4.6, 4.5: 4096 tokens
- Claude Sonnet 4.6: 2048 tokens
- Claude Haiku 4.5: 4096 tokens
- Most other models: 1024-2048 tokens

Shorter prompts cannot be cached, even if marked with `cache_control`.

## Performance Tracking

Monitor cache performance using these API response fields:

- `cache_creation_input_tokens`: Tokens written to cache
- `cache_read_input_tokens`: Tokens retrieved from cache
- `input_tokens`: Tokens after the last cache breakpoint

Total input tokens = cache_read + cache_creation + input_tokens

## Best Practices

### Optimal Use Cases

- **Conversational agents**: Extended conversations with long instructions
- **Coding assistants**: Autocomplete and codebase Q&A
- **Large document processing**: Complete long-form material processing
- **Detailed instruction sets**: Extensive examples and procedures
- **Agentic tool use**: Multiple tool calls and iterative changes

### Strategic Guidelines

1. **Start with automatic caching** for multi-turn conversations
2. **Use explicit breakpoints** for different change frequencies
3. **Cache stable, reusable content** like system instructions
4. **Place cached content at prompt beginning**
5. **Position breakpoints on stable blocks** that stay identical across requests

### Common Pitfalls

- **Breakpoint on changing content**: Don't place `cache_control` on blocks that change every request (timestamps, per-request context)
- **Insufficient token count**: Ensure you meet minimum token thresholds
- **Inconsistent tool usage**: Changes to `tool_choice` or image presence invalidate cache

## Extended Cache Duration

By default, cache has a 5-minute lifetime. For scenarios requiring longer duration, use 1-hour cache at 2x cost:

```json
{"cache_control": {"type": "ephemeral", "ttl": "1h"}}
```

Best for:
- Prompts used less frequently than every 5 minutes
- Scenarios where latency is critical beyond 5 minutes
- Improving rate limit utilization

## Data Security

Prompt caching is eligible for Zero Data Retention (ZDR). Key-value cache representations and cryptographic hashes are held in memory only and not stored at rest. Caches are isolated between organizations, with workspace-level isolation coming February 5, 2026.