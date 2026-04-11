---
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool.md
ingested_at: 2026-04-05T11:00:52.510643+00:00
file_type: url
word_count: 2894
compiled: true
compiled_at: 2026-04-11T02:02:11.818500+00:00
---

# [no-title]

# Tool search tool
---
The tool search tool enables Claude to work with hundreds or thousands of tools by dynamically discovering and loading them on-demand. Instead of loading all tool definitions into the context window upfront, Claude searches your tool catalog (including tool names, descriptions, argument names, and argument descriptions) and loads only the tools it needs.
This approach solves two problems that compound quickly as tool libraries scale:
- \*\*Context bloat:\*\* Tool definitions eat into your context budget fast. A typical multi-server setup (GitHub, Slack, Sentry, Grafana, Splunk) can consume ~55k tokens in definitions before Claude does any actual work. Tool search typically reduces this by over 85%, loading only the 3–5 tools Claude actually needs for a given request.
- \*\*Tool selection accuracy:\*\* Claude's ability to correctly pick the right tool degrades significantly once you exceed 30–50 available tools. By surfacing a focused set of relevant tools on demand, tool search keeps selection accuracy high even across thousands of tools.
For background on the scaling challenges that tool search solves, see [Advanced tool use](https://www.anthropic.com/engineering/advanced-tool-use). Tool search's on-demand loading is also an instance of the broader just-in-time retrieval principle described in [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents).
Although this is provided as a server-side tool, you can also implement your own client-side tool search functionality. See [Custom tool search implementation](#custom-tool-search-implementation) for details.
Share feedback on this feature through the [feedback form](https://forms.gle/MhcGFFwLxuwnWTkYA).

This feature qualifies for [Zero Data Retention (ZDR)](/docs/en/build-with-claude/api-and-data-retention) with limited technical retention. See the [Data retention](#data-retention) section for details on what is retained and why.

On Amazon Bedrock, server-side tool search is available only via the [invoke
API](https://docs.aws.amazon.com/bedrock/latest/userguide/bedrock-runtime\_example\_bedrock-runtime\_InvokeModel\_AnthropicClaude\_section.html),
not the converse API.
You can also implement [client-side tool search](#custom-tool-search-implementation) by returning `tool\_reference` blocks from your own search implementation.
## How tool search works
There are two tool search variants:
- \*\*Regex\*\* (`tool\_search\_tool\_regex\_20251119`): Claude constructs regex patterns to search for tools
- \*\*BM25\*\* (`tool\_search\_tool\_bm25\_20251119`): Claude uses natural language queries to search for tools
When you enable the tool search tool:
1. You include a tool search tool (e.g., `tool\_search\_tool\_regex\_20251119` or `tool\_search\_tool\_bm25\_20251119`) in your tools list
2. You provide all tool definitions with `defer\_loading: true` for tools that shouldn't be loaded immediately
3. Claude sees only the tool search tool and any non-deferred tools initially
4. When Claude needs additional tools, it searches using a tool search tool
5. The API returns 3-5 most relevant `tool\_reference` blocks
6. These references are automatically expanded into full tool definitions
7. Claude selects from the discovered tools and invokes them
This keeps your context window efficient while maintaining high tool selection accuracy.
## Quick start
Here's a simple example with deferred tools:
```bash Shell
curl https://api.anthropic.com/v1/messages \
--header "x-api-key: $ANTHROPIC\_API\_KEY" \
--header "anthropic-version: 2023-06-01" \
--header "content-type: application/json" \
--data '{
"model": "claude-opus-4-6",
"max\_tokens": 2048,
"messages": [
{
"role": "user",
"content": "What is the weather in San Francisco?"
}
],
"tools": [
{
"type": "tool\_search\_tool\_regex\_20251119",
"name": "tool\_search\_tool\_regex"
},
{
"name": "get\_weather",
"description": "Get the weather at a specific location",
"input\_schema": {
"type": "object",
"properties": {
"location": {"type": "string"},
"unit": {
"type": "string",
"enum": ["celsius", "fahrenheit"]
}
},
"required": ["location"]
},
"defer\_loading": true
},
{
"name": "search\_files",
"description": "Search through files in the workspace",
"input\_schema": {
"type": "object",
"properties": {
"query": {"type": "string"},
"file\_types": {
"type": "array",
"items": {"type": "string"}
}
},
"required": ["query"]
},
"defer\_loading": true
}
]
}'
```
```python Python hidelines={1..2}
import anthropic
client = anthropic.Anthropic()
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=2048,
messages=[{"role": "user", "content": "What is the weather in San Francisco?"}],
tools=[
{"type": "tool\_search\_tool\_regex\_20251119", "name": "tool\_search\_tool\_regex"},
{
"name": "get\_weather",
"description": "Get the weather at a specific location",
"input\_schema": {
"type": "object",
"properties": {
"location": {"type": "string"},
"unit": {"type": "string", "enum": ["celsius", "fahrenheit"]},
},
"required": ["location"],
},
"defer\_loading": True,
},
{
"name": "search\_files",
"description": "Search through files in the workspace",
"input\_schema": {
"type": "object",
"properties": {
"query": {"type": "string"},
"file\_types": {"type": "array", "items": {"type": "string"}},
},
"required": ["query"],
},
"defer\_loading": True,
},
],
)
print(response)
```
```typescript TypeScript hidelines={1..5,-3..-1}
import Anthropic from "@anthropic-ai/sdk";
const client = new Anthropic();
async function main() {
const response = await client.messages.create({
model: "claude-opus-4-6",
max\_tokens: 2048,
messages: [
{
role: "user",
content: "What is the weather in San Francisco?"
}
],
tools: [
{
type: "tool\_search\_tool\_regex\_20251119",
name: "tool\_search\_tool\_regex"
},
{
name: "get\_weather",
description: "Get the weather at a specific location",
input\_schema: {
type: "object" as const,
properties: {
location: { type: "string" },
unit: {
type: "string",
enum: ["celsius", "fahrenheit"]
}
},
required: ["location"]
},
defer\_loading: true
},
{
name: "search\_files",
description: "Search through files in the workspace",
input\_schema: {
type: "object" as const,
properties: {
query: { type: "string" },
file\_types: {
type: "array",
items: { type: "string" }
}
},
required: ["query"]
},
defer\_loading: true
}
]
});
console.log(JSON.stringify(response, null, 2));
}
main();
```
```csharp C#
using System;
using System.Text.Json;
using System.Threading.Tasks;
using Anthropic;
using Anthropic.Models.Messages;
class Program
{
static async Task Main(string[] args)
{
AnthropicClient client = new();
var parameters = new MessageCreateParams
{
Model = Model.ClaudeOpus4\_6,
MaxTokens = 2048,
Messages = [
new() {
Role = Role.User,
Content = "What is the weather in San Francisco?"
}
],
Tools = [
new ToolUnion(new ToolSearchToolRegex20251119
{
Type = ToolSearchToolRegex20251119Type.ToolSearchToolRegex20251119
}),
new ToolUnion(new Tool()
{
Name = "get\_weather",
Description = "Get the weather at a specific location",
InputSchema = new InputSchema()
{
Properties = new Dictionary
{
["location"] = JsonSerializer.SerializeToElement(new { type = "string" }),
["unit"] = JsonSerializer.SerializeToElement(new { type = "string", @enum = new[] { "celsius", "fahrenheit" } }),
},
Required = ["location"],
},
DeferLoading = true,
}),
new ToolUnion(new Tool()
{
Name = "search\_files",
Description = "Search through files in the workspace",
InputSchema = new InputSchema()
{
Properties = new Dictionary
{
["query"] = JsonSerializer.SerializeToElement(new { type = "string" }),
["file\_types"] = JsonSerializer.SerializeToElement(new { type = "array", items = new { type = "string" } }),
},
Required = ["query"],
},
DeferLoading = true,
}),
]
};
var message = await client.Messages.Create(parameters);
Console.WriteLine(message);
}
}
```
```go Go hidelines={1..11,-1}
package main
import (
"context"
"fmt"
"log"
"github.com/anthropics/anthropic-sdk-go"
)
func main() {
client := anthropic.NewClient()
response, err := client.Messages.New(context.TODO(), anthropic.MessageNewParams{
Model: anthropic.ModelClaudeOpus4\_6,
MaxTokens: 2048,
Messages: []anthropic.MessageParam{
anthropic.NewUserMessage(anthropic.NewTextBlock("What is the weather in San Francisco?")),
},
Tools: []anthropic.ToolUnionParam{
{OfToolSearchToolRegex20251119: &anthropic.ToolSearchToolRegex20251119Param{
Type: anthropic.ToolSearchToolRegex20251119TypeToolSearchToolRegex20251119,
}},
{OfTool: &anthropic.ToolParam{
Name: "get\_weather",
Description: anthropic.String("Get the weather at a specific location"),
InputSchema: anthropic.ToolInputSchemaParam{
Properties: map[string]any{
"location": map[string]any{"type": "string"},
"unit": map[string]any{
"type": "string",
"enum": []string{"celsius", "fahrenheit"},
},
},
Required: []string{"location"},
},
DeferLoading: anthropic.Bool(true),
}},
{OfTool: &anthropic.ToolParam{
Name: "search\_files",
Description: anthropic.String("Search through files in the workspace"),
InputSchema: anthropic.ToolInputSchemaParam{
Properties: map[string]any{
"query": map[string]any{"type": "string"},
"file\_types": map[string]any{"type": "array", "items": map[string]any{"type": "string"}},
},
Required: []string{"query"},
},
DeferLoading: anthropic.Bool(true),
}},
},
})
if err != nil {
log.Fatal(err)
}
fmt.Println(response)
}
```
```java Java hidelines={1..8,10..14,-2..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.core.JsonValue;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.Model;
import com.anthropic.models.messages.Tool;
import com.anthropic.models.messages.Tool.InputSchema;
import com.anthropic.models.messages.ToolSearchToolRegex20251119;
import java.util.List;
import java.util.Map;
public class ToolSearchExample {
public static void main(String[] args) {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
InputSchema weatherSchema = InputSchema.builder()
.properties(JsonValue.from(Map.of(
"location", Map.of("type", "string"),
"unit", Map.of(
"type", "string",
"enum", List.of("celsius", "fahrenheit")
)
)))
.putAdditionalProperty("required", JsonValue.from(List.of("location")))
.build();
InputSchema searchSchema = InputSchema.builder()
.properties(JsonValue.from(Map.of(
"query", Map.of("type", "string"),
"file\_types", Map.of(
"type", "array",
"items", Map.of("type", "string")
)
)))
.putAdditionalProperty("required", JsonValue.from(List.of("query")))
.build();
MessageCreateParams params = MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(2048L)
.addUserMessage("What is the weather in San Francisco?")
.addTool(ToolSearchToolRegex20251119.builder()
.type(ToolSearchToolRegex20251119.Type.TOOL\_SEARCH\_TOOL\_REGEX\_20251119)
.build())
.addTool(Tool.builder()
.name("get\_weather")
.description("Get the weather at a specific location")
.inputSchema(weatherSchema)
.deferLoading(true)
.build())
.addTool(Tool.builder()
.name("search\_files")
.description("Search through files in the workspace")
.inputSchema(searchSchema)
.deferLoading(true)
.build())
.build();
Message response = client.messages().create(params);
System.out.println(response);
}
}
```
```php PHP hidelines={1..4}
messages->create(
maxTokens: 2048,
messages: [
['role' => 'user', 'content' => 'What is the weather in San Francisco?'],
],
model: 'claude-opus-4-6',
tools: [
[
'type' => 'tool\_search\_tool\_regex\_20251119',
'name' => 'tool\_search\_tool\_regex',
],
[
'name' => 'get\_weather',
'description' => 'Get the weather at a specific location',
'input\_schema' => [
'type' => 'object',
'properties' => [
'location' => ['type' => 'string'],
'unit' => [
'type' => 'string',
'enum' => ['celsius', 'fahrenheit'],
],
],
'required' => ['location'],
],
'defer\_loading' => true,
],
[
'name' => 'search\_files',
'description' => 'Search through files in the workspace',
'input\_schema' => [
'type' => 'object',
'properties' => [
'query' => ['type' => 'string'],
'file\_types' => [
'type' => 'array',
'items' => ['type' => 'string'],
],
],
'required' => ['query'],
],
'defer\_loading' => true,
],
],
);
echo $message;
```
```ruby Ruby hidelines={1..2}
require "anthropic"
client = Anthropic::Client.new
message = client.messages.create(
model: "claude-opus-4-6",
max\_tokens: 2048,
messages: [
{ role: "user", content: "What is the weather in San Francisco?" }
],
tools: [
{
type: "tool\_search\_tool\_regex\_20251119",
name: "tool\_search\_tool\_regex"
},
{
name: "get\_weather",
description: "Get the weather at a specific location",
input\_schema: {
type: "object",
properties: {
location: { type: "string" },
unit: {
type: "string",
enum: ["celsius", "fahrenheit"]
}
},
required: ["location"]
},
defer\_loading: true
},
{
name: "search\_files",
description: "Search through files in the workspace",
input\_schema: {
type: "object",
properties: {
query: { type: "string" },
file\_types: {
type: "array",
items: { type: "string" }
}
},
required: ["query"]
},
defer\_loading: true
}
]
)
puts message
```
## Tool definition
The tool search tool has two variants:
```json JSON
{
"type": "tool\_search\_tool\_regex\_20251119",
"name": "tool\_search\_tool\_regex"
}
```
```json JSON
{
"type": "tool\_search\_tool\_bm25\_20251119",
"name": "tool\_search\_tool\_bm25"
}
```
\*\*Regex variant query format: Python regex, NOT natural language\*\*
When using `tool\_search\_tool\_regex\_20251119`, Claude constructs regex patterns using Python's `re.search()` syntax, not natural language queries. Common patterns:
- `"weather"` - matches tool names/descriptions containing "weather"
- `"get\_.\*\_data"` - matches tools like `get\_user\_data`, `get\_weather\_data`
- `"database.\*query|query.\*database"` - OR patterns for flexibility
- `"(?i)slack"` - case-insensitive search
Maximum query length: 200 characters

\*\*BM25 variant query format: Natural language\*\*
When using `tool\_search\_tool\_bm25\_20251119`, Claude uses natural language queries to search for tools.
### Deferred tool loading
Mark tools for on-demand loading by adding `defer\_loading: true`:
```json JSON
{
"name": "get\_weather",
"description": "Get current weather for a location",
"input\_schema": {
"type": "object",
"properties": {
"location": { "type": "string" },
"unit": { "type": "string", "enum": ["celsius", "fahrenheit"] }
},
"required": ["location"]
},
"defer\_loading": true
}
```
\*\*Key points:\*\*
- Tools without `defer\_loading` are loaded into context immediately
- Tools with `defer\_loading: true` are only loaded when Claude discovers them via search
- The tool search tool itself should \*\*never\*\* have `defer\_loading: true`
- Keep your 3-5 most frequently used tools as non-deferred for optimal performance
Both tool search variants (`regex` and `bm25`) search tool names, descriptions, argument names, and argument descriptions.
\*\*How deferral works internally:\*\* Deferred tools are not included in the system-prompt prefix. When the model discovers a deferred tool through tool search, the tool definition is appended inline as a `tool\_reference` block in the conversation. The prefix is untouched, so prompt caching is preserved. The grammar for strict mode builds from the full toolset, so `defer\_loading` and strict mode compose without grammar recompilation.
## Response format
When Claude uses the tool search tool, the response includes new block types:
```json JSON
{
"role": "assistant",
"content": [
{
"type": "text",
"text": "I'll search for tools to help with the weather information."
},
{
"type": "server\_tool\_use",
"id": "srvtoolu\_01ABC123",
"name": "tool\_search\_tool\_regex",
"input": {
"query": "weather"
}
},
{
"type": "tool\_search\_tool\_result",
"tool\_use\_id": "srvtoolu\_01ABC123",
"content": {
"type": "tool\_search\_tool\_search\_result",
"tool\_references": [{ "type": "tool\_reference", "tool\_name": "get\_weather" }]
}
},
{
"type": "text",
"text": "I found a weather tool. Let me get the weather for San Francisco."
},
{
"type": "tool\_use",
"id": "toolu\_01XYZ789",
"name": "get\_weather",
"input": { "location": "San Francisco", "unit": "fahrenheit" }
}
],
"stop\_reason": "tool\_use"
}
```
### Understanding the response
- \*\*`server\_tool\_use`:\*\* Indicates Claude is invoking the tool search tool
- \*\*`tool\_search\_tool\_result`:\*\* Contains the search results with a nested `tool\_search\_tool\_search\_result` object
- \*\*`tool\_references`:\*\* Array of `tool\_reference` objects pointing to discovered tools
- \*\*`tool\_use`:\*\* Claude invoking the discovered tool
The `tool\_reference` blocks are automatically expanded into full tool definitions before being shown to Claude. You don't need to handle this expansion yourself. It happens automatically in the API as long as you provide all matching tool definitions in the `tools` parameter.
## MCP integration
For configuring `mcp\_toolset` with `defer\_loading`, see [MCP connector](/docs/en/agents-and-tools/mcp-connector).
## Custom tool search implementation
You can implement your own tool search logic (e.g., using embeddings or semantic search) by returning `tool\_reference` blocks from a custom tool. When Claude calls your custom search tool, return a standard `tool\_result` with `tool\_reference` blocks in the content array:
```json JSON
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_your\_tool\_id",
"content": [{ "type": "tool\_reference", "tool\_name": "discovered\_tool\_name" }]
}
```
Every tool referenced must have a corresponding tool definition in the top-level `tools` parameter with `defer\_loading: true`. This approach lets you use more sophisticated search algorithms while maintaining compatibility with the tool search system.
The `tool\_search\_tool\_result` format shown in the [Response format](#response-format) section is the server-side format used internally by Anthropic's built-in tool search. For custom client-side implementations, always use the standard `tool\_result` format with `tool\_reference` content blocks as shown above.
For a complete example using embeddings, see the [tool search with embeddings cookbook](https://platform.claude.com/cookbooks/tool\_use).
## Error handling
The tool search tool is not compatible with [tool use
examples](/docs/en/agents-and-tools/tool-use/define-tools#providing-tool-use-examples).
If you need to provide examples of tool usage, use standard tool calling
without tool search.
### HTTP errors (400 status)
These errors prevent the request from being processed:
\*\*All tools deferred:\*\*
```json
{
"type": "error",
"error": {
"type": "invalid\_request\_error",
"message": "All tools have defer\_loading set. At least one tool must be non-deferred."
}
}
```
\*\*Missing tool definition:\*\*
```json
{
"type": "error",
"error": {
"type": "invalid\_request\_error",
"message": "Tool reference 'unknown\_tool' has no corresponding tool definition"
}
}
```
### Tool result errors (200 status)
Errors during tool execution return a 200 response with error information in the body:
```json JSON
{
"type": "tool\_result",
"tool\_use\_id": "srvtoolu\_01ABC123",
"content": {
"type": "tool\_search\_tool\_result\_error",
"error\_code": "invalid\_pattern"
}
}
```
\*\*Error codes:\*\*
- `too\_many\_requests`: Rate limit exceeded for tool search operations
- `invalid\_pattern`: Malformed regex pattern
- `pattern\_too\_long`: Pattern exceeds 200 character limit
- `unavailable`: Tool search service temporarily unavailable
### Common mistakes

\*\*Cause:\*\* You set `defer\_loading: true` on ALL tools including the search tool
\*\*Fix:\*\* Remove `defer\_loading` from the tool search tool:
```json
{
"type": "tool\_search\_tool\_regex\_20251119", // No defer\_loading here
"name": "tool\_search\_tool\_regex"
}
```

\*\*Cause:\*\* A `tool\_reference` points to a tool not in your `tools` array
\*\*Fix:\*\* Ensure every tool that could be discovered has a complete definition:
```json
{
"name": "my\_tool",
"description": "Full description here",
"input\_schema": {
// complete schema
},
"defer\_loading": true
}
```

\*\*Cause:\*\* Tool names or descriptions don't match the regex pattern
\*\*Debugging steps:\*\*
1. Check tool name and description. Claude searches BOTH fields
2. Test your pattern: `import re; re.search(r"your\_pattern", "tool\_name")`
3. Remember searches are case-sensitive by default (use `(?i)` for case-insensitive)
4. Claude uses broad patterns like `".\*weather.\*"` not exact matches
\*\*Tip:\*\* Add common keywords to tool descriptions to improve discoverability

## Prompt caching
For how `defer\_loading` preserves prompt caching, see [Tool use with prompt caching](/docs/en/agents-and-tools/tool-use/tool-use-with-prompt-caching).
The system automatically expands `tool\_reference` blocks throughout the entire conversation history, so Claude can reuse discovered tools in subsequent turns without re-searching.
## Streaming
With streaming enabled, you'll receive tool search events as part of the stream:
```sse
event: content\_block\_start
data: {"type": "content\_block\_start", "index": 1, "content\_block": {"type": "server\_tool\_use", "id": "srvtoolu\_xyz789", "name": "tool\_search\_tool\_regex"}}
// Search query streamed
event: content\_block\_delta
data: {"type": "content\_block\_delta", "index": 1, "delta": {"type": "input\_json\_delta", "partial\_json": "{\"query\":\"weather\"}"}}
// Pause while search executes
// Search results streamed
event: content\_block\_start
data: {"type": "content\_block\_start", "index": 2, "content\_block": {"type": "tool\_search\_tool\_result", "tool\_use\_id": "srvtoolu\_xyz789", "content": {"type": "tool\_search\_tool\_search\_result", "tool\_references": [{"type": "tool\_reference", "tool\_name": "get\_weather"}]}}}
// Claude continues with discovered tools
```
## Batch requests
You can include the tool search tool in the [Messages Batches API](/docs/en/build-with-claude/batch-processing). Tool search operations through the Messages Batches API are priced the same as those in regular Messages API requests.
## Data retention
Server-side tool search (`tool\_search` tool) indexes and stores tool catalog data (tool names, descriptions, and argument metadata) beyond the immediate API response; this catalog data is retained according to Anthropic's standard retention policy. Custom client-side tool search implementations that use the standard Messages API are fully ZDR-eligible.
For ZDR eligibility across all features, see [API and data retention](/docs/en/build-with-claude/api-and-data-retention).
## Limits and best practices
### Limits
- \*\*Maximum tools:\*\* 10,000 tools in your catalog
- \*\*Search results:\*\* Returns 3-5 most relevant tools per search
- \*\*Pattern length:\*\* Maximum 200 characters for regex patterns
- \*\*Model support:\*\* Sonnet 4.0+, Opus 4.0+ only (no Haiku)
### When to use tool search
\*\*Good use cases:\*\*
- 10+ tools available in your system
- Tool definitions consuming >10k tokens
- Experiencing tool selection accuracy issues with large tool sets
- Building MCP-powered systems with multiple servers (200+ tools)
- Tool library growing over time
\*\*When traditional tool calling might be better:\*\*
- Less than 10 tools total
- All tools are frequently used in every request
- Very small tool definitions (\<100 tokens total)
### Optimization tips
- Keep 3-5 most frequently used tools as non-deferred
- Write clear, descriptive tool names and descriptions
- Use consistent namespacing in tool names: prefix by service or resource (e.g., `github\_`, `slack\_`) so that search queries naturally surface the right tool group
- Use semantic keywords in descriptions that match how users describe tasks
- Add a system prompt section describing available tool categories: "You can search for tools to interact with Slack, GitHub, and Jira"
- Monitor which tools Claude discovers to refine descriptions
## Usage
Tool search tool usage is tracked in the response usage object:
```json JSON
{
"usage": {
"input\_tokens": 1024,
"output\_tokens": 256,
"server\_tool\_use": {
"tool\_search\_requests": 2
}
}
}
```
## Next steps

Full tool catalog with model compatibility and parameters.

Configure MCP toolsets with deferred loading.

Combine tool search with cached tool definitions.

Step-by-step guide for defining tools.