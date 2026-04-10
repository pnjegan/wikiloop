# Server Tools

Server tools are a set of features that allow users to interact with external services, such as web search and web fetch, in a secure and controlled manner.

## The server_tool_use block
The `server_tool_use` block is a JSON object that appears in Claude's response when a server-executed tool runs. Its `id` field uses the `srvtoolu_` prefix to distinguish it from client tool calls.

## Handling pause_turn
When using server tools like web search, the API may return a `pause_turn` stop reason, indicating that the API has paused a long-running turn. To handle the `pause_turn` stop reason, continue the conversation with the paused content and include the same tools in the continuation request to maintain functionality.

## ZDR and allowed_callers
The basic versions of web search and web fetch are eligible for Zero Data Retention (ZDR). To use a `_20260209` server tool with ZDR, disable dynamic filtering by setting `allowed_callers` to `["direct"]` on the tool.

## Domain filtering
Server tools that access the web accept `allowed_domains` and `blocked_domains` parameters to control which domains Claude can reach. When using domain filters, domains should not include the HTTP/HTTPS scheme, and subdomains are automatically included.

## Dynamic filtering with code execution
The `_20260209` versions of web search and web fetch use code execution internally to apply dynamic filters against search results. Including a standalone `code_execution` tool alongside `_20260209` versions of web tools creates two execution environments, which can confuse the model.

## Streaming server-tool events
Server-tool events stream as part of the normal SSE flow. The `server_tool_use` block and its result arrive as `content_block_start` and `content_block_delta` events.

## Batch requests
All server tools support batch processing.

## Next steps
Search the web and cite results. Retrieve content from specific URLs. Run Python in a sandboxed container. Discover and load tools on demand.