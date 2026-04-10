---
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/server-tools.md
ingested_at: 2026-04-05T11:00:48.402062+00:00
file_type: url
word_count: 1587
compiled: true
compiled_at: 2026-04-10T12:54:43.686901+00:00
---

# [no-title]

# Server tools
Work with Anthropic-executed tools: server\_tool\_use blocks, pause\_turn continuation, and domain filtering.
---
This page covers the shared mechanics of server-executed tools: the `server\_tool\_use` block, `pause\_turn` continuation, ZDR considerations, and domain filtering. For individual tools, see the [tool reference](/docs/en/agents-and-tools/tool-use/tool-reference).
## The server\_tool\_use block
The `server\_tool\_use` block appears in Claude's response when a server-executed tool runs. Its `id` field uses the `srvtoolu\_` prefix to distinguish it from client tool calls:
```json
{
"type": "server\_tool\_use",
"id": "srvtoolu\_01A2B3C4D5E6F7G8H9",
"name": "web\_search",
"input": { "query": "latest quantum computing breakthroughs" }
}
```
The API executes the tool internally. You see the call and its result in the response, but you don't handle execution. Unlike client `tool\_use` blocks, you don't need to respond with a `tool\_result`. The result block appears immediately after the `server\_tool\_use` block in the same assistant turn.
## The server-side loop and pause\_turn
When using server tools like web search, the API may return a `pause\_turn` stop reason, indicating that the API has paused a long-running turn.
Here's how to handle the `pause\_turn` stop reason:
```python Python hidelines={1..4}
import anthropic
client = anthropic.Anthropic()
# Initial request with web search
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
messages=[
{
"role": "user",
"content": "Search for comprehensive information about quantum computing breakthroughs in 2025",
}
],
tools=[{"type": "web\_search\_20250305", "name": "web\_search", "max\_uses": 10}],
)
# Check if the response has pause\_turn stop reason
if response.stop\_reason == "pause\_turn":
# Continue the conversation with the paused content
messages = [
{
"role": "user",
"content": "Search for comprehensive information about quantum computing breakthroughs in 2025",
},
{"role": "assistant", "content": response.content},
]
# Send the continuation request
continuation = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
messages=messages,
tools=[{"type": "web\_search\_20250305", "name": "web\_search", "max\_uses": 10}],
)
print(continuation)
else:
print(response)
```
```typescript TypeScript hidelines={1..4}
import Anthropic from "@anthropic-ai/sdk";
const client = new Anthropic();
async function main() {
// Initial request with web search
const response = await client.messages.create({
model: "claude-opus-4-6",
max\_tokens: 1024,
messages: [
{
role: "user",
content:
"Search for comprehensive information about quantum computing breakthroughs in 2025"
}
],
tools: [
{
type: "web\_search\_20250305",
name: "web\_search",
max\_uses: 10
}
]
});
// Check if the response has pause\_turn stop reason
if (response.stop\_reason === "pause\_turn") {
// Continue the conversation with the paused content
const messages: Anthropic.MessageParam[] = [
{
role: "user",
content:
"Search for comprehensive information about quantum computing breakthroughs in 2025"
},
{ role: "assistant", content: response.content }
];
// Send the continuation request
const continuation = await client.messages.create({
model: "claude-opus-4-6",
max\_tokens: 1024,
messages: messages,
tools: [
{
type: "web\_search\_20250305",
name: "web\_search",
max\_uses: 10
}
]
});
console.log(continuation);
} else {
console.log(response);
}
}
main().catch(console.error);
```
```csharp C#
using Anthropic;
using Anthropic.Models.Messages;
using System;
using System.Linq;
using System.Threading.Tasks;
class Program
{
static async Task Main(string[] args)
{
AnthropicClient client = new();
var parameters = new MessageCreateParams
{
Model = "claude-opus-4-6",
MaxTokens = 1024,
Messages = [
new() {
Role = Role.User,
Content = "Search for comprehensive information about quantum computing breakthroughs in 2025"
}
],
Tools = [new ToolUnion(new WebSearchTool20250305() { MaxUses = 10 })]
};
var response = await client.Messages.Create(parameters);
if (response.StopReason == "pause\_turn")
{
var continuationParams = new MessageCreateParams
{
Model = "claude-opus-4-6",
MaxTokens = 1024,
Messages = [
new() {
Role = Role.User,
Content = "Search for comprehensive information about quantum computing breakthroughs in 2025"
},
new() {
Role = Role.Assistant,
Content = response.Content.Select(block => new ContentBlockParam(block.Json)).ToList()
}
],
Tools = [new ToolUnion(new WebSearchTool20250305() { MaxUses = 10 })]
};
var continuation = await client.Messages.Create(continuationParams);
Console.WriteLine(continuation);
}
else
{
Console.WriteLine(response);
}
}
}
```
```go Go hidelines={1..13,-1}
package main
import (
"context"
"fmt"
"log"
"github.com/anthropics/anthropic-sdk-go"
)
func main() {
client := anthropic.NewClient()
webSearchTool := []anthropic.ToolUnionParam{
{OfWebSearchTool20250305: &anthropic.WebSearchTool20250305Param{
MaxUses: anthropic.Int(10),
}},
}
response, err := client.Messages.New(context.TODO(), anthropic.MessageNewParams{
Model: anthropic.ModelClaudeOpus4\_6,
MaxTokens: 1024,
Messages: []anthropic.MessageParam{
anthropic.NewUserMessage(anthropic.NewTextBlock("Search for comprehensive information about quantum computing breakthroughs in 2025")),
},
Tools: webSearchTool,
})
if err != nil {
log.Fatal(err)
}
if response.StopReason == "pause\_turn" {
// Convert response content to param types for the assistant message
var contentParams []anthropic.ContentBlockParamUnion
for \_, block := range response.Content {
contentParams = append(contentParams, block.ToParam())
}
continuation, err := client.Messages.New(context.TODO(), anthropic.MessageNewParams{
Model: anthropic.ModelClaudeOpus4\_6,
MaxTokens: 1024,
Messages: []anthropic.MessageParam{
anthropic.NewUserMessage(anthropic.NewTextBlock("Search for comprehensive information about quantum computing breakthroughs in 2025")),
anthropic.NewAssistantMessage(contentParams...),
},
Tools: webSearchTool,
})
if err != nil {
log.Fatal(err)
}
fmt.Println(continuation)
} else {
fmt.Println(response)
}
}
```
```java Java hidelines={1..4,7..8,-1..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.StopReason;
import com.anthropic.models.messages.WebSearchTool20250305;
void main() {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
MessageCreateParams params = MessageCreateParams.builder()
.model("claude-opus-4-6")
.maxTokens(1024L)
.addUserMessage("Search for comprehensive information about quantum computing breakthroughs in 2025")
.addTool(WebSearchTool20250305.builder()
.maxUses(10L)
.build())
.build();
Message response = client.messages().create(params);
if (response.stopReason().isPresent()
&& response.stopReason().get().equals(StopReason.PAUSE\_TURN)) {
MessageCreateParams continuationParams = MessageCreateParams.builder()
.model("claude-opus-4-6")
.maxTokens(1024L)
.addUserMessage("Search for comprehensive information about quantum computing breakthroughs in 2025")
.addMessage(response)
.addTool(WebSearchTool20250305.builder()
.maxUses(10L)
.build())
.build();
Message continuation = client.messages().create(continuationParams);
IO.println(continuation);
} else {
IO.println(response);
}
}
```
```php PHP hidelines={1..6}
messages->create(
maxTokens: 1024,
messages: [
[
'role' => 'user',
'content' => 'Search for comprehensive information about quantum computing breakthroughs in 2025'
]
],
model: 'claude-opus-4-6',
tools: [
[
'type' => 'web\_search\_20250305',
'name' => 'web\_search',
'max\_uses' => 10
]
],
);
if ($response->stopReason === 'pause\_turn') {
$messages = [
[
'role' => 'user',
'content' => 'Search for comprehensive information about quantum computing breakthroughs in 2025'
],
[
'role' => 'assistant',
'content' => $response->content
]
];
$continuation = $client->messages->create(
maxTokens: 1024,
messages: $messages,
model: 'claude-opus-4-6',
tools: [
[
'type' => 'web\_search\_20250305',
'name' => 'web\_search',
'max\_uses' => 10
]
],
);
echo $continuation;
} else {
echo $response;
}
```
```ruby Ruby
require "anthropic"
client = Anthropic::Client.new
response = client.messages.create(
model: "claude-opus-4-6",
max\_tokens: 1024,
messages: [
{
role: "user",
content:
"Search for comprehensive information about quantum computing breakthroughs in 2025"
}
],
tools: [
{
type: "web\_search\_20250305",
name: "web\_search",
max\_uses: 10
}
]
)
if response.stop\_reason == :pause\_turn
messages = [
{
role: "user",
content: "Search for comprehensive information about quantum computing breakthroughs in 2025"
},
{
role: "assistant",
content: response.content
}
]
continuation = client.messages.create(
model: "claude-opus-4-6",
max\_tokens: 1024,
messages: messages,
tools: [
{
type: "web\_search\_20250305",
name: "web\_search",
max\_uses: 10
}
]
)
puts continuation
else
puts response
end
```
When handling `pause\_turn`:
- \*\*Continue the conversation:\*\* Pass the paused response back as-is in a subsequent request to let Claude continue its turn
- \*\*Modify if needed:\*\* You can optionally modify the content before continuing if you want to interrupt or redirect the conversation
- \*\*Preserve tool state:\*\* Include the same tools in the continuation request to maintain functionality
## ZDR and allowed\_callers
The basic versions of web search (`web\_search\_20250305`) and web fetch (`web\_fetch\_20250910`) are eligible for [Zero Data Retention (ZDR)](/docs/en/build-with-claude/zero-data-retention).
The `\_20260209` versions with dynamic filtering are \*\*not\*\* ZDR-eligible by default because dynamic filtering relies on code execution internally.
To use a `\_20260209` server tool with ZDR, disable dynamic filtering by setting `"allowed\_callers": ["direct"]` on the tool:
```json
{
"type": "web\_search\_20260209",
"name": "web\_search",
"allowed\_callers": ["direct"]
}
```
This restricts the tool to direct invocation only, bypassing the internal code execution step.
While the web fetch tool itself is ZDR-eligible, website publishers may retain any parameters passed to the URL if Claude fetches content from their site.
## Domain filtering
Server tools that access the web accept `allowed\_domains` and `blocked\_domains` parameters to control which domains Claude can reach.
When using domain filters:
- Domains should not include the HTTP/HTTPS scheme (use `example.com` instead of `https://example.com`)
- Subdomains are automatically included (`example.com` covers `docs.example.com`)
- Specific subdomains restrict results to only that subdomain (`docs.example.com` returns only results from that subdomain, not from `example.com` or `api.example.com`)
- Subpaths are supported and match anything after the path (`example.com/blog` matches `example.com/blog/post-1`)
- You can use either `allowed\_domains` or `blocked\_domains`, but not both in the same request
\*\*Wildcard support:\*\*
- Only one wildcard (`\*`) is allowed per domain entry, and it must appear after the domain part (in the path)
- Valid: `example.com/\*`, `example.com/\*/articles`
- Invalid: `\*.example.com`, `ex\*.com`, `example.com/\*/news/\*`
Invalid domain formats return an `invalid\_tool\_input` tool error.
Request-level domain restrictions must be compatible with organization-level domain restrictions configured in the Console. Request-level domains can only further restrict domains, not override or expand beyond the organization-level list. If your request includes domains that conflict with organization settings, the API returns a validation error.

