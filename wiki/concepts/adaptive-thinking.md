---
explored: false
confidence: high
wiki_role: article
---

# Adaptive Thinking

Adaptive thinking is a feature that allows Claude to dynamically determine when and how much to use extended thinking based on the complexity of each request, without requiring manual token budget configuration.

## Overview

Adaptive thinking is the recommended approach for using extended thinking with Claude Opus 4.6 and Sonnet 4.6 models. Instead of manually setting a fixed `budget_tokens` value, adaptive thinking enables Claude to evaluate request complexity and allocate thinking resources accordingly.

## How It Works

In adaptive mode, thinking becomes optional for the model. Claude analyzes each request and determines:
- Whether extended thinking is necessary
- How much thinking to allocate based on problem complexity
- When to think between tool calls in agentic workflows

At the default `high` effort level, Claude almost always engages thinking. At lower effort levels, Claude may skip thinking for simpler problems to optimize for speed.

## Key Features

### Automatic Interleaved Thinking
Adaptive thinking automatically enables interleaved thinking, allowing Claude to think between tool calls. This makes it particularly effective for agentic workflows that require reasoning at multiple steps.

### Effort Parameter Integration
Adaptive thinking works with the effort parameter to provide soft guidance on thinking allocation:
- `max`: Always thinks with no constraints (Opus 4.6 only)
- `high`: Always thinks with deep reasoning
- `medium`: Moderate thinking, may skip simple queries
- `low`: Minimizes thinking for speed-critical tasks

## Implementation

To enable adaptive thinking, set `thinking.type` to `"adaptive"` in API requests:

```python
response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=16000,
    thinking={"type": "adaptive"},
    messages=[...]
)
```

### With Effort Control
```python
response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=16000,
    thinking={"type": "adaptive"},
    output_config={"effort": "medium"},
    messages=[...]
)
```

## Comparison with Manual Thinking

| Mode | Configuration | When to Use |
|------|--------------|-------------|
| Adaptive | `{"type": "adaptive"}` | Let Claude decide when/how much to think |
| Manual | `{"type": "enabled", "budget_tokens": N}` | Precise control over thinking costs |
| Disabled | Omit parameter | Lowest latency, no thinking |

Note: Manual mode with `budget_tokens` is deprecated on Opus 4.6 and Sonnet 4.6, though still functional.

## Cost and Performance Considerations

### Cost Control
- Use `max_tokens` as a hard limit on total output
- The `effort` parameter provides soft guidance on thinking allocation
- Higher effort levels may exhaust token budgets more quickly

### Prompt Caching
Consecutive requests using adaptive thinking preserve prompt cache breakpoints. However, switching between adaptive and enabled/disabled modes breaks cache breakpoints for messages.

### Tuning Behavior
Adaptive thinking behavior is promptable. You can add guidance to system prompts to influence when Claude chooses to think:

```
Extended thinking adds latency and should only be used when it
will meaningfully improve answer quality — typically for problems
that require multi-step reasoning. When in doubt, respond directly.
```

## Streaming Support

Adaptive thinking works seamlessly with streaming APIs. Thinking content is delivered via `thinking_delta` events, allowing real-time observation of Claude's reasoning process.

## Display Options

Like manual thinking, adaptive thinking supports different display modes:
- `"summarized"` (default): Returns summarized thinking content
- `"omitted"`: Returns empty thinking field for faster time-to-first-token

## Best Practices

1. **Use adaptive mode as default** for new implementations on supported models
2. **Combine with effort parameter** to guide thinking allocation
3. **Monitor token usage** at higher effort levels
4. **Preserve thinking blocks** in multi-turn conversations for tool use
5. **Test prompt-based tuning** before deploying thinking behavior modifications

## Migration from Manual Mode

When migrating from manual thinking mode:
1. Replace `{"type": "enabled", "budget_tokens": N}` with `{"type": "adaptive"}`
2. Use effort parameter instead of token budgets for control
3. Test performance on your specific workloads
4. Adjust `max_tokens` if needed for higher effort levels

Adaptive thinking represents a significant improvement in making extended thinking more accessible and effective for diverse AI workflows.