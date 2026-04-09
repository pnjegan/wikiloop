---
explored: false
confidence: high
wiki_role: article
---

# Effort Parameter

The effort parameter is a control mechanism in Claude that allows you to trade off between response thoroughness and token efficiency. It controls how eager Claude is about spending tokens when responding to requests, providing granular control over the balance between quality and cost.

## Overview

By default, Claude uses high effort, spending as many tokens as needed for excellent results. You can raise the effort level to `max` for absolute highest capability, or lower it to be more conservative with token usage, optimizing for speed and cost while accepting some reduction in capability.

The effort parameter is generally available on all supported models with no beta header required and is eligible for Zero Data Retention (ZDR).

## Model Support

The effort parameter is supported by:
- Claude Opus 4.6
- Claude Sonnet 4.6  
- Claude Opus 4.5

For Claude Opus 4.6 and Sonnet 4.6, effort replaces `budget_tokens` as the recommended way to control thinking depth when combined with adaptive thinking.

## Effort Levels

| Level | Description | Typical Use Case |
|-------|-------------|------------------|
| `max` | Absolute maximum capability with no token constraints (Opus 4.6 only) | Tasks requiring deepest possible reasoning and most thorough analysis |
| `high` | High capability (equivalent to default behavior) | Complex reasoning, difficult coding problems, agentic tasks |
| `medium` | Balanced approach with moderate token savings | Agentic tasks requiring balance of speed, cost, and performance |
| `low` | Most efficient with significant token savings | Simpler tasks needing best speed and lowest costs, such as subagents |

Effort is a behavioral signal, not a strict token budget. At lower effort levels, Claude will still think on sufficiently difficult problems, but less than at higher effort levels.

## Token Impact

The effort parameter affects **all tokens** in the response, including:
- Text responses and explanations
- Tool calls and function arguments
- Extended thinking (when enabled)

This comprehensive approach provides two major advantages:
1. Doesn't require thinking to be enabled to use
2. Can affect all token spend including tool calls

## Usage with Tool Use

When using tools, effort affects both explanations around tool calls and the tool calls themselves:

**Lower effort levels:**
- Combine multiple operations into fewer tool calls
- Make fewer tool calls overall
- Proceed directly to action without preamble
- Use terse confirmation messages

**Higher effort levels:**
- Make more tool calls
- Explain the plan before taking action
- Provide detailed summaries of changes
- Include comprehensive code comments

## Integration with Extended Thinking

Effort works alongside extended thinking with model-specific behaviors:

**Claude Opus 4.6:** Uses adaptive thinking where effort controls thinking depth. At `high` and `max` effort, Claude almost always thinks deeply. At lower levels, may skip thinking for simpler problems.

**Claude Sonnet 4.6:** Uses adaptive thinking with effort controlling thinking depth. Manual thinking with interleaved mode is deprecated but still functional.

**Claude Opus 4.5:** Uses manual thinking where effort works alongside the thinking token budget.

## Recommended Practices

### For Sonnet 4.6
Sonnet 4.6 defaults to `high` effort but explicit setting is recommended:
- **Medium effort (recommended default):** Best balance for most applications, suitable for agentic coding and tool-heavy workflows
- **Low effort:** For high-volume or latency-sensitive workloads, chat and non-coding use cases
- **High effort:** For tasks requiring maximum intelligence

### General Best Practices
1. **Set effort explicitly** - Don't rely on defaults
2. **Use low for speed-sensitive tasks** - When latency matters or tasks are straightforward
3. **Test your use case** - Impact varies by task type
4. **Consider dynamic effort** - Adjust based on task complexity

## Implementation

The effort parameter is set in the `output_config` field of API requests:

```json
{
  "model": "claude-opus-4-6",
  "max_tokens": 4096,
  "messages": [...],
  "output_config": {
    "effort": "medium"
  }
}
```

## Trade-offs

**Higher Effort:**
- More thorough analysis
- Better quality responses
- More token usage
- Higher latency
- Increased cost

**Lower Effort:**
- Faster responses
- Lower token usage
- Reduced cost
- Some capability reduction
- More concise outputs

The effort parameter provides a powerful mechanism for optimizing Claude's behavior based on specific use case requirements, enabling fine-tuned control over the quality-efficiency trade-off.