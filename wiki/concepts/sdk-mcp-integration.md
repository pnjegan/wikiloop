---
explored: false
confidence: high
wiki_role: article
---

# SDK MCP Integration

The Claude SDK provides native support for Model Context Protocol (MCP) integration, allowing AI agents to connect to external tools and data sources through standardized protocol interfaces. This integration enables querying databases, integrating with APIs like Slack and GitHub, and connecting to other services without custom tool implementations.

## Integration Types

MCP servers can run in three different modes within the SDK:

### Stdio Servers
Local processes that communicate via stdin/stdout. Used for MCP servers running on the same machine:

```javascript
mcpServers: {
  "filesystem": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/projects"]
  }
}
```

### HTTP/SSE Servers
Cloud-hosted MCP servers and remote APIs accessible via HTTP or Server-Sent Events:

```javascript
mcpServers: {
  "claude-code-docs": {
    "type": "http",
    "url": "https://code.claude.com/docs/mcp"
  }
}
```

### SDK MCP Servers
Custom tools defined directly in application code without separate server processes.

## Permission System

MCP tools require explicit permission through the `allowedTools` configuration. Tools follow the naming pattern `mcp__<server-name>__<tool-name>`.

```javascript
allowedTools: [
  "mcp__github__*", // All tools from github server
  "mcp__db__query", // Only query tool from db server
  "mcp__slack__send_message" // Specific tool from slack server
]
```

Wildcards (`*`) enable bulk permission grants for entire servers while maintaining security boundaries.

## Authentication Patterns

Credentials are passed through environment variables or headers:

### Environment Variables
```javascript
env: {
  "GITHUB_TOKEN": process.env.GITHUB_TOKEN
}
```

### HTTP Headers
```javascript
headers: {
  "Authorization": "Bearer your-token-here"
}
```

## Tool Search Optimization

Tool search is enabled by default to manage context window consumption. When many MCP tools are configured, the system withholds tool definitions from context and loads only those Claude needs for each turn.

## Error Handling

The SDK emits system messages with connection status information. Common failure modes include:

- Missing environment variables
- Server installation issues
- Invalid connection strings
- Network connectivity problems
- Permission misconfigurations

Connection failures can be detected through the `init` message status field before agent execution begins.

## Configuration Sources

MCP servers can be configured:
- Directly in code via the `mcpServers` option
- Through `.mcp.json` files loaded via `settingSources: ["project"]`

This dual configuration approach supports both programmatic and declarative setup patterns for different deployment scenarios.