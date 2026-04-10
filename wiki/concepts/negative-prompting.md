---
explored: false
confidence: low
wiki_role: article
---

# Negative Prompting

Negative prompting is a prompt engineering technique that significantly improves prompt quality by explicitly instructing the AI on what NOT to do or include in its response. This approach contrasts with traditional positive prompting, which focuses solely on desired behaviors and outputs.

## Core Concept

Negative prompting works by adding specific instructions that tell the model to avoid certain behaviors, patterns, or outputs. Rather than just describing what you want, you also explicitly describe what you don't want.

## Key Benefits

- **Quality Improvement**: Can reportedly achieve up to 10x improvement in prompt effectiveness
- **Reduced Unwanted Behaviors**: Helps eliminate common AI failure modes
- **More Precise Control**: Provides finer-grained control over model outputs
- **Enhanced Reliability**: Reduces variance in response quality

## How It Works

The technique leverages the model's understanding of negative instructions to:

1. Avoid common pitfalls and errors
2. Prevent unwanted response patterns
3. Exclude irrelevant or harmful content
4. Maintain focus on desired outcomes

## Implementation

Negative prompts typically include phrases like:
- "Do not..."
- "Avoid..."
- "Never..."
- "Don't include..."

## Impact on Prompt Engineering

This technique represents a significant evolution in prompt engineering methodology, moving beyond basic positive instruction to include explicit negative guidance. It challenges the traditional "basic prompting" approach by demonstrating that what you exclude is as important as what you include.

## Relationship to Other Techniques

Negative prompting can be combined with other prompt engineering strategies such as:
- Few-shot prompting
- Chain-of-thought reasoning
- Role-based prompting
- Constitutional AI approaches

## Considerations

- Requires careful balance to avoid over-constraining the model
- May need adjustment based on specific use cases
- Effectiveness may vary across different models and tasks