Be aware that Unicode characters in domain names can create security vulnerabilities through homograph attacks, where visually similar characters from different scripts can bypass domain filters. For example, `аmazon.com` (using Cyrillic 'а') may appear identical to `amazon.com` but represents a different domain.
When configuring domain allow/block lists:
- Use ASCII-only domain names when possible
- Consider that URL parsers may handle Unicode normalization differently
- Test your domain filters with potential homograph variations
- Regularly audit your domain configurations for suspicious Unicode characters
## Dynamic filtering with code execution
The `\_20260209` versions of web search and web fetch use code execution internally to apply dynamic filters against search results.
Including a standalone `code\_execution` tool alongside `\_20260209` versions of web tools creates two execution environments, which can confuse the model. Use one or the other, or pin both to the same version.
## Streaming server-tool events
Server-tool events stream as part of the normal SSE flow. The `server\_tool\_use` block and its result arrive as `content\_block\_start` and `content\_block\_delta` events, the same way text and client tool calls stream.
See [Streaming](/docs/en/build-with-claude/streaming) for the full event reference. Individual tool pages document tool-specific event names where they differ.
## Batch requests
All server tools support batch processing. See [Batch processing](/docs/en/build-with-claude/batch-processing).
## Next steps

Search the web and cite results.

Retrieve content from specific URLs.

Run Python in a sandboxed container.

Discover and load tools on demand.