---
explored: false
confidence: high
wiki_role: article
---

# Tool Use

Tool use is a fundamental capability in Claude that allows the AI to call functions defined by developers or provided by Anthropic. Claude autonomously decides when to call tools based on user requests and tool descriptions, enabling sophisticated agent behaviors.

## Architecture Types

Tool use operates through two distinct execution models:

### Client Tools
- **Execution**: Run in the developer's application environment
- **Process**: Claude returns `stop_reason: "tool_use"` with structured tool calls, application executes operations, results sent back via `tool_result`
- **Examples**: User-defined functions, bash, text_editor
- **Control**: Full developer control over execution and security

### Server Tools
- **Execution**: Run on Anthropic's infrastructure
- **Process**: Results returned directly without developer handling
- **Examples**: web_search, code_execution, web_fetch, tool_search
- **Convenience**: Simplified integration but less control

## Implementation Example

```python
import anthropic

client = anthropic.Anthropic()
response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=1024,
    tools=[{"type": "web_search_20260209", "name": "web_search"}],
    messages=[{"role": "user", "content": "What's the latest on the Mars rover?"}],
)
print(response.content)
```

## Schema Enforcement

Strict tool use ensures Claude's tool calls exactly match defined schemas:
- Add `strict: true` to tool definitions
- Guarantees precise schema conformance
- Reduces parsing errors and improves reliability

## Performance Impact

Tool access provides substantial capability improvements:
- **LAB-Bench FigQA**: Scientific figure interpretation surpassing human baselines
- **SWE-bench**: Real-world software engineering task completion
- High-leverage primitive for autonomous agent development

## Cost Structure

Tool use pricing includes:
1. **Input tokens**: All content sent to model including `tools` parameter
2. **Output tokens**: Generated response content
3. **Server tool usage**: Additional charges for server-side tool execution

### Token Overhead

Automatic system prompts enable tool use with model-specific token costs:

| Model Generation | auto/none choice | any/tool choice |
|------------------|------------------|------------------|
| Claude 4.x series | 346 tokens | 313 tokens |
| Claude Haiku 3.5 | 264 tokens | 340 tokens |
| Claude 3.x series | 159-530 tokens | 235-340 tokens |

## Integration Patterns

### MCP Integration
- Connect to Model Context Protocol servers
- Standardized tool discovery and execution
- See MCP connector documentation for implementation

### Custom Tool Development
- Define tools with JSON schemas
- Handle tool calls in application logic
- Implement error handling and validation

## Architecture Considerations

Tool use enables the core agentic loop pattern where Claude can:
1. **Read** available tools and user requests
2. **Decide** which tools to invoke
3. **Execute** tool calls (client) or receive results (server)
4. **Evaluate** tool outputs
5. **Continue** with enhanced context

This capability transforms Claude from a conversational AI into an autonomous agent capable of complex task execution across diverse domains.