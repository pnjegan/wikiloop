---
explored: false
confidence: high
wiki_role: article
---

# Chain-of-Thought Prompting

Chain-of-thought (CoT) prompting is a technique where language models are explicitly instructed to show their step-by-step reasoning process. This approach improves performance on complex reasoning tasks by breaking down multi-step problems into intermediate steps that can be followed and verified.

## Core Principles

Chain-of-thought prompting works by encouraging models to externalize their reasoning process rather than jumping directly to conclusions. The technique is particularly effective for:

- Mathematical reasoning and calculations
- Logical deduction problems
- Multi-step analysis tasks
- Complex decision-making scenarios

## Implementation Approaches

### Manual Chain-of-Thought

The traditional approach involves explicitly asking the model to think through problems step-by-step:

```
Think through this problem step by step:
<thinking>
[reasoning process]
</thinking>
<answer>
[final answer]
</answer>
```

### Automatic Thinking Capabilities

Modern models like Claude 4.6 offer adaptive thinking modes that automatically engage reasoning when beneficial:

- **Adaptive thinking**: The model dynamically decides when and how much to think based on problem complexity
- **Extended thinking**: Manual control over reasoning with token budgets
- **Interleaved thinking**: Reasoning that occurs between tool calls and actions

### Thinking Configuration

For Claude 4.6 models, thinking behavior can be controlled through API parameters:

```python
client.messages.create(
    model="claude-opus-4-6",
    thinking={"type": "adaptive"},
    output_config={"effort": "high"},
    messages=[{"role": "user", "content": "..."}]
)
```

## Best Practices

### Prompting for Effective Reasoning

1. **Use general instructions over prescriptive steps**: "Think thoroughly" often produces better reasoning than detailed step-by-step plans
2. **Include examples with reasoning**: Use `<thinking>` tags in few-shot examples to demonstrate the desired reasoning pattern
3. **Request self-verification**: Ask Claude to verify answers against test criteria to catch errors
4. **Balance thinking depth**: Use effort parameters to control the thoroughness of reasoning

### Managing Thinking Behavior

To optimize thinking usage:

```
Extended thinking adds latency and should only be used when it will meaningfully improve answer quality - typically for problems that require multi-step reasoning. When in doubt, respond directly.
```

For encouraging more structured reasoning:

```
After receiving tool results, carefully reflect on their quality and determine optimal next steps before proceeding. Use your thinking to plan and iterate based on this new information.
```

## Advantages and Trade-offs

### Benefits

- **Improved accuracy**: Explicit reasoning reduces errors in complex tasks
- **Transparency**: Visible reasoning process aids debugging and verification
- **Better calibration**: Models can assess their own confidence more accurately
- **Error detection**: Step-by-step approach makes mistakes easier to identify

### Considerations

- **Increased latency**: Thinking processes add time to responses
- **Token usage**: Extended reasoning consumes additional tokens
- **Potential overthinking**: Models may reason excessively on simple problems

## Migration from Extended Thinking

When moving from extended thinking with budget_tokens to adaptive thinking:

```python
# Before (extended thinking)
client.messages.create(
    model="claude-sonnet-4-5-20250929",
    thinking={"type": "enabled", "budget_tokens": 32000},
    messages=[{"role": "user", "content": "..."}]
)

# After (adaptive thinking)
client.messages.create(
    model="claude-opus-4-6",
    thinking={"type": "adaptive"},
    output_config={"effort": "high"},
    messages=[{"role": "user", "content": "..."}]
)
```

## Applications

Chain-of-thought prompting is particularly valuable for:

- **Agentic workflows**: Multi-step tool use and decision making
- **Complex coding tasks**: Architecture decisions and debugging
- **Research and analysis**: Information synthesis and verification
- **Mathematical problem solving**: Step-by-step calculations
- **Long-horizon reasoning**: Tasks spanning multiple context windows

The technique represents a fundamental shift from treating language models as simple input-output systems to leveraging their capacity for structured reasoning and self-reflection.