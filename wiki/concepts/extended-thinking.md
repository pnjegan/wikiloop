---
explored: false
confidence: high
wiki_role: article
---

# Extended Thinking

Extended thinking gives Claude enhanced reasoning capabilities for complex tasks, providing varying levels of transparency into its step-by-step thought process before delivering a final answer. It allows Claude to create internal reasoning blocks that are then incorporated into the final response.

## How Extended Thinking Works

When extended thinking is enabled, Claude creates `thinking` content blocks where it outputs its internal reasoning process. The API response includes these thinking blocks followed by text content blocks. For Claude Opus 4.6 and Claude Sonnet 4.6, adaptive thinking with the effort parameter is recommended over manual thinking mode.

## Supported Models

Extended thinking is supported across multiple Claude model versions:
- Claude Opus 4.6 (adaptive thinking recommended)
- Claude Opus 4.5, 4.1, and 4
- Claude Sonnet 4.6 (adaptive thinking recommended)
- Claude Sonnet 4.5, 4, and 3.7
- Claude Haiku 4.5

## Configuration

Extended thinking is configured using a `thinking` parameter with:
- `type`: Set to "enabled" for manual mode or "adaptive" for newer models
- `budget_tokens`: Maximum tokens for internal reasoning (deprecated for newer models)
- `display`: Controls how thinking content is returned ("summarized" or "omitted")

## Key Features

### Summarized Thinking
Claude 4 models return a summary of the full thinking process by default, providing intelligence benefits while preventing misuse. The full thinking tokens are billed but only the summary is returned.

### Thinking Display Control
The `display` field controls thinking content visibility:
- `"summarized"` (default): Returns thinking summaries
- `"omitted"`: Returns empty thinking fields with faster streaming

### Interleaved Thinking
With tool use, Claude can think between tool calls, enabling:
- Reasoning about tool results before next actions
- Chaining multiple tool calls with reasoning steps
- More sophisticated decision-making based on intermediate results

## Tool Use Integration

Extended thinking works with tool use but has specific requirements:
- Only supports `tool_choice: "auto"` or `tool_choice: "none"`
- Thinking blocks must be preserved during tool use conversations
- Entire assistant turns must operate in single thinking mode

## Context and Token Management

Thinking blocks affect context windows differently:
- Previous thinking blocks are stripped from context (except Claude Opus 4.5+)
- Current thinking counts toward `max_tokens` limit
- Thinking blocks must be preserved when using tools
- Starting with Claude Opus 4.5, thinking blocks are preserved by default

## Prompt Caching Considerations

Extended thinking has specific caching behavior:
- Thinking parameter changes invalidate message cache
- Thinking blocks count as input tokens when cached
- One-hour cache duration recommended for longer thinking sessions
- Cache invalidation amplified with interleaved thinking

## Best Practices

### Budget Optimization
- Start with minimum 1,024 tokens and increase incrementally
- Use larger budgets (16k+ tokens) for complex tasks
- Use batch processing for budgets above 32k tokens
- Monitor token usage for cost optimization

### Performance Considerations
- Expect longer response times due to additional processing
- Use streaming for requests with large token budgets
- Set `display: "omitted"` if not displaying thinking content
- Handle both thinking and text content blocks in streams

### Task Selection
Use extended thinking for:
- Mathematical reasoning and calculations
- Code analysis and generation
- Complex analytical tasks
- Multi-step problem solving

## Limitations

- Not compatible with temperature or top_k modifications
- Cannot use forced tool use
- No response pre-filling when thinking enabled
- Thinking budget changes invalidate cached prompts

## Security and Encryption

Thinking content is encrypted and returned in a `signature` field to verify authenticity when passed back to the API. Signatures are compatible across different Claude platforms.

## Pricing

Thinking incurs charges for:
- Tokens used during the thinking process (output tokens)
- Thinking blocks included in subsequent requests (input tokens)
- Standard text output tokens

Billed tokens represent the full thinking process, not just visible summarized content.