---
source: https://platform.claude.com/docs/en/agent-sdk/mcp.md
ingested_at: 2026-04-05T11:00:17.363901+00:00
file_type: url
word_count: 2387
compiled: true
compiled_at: 2026-04-11T12:47:26.757153+00:00
---

# [no-title]

# Connect to external tools with MCP
Configure MCP servers to extend your agent with external tools. Covers transport types, tool search for large tool sets, authentication, and error handling.
---
The [Model Context Protocol (MCP)](https://modelcontextprotocol.io/docs/getting-started/intro) is an open standard for connecting AI agents to external tools and data sources. With MCP, your agent can query databases, integrate with APIs like Slack and GitHub, and connect to other services without writing custom tool implementations.
MCP servers can run as local processes, connect over HTTP, or execute directly within your SDK application.
## Quickstart
This example connects to the [Claude Code documentation](https://code.claude.com/docs) MCP server using [HTTP transport](#httpsse-servers) and uses [`allowedTools`](#allow-mcp-tools) with a wildcard to permit all tools from the server.
```typescript TypeScript
import { query } from "@anthropic-ai/claude-agent-sdk";
for await (const message of query({
prompt: "Use the docs MCP server to explain what hooks are in Claude Code",
options: {
mcpServers: {
"claude-code-docs": {
type: "http",
url: "https://code.claude.com/docs/mcp"
}
},
allowedTools: ["mcp\_\_claude-code-docs\_\_\*"]
}
})) {
if (message.type === "result" && message.subtype === "success") {
console.log(message.result);
}
}
```
```python Python
import asyncio
from claude\_agent\_sdk import query, ClaudeAgentOptions, ResultMessage
async def main():
options = ClaudeAgentOptions(
mcp\_servers={
"claude-code-docs": {
"type": "http",
"url": "https://code.claude.com/docs/mcp",
}
},
allowed\_tools=["mcp\_\_claude-code-docs\_\_\*"],
)
async for message in query(
prompt="Use the docs MCP server to explain what hooks are in Claude Code",
options=options,
):
if isinstance(message, ResultMessage) and message.subtype == "success":
print(message.result)
asyncio.run(main())
```
The agent connects to the documentation server, searches for information about hooks, and returns the results.
## Add an MCP server
You can configure MCP servers in code when calling `query()`, or in a `.mcp.json` file loaded via [`settingSources`](#from-a-config-file).
### In code
Pass MCP servers directly in the `mcpServers` option:
```typescript TypeScript
import { query } from "@anthropic-ai/claude-agent-sdk";
for await (const message of query({
prompt: "List files in my project",
options: {
mcpServers: {
filesystem: {
command: "npx",
args: ["-y", "@modelcontextprotocol/server-filesystem", "/Users/me/projects"]
}
},
allowedTools: ["mcp\_\_filesystem\_\_\*"]
}
})) {
if (message.type === "result" && message.subtype === "success") {
console.log(message.result);
}
}
```
```python Python
import asyncio
from claude\_agent\_sdk import query, ClaudeAgentOptions, ResultMessage
async def main():
options = ClaudeAgentOptions(
mcp\_servers={
"filesystem": {
"command": "npx",
"args": [
"-y",
"@modelcontextprotocol/server-filesystem",
"/Users/me/projects",
],
}
},
allowed\_tools=["mcp\_\_filesystem\_\_\*"],
)
async for message in query(prompt="List files in my project", options=options):
if isinstance(message, ResultMessage) and message.subtype == "success":
print(message.result)
asyncio.run(main())
```
### From a config file
Create a `.mcp.json` file at your project root. The SDK does not load filesystem settings by default, so set `settingSources: ["project"]` (Python: `setting\_sources=["project"]`) in your options for the file to be picked up:
```json
{
"mcpServers": {
"filesystem": {
"command": "npx",
"args": ["-y", "@modelcontextprotocol/server-filesystem", "/Users/me/projects"]
}
}
}
```
## Allow MCP tools
MCP tools require explicit permission before Claude can use them. Without permission, Claude will see that tools are available but won't be able to call them.
### Tool naming convention
MCP tools follow the naming pattern `mcp\_\_\_\_`. For example, a GitHub server named `"github"` with a `list\_issues` tool becomes `mcp\_\_github\_\_list\_issues`.
### Grant access with allowedTools
Use `allowedTools` to specify which MCP tools Claude can use:
```typescript hidelines={1,-1}
const \_ = {
options: {
mcpServers: {
// your servers
},
allowedTools: [
"mcp\_\_github\_\_\*", // All tools from the github server
"mcp\_\_db\_\_query", // Only the query tool from db server
"mcp\_\_slack\_\_send\_message" // Only send\_message from slack server
]
}
};
```
Wildcards (`\*`) let you allow all tools from a server without listing each one individually.
\*\*Prefer `allowedTools` over permission modes for MCP access.\*\* `permissionMode: "acceptEdits"` does not auto-approve MCP tools (only file edits and filesystem Bash commands). `permissionMode: "bypassPermissions"` does auto-approve MCP tools but also disables all other safety prompts, which is broader than necessary. A wildcard in `allowedTools` grants exactly the MCP server you want and nothing more. See [Permission modes](/docs/en/agent-sdk/permissions#permission-modes) for a full comparison.
### Discover available tools
To see what tools an MCP server provides, check the server's documentation or connect to the server and inspect the `system` init message:
```typescript
for await (const message of query({ prompt: "...", options })) {
if (message.type === "system" && message.subtype === "init") {
console.log("Available MCP tools:", message.mcp\_servers);
}
}
```
## Transport types
MCP servers communicate with your agent using different transport protocols. Check the server's documentation to see which transport it supports:
- If the docs give you a \*\*command to run\*\* (like `npx @modelcontextprotocol/server-github`), use stdio
- If the docs give you a \*\*URL\*\*, use HTTP or SSE
- If you're building your own tools in code, use an SDK MCP server
### stdio servers
Local processes that communicate via stdin/stdout. Use this for MCP servers you run on the same machine:

```typescript TypeScript hidelines={1,-1}
const \_ = {
options: {
mcpServers: {
github: {
command: "npx",
args: ["-y", "@modelcontextprotocol/server-github"],
env: {
GITHUB\_TOKEN: process.env.GITHUB\_TOKEN
}
}
},
allowedTools: ["mcp\_\_github\_\_list\_issues", "mcp\_\_github\_\_search\_issues"]
}
};
```
```python Python
options = ClaudeAgentOptions(
mcp\_servers={
"github": {
"command": "npx",
"args": ["-y", "@modelcontextprotocol/server-github"],
"env": {"GITHUB\_TOKEN": os.environ["GITHUB\_TOKEN"]},
}
},
allowed\_tools=["mcp\_\_github\_\_list\_issues", "mcp\_\_github\_\_search\_issues"],
)
```

```json
{
"mcpServers": {
"github": {
"command": "npx",
"args": ["-y", "@modelcontextprotocol/server-github"],
"env": {
"GITHUB\_TOKEN": "${GITHUB\_TOKEN}"
}
}
}
}
```
### HTTP/SSE servers
Use HTTP or SSE for cloud-hosted MCP servers and remote APIs:

```typescript TypeScript hidelines={1,-1}
const \_ = {
options: {
mcpServers: {
"remote-api": {
type: "sse",
url: "https://api.example.com/mcp/sse",
headers: {
Authorization: `Bearer ${process.env.API\_TOKEN}`
}
}
},
allowedTools: ["mcp\_\_remote-api\_\_\*"]
}
};
```
```python Python
options = ClaudeAgentOptions(
mcp\_servers={
"remote-api": {
"type": "sse",
"url": "https://api.example.com/mcp/sse",
"headers": {"Authorization": f"Bearer {os.environ['API\_TOKEN']}"},
}
},
allowed\_tools=["mcp\_\_remote-api\_\_\*"],
)
```

```json
{
"mcpServers": {
"remote-api": {
"type": "sse",
"url": "https://api.example.com/mcp/sse",
"headers": {
"Authorization": "Bearer ${API\_TOKEN}"
}
}
}
}
```
For HTTP (non-streaming), use `"type": "http"` instead.
### SDK MCP servers
Define custom tools directly in your application code instead of running a separate server process. See the [custom tools guide](/docs/en/agent-sdk/custom-tools) for implementation details.
## MCP tool search
When you have many MCP tools configured, tool definitions can consume a significant portion of your context window. Tool search solves this by withholding tool definitions from context and loading only the ones Claude needs for each turn.
Tool search is enabled by default. See [Tool search](/docs/en/agent-sdk/tool-search) for configuration options and details.
For more detail, including best practices and using tool search with custom SDK tools, see the [tool search guide](/docs/en/agent-sdk/tool-search).
## Authentication
Most MCP servers require authentication to access external services. Pass credentials through environment variables in the server configuration.
### Pass credentials via environment variables
Use the `env` field to pass API keys, tokens, and other credentials to the MCP server:

```typescript TypeScript hidelines={1,-1}
const \_ = {
options: {
mcpServers: {
github: {
command: "npx",
args: ["-y", "@modelcontextprotocol/server-github"],
env: {
GITHUB\_TOKEN: process.env.GITHUB\_TOKEN
}
}
},
allowedTools: ["mcp\_\_github\_\_list\_issues"]
}
};
```
```python Python
options = ClaudeAgentOptions(
mcp\_servers={
"github": {
"command": "npx",
"args": ["-y", "@modelcontextprotocol/server-github"],
"env": {"GITHUB\_TOKEN": os.environ["GITHUB\_TOKEN"]},
}
},
allowed\_tools=["mcp\_\_github\_\_list\_issues"],
)
```

```json
{
"mcpServers": {
"github": {
"command": "npx",
"args": ["-y", "@modelcontextprotocol/server-github"],
"env": {
"GITHUB\_TOKEN": "${GITHUB\_TOKEN}"
}
}
}
}
```
The `${GITHUB\_TOKEN}` syntax expands environment variables at runtime.
See [List issues from a repository](#list-issues-from-a-repository) for a complete working example with debug logging.
### HTTP headers for remote servers
For HTTP and SSE servers, pass authentication headers directly in the server configuration:

```typescript TypeScript hidelines={1,-1}
const \_ = {
options: {
mcpServers: {
"secure-api": {
type: "http",
url: "https://api.example.com/mcp",
headers: {
Authorization: `Bearer ${process.env.API\_TOKEN}`
}
}
},
allowedTools: ["mcp\_\_secure-api\_\_\*"]
}
};
```
```python Python
options = ClaudeAgentOptions(
mcp\_servers={
"secure-api": {
"type": "http",
"url": "https://api.example.com/mcp",
"headers": {"Authorization": f"Bearer {os.environ['API\_TOKEN']}"},
}
},
allowed\_tools=["mcp\_\_secure-api\_\_\*"],
)
```

```json
{
"mcpServers": {
"secure-api": {
"type": "http",
"url": "https://api.example.com/mcp",
"headers": {
"Authorization": "Bearer ${API\_TOKEN}"
}
}
}
}
```
The `${API\_TOKEN}` syntax expands environment variables at runtime.
### OAuth2 authentication
The [MCP specification supports OAuth 2.1](https://modelcontextprotocol.io/specification/2025-03-26/basic/authorization) for authorization. The SDK doesn't handle OAuth flows automatically, but you can pass access tokens via headers after completing the OAuth flow in your application:
```typescript TypeScript
// After completing OAuth flow in your app
const accessToken = await getAccessTokenFromOAuthFlow();
const options = {
mcpServers: {
"oauth-api": {
type: "http",
url: "https://api.example.com/mcp",
headers: {
Authorization: `Bearer ${accessToken}`
}
}
},
allowedTools: ["mcp\_\_oauth-api\_\_\*"]
};
```
```python Python
# After completing OAuth flow in your app
access\_token = await get\_access\_token\_from\_oauth\_flow()
options = ClaudeAgentOptions(
mcp\_servers={
"oauth-api": {
"type": "http",
"url": "https://api.example.com/mcp",
"headers": {"Authorization": f"Bearer {access\_token}"},
}
},
allowed\_tools=["mcp\_\_oauth-api\_\_\*"],
)
```
## Examples
### List issues from a repository
This example connects to the [GitHub MCP server](https://github.com/modelcontextprotocol/servers/tree/main/src/github) to list recent issues. The example includes debug logging to verify the MCP connection and tool calls.
Before running, create a [GitHub personal access token](https://github.com/settings/tokens) with `repo` scope and set it as an environment variable:
```bash
export GITHUB\_TOKEN=ghp\_xxxxxxxxxxxxxxxxxxxx
```
```typescript TypeScript
import { query } from "@anthropic-ai/claude-agent-sdk";
for await (const message of query({
prompt: "List the 3 most recent issues in anthropics/claude-code",
options: {
mcpServers: {
github: {
command: "npx",
args: ["-y", "@modelcontextprotocol/server-github"],
env: {
GITHUB\_TOKEN: process.env.GITHUB\_TOKEN
}
}
},
allowedTools: ["mcp\_\_github\_\_list\_issues"]
}
})) {
// Verify MCP server connected successfully
if (message.type === "system" && message.subtype === "init") {
console.log("MCP servers:", message.mcp\_servers);
}
// Log when Claude calls an MCP tool
if (message.type === "assistant") {
for (const block of message.message.content) {
if (block.type === "tool\_use" && block.name.startsWith("mcp\_\_")) {
console.log("MCP tool called:", block.name);
}
}
}
// Print the final result
if (message.type === "result" && message.subtype === "success") {
console.log(message.result);
}
}
```
```python Python
import asyncio
import os
from claude\_agent\_sdk import (
query,
ClaudeAgentOptions,
ResultMessage,
SystemMessage,
AssistantMessage,
)
async def main():
options = ClaudeAgentOptions(
mcp\_servers={
"github": {
"command": "npx",
"args": ["-y", "@modelcontextprotocol/server-github"],
"env": {"GITHUB\_TOKEN": os.environ["GITHUB\_TOKEN"]},
}
},
allowed\_tools=["mcp\_\_github\_\_list\_issues"],
)
async for message in query(
prompt="List the 3 most recent issues in anthropics/claude-code",
options=options,
):
# Verify MCP server connected successfully
if isinstance(message, SystemMessage) and message.subtype == "init":
print("MCP servers:", message.data.get("mcp\_servers"))
# Log when Claude calls an MCP tool
if isinstance(message, AssistantMessage):
for block in message.content:
if hasattr(block, "name") and block.name.startswith("mcp\_\_"):
print("MCP tool called:", block.name)
# Print the final result
if isinstance(message, ResultMessage) and message.subtype == "success":
print(message.result)
asyncio.run(main())
```
### Query a database
This example uses the [Postgres MCP server](https://github.com/modelcontextprotocol/servers/tree/main/src/postgres) to query a database. The connection string is passed as an argument to the server. The agent automatically discovers the database schema, writes the SQL query, and returns the results:
```typescript TypeScript
import { query } from "@anthropic-ai/claude-agent-sdk";
// Connection string from environment variable
const connectionString = process.env.DATABASE\_URL;
for await (const message of query({
// Natural language query - Claude writes the SQL
prompt: "How many users signed up last week? Break it down by day.",
options: {
mcpServers: {
postgres: {
command: "npx",
// Pass connection string as argument to the server
args: ["-y", "@modelcontextprotocol/server-postgres", connectionString]
}
},
// Allow only read queries, not writes
allowedTools: ["mcp\_\_postgres\_\_query"]
}
})) {
if (message.type === "result" && message.subtype === "success") {
console.log(message.result);
}
}
```
```python Python
import asyncio
import os
from claude\_agent\_sdk import query, ClaudeAgentOptions, ResultMessage
async def main():
# Connection string from environment variable
connection\_string = os.environ["DATABASE\_URL"]
options = ClaudeAgentOptions(
mcp\_servers={
"postgres": {
"command": "npx",
# Pass connection string as argument to the server
"args": [
"-y",
"@modelcontextprotocol/server-postgres",
connection\_string,
],
}
},
# Allow only read queries, not writes
allowed\_tools=["mcp\_\_postgres\_\_query"],
)
# Natural language query - Claude writes the SQL
async for message in query(
prompt="How many users signed up last week? Break it down by day.",
options=options,
):
if isinstance(message, ResultMessage) and message.subtype == "success":
print(message.result)
asyncio.run(main())
```
## Error handling
MCP servers can fail to connect for various reasons: the server process might not be installed, credentials might be invalid, or a remote server might be unreachable.
The SDK emits a `system` message with subtype `init` at the start of each query. This message includes the connection status for each MCP server. Check the `status` field to detect connection failures before the agent starts working:
```typescript TypeScript
import { query } from "@anthropic-ai/claude-agent-sdk";
for await (const message of query({
prompt: "Process data",
options: {
mcpServers: {
"data-processor": dataServer
}
}
})) {
if (message.type === "system" && message.subtype === "init") {
const failedServers = message.mcp\_servers.filter((s) => s.status !== "connected");
if (failedServers.length > 0) {
console.warn("Failed to connect:", failedServers);
}
}
if (message.type === "result" && message.subtype === "error\_during\_execution") {
console.error("Execution failed");
}
}
```
```python Python
import asyncio
from claude\_agent\_sdk import query, ClaudeAgentOptions, SystemMessage, ResultMessage
async def main():
options = ClaudeAgentOptions(mcp\_servers={"data-processor": data\_server})
async for message in query(prompt="Process data", options=options):
if isinstance(message, SystemMessage) and message.subtype == "init":
failed\_servers = [
s
for s in message.data.get("mcp\_servers", [])
if s.get("status") != "connected"
]
if failed\_servers:
print(f"Failed to connect: {failed\_servers}")
if (
isinstance(message, ResultMessage)
and message.subtype == "error\_during\_execution"
):
print("Execution failed")
asyncio.run(main())
```
## Troubleshooting
### Server shows "failed" status
Check the `init` message to see which servers failed to connect:
```typescript
if (message.type === "system" && message.subtype === "init") {
for (const server of message.mcp\_servers) {
if (server.status === "failed") {
console.error(`Server ${server.name} failed to connect`);
}
}
}
```
Common causes:
- \*\*Missing environment variables\*\*: Ensure required tokens and credentials are set. For stdio servers, check the `env` field matches what the server expects.
- \*\*Server not installed\*\*: For `npx` commands, verify the package exists and Node.js is in your PATH.
- \*\*Invalid connection string\*\*: For database servers, verify the connection string format and that the database is accessible.
- \*\*Network issues\*\*: For remote HTTP/SSE servers, check the URL is reachable and any firewalls allow the connection.
### Tools not being called
If Claude sees tools but doesn't use them, check that you've granted permission with `allowedTools`:
```typescript hidelines={1,-1}
const \_ = {
options: {
mcpServers: {
// your servers
},
allowedTools: ["mcp\_\_servername\_\_\*"] // Required for Claude to use the tools
}
};
```
### Connection timeouts
The MCP SDK has a default timeout of 60 seconds for server connections. If your server takes longer to start, the connection will fail. For servers that need more startup time, consider:
- Using a lighter-weight server if available
- Pre-warming the server before starting your agent
- Checking server logs for slow initialization causes
## Related resources
- \*\*[Custom tools guide](/docs/en/agent-sdk/custom-tools)\*\*: Build your own MCP server that runs in-process with your SDK application
- \*\*[Permissions](/docs/en/agent-sdk/permissions)\*\*: Control which MCP tools your agent can use with `allowedTools` and `disallowedTools`
- \*\*[TypeScript SDK reference](/docs/en/agent-sdk/typescript)\*\*: Full API reference including MCP configuration options
- \*\*[Python SDK reference](/docs/en/agent-sdk/python)\*\*: Full API reference including MCP configuration options
- \*\*[MCP server directory](https://github.com/modelcontextprotocol/servers)\*\*: Browse available MCP servers for databases, APIs, and more