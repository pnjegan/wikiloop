---
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool.md
ingested_at: 2026-04-05T11:00:54.504941+00:00
file_type: url
word_count: 2418
compiled: true
compiled_at: 2026-04-10T12:49:08.026944+00:00
---

# [no-title]

# Web fetch tool
Fetch and read content from specific URLs to augment Claude's context with live web content.
---
The web fetch tool allows Claude to retrieve full content from specified web pages and PDF documents.
The latest web fetch tool version (`web\_fetch\_20260209`) supports \*\*dynamic filtering\*\* with Claude Opus 4.6 and Sonnet 4.6. Claude can write and execute code to filter fetched content before it reaches the context window, keeping only relevant information and discarding the rest. This reduces token consumption while maintaining response quality. The previous tool version (`web\_fetch\_20250910`) remains available without dynamic filtering.
Use the [feedback form](https://forms.gle/NhWcgmkcvPCMmPE86) to provide feedback on the quality of the model responses, the API itself, or the quality of the documentation.
For Zero Data Retention eligibility and the `allowed\_callers` workaround, see [Server tools](/docs/en/agents-and-tools/tool-use/server-tools#zdr-and-allowed-callers).
Enabling the web fetch tool in environments where Claude processes untrusted input alongside sensitive data poses data exfiltration risks. Only use this tool in trusted environments or when handling non-sensitive data.
To minimize exfiltration risks, Claude is not allowed to dynamically construct URLs. Claude can only fetch URLs that have been explicitly provided by the user or that come from previous web search or web fetch results. However, there is still residual risk that should be carefully considered when using this tool.
If data exfiltration is a concern, consider:
- Disabling the web fetch tool entirely
- Using the `max\_uses` parameter to limit the number of requests
- Using the `allowed\_domains` parameter to restrict to known safe domains
For model support, see the [Tool reference](/docs/en/agents-and-tools/tool-use/tool-reference).
## How web fetch works
When you add the web fetch tool to your API request:
1. Claude decides when to fetch content based on the prompt and available URLs.
2. The API retrieves the full text content from the specified URL.
3. For PDFs, automatic text extraction is performed.
4. Claude analyzes the fetched content and provides a response with optional citations.
The web fetch tool currently does not support websites dynamically rendered via JavaScript.
### Dynamic filtering with Opus 4.6 and Sonnet 4.6
Fetching full web pages and PDFs can quickly consume tokens, especially when only specific information is needed from large documents. With the `web\_fetch\_20260209` tool version, Claude can write and execute code to filter the fetched content before loading it into context.
This dynamic filtering is particularly useful for:
- Extracting specific sections from long documents
- Processing structured data from web pages
- Filtering relevant information from PDFs
- Reducing token costs when working with large documents
Dynamic filtering requires the [code execution tool](/docs/en/agents-and-tools/tool-use/code-execution-tool) to be enabled. The web fetch tool (with and without dynamic filtering) is available on the Claude API and Microsoft Azure.
To enable dynamic filtering, use the `web\_fetch\_20260209` tool version:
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
"content": "Fetch the content at https://example.com/research-paper and extract the key findings."
}
],
"tools": [{
"type": "web\_fetch\_20260209",
"name": "web\_fetch"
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
"content": "Fetch the content at https://example.com/research-paper and extract the key findings.",
}
],
tools=[{"type": "web\_fetch\_20260209", "name": "web\_fetch"}],
)
print(response)
```
```typescript TypeScript hidelines={1..5,-3..-1}
import { Anthropic } from "@anthropic-ai/sdk";
const anthropic = new Anthropic();
async function main() {
const response = await anthropic.messages.create({
model: "claude-opus-4-6",
max\_tokens: 4096,
messages: [
{
role: "user",
content:
"Fetch the content at https://example.com/research-paper and extract the key findings."
}
],
tools: [{ type: "web\_fetch\_20260209", name: "web\_fetch" }]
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
AnthropicClient client = new()
{
ApiKey = Environment.GetEnvironmentVariable("ANTHROPIC\_API\_KEY")
};
var parameters = new MessageCreateParams
{
Model = Model.ClaudeOpus4\_6,
MaxTokens = 4096,
Messages = [new() { Role = Role.User, Content = "Fetch the content at https://example.com/research-paper and extract the key findings." }],
Tools = [new ToolUnion(new WebFetchTool20260209())]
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
anthropic.NewUserMessage(anthropic.NewTextBlock("Fetch the content at https://example.com/research-paper and extract the key findings.")),
},
Tools: []anthropic.ToolUnionParam{
{OfWebFetchTool20260209: &anthropic.WebFetchTool20260209Param{}},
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
import com.anthropic.models.messages.WebFetchTool20260209;
public class WebFetchExample {
public static void main(String[] args) {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
MessageCreateParams params = MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(4096L)
.addUserMessage("Fetch the content at https://example.com/research-paper and extract the key findings.")
.addTool(WebFetchTool20260209.builder().build())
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
['role' => 'user', 'content' => 'Fetch the content at https://example.com/research-paper and extract the key findings.']
],
model: 'claude-opus-4-6',
tools: [[
'type' => 'web\_fetch\_20260209',
'name' => 'web\_fetch',
]],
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
{ role: "user", content: "Fetch the content at https://example.com/research-paper and extract the key findings." }
],
tools: [{
type: "web\_fetch\_20260209",
name: "web\_fetch"
}]
)
puts message
```
## How to use web fetch
Provide the web fetch tool in your API request:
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
"content": "Please analyze the content at https://example.com/article"
}
],
"tools": [{
"type": "web\_fetch\_20250910",
"name": "web\_fetch",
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
messages=[
{
"role": "user",
"content": "Please analyze the content at https://example.com/article",
}
],
tools=[{"type": "web\_fetch\_20250910", "name": "web\_fetch", "max\_uses": 5}],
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
content: "Please analyze the content at https://example.com/article"
}
],
tools: [
{
type: "web\_fetch\_20250910",
name: "web\_fetch",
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
AnthropicClient client = new()
{
ApiKey = Environment.GetEnvironmentVariable("ANTHROPIC\_API\_KEY")
};
var parameters = new MessageCreateParams
{
Model = Model.ClaudeOpus4\_6,
MaxTokens = 1024,
Messages = [new() { Role = Role.User, Content = "Please analyze the content at https://example.com/article" }],
Tools = [new ToolUnion(new WebFetchTool20250910() { MaxUses = 5 })]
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
anthropic.NewUserMessage(anthropic.NewTextBlock("Please analyze the content at https://example.com/article")),
},
Tools: []anthropic.ToolUnionParam{
{OfWebFetchTool20250910: &anthropic.WebFetchTool20250910Param{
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
import com.anthropic.models.messages.WebFetchTool20250910;
public class WebFetchExample {
public static void main(String[] args) {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
MessageCreateParams params = MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(1024L)
.addUserMessage("Please analyze the content at https://example.com/article")
.addTool(WebFetchTool20250910.builder()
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
['role' => 'user', 'content' => 'Please analyze the content at https://example.com/article']
],
model: 'claude-opus-4-6',
tools: [[
'type' => 'web\_fetch\_20250910',
'name' => 'web\_fetch',
'max\_uses' => 5,
]],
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
{ role: "user", content: "Please analyze the content at https://example.com/article" }
],
tools: [{
type: "web\_fetch\_20250910",
name: "web\_fetch",
max\_uses: 5
}]
)
puts message
```
### Tool definition
The web fetch tool supports the following parameters:
```json JSON
{
"type": "web\_fetch\_20250910",
"name": "web\_fetch",
// Optional: Limit the number of fetches per request
"max\_uses": 10,
// Optional: Only fetch from these domains
"allowed\_domains": ["example.com", "docs.example.com"],
// Optional: Never fetch from these domains
"blocked\_domains": ["private.example.com"],
// Optional: Enable citations for fetched content
"citations": {
"enabled": true
},
// Optional: Maximum content length in tokens
"max\_content\_tokens": 100000
}
```
#### Max uses
The `max\_uses` parameter limits the number of web fetches performed. If Claude attempts more fetches than allowed, the `web\_fetch\_tool\_result` is an error with the `max\_uses\_exceeded` error code. There is currently no default limit.
#### Domain filtering
For domain filtering with `allowed\_domains` and `blocked\_domains`, see [Server tools](/docs/en/agents-and-tools/tool-use/server-tools#domain-filtering).
#### Content limits
The `max\_content\_tokens` parameter limits the amount of content included in the context. If the fetched content exceeds this limit, the tool truncates it. This helps control token usage when fetching large documents.
The `max\_content\_tokens` parameter limit is approximate. The actual number of input tokens used can vary by a small amount.
#### Citations
Unlike web search where citations are always enabled, citations are optional for web fetch. Set `"citations": {"enabled": true}` to enable Claude to cite specific passages from fetched documents.
When displaying API outputs directly to end users, citations must be included to the original source. If you are making modifications to API outputs, including by reprocessing and/or combining them with your own material before displaying them to end users, display citations as appropriate based on consultation with your legal team.
### Response
Here's an example response structure:
```json
{
"role": "assistant",
"content": [
// 1. Claude's decision to fetch
{
"type": "text",
"text": "I'll fetch the content from the article to analyze it."
},
// 2. The fetch request
{
"type": "server\_tool\_use",
"id": "srvtoolu\_01234567890abcdef",
"name": "web\_fetch",
"input": {
"url": "https://example.com/article"
}
},
// 3. Fetch results
{
"type": "web\_fetch\_tool\_result",
"tool\_use\_id": "srvtoolu\_01234567890abcdef",
"content": {
"type": "web\_fetch\_result",
"url": "https://example.com/article",
"content": {
"type": "document",
"source": {
"type": "text",
"media\_type": "text/plain",
"data": "Full text content of the article..."
},
"title": "Article Title",
"citations": { "enabled": true }
},
"retrieved\_at": "2025-08-25T10:30:00Z"
}
},
// 4. Claude's analysis with citations (if enabled)
{
"text": "Based on the article, ",
"type": "text"
},
{
"text": "the main argument presented is that artificial intelligence will transform healthcare",
"type": "text",
"citations": [
{
"type": "char\_location",
"document\_index": 0,
"document\_title": "Article Title",
"start\_char\_index": 1234,
"end\_char\_index": 1456,
"cited\_text": "Artificial intelligence is poised to revolutionize healthcare delivery..."
}
]
}
],
"id": "msg\_a930390d3a",
"usage": {
"input\_tokens": 25039,
"output\_tokens": 931,
"server\_tool\_use": {
"web\_fetch\_requests": 1
}
},
"stop\_reason": "end\_turn"
}
```
#### Fetch results
Fetch results include:
- `url`: The URL that was fetched
- `content`: A document block containing the fetched content
- `retrieved\_at`: Timestamp when the content was retrieved
The web fetch tool caches results to improve performance and reduce redundant requests. The content returned may not always reflect the latest version available at the URL. The cache behavior is managed automatically and may change over time to optimize for different content types and usage patterns.
For PDF documents, content is returned as base64-encoded data:
```json
{
"type": "web\_fetch\_tool\_result",
"tool\_use\_id": "srvtoolu\_02",
"content": {
"type": "web\_fetch\_result",
"url": "https://example.com/paper.pdf",
"content": {
"type": "document",
"source": {
"type": "base64",
"media\_type": "application/pdf",
"data": "JVBERi0xLjQKJcOkw7zDtsOfCjIgMCBvYmo..."
},
"citations": { "enabled": true }
},
"retrieved\_at": "2025-08-25T10:30:02Z"
}
}
```
#### Errors
When the web fetch tool encounters an error, the Claude API returns a 200 (success) response with the error represented in the response body:
```json
{
"type": "web\_fetch\_tool\_result",
"tool\_use\_id": "srvtoolu\_a93jad",
"content": {
"type": "web\_fetch\_tool\_error",
"error\_code": "url\_not\_accessible"
}
}
```
These are the possible error codes:
- `invalid\_input`: Invalid URL format
- `url\_too\_long`: URL exceeds maximum length (250 characters)
- `url\_not\_allowed`: URL blocked by domain filtering rules and model restrictions
- `url\_not\_accessible`: Failed to fetch content (HTTP error)
- `too\_many\_requests`: Rate limit exceeded
- `unsupported\_content\_type`: Content type not supported (only text and PDF)
- `max\_uses\_exceeded`: Maximum web fetch tool uses exceeded
- `unavailable`: An internal error occurred
## URL validation
For security reasons, the web fetch tool can only fetch URLs that have previously appeared in the conversation context. This includes:
- URLs in user messages
- URLs in client-side tool results
- URLs from previous web search or web fetch results
The tool cannot fetch arbitrary URLs that Claude generates or URLs from container-based server tools (Code Execution, Bash, etc.).
## Combined search and fetch
Web fetch works seamlessly with web search for comprehensive information gathering:
```python hidelines={1..2}
import anthropic
client = anthropic.Anthropic()
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=4096,
messages=[
{
"role": "user",
"content": "Find recent articles about quantum computing and analyze the most relevant one in detail",
}
],
tools=[
{"type": "web\_search\_20250305", "name": "web\_search", "max\_uses": 3},
{
"type": "web\_fetch\_20250910",
"name": "web\_fetch",
"max\_uses": 5,
"citations": {"enabled": True},
},
],
)
```
In this workflow, Claude will:
1. Use web search to find relevant articles
2. Select the most promising results
3. Use web fetch to retrieve full content
4. Provide detailed analysis with citations
## Prompt caching
For caching tool definitions across turns, see [Tool use with prompt caching](/docs/en/agents-and-tools/tool-use/tool-use-with-prompt-caching).
## Streaming
With streaming enabled, fetch events are part of the stream with a pause during content retrieval:
```sse
event: message\_start
data: {"type": "message\_start", "message": {"id": "msg\_abc123", "type": "message"}}
event: content\_block\_start
data: {"type": "content\_block\_start", "index": 0, "content\_block": {"type": "text", "text": ""}}
// Claude's decision to fetch
event: content\_block\_start
data: {"type": "content\_block\_start", "index": 1, "content\_block": {"type": "server\_tool\_use", "id": "srvtoolu\_xyz789", "name": "web\_fetch"}}
// Fetch URL streamed
event: content\_block\_delta
data: {"type": "content\_block\_delta", "index": 1, "delta": {"type": "input\_json\_delta", "partial\_json": "{\"url\":\"https://example.com/article\"}"}}
// Pause while fetch executes
// Fetch results streamed
event: content\_block\_start
data: {"type": "content\_block\_start", "index": 2, "content\_block": {"type": "web\_fetch\_tool\_result", "tool\_use\_id": "srvtoolu\_xyz789", "content": {"type": "web\_fetch\_result", "url": "https://example.com/article", "content": {"type": "document", "source": {"type": "text", "media\_type": "text/plain", "data": "Article content..."}}}}}
// Claude's response continues...
```
## Batch requests
You can include the web fetch tool in the [Messages Batches API](/docs/en/build-with-claude/batch-processing). Web fetch tool calls through the Messages Batches API are priced the same as those in regular Messages API requests.
## Usage and pricing
Web fetch usage has \*\*no additional charges\*\* beyond standard token costs:
```json
"usage": {
"input\_tokens": 25039,
"output\_tokens": 931,
"cache\_read\_input\_tokens": 0,
"cache\_creation\_input\_tokens": 0,
"server\_tool\_use": {
"web\_fetch\_requests": 1
}
}
```
The web fetch tool is available on the Claude API at \*\*no additional cost\*\*. You only pay standard token costs for the fetched content that becomes part of your conversation context.
To protect against inadvertently fetching large content that would consume excessive tokens, use the `max\_content\_tokens` parameter to set appropriate limits based on your use case and budget considerations.
Example token usage for typical content:
- Average web page (10 kB): ~2,500 tokens
- Large documentation page (100 kB): ~25,000 tokens
- Research paper PDF (500 kB): ~125,000 tokens
## Next steps

Shared mechanics for Anthropic-executed tools.

Directory of all Anthropic-provided tools.