---
explored: false
confidence: high
wiki_role: article
---

# Tool-Use Tutorial

A comprehensive tutorial for building tool-using agents with Claude, from simple single-turn interactions to production-ready agentic loops with error handling.

## Overview

This tutorial demonstrates the evolution from a basic tool call to a sophisticated agent through five "rings" of increasing complexity:

1. **Ring 1**: Single tool, single turn
2. **Ring 2**: The agentic loop
3. **Ring 3**: Multiple tools, parallel calls
4. **Ring 4**: Error handling
5. **Ring 5**: Tool Runner SDK abstraction

Each ring builds upon the previous one while remaining a complete, runnable program.

## Example Tool

The tutorial uses `create_calendar_event` as the primary example tool, featuring:
- Nested objects (recurrence settings)
- Arrays (attendees list)
- Optional fields
- Complex JSON Schema validation

This realistic schema demonstrates how Claude handles structured input beyond simple string parameters.

## Ring 1: Single Tool, Single Turn

The minimal tool-using program:

### Key Components
- Tool definition with JSON Schema
- Single user message with tool array
- Tool execution based on `tool_use` block
- Result returned via `tool_result` block
- `tool_use_id` matching for response correlation

### Expected Flow
1. Send user message with available tools
2. Claude responds with `stop_reason: "tool_use"`
3. Extract tool name, ID, and structured input
4. Execute tool function
5. Send result back with matching `tool_use_id`
6. Claude produces final natural language response

## Ring 2: The Agentic Loop

Adds the core agent pattern:

### Key Additions
- `while` loop based on `stop_reason`
- Persistent conversation history
- Multiple tool calls per session
- Continuous context preservation

### Loop Logic
```python
while response.stop_reason == "tool_use":
    # Execute tools
    # Append to conversation history
    # Request next turn
```

## Ring 3: Multiple Tools, Parallel Calls

Expands agent capabilities:

### New Features
- Multiple tool definitions (`list_calendar_events` added)
- Parallel tool execution within single response
- Processing all `tool_use` blocks in one iteration
- Batch result submission

### Parallel Processing Pattern
```python
tool_results = []
for block in response.content:
    if block.type == "tool_use":
        result = run_tool(block.name, block.input)
        tool_results.append(create_tool_result(block.id, result))
```

## Ring 4: Error Handling

Adds production-ready error management:

### Error Handling Strategy
- Try/catch around tool execution
- `is_error: true` flag for failed tools
- Error message returned as content
- Claude can retry with corrected input

### Error Response Format
```python
{
    "type": "tool_result",
    "tool_use_id": block.id,
    "content": str(exception),
    "is_error": True
}
```

## Ring 5: Tool Runner SDK Abstraction

Simplifies development with SDK abstractions:

### SDK Features
- **Python**: `@beta_tool` decorator with type hint inference
- **TypeScript**: `betaZodTool` with Zod schema validation
- Automatic loop management
- Built-in error handling
- Schema generation from function signatures

### Benefits
- Reduced code complexity (~50% fewer lines)
- Automatic conversation management
- Schema co-location with implementation
- Built-in best practices

## Key Concepts

### Tool Use Lifecycle
1. Tool definition with JSON Schema
2. User request with tools array
3. Claude analysis and tool selection
4. Structured tool call with parameters
5. Tool execution and result generation
6. Result feedback to Claude
7. Natural language response synthesis

### JSON Schema Design
- Use realistic nested structures
- Include optional and required fields
- Provide clear descriptions
- Specify format constraints (email, date-time)
- Define enums for restricted values

### Error Recovery Patterns
- Validation errors trigger retries
- Business logic errors prompt alternatives
- Resource limit errors suggest modifications
- Unknown tools generate clarification requests

## Production Considerations

### Conversation Management
- Maintain complete message history
- Preserve assistant responses
- Track tool call/result pairs
- Handle context window limits

### Security
- Validate tool inputs
- Sanitize tool outputs
- Implement rate limiting
- Log tool executions

### Performance
- Cache tool results when appropriate
- Optimize for parallel execution
- Monitor token usage
- Implement timeouts

## Integration Patterns

### Multi-Agent Orchestration
- Specialized tools per agent
- Cross-agent communication
- Shared context management
- Hierarchical task delegation

### External System Integration
- API client abstractions
- Authentication handling
- Data format transformations
- Error mapping

## Next Steps

After completing this tutorial:
1. Study schema design best practices
2. Explore Tool Runner SDK documentation
3. Implement error handling patterns
4. Build production monitoring
5. Design tool composition strategies

## Related Concepts

- **Agentic Loop**: Core agent execution pattern
- **Tool Design**: Best practices for tool interfaces
- **JSON Schema**: Schema definition standards
- **Error Handling**: Production error management
- **Parallel Tool Use**: Concurrent tool execution
- **Claude API**: Core API integration patterns