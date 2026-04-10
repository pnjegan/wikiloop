---
explored: false
confidence: high
wiki_role: article
---

# Claude Agent SDK Custom Tools

Custom tools extend Claude's capabilities by letting developers define functions that Claude can call during conversations. Using the Agent SDK's in-process MCP (Model Context Protocol) server, developers can give Claude access to databases, external APIs, domain-specific logic, or any other functionality their application requires.

## Core Components

A custom tool consists of four essential parts:

1. **Name** - A unique identifier Claude uses to call the tool
2. **Description** - What the tool does, which Claude reads to decide when to call it
3. **Input schema** - The arguments Claude must provide, defined as JSON Schema
4. **Handler** - The async function that executes when Claude calls the tool

## Tool Definition

Tools are defined using the `@tool` decorator (Python) or `tool()` helper (TypeScript):

### Python Example
```python
from claude_agent_sdk import tool, create_sdk_mcp_server

@tool(
    "get_temperature",
    "Get the current temperature at a location",
    {"latitude": float, "longitude": float},
)
async def get_temperature(args):
    # Implementation here
    return {
        "content": [{
            "type": "text",
            "text": f"Temperature: {temp}°F"
        }]
    }
```

### TypeScript Example
```typescript
import { tool, createSdkMcpServer } from "@anthropic-ai/claude-agent-sdk";
import { z } from "zod";

const getTemperature = tool(
    "get_temperature",
    "Get the current temperature at a location",
    {
        latitude: z.number().describe("Latitude coordinate"),
        longitude: z.number().describe("Longitude coordinate")
    },
    async (args) => {
        // Implementation here
        return {
            content: [{ type: "text", text: `Temperature: ${temp}°F` }]
        };
    }
);
```

## MCP Server Creation

Tools must be wrapped in an MCP server that runs in-process within your application:

```python
# Python
weather_server = create_sdk_mcp_server(
    name="weather",
    version="1.0.0",
    tools=[get_temperature],
)
```

```typescript
// TypeScript
const weatherServer = createSdkMcpServer({
    name: "weather",
    version: "1.0.0",
    tools: [getTemperature]
});
```

## Tool Registration and Access Control

Tools are registered with Claude through the `mcpServers` option in `query()`. The tool naming format follows the pattern: `mcp__{server_name}__{tool_name}`.

```python
options = ClaudeAgentOptions(
    mcp_servers={"weather": weather_server},
    allowed_tools=["mcp__weather__get_temperature"],
)
```

## Tool Annotations

Optional metadata can be added to describe tool behavior:

- `readOnlyHint` - Tool doesn't modify environment (enables parallel execution)
- `destructiveHint` - Tool may perform destructive updates
- `idempotentHint` - Repeated calls have no additional effect
- `openWorldHint` - Tool reaches systems outside the process

## Error Handling Patterns

Tools can handle errors in two ways:

1. **Uncaught exceptions** - Stop the agent loop entirely
2. **Controlled errors** - Return `isError: true` to continue the loop and let Claude react

```python
try:
    result = await api_call()
    return {"content": [{"type": "text", "text": result}]}
except Exception as e:
    return {
        "content": [{"type": "text", "text": f"Error: {e}"}],
        "is_error": True
    }
```

## Return Types

Tools can return three types of content:

- **Text blocks** - Standard text responses
- **Image blocks** - Base64-encoded images with MIME type
- **Resource blocks** - Content identified by URI for later reference

## Schema Design

### TypeScript
Uses Zod schemas with automatic type inference and field descriptions.

### Python
Supports both simple dict schemas (`{"param": type}`) and full JSON Schema dictionaries for complex validation including enums, ranges, and nested objects.

## Performance Considerations

- Each tool consumes context window space on every turn
- For large numbers of tools, use tool search to load on demand
- Mark read-only tools with `readOnlyHint: true` for parallel execution

## Permission System

Two layers control tool access:

1. **Availability layer** - `tools` option controls which built-ins appear
2. **Permission layer** - `allowedTools`/`disallowedTools` control execution approval

The system evaluates permissions before execution, with allowed tools running without prompts and disallowed tools being rejected.

## Integration with External Systems

Custom tools can integrate with:
- REST APIs and web services
- Databases and data stores
- File systems and local resources
- Third-party services and platforms
- Domain-specific business logic

This makes them a powerful bridge between Claude's reasoning capabilities and external systems or data sources.