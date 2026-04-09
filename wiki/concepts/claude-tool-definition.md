---
explored: false
confidence: high
wiki_role: article
---

# Claude Tool Definition

Defining effective tools for Claude requires careful attention to schema design, descriptions, and output control. Tools enable Claude to interact with external systems and APIs in a structured, predictable way.

## Tool Specification Structure

Each tool definition includes four core components:
- **name**: Must match regex `^[a-zA-Z0-9\_-]{1,64}$`
- **description**: Detailed plaintext explanation of functionality and usage
- **input_schema**: JSON Schema object defining expected parameters
- **input_examples**: Optional array of example inputs for complex tools

## Best Practices for Tool Definitions

### Comprehensive Descriptions
The most critical factor in tool performance is extremely detailed descriptions. Include:
- What the tool does and when to use it
- Parameter meanings and behavioral effects
- Important limitations and caveats
- Context about what information is NOT returned

Aim for 3-4 sentences minimum per tool description.

### Tool Consolidation
Group related operations into fewer, more capable tools rather than creating separate tools for every action. Use an `action` parameter to distinguish between operations within a single tool.

### Meaningful Naming
Use namespaced prefixes for tools spanning multiple services (e.g., `github_list_prs`, `slack_send_message`) to reduce selection ambiguity.

### High-Signal Responses
Design tools to return only semantic, stable identifiers and fields Claude needs for reasoning. Avoid bloated responses that waste context.

## Input Examples

For complex tools with nested objects or format-sensitive parameters, provide concrete examples in the `input_examples` field. Examples must validate against the tool's schema and help Claude understand proper usage patterns.

## Output Control

The `tool_choice` parameter controls when and how Claude uses tools:
- `auto`: Claude decides whether to use tools (default)
- `any`: Claude must use one of the provided tools
- `tool`: Forces use of a specific tool
- `none`: Prevents tool usage

When `tool_choice` is `any` or `tool`, the API prefills the assistant message to force tool usage, preventing natural language responses before tool calls.

## Model Selection

Use Claude Opus 4.6 for complex tools and ambiguous queries - it handles multiple tools better and seeks clarification when needed. Claude Haiku works for straightforward tools but may infer missing parameters.

## System Prompt Integration

When tools are provided, Claude constructs a special system prompt that includes formatting instructions, tool definitions in JSON Schema format, and configuration details. This instructs the model on proper tool usage and provides necessary operational context.

## Related Concepts

- Tool responses should return semantic identifiers rather than opaque references
- Consolidation reduces selection ambiguity compared to many specialized tools
- Namespacing becomes critical when using tool search functionality