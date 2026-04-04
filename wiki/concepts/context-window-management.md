# Context Window Management

Context window management is the strategic practice of handling token capacity and memory limitations in Claude's API interactions. The context window represents the "working memory" that Claude can reference when generating responses, including all conversation history and the response itself.

## Core Concepts

### Context Window Definition
The context window is all text a language model can reference during response generation, functioning as working memory rather than training data. While larger context windows enable more complex prompts, increased token count leads to accuracy degradation known as *context rot*.

### Token Accumulation Patterns
- **Progressive accumulation**: Each conversation turn adds to the total token count
- **Linear growth**: Token usage grows linearly with conversation length
- **Complete preservation**: Previous turns are preserved entirely in standard operation

## Context Window Sizes by Model
- Claude Opus 4.6 and Sonnet 4.6: 1M tokens
- Other Claude models (including Sonnet 4.5, Sonnet 4, Haiku 4.5): 200k tokens
- Single request limits: 600 images/PDF pages (100 for 200k-token models)

## Extended Thinking Integration

When using extended thinking, token management follows specialized rules:
- Thinking tokens count toward context window during generation
- Previous thinking blocks are automatically stripped from subsequent turns
- Extended thinking tokens are billed only once as output tokens
- Effective context calculation: `context_window = (input_tokens - previous_thinking_tokens) + current_turn_tokens`

### Tool Use with Extended Thinking
Combining extended thinking with tool use requires careful token management:
- Complete thinking blocks must be preserved during tool use cycles
- Cryptographic signatures verify thinking block authenticity
- Modified thinking blocks cause API errors
- Claude 4 models support interleaved thinking between tool calls

## Context Awareness

Claude Sonnet 4.6, 4.5, and Haiku 4.5 feature context awareness—the ability to track remaining token budget throughout conversations.

### Implementation
```
<budget:token_budget>1000000</budget:token_budget>
```

After tool calls, Claude receives capacity updates:
```
<system_warning>Token usage: 35000/1000000; 965000 remaining</system_warning>
```

### Benefits
- Long-running agent sessions with sustained focus
- Multi-context-window workflow management
- Precise token allocation for complex tasks
- Task persistence until context exhaustion

## Management Strategies

### Server-side Compaction
The primary strategy for long-running conversations, providing automatic summarization of earlier conversation parts. Available in beta for Claude Opus 4.6 and Sonnet 4.6.

### Context Editing
Specialized strategies for specific use cases:
- **Tool result clearing**: Remove old tool results in agentic workflows
- **Thinking block clearing**: Manage thinking blocks with extended thinking

### Token Counting
Use the token counting API to estimate usage before sending messages, enabling proactive context window planning.

## Error Handling

Newer Claude models (starting with Sonnet 3.7) return validation errors when prompt and output tokens exceed context limits, rather than silently truncating. This provides predictable behavior but requires careful token management.

## Best Practices

### Multi-Session Workflows
- Design state artifacts for fast context recovery
- Implement memory tool multi-session patterns
- Create effective harnesses for long-running agents

### Context Optimization
- Curate context content strategically
- Prioritize relevant information over quantity
- Monitor token usage throughout conversations
- Plan for context transitions in multi-window workflows