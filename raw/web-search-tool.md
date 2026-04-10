---
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool.md
ingested_at: 2026-04-05T11:00:55.202887+00:00
file_type: url
word_count: 2125
compiled: false
---

# [no-title]

# Web search tool
---
The web search tool gives Claude direct access to real-time web content, allowing it to answer questions with up-to-date information beyond its knowledge cutoff. The response includes citations for sources drawn from search results.
The latest web search tool version (`web\_search\_20260209`) supports \*\*dynamic filtering\*\* with Claude Opus 4.6 and Sonnet 4.6. Claude can write and execute code to filter search results before they reach the context window, keeping only relevant information and discarding the rest. This leads to more accurate responses while reducing token consumption. The previous tool version (`web\_search\_20250305`) remains available without dynamic filtering.
For Zero Data Retention eligibility and the `allowed\_callers` workaround, see [Server tools](/docs/en/agents-and-tools/tool-use/server-tools#zdr-and-allowed-callers).
For model support, see the [Tool reference](/docs/en/agents-and-tools/tool-use/tool-reference).
## How web search works
When you add the web search tool to your API request:
1. Claude decides when to search based on the prompt.
2. The API executes the searches and provides Claude with the results. This process may repeat multiple times throughout a single request.
3. At the end of its turn, Claude provides a final response with cited sources.
### Dynamic filtering with Opus 4.6 and Sonnet 4.6
Web search is a token-intensive task. With basic web search, Claude needs to pull search results into context, fetch full HTML from multiple websites, and reason over all of it before arriving at an answer. Often, much of this content is irrelevant, which can degrade response quality.
With the `web\_search\_20260209` tool version, Claude can write and execute code to post-process query results. Instead of reasoning over full HTML files, Claude dynamically filters search results before loading them into context, keeping only what's relevant and discarding the rest.
Dynamic filtering is particularly effective for:
- Searching through technical documentation
- Literature review and citation verification
- Technical research
- Response grounding and verification
Dynamic filtering requires the [code execution tool](/docs/en/agents-and-tools/tool-use/code-execution-tool) to be enabled. The improved web search tool is available on the Claude API and Microsoft Azure. On Google Vertex AI, the basic web search tool (without dynamic filtering) is available.
To enable dynamic filtering, use the `web\_search\_20260209` tool version:
```bash Shell
curl https://api.anthropic.com/v1/messages \
--header "x-api-key: $ANTHROPIC\_API\_KEY" \
--header "anthropic-version: 2023-06-01" \
--header "content-type: application/json" \
--data '{
"model": "claude-opus-4-6",
"max\_tokens": 4096,
"messages": [
{
"role": "user",
"content": "Search for the current prices of AAPL and GOOGL, then calculate which has a better P/E ratio."
}
],
"tools": [{
"type": "web\_search\_20260209",
"name": "web\_search"
}]
}'
```
```python Python hidelines={1..2}
import anthropic
client = anthropic.Anthropic()
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=4096,
messages=[
{
"role": "user",
"content": "Search for the current prices of AAPL and GOOGL, then calculate which has a better P/E ratio.",
}
],
tools=[{"type": "web\_search\_20260209", "name": "web\_search"}],
)
print(response)
```
```typescript TypeScript nocheck hidelines={1..5,-3..-1}
import Anthropic from "@anthropic-ai/sdk";
const anthropic = new Anthropic();
async function main() {
const response = await anthropic.messages.create({
model: "claude-opus-4-6",
max\_tokens: 4096,
messages: [
{
role: "user",
content:
"Search for the current prices of AAPL and GOOGL, then calculate which has a better P/E ratio."
}
],
tools: [{ type: "web\_search\_20260209", name: "web\_search" }]
});
console.log(response);
}
main().catch(console.error);
```
```csharp C#
using System;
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
MaxTokens = 4096,
Messages = [new() { Role = Role.User, Content = "Search for the current prices of AAPL and GOOGL, then calculate which has a better P/E ratio." }],
Tools = [new ToolUnion(new WebSearchTool20260209())]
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
MaxTokens: 4096,
Messages: []anthropic.MessageParam{
anthropic.NewUserMessage(anthropic.NewTextBlock("Search for the current prices of AAPL and GOOGL, then calculate which has a better P/E ratio.")),
},
Tools: []anthropic.ToolUnionParam{
{OfWebSearchTool20260209: &anthropic.WebSearchTool20260209Param{}},
},
})
if err != nil {
log.Fatal(err)
}
fmt.Println(response)
}
```
```java Java hidelines={1..5,7..9,-2..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.Model;
import com.anthropic.models.messages.WebSearchTool20260209;
public class WebSearchExample {
public static void main(String[] args) {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
MessageCreateParams params = MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(4096L)
.addUserMessage("Search for the current prices of AAPL and GOOGL, then calculate which has a better P/E ratio.")
.addTool(WebSearchTool20260209.builder().build())
.build();
Message response = client.messages().create(params);
System.out.println(response);
}
}
```
```php PHP hidelines={1..4}
messages->create(
maxTokens: 4096,
messages: [
['role' => 'user', 'content' => 'Search for the current prices of AAPL and GOOGL, then calculate which has a better P/E ratio.'],
],
model: 'claude-opus-4-6',
tools: [
[
'type' => 'web\_search\_20260209',
'name' => 'web\_search',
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
max\_tokens: 4096,
messages: [
{ role: "user", content: "Search for the current prices of AAPL and GOOGL, then calculate which has a better P/E ratio." }
],
tools: [{
type: "web\_search\_20260209",
name: "web\_search"
}]
)
puts message
```
## How to use web search
Your organization's administrator must enable web search in the [Claude Console](/settings/privacy).
Provide the web search tool in your API request:
```bash Shell
curl https://api.anthropic.com/v1/messages \
--header "x-api-key: $ANTHROPIC\_API\_KEY" \
--header "anthropic-version: 2023-06-01" \
--header "content-type: application/json" \
--data '{
"model": "claude-opus-4-6",
"max\_tokens": 1024,
"messages": [
{
"role": "user",
"content": "What is the weather in NYC?"
}
],
"tools": [{
"type": "web\_search\_20250305",
"name": "web\_search",
"max\_uses": 5
}]
}'
```
```python Python hidelines={1..2}
import anthropic
client = anthropic.Anthropic()
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
messages=[{"role": "user", "content": "What's the weather in NYC?"}],
tools=[{"type": "web\_search\_20250305", "name": "web\_search", "max\_uses": 5}],
)
print(response)
```
```typescript TypeScript hidelines={1..5,-3..-1}
import Anthropic from "@anthropic-ai/sdk";
const client = new Anthropic();
async function main() {
const response = await client.messages.create({
model: "claude-opus-4-6",
max\_tokens: 1024,
messages: [
{
role: "user",
content: "What's the weather in NYC?"
}
],
tools: [
{
type: "web\_search\_20250305",
name: "web\_search",
max\_uses: 5
}
]
});
console.log(response);
}
main().catch(console.error);
```
```csharp C#
using System;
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
MaxTokens = 1024,
Messages = [new() { Role = Role.User, Content = "What's the weather in NYC?" }],
Tools = [new ToolUnion(new WebSearchTool20250305() { MaxUses = 5 })]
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
MaxTokens: 1024,
Messages: []anthropic.MessageParam{
anthropic.NewUserMessage(anthropic.NewTextBlock("What's the weather in NYC?")),
},
Tools: []anthropic.ToolUnionParam{
{OfWebSearchTool20250305: &anthropic.WebSearchTool20250305Param{
MaxUses: anthropic.Int(5),
}},
},
})
if err != nil {
log.Fatal(err)
}
fmt.Println(response)
}
```
```java Java hidelines={1..5,7..9,-2..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.Model;
import com.anthropic.models.messages.WebSearchTool20250305;
public class WebSearchExample {
public static void main(String[] args) {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
MessageCreateParams params = MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(1024L)
.addUserMessage("What's the weather in NYC?")
.addTool(WebSearchTool20250305.builder()
.maxUses(5L)
.build())
.build();
Message response = client.messages().create(params);
System.out.println(response);
}
}
```
```php PHP hidelines={1..4}
messages->create(
maxTokens: 1024,
messages: [
['role' => 'user', 'content' => "What's the weather in NYC?"],
],
model: 'claude-opus-4-6',
tools: [
[
'type' => 'web\_search\_20250305',
'name' => 'web\_search',
'max\_uses' => 5,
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
max\_tokens: 1024,
messages: [
{ role: "user", content: "What's the weather in NYC?" }
],
tools: [{
type: "web\_search\_20250305",
name: "web\_search",
max\_uses: 5
}]
)
puts message
```
### Tool definition
The web search tool supports the following parameters:
```json JSON
{
"type": "web\_search\_20250305",
"name": "web\_search",
// Optional: Limit the number of searches per request
"max\_uses": 5,
// Optional: Only include results from these domains
"allowed\_domains": ["example.com", "trusteddomain.org"],
// Optional: Never include results from these domains
"blocked\_domains": ["untrustedsource.com"],
// Optional: Localize search results
"user\_location": {
"type": "approximate",
"city": "San Francisco",
"region": "California",
"country": "US",
"timezone": "America/Los\_Angeles"
}
}
```
#### Max uses
The `max\_uses` parameter limits the number of searches performed. If Claude attempts more searches than allowed, the `web\_search\_tool\_result` is an error with the `max\_uses\_exceeded` error code.
#### Domain filtering
For domain filtering with `allowed\_domains` and `blocked\_domains`, see [Server tools](/docs/en/agents-and-tools/tool-use/server-tools#domain-filtering).
#### Localization
The `user\_location` parameter allows you to localize search results based on a user's location.
- `type`: The type of location (must be `approximate`)
- `city`: The city name
- `region`: The region or state
- `country`: The country
- `timezone`: The [IANA timezone ID](https://en.wikipedia.org/wiki/List\_of\_tz\_database\_time\_zones).
### Response
Here's an example response structure:
```json
{
"role": "assistant",
"content": [
// 1. Claude's decision to search
{
"type": "text",
"text": "I'll search for when Claude Shannon was born."
},
// 2. The search query used
{
"type": "server\_tool\_use",
"id": "srvtoolu\_01WYG3ziw53XMcoyKL4XcZmE",
"name": "web\_search",
"input": {
"query": "claude shannon birth date"
}
},
// 3. Search results
{
"type": "web\_search\_tool\_result",
"tool\_use\_id": "srvtoolu\_01WYG3ziw53XMcoyKL4XcZmE",
"content": [
{
"type": "web\_search\_result",
"url": "https://en.wikipedia.org/wiki/Claude\_Shannon",
"title": "Claude Shannon - Wikipedia",
"encrypted\_content": "EqgfCioIARgBIiQ3YTAwMjY1Mi1mZjM5LTQ1NGUtODgxNC1kNjNjNTk1ZWI3Y...",
"page\_age": "April 30, 2025"
}
]
},
{
"text": "Based on the search results, ",
"type": "text"
},
// 4. Claude's response with citations
{
"text": "Claude Shannon was born on April 30, 1916, in Petoskey, Michigan",
"type": "text",
"citations": [
{
"type": "web\_search\_result\_location",
"url": "https://en.wikipedia.org/wiki/Claude\_Shannon",
"title": "Claude Shannon - Wikipedia",
"encrypted\_index": "Eo8BCioIAhgBIiQyYjQ0OWJmZi1lNm..",
"cited\_text": "Claude Elwood Shannon (April 30, 1916 – February 24, 2001) was an American mathematician, electrical engineer, computer scientist, cryptographer and i..."
}
]
}
],
"id": "msg\_a930390d3a",
"usage": {
"input\_tokens": 6039,
"output\_tokens": 931,
"server\_tool\_use": {
"web\_search\_requests": 1
}
},
"stop\_reason": "end\_turn"
}
```
#### Search results
Search results include:
- `url`: The URL of the source page
- `title`: The title of the source page
- `page\_age`: When the site was last updated
- `encrypted\_content`: Encrypted content that must be passed back in multi-turn conversations for citations
#### Citations
Citations are always enabled for web search, and each `web\_search\_result\_location` includes:
- `url`: The URL of the cited source
- `title`: The title of the cited source
- `encrypted\_index`: A reference that must be passed back for multi-turn conversations.
- `cited\_text`: Up to 150 characters of the cited content
The web search citation fields `cited\_text`, `title`, and `url` do not count towards input or output token usage.
When displaying API outputs directly to end users, citations must be included to the original source. If you are making modifications to API outputs, including by reprocessing and/or combining them with your own material before displaying them to end users, display citations as appropriate based on consultation with your legal team.
#### Errors
When the web search tool encounters an error (such as hitting rate limits), the Claude API still returns a 200 (success) response. The error is represented within the response body using the following structure:
```json
{
"type": "web\_search\_tool\_result",
"tool\_use\_id": "servertoolu\_a93jad",
"content": {
"type": "web\_search\_tool\_result\_error",
"error\_code": "max\_uses\_exceeded"
}
}
```
These are the possible error codes:
- `too\_many\_requests`: Rate limit exceeded
- `invalid\_input`: Invalid search query parameter
- `max\_uses\_exceeded`: Maximum web search tool uses exceeded
- `query\_too\_long`: Query exceeds maximum length
- `unavailable`: An internal error occurred
#### `pause\_turn` stop reason
For continuing after a `pause\_turn` stop reason, see [Server tools](/docs/en/agents-and-tools/tool-use/server-tools#the-server-side-loop-and-pause-turn).
## Prompt caching
For caching tool definitions across turns, see [Tool use with prompt caching](/docs/en/agents-and-tools/tool-use/tool-use-with-prompt-caching).
## Streaming
With streaming enabled, you'll receive search events as part of the stream. There will be a pause while the search executes:
```sse
event: message\_start
data: {"type": "message\_start", "message": {"id": "msg\_abc123", "type": "message"}}
event: content\_block\_start
data: {"type": "content\_block\_start", "index": 0, "content\_block": {"type": "text", "text": ""}}
// Claude's decision to search
event: content\_block\_start
data: {"type": "content\_block\_start", "index": 1, "content\_block": {"type": "server\_tool\_use", "id": "srvtoolu\_xyz789", "name": "web\_search"}}
// Search query streamed
event: content\_block\_delta
data: {"type": "content\_block\_delta", "index": 1, "delta": {"type": "input\_json\_delta", "partial\_json": "{\"query\":\"latest quantum computing breakthroughs 2025\"}"}}
// Pause while search executes
// Search results streamed
event: content\_block\_start
data: {"type": "content\_block\_start", "index": 2, "content\_block": {"type": "web\_search\_tool\_result", "tool\_use\_id": "srvtoolu\_xyz789", "content": [{"type": "web\_search\_result", "title": "Quantum Computing Breakthroughs in 2025", "url": "https://example.com"}]}}
// Claude's response with citations (omitted in this example)
```
## Batch requests
You can include the web search tool in the [Messages Batches API](/docs/en/build-with-claude/batch-processing). Web search tool calls through the Messages Batches API are priced the same as those in regular Messages API requests.
## Usage and pricing
Web search usage is charged in addition to token usage:
```json
"usage": {
"input\_tokens": 105,
"output\_tokens": 6039,
"cache\_read\_input\_tokens": 7123,
"cache\_creation\_input\_tokens": 7345,
"server\_tool\_use": {
"web\_search\_requests": 1
}
}
```
Web search is available on the Claude API for \*\*$10 per 1,000 searches\*\*, plus standard token costs for search-generated content. Web search results retrieved throughout a conversation are counted as input tokens, in search iterations executed during a single turn and in subsequent conversation turns.
Each web search counts as one use, regardless of the number of results returned. If an error occurs during web search, the web search will not be billed.
## Next steps

Shared mechanics for Anthropic-executed tools.

Directory of all Anthropic-provided tools.