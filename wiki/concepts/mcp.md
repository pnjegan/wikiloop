# Model Context Protocol (MCP)

The Model Context Protocol (MCP) is an open standard for connecting AI agents to external tools and data sources. With MCP, your agent can query databases, integrate with APIs like Slack and GitHub, and connect to other services without writing custom tool implementations.

## Quickstart
This example connects to the Claude Code documentation MCP server using HTTP transport and uses `allowedTools` with a wildcard to permit all tools from the server.

## Adding an MCP Server
You can configure MCP servers in code when calling `query()`, or in a `.mcp.json` file loaded via `settingSources`.

### In Code
Pass MCP servers directly in the `mcpServers` option.

### From a Config File
Create a `.mcp.json` file at your project root.

## Allowing MCP Tools
MCP tools require explicit permission before Claude can use them. Without permission, Claude will see that tools are available but won't be able to call them.

### Tool Naming Convention
MCP tools follow the naming pattern `mcp___<server_name>___<tool_name>`.

### Grant Access with `allowedTools`
Use `allowedTools` to specify which MCP tools Claude can use.

## Transport Types
MCP servers communicate with your agent using different transport protocols.

### stdio Servers
Local processes that communicate via stdin/stdout.

### HTTP/SSE Servers
Use HTTP or SSE for cloud-hosted MCP servers and remote APIs.

### SDK MCP Servers
Define custom tools directly in your application code instead of running a separate server process.

## MCP Tool Search
Tool search solves the issue of tool definitions consuming a significant portion of your context window by withholding tool definitions from context and loading only the ones Claude needs for each turn.

## Authentication
Most MCP servers require authentication to access external services.

### Pass Credentials via Environment Variables
Use the `env` field to pass API keys, tokens, and other credentials to the MCP server.

## Examples
### List Issues from a Repository
This example connects to the GitHub MCP server to list recent issues.

### Query a Database
This example uses the Postgres MCP server to query a database.

## Error Handling
MCP servers can fail to connect for various reasons.

## Troubleshooting
### Server Shows 'Failed' Status
Check the `init` message to see which servers failed to connect.

### Tools Not Being Called
If Claude sees tools but doesn't use them, check that you've granted permission with `allowedTools`.

### Connection Timeouts
The MCP SDK has a default timeout of 60 seconds for server connections.

## Related Resources
- [Custom Tools Guide](/docs/en/agent-sdk/custom-tools)
- [Permissions](/docs/en/agent-sdk/permissions)
- [TypeScript SDK Reference](/docs/en/agent-sdk/typescript)
- [Python SDK Reference](/docs/en/agent-sdk/python)
- [MCP Server Directory](https://github.com/modelcontextprotocol/servers)
