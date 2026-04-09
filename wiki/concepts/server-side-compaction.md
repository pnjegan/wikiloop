---
explored: false
confidence: high
wiki_role: article
---

# Server-Side Compaction

Server-side compaction is Claude's built-in feature for automatically managing context in long-running conversations and agentic workflows by summarizing older content when approaching context window limits.

## Overview

Compaction extends effective context length by automatically replacing stale content with concise summaries when token thresholds are reached. This maintains focus and performance by keeping active context manageable while preserving conversation continuity.

## How It Works

1. **Detection**: When input tokens exceed the configured threshold (default: 150,000)
2. **Summarization**: Claude generates a summary of the current conversation
3. **Replacement**: Creates a `compaction` block containing the summary
4. **Continuation**: Proceeds with the response using compacted context

On subsequent requests, all content blocks prior to the `compaction` block are automatically ignored.

## Key Features

### Configurable Triggers
Set custom token thresholds for when compaction occurs:
- Minimum: 50,000 tokens
- Default: 150,000 tokens
- Type: `input_tokens`

### Custom Summarization
Replace the default summarization prompt with custom instructions tailored to your use case (e.g., preserving code snippets, technical decisions).

### Pause After Compaction
Enable `pause_after_compaction` to:
- Receive only the compaction block initially
- Add additional content (preserved messages, instructions)
- Continue with a follow-up request

### Streaming Support
Compaction blocks stream differently from text:
- Single `content_block_delta` with complete summary
- No intermediate streaming of compaction content

## Usage Patterns

### Basic Implementation
```python
response = client.beta.messages.create(
    betas=["compact-2026-01-12"],
    model="claude-opus-4-6",
    messages=messages,
    context_management={
        "edits": [{"type": "compact_20260112"}]
    }
)
# Append entire response (including compaction blocks)
messages.append({"role": "assistant", "content": response.content})
```

### Budget Control
Combine with compaction counting for total token budget enforcement:
```python
n_compactions = 0
TRIGGER_THRESHOLD = 100_000
TOTAL_BUDGET = 3_000_000

# Track compactions and estimate cumulative usage
if response.stop_reason == "compaction":
    n_compactions += 1
    if n_compactions * TRIGGER_THRESHOLD >= TOTAL_BUDGET:
        # Prompt wrap-up
```

### Preserving Recent Context
Use pause functionality to maintain recent exchanges:
```python
if response.stop_reason == "compaction":
    compaction_block = response.content[0]
    preserved = messages[-3:]  # Keep last 3 messages
    new_messages = [
        {"role": "assistant", "content": [compaction_block]}
    ] + preserved
```

## Integration Considerations

### Prompt Caching
Compaction works with prompt caching. Best practices:
- Add `cache_control` breakpoint at end of system prompt
- Cache compaction blocks with `ephemeral` cache control
- System prompt cache remains valid across compactions

### Usage Tracking
Compaction adds sampling iterations to billing:
```json
{
  "usage": {
    "input_tokens": 23000,
    "output_tokens": 1000,
    "iterations": [
      {"type": "compaction", "input_tokens": 180000, "output_tokens": 3500},
      {"type": "message", "input_tokens": 23000, "output_tokens": 1000}
    ]
  }
}
```

### Token Counting
The `/v1/messages/count_tokens` endpoint:
- Applies existing compaction blocks
- Does not trigger new compactions
- Returns both current and original token counts

## Supported Models

- Claude Opus 4.6 (`claude-opus-4-6`)
- Claude Sonnet 4.6 (`claude-sonnet-4-6`)

## Use Cases

### Ideal For
- Long-running chat conversations
- Task-oriented workflows with extensive tool use
- Agentic systems requiring extended context
- Multi-turn coding assistance

### Limitations
- Same model used for both summarization and response
- Beta feature requiring specific header
- Only available on latest model versions

## Best Practices

1. **Set appropriate thresholds** based on your use case and budget
2. **Use custom instructions** for domain-specific summarization needs
3. **Implement budget controls** for cost management in long workflows
4. **Combine with caching** for optimal performance
5. **Monitor usage patterns** through the iterations array
6. **Test compaction behavior** with representative conversations

## Technical Implementation

Compaction requires:
- Beta header: `anthropic-beta: compact-2026-01-12`
- Context management configuration in request
- Proper handling of compaction blocks in responses
- Updated message handling to include full response content

The feature automatically manages context window limits while preserving conversation continuity, making it essential for production agentic workflows and extended user interactions.