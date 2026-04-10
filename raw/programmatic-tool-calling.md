---
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling.md
ingested_at: 2026-04-05T11:00:47.689915+00:00
file_type: url
word_count: 4732
compiled: true
compiled_at: 2026-04-10T12:40:17.342889+00:00
---

# [no-title]

# Programmatic tool calling
---
Programmatic tool calling allows Claude to write code that calls your tools programmatically within a [code execution](/docs/en/agents-and-tools/tool-use/code-execution-tool) container, rather than requiring round trips through the model for each tool invocation. This reduces latency for multi-tool workflows and decreases token consumption by allowing Claude to filter or process data before it reaches the model's context window. On agentic search benchmarks like [BrowseComp](https://arxiv.org/abs/2504.12516) and [DeepSearchQA](https://github.com/google-deepmind/deepsearchqa), which test multi-step web research and complex information retrieval, adding programmatic tool calling on top of basic search tools was the key factor that fully unlocked agent performance.
The difference compounds fast in real workflows. Consider checking budget compliance across 20 employees: the traditional approach requires 20 separate model round-trips, pulling thousands of expense line items into the context along the way. With programmatic tool calling, a single script runs all 20 lookups, filters the results, and returns only the employees who exceeded their limits, shrinking what Claude needs to reason over from hundreds of kilobytes down to a handful of lines.
For a deeper look at the inference and context costs that programmatic tool calling addresses, see [Advanced tool use](https://www.anthropic.com/engineering/advanced-tool-use).

This feature requires the code execution tool to be enabled.

This feature is \*\*not\*\* eligible for [Zero Data Retention (ZDR)](/docs/en/build-with-claude/api-and-data-retention). Data is retained according to the feature's standard retention policy.
## Model compatibility
For model compatibility and tool version details, see the [Tool reference](/docs/en/agents-and-tools/tool-use/tool-reference). Programmatic tool calling is available via the Claude API and Microsoft Foundry.
## Quick start
Here's a simple example where Claude programmatically queries a database multiple times and aggregates results:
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
"content": "Query sales data for the West, East, and Central regions, then tell me which region had the highest revenue"
}
],
"tools": [
{
"type": "code\_execution\_20260120",
"name": "code\_execution"
},
{
"name": "query\_database",
"description": "Execute a SQL query against the sales database. Returns a list of rows as JSON objects.",
"input\_schema": {
"type": "object",
"properties": {
"sql": {
"type": "string",
"description": "SQL query to execute"
}
},
"required": ["sql"]
},
"allowed\_callers": ["code\_execution\_20260120"]
}
]
}'
```
```python Python
import anthropic
client = anthropic.Anthropic()
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=4096,
messages=[
{
"role": "user",
"content": "Query sales data for the West, East, and Central regions, then tell me which region had the highest revenue",
}
],
tools=[
{"type": "code\_execution\_20260120", "name": "code\_execution"},
{
"name": "query\_database",
"description": "Execute a SQL query against the sales database. Returns a list of rows as JSON objects.",
"input\_schema": {
"type": "object",
"properties": {
"sql": {"type": "string", "description": "SQL query to execute"}
},
"required": ["sql"],
},
"allowed\_callers": ["code\_execution\_20260120"],
},
],
)
print(response)
```
```typescript TypeScript hidelines={1..4}
import Anthropic from "@anthropic-ai/sdk";
const client = new Anthropic();
async function main() {
const response = await client.messages.create({
model: "claude-opus-4-6",
max\_tokens: 4096,
messages: [
{
role: "user",
content:
"Query sales data for the West, East, and Central regions, then tell me which region had the highest revenue"
}
],
tools: [
{
type: "code\_execution\_20260120",
name: "code\_execution"
},
{
name: "query\_database",
description:
"Execute a SQL query against the sales database. Returns a list of rows as JSON objects.",
input\_schema: {
type: "object" as const,
properties: {
sql: {
type: "string",
description: "SQL query to execute"
}
},
required: ["sql"]
},
allowed\_callers: ["code\_execution\_20260120"]
}
]
});
console.log(response);
}
main().catch(console.error);
```
```csharp C#
using Anthropic;
using Anthropic.Models.Messages;
using System;
using System.Collections.Generic;
using System.Text.Json;
using System.Threading.Tasks;
class Program
{
static async Task Main(string[] args)
{
AnthropicClient client = new();
var parameters = new MessageCreateParams
{
Model = Model.ClaudeOpus4\_6,
MaxTokens = 4096,
Messages = [
new() {
Role = Role.User,
Content = "Query sales data for the West, East, and Central regions, then tell me which region had the highest revenue"
}
],
Tools = [
new CodeExecutionTool20260120(),
new ToolUnion(new Tool()
{
Name = "query\_database",
Description = "Execute a SQL query against the sales database. Returns a list of rows as JSON objects.",
InputSchema = new InputSchema()
{
Properties = new Dictionary
{
["sql"] = JsonSerializer.SerializeToElement(new { type = "string", description = "SQL query to execute" }),
},
Required = ["sql"],
},
AllowedCallers = ["code\_execution\_20260120"]
}),
]
};
var message = await client.Messages.Create(parameters);
Console.WriteLine(message);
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
response, err := client.Messages.New(context.TODO(), anthropic.MessageNewParams{
Model: anthropic.ModelClaudeOpus4\_6,
MaxTokens: 4096,
Messages: []anthropic.MessageParam{
anthropic.NewUserMessage(anthropic.NewTextBlock("Query sales data for the West, East, and Central regions, then tell me which region had the highest revenue")),
},
Tools: []anthropic.ToolUnionParam{
{OfCodeExecutionTool20260120: &anthropic.CodeExecutionTool20260120Param{}},
{OfTool: &anthropic.ToolParam{
Name: "query\_database",
Description: anthropic.String("Execute a SQL query against the sales database. Returns a list of rows as JSON objects."),
InputSchema: anthropic.ToolInputSchemaParam{
Properties: map[string]any{
"sql": map[string]any{
"type": "string",
"description": "SQL query to execute",
},
},
Required: []string{"sql"},
},
AllowedCallers: []string{"code\_execution\_20260120"},
}},
},
})
if err != nil {
log.Fatal(err)
}
fmt.Println(response)
}
```
```java Java hidelines={1..7,9..13,-2..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.core.JsonValue;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.Tool;
import com.anthropic.models.messages.Tool.InputSchema;
import com.anthropic.models.messages.CodeExecutionTool20260120;
import java.util.List;
import java.util.Map;
public class Main {
public static void main(String[] args) {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
MessageCreateParams params = MessageCreateParams.builder()
.model("claude-opus-4-6")
.maxTokens(4096L)
.addUserMessage("Query sales data for the West, East, and Central regions, then tell me which region had the highest revenue")
.addTool(CodeExecutionTool20260120.builder().build())
.addTool(Tool.builder()
.name("query\_database")
.description("Execute a SQL query against the sales database. Returns a list of rows as JSON objects.")
.inputSchema(InputSchema.builder()
.properties(JsonValue.from(Map.of(
"sql", Map.of(
"type", "string",
"description", "SQL query to execute"
)
)))
.putAdditionalProperty("required", JsonValue.from(List.of("sql")))
.build())
.allowedCallers(List.of(Tool.AllowedCaller.of("code\_execution\_20260120")))
.build())
.build();
Message response = client.messages().create(params);
System.out.println(response);
}
}
```
```php PHP
messages->create(
maxTokens: 4096,
messages: [
['role' => 'user', 'content' => 'Query sales data for the West, East, and Central regions, then tell me which region had the highest revenue'],
],
model: 'claude-opus-4-6',
tools: [
[
'type' => 'code\_execution\_20260120',
'name' => 'code\_execution',
],
[
'name' => 'query\_database',
'description' => 'Execute a SQL query against the sales database. Returns a list of rows as JSON objects.',
'input\_schema' => [
'type' => 'object',
'properties' => [
'sql' => [
'type' => 'string',
'description' => 'SQL query to execute',
],
],
'required' => ['sql'],
],
'allowed\_callers' => ['code\_execution\_20260120'],
],
],
);
echo $message;
```
```ruby Ruby
require "anthropic"
client = Anthropic::Client.new
message = client.messages.create(
model: "claude-opus-4-6",
max\_tokens: 4096,
messages: [
{
role: "user",
content: "Query sales data for the West, East, and Central regions, then tell me which region had the highest revenue"
}
],
tools: [
{
type: "code\_execution\_20260120",
name: "code\_execution"
},
{
name: "query\_database",
description: "Execute a SQL query against the sales database. Returns a list of rows as JSON objects.",
input\_schema: {
type: "object",
properties: {
sql: {
type: "string",
description: "SQL query to execute"
}
},
required: ["sql"]
},
allowed\_callers: ["code\_execution\_20260120"]
}
]
)
puts message
```
## How programmatic tool calling works
When you configure a tool to be callable from code execution and Claude decides to use that tool:
1. Claude writes Python code that invokes the tool as a function, potentially including multiple tool calls and pre/post-processing logic
2. Claude runs this code in a sandboxed container via code execution
3. When a tool function is called, code execution pauses and the API returns a `tool\_use` block
4. You provide the tool result, and code execution continues (intermediate results are not loaded into Claude's context window)
5. Once all code execution completes, Claude receives the final output and continues working on the task
This approach is particularly useful for:
- \*\*Large data processing:\*\* Filter or aggregate tool results before they reach Claude's context
- \*\*Multi-step workflows:\*\* Save tokens and latency by calling tools serially or in a loop without sampling Claude in-between tool calls
- \*\*Conditional logic:\*\* Make decisions based on intermediate tool results
Custom tools are converted to async Python functions to support parallel tool calling. When Claude writes code that calls your tools, it uses `await` (e.g., `result = await query\_database("")`) and automatically includes the appropriate async wrapper function.
The async wrapper is omitted from code examples in this documentation for clarity.
## Core concepts
### The `allowed\_callers` field
The `allowed\_callers` field specifies which contexts can invoke a tool:
```json
{
"name": "query\_database",
"description": "Execute a SQL query against the database",
"input\_schema": {
// ...
},
"allowed\_callers": ["code\_execution\_20260120"]
}
```
\*\*Possible values:\*\*
- `["direct"]` - Only Claude can call this tool directly (default if omitted)
- `["code\_execution\_20260120"]` - Only callable from within code execution
- `["direct", "code\_execution\_20260120"]` - Callable both directly and from code execution
Choose either `["direct"]` or `["code\_execution\_20260120"]` for each tool rather than enabling both, as this provides clearer guidance to Claude for how best to use the tool.
### The `caller` field in responses
Every tool use block includes a `caller` field indicating how it was invoked:
\*\*Direct invocation (traditional tool use):\*\*
```json
{
"type": "tool\_use",
"id": "toolu\_abc123",
"name": "query\_database",
"input": { "sql": "" },
"caller": { "type": "direct" }
}
```
\*\*Programmatic invocation:\*\*
```json
{
"type": "tool\_use",
"id": "toolu\_xyz789",
"name": "query\_database",
"input": { "sql": "" },
"caller": {
"type": "code\_execution\_20260120",
"tool\_id": "srvtoolu\_abc123"
}
}
```
The `tool\_id` references the code execution tool that made the programmatic call.
### Container lifecycle
Programmatic tool calling uses the same containers as code execution:
- \*\*Container creation:\*\* A new container is created for each session unless you reuse an existing one
- \*\*Expiration:\*\* Containers have a 30-day maximum lifetime and are cleaned up after 4.5 minutes of idle time
- \*\*Container ID:\*\* Returned in responses via the `container` field
- \*\*Reuse:\*\* Pass the container ID to maintain state across requests
When a tool is called programmatically and the container is waiting for your tool result, you must respond before the container expires. Monitor the `expires\_at` field. If the container expires, Claude may treat the tool call as timed out and retry it.
## Example workflow
Here's how a complete programmatic tool calling flow works:
### Step 1: Initial request
Send a request with code execution and a tool that allows programmatic calling. To enable programmatic calling, add the `allowed\_callers` field to your tool definition.
Provide detailed descriptions of your tool's output format in the tool description. If you specify that the tool returns JSON, Claude attempts to deserialize and process the result in code. The more detail you provide about the output schema, the better Claude can handle the response programmatically.
The request shape is identical to the [Quick start](#quick-start) example: include `code\_execution` in your tools list, add `allowed\_callers: ["code\_execution\_20260120"]` to any tool you want Claude to invoke from code, and send your user message.
### Step 2: API response with tool call
Claude writes code that calls your tool. The API pauses and returns:
```json
{
"role": "assistant",
"content": [
{
"type": "text",
"text": "I'll query the purchase history and analyze the results."
},
{
"type": "server\_tool\_use",
"id": "srvtoolu\_abc123",
"name": "code\_execution",
"input": {
"code": "results = await query\_database('')\ntop\_customers = sorted(results, key=lambda x: x['revenue'], reverse=True)[:5]\nprint(f'Top 5 customers: {top\_customers}')"
}
},
{
"type": "tool\_use",
"id": "toolu\_def456",
"name": "query\_database",
"input": { "sql": "" },
"caller": {
"type": "code\_execution\_20260120",
"tool\_id": "srvtoolu\_abc123"
}
}
],
"container": {
"id": "container\_xyz789",
"expires\_at": "2025-01-15T14:30:00Z"
},
"stop\_reason": "tool\_use"
}
```
### Step 3: Provide tool result
Include the full conversation history plus your tool result:
```python Python nocheck
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=4096,
container="container\_xyz789", # Reuse the container
messages=[
{
"role": "user",
"content": "Query customer purchase history from the last quarter and identify our top 5 customers by revenue",
},
{
"role": "assistant",
"content": [
{
"type": "text",
"text": "I'll query the purchase history and analyze the results.",
},
{
"type": "server\_tool\_use",
"id": "srvtoolu\_abc123",
"name": "code\_execution",
"input": {"code": "..."},
},
{
"type": "tool\_use",
"id": "toolu\_def456",
"name": "query\_database",
"input": {"sql": ""},
"caller": {
"type": "code\_execution\_20260120",
"tool\_id": "srvtoolu\_abc123",
},
},
],
},
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_def456",
"content": '[{"customer\_id": "C1", "revenue": 45000}, {"customer\_id": "C2", "revenue": 38000}, ...]',
}
],
},
],
tools=[...],
)
print(response)
```
```typescript TypeScript nocheck
const response = await client.messages.create({
model: "claude-opus-4-6",
max\_tokens: 4096,
container: "container\_xyz789", // Reuse the container
messages: [
{
role: "user",
content:
"Query customer purchase history from the last quarter and identify our top 5 customers by revenue"
},
{
role: "assistant",
content: [
{ type: "text", text: "I'll query the purchase history and analyze the results." },
{
type: "server\_tool\_use",
id: "srvtoolu\_abc123",
name: "code\_execution",
input: { code: "..." }
},
{
type: "tool\_use",
id: "toolu\_def456",
name: "query\_database",
input: { sql: "" },
caller: {
type: "code\_execution\_20260120",
tool\_id: "srvtoolu\_abc123"
}
}
]
},
{
role: "user",
content: [
{
type: "tool\_result",
tool\_use\_id: "toolu\_def456",
content:
'[{"customer\_id": "C1", "revenue": 45000}, {"customer\_id": "C2", "revenue": 38000}, ...]'
}
]
}
],
tools: [
/\* ... \*/
]
});
console.log(response);
```
```csharp C# nocheck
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
Container = "container\_xyz789",
Messages =
[
new()
{
Role = Role.User,
Content = "Query customer purchase history from the last quarter and identify our top 5 customers by revenue"
},
new()
{
Role = Role.Assistant,
Content = new ContentBlock[]
{
new TextBlock { Text = "I'll query the purchase history and analyze the results." },
new ServerToolUseBlock
{
Id = "srvtoolu\_abc123",
Name = "code\_execution",
Input = new { code = "..." }
},
new ToolUseBlock
{
Id = "toolu\_def456",
Name = "query\_database",
Input = new { sql = "" },
Caller = new ToolCaller
{
Type = "code\_execution\_20260120",
ToolId = "srvtoolu\_abc123"
}
}
}
},
new()
{
Role = Role.User,
Content = new ContentBlockParam[]
{
new ToolResultBlockParam
{
ToolUseID = "toolu\_def456",
Content = "[{\"customer\_id\": \"C1\", \"revenue\": 45000}, {\"customer\_id\": \"C2\", \"revenue\": 38000}, ...]"
}
}
}
],
Tools = []
};
var message = await client.Messages.Create(parameters);
Console.WriteLine(message);
}
}
```
```go Go nocheck hidelines={1..13,-1}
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
Container: anthropic.MessageNewParamsContainerUnion{
OfString: anthropic.String("container\_xyz789"),
},
Messages: []anthropic.MessageParam{
anthropic.NewUserMessage(anthropic.NewTextBlock("Query customer purchase history from the last quarter and identify our top 5 customers by revenue")),
{
Role: anthropic.MessageParamRoleAssistant,
Content: []anthropic.ContentBlockParamUnion{
anthropic.NewTextBlock("I'll query the purchase history and analyze the results."),
{OfServerToolUse: &anthropic.ServerToolUseBlockParam{
ID: "srvtoolu\_abc123",
Name: anthropic.ServerToolUseBlockParamNameCodeExecution,
Input: map[string]any{"code": "..."},
}},
{OfToolUse: &anthropic.ToolUseBlockParam{
ID: "toolu\_def456",
Name: "query\_database",
Input: map[string]any{"sql": ""},
Caller: anthropic.ServerToolUseBlockParamCallerUnion{
OfCodeExecution20260120: &anthropic.ServerToolCaller20260120Param{
ToolID: "srvtoolu\_abc123",
},
},
}},
},
},
{
Role: anthropic.MessageParamRoleUser,
Content: []anthropic.ContentBlockParamUnion{
{OfToolResult: &anthropic.ToolResultBlockParam{
ToolUseID: "toolu\_def456",
Content: []anthropic.ToolResultBlockParamContentUnion{
{OfText: &anthropic.TextBlockParam{
Text: `[{"customer\_id": "C1", "revenue": 45000}, {"customer\_id": "C2", "revenue": 38000}, ...]`,
}},
},
}},
},
},
},
Tools: []anthropic.ToolUnionParam{
{OfCodeExecutionTool20260120: &anthropic.CodeExecutionTool20260120Param{}},
},
})
if err != nil {
log.Fatal(err)
}
fmt.Println(response)
}
```
```java Java nocheck hidelines={1..3,5..8,10..17,-2..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.core.JsonValue;
import com.anthropic.models.messages.CodeExecutionTool20260120;
import com.anthropic.models.messages.ContentBlockParam;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.Model;
import com.anthropic.models.messages.ServerToolUseBlockParam;
import com.anthropic.models.messages.TextBlockParam;
import com.anthropic.models.messages.ToolResultBlockParam;
import com.anthropic.models.messages.ToolUseBlockParam;
import java.util.List;
import java.util.Map;
public class ContainerReuse {
public static void main(String[] args) {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
MessageCreateParams params = MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(4096L)
.container("container\_xyz789")
.addUserMessage("Query customer purchase history from the last quarter and identify our top 5 customers by revenue")
.addAssistantMessageOfBlockParams(List.of(
ContentBlockParam.ofText(
TextBlockParam.builder()
.text("I'll query the purchase history and analyze the results.")
.build()),
ContentBlockParam.ofServerToolUse(
ServerToolUseBlockParam.builder()
.id("srvtoolu\_abc123")
.name("code\_execution")
.input(JsonValue.from(Map.of("code", "...")))
.build()),
ContentBlockParam.ofToolUse(
ToolUseBlockParam.builder()
.id("toolu\_def456")
.name("query\_database")
.input(JsonValue.from(Map.of("sql", "")))
.codeExecution20260120Caller("srvtoolu\_abc123")
.build())
))
.addUserMessageOfBlockParams(List.of(
ContentBlockParam.ofToolResult(
ToolResultBlockParam.builder()
.toolUseId("toolu\_def456")
.content("[{\"customer\_id\": \"C1\", \"revenue\": 45000}, {\"customer\_id\": \"C2\", \"revenue\": 38000}, ...]")
.build())
))
.addTool(CodeExecutionTool20260120.builder().build())
.build();
Message response = client.messages().create(params);
System.out.println(response);
}
}
```
```php PHP hidelines={1..6} nocheck
messages->create(
maxTokens: 4096,
messages: [
[
'role' => 'user',
'content' => 'Query customer purchase history from the last quarter and identify our top 5 customers by revenue',
],
[
'role' => 'assistant',
'content' => [
[
'type' => 'text',
'text' => "I'll query the purchase history and analyze the results.",
],
[
'type' => 'server\_tool\_use',
'id' => 'srvtoolu\_abc123',
'name' => 'code\_execution',
'input' => ['code' => '...'],
],
[
'type' => 'tool\_use',
'id' => 'toolu\_def456',
'name' => 'query\_database',
'input' => ['sql' => ''],
'caller' => [
'type' => 'code\_execution\_20260120',
'tool\_id' => 'srvtoolu\_abc123',
],
],
],
],
[
'role' => 'user',
'content' => [
[
'type' => 'tool\_result',
'tool\_use\_id' => 'toolu\_def456',
'content' => '[{"customer\_id": "C1", "revenue": 45000}, {"customer\_id": "C2", "revenue": 38000}, ...]',
],
],
],
],
model: 'claude-opus-4-6',
container: 'container\_xyz789',
tools: [],
);
echo $message;
```
```ruby Ruby nocheck
require "anthropic"
client = Anthropic::Client.new
message = client.messages.create(
model: "claude-opus-4-6",
max\_tokens: 4096,
container: "container\_xyz789",
messages: [
{
role: "user",
content: "Query customer purchase history from the last quarter and identify our top 5 customers by revenue"
},
{
role: "assistant",
content: [
{
type: "text",
text: "I'll query the purchase history and analyze the results."
},
{
type: "server\_tool\_use",
id: "srvtoolu\_abc123",
name: "code\_execution",
input: { code: "..." }
},
{
type: "tool\_use",
id: "toolu\_def456",
name: "query\_database",
input: { sql: "" },
caller: {
type: "code\_execution\_20260120",
tool\_id: "srvtoolu\_abc123"
}
}
]
},
{
role: "user",
content: [
{
type: "tool\_result",
tool\_use\_id: "toolu\_def456",
content: '[{"customer\_id": "C1", "revenue": 45000}, {"customer\_id": "C2", "revenue": 38000}, ...]'
}
]
}
],
tools: [
{ type: "code\_execution\_20260120", name: "code\_execution" }
]
)
puts message
```
### Step 4: Next tool call or completion
The code execution continues and processes the results. If additional tool calls are needed, repeat Step 3 until all tool calls are satisfied.
### Step 5: Final response
Once the code execution completes, Claude provides the final response:
```json
{
"content": [
{
"type": "code\_execution\_tool\_result",
"tool\_use\_id": "srvtoolu\_abc123",
"content": {
"type": "code\_execution\_result",
"stdout": "Top 5 customers by revenue:\n1. Customer C1: $45,000\n2. Customer C2: $38,000\n3. Customer C5: $32,000\n4. Customer C8: $28,500\n5. Customer C3: $24,000",
"stderr": "",
"return\_code": 0,
"content": []
}
},
{
"type": "text",
"text": "I've analyzed the purchase history from last quarter. Your top 5 customers generated $167,500 in total revenue, with Customer C1 leading at $45,000."
}
],
"stop\_reason": "end\_turn"
}
```
## Advanced patterns
### Batch processing with loops
Claude can write code that processes multiple items efficiently:
```python hidelines={1..4,-1}
async def query\_database(sql):
return [{"revenue": 100}]
async def \_claude\_code():
regions = ["West", "East", "Central", "North", "South"]
results = {}
for region in regions:
data = await query\_database(f"")
results[region] = sum(row["revenue"] for row in data)
# Process results programmatically
top\_region = max(results.items(), key=lambda x: x[1])
print(f"Top region: {top\_region[0]} with ${top\_region[1]:,} in revenue")
\_ = \_claude\_code
```
This pattern:
- Reduces model round-trips from N (one per region) to 1
- Processes large result sets programmatically before returning to Claude
- Saves tokens by only returning aggregated conclusions instead of raw data
### Early termination
Claude can stop processing as soon as success criteria are met:
```python hidelines={1..4,-1}
async def check\_health(ep):
return "healthy"
async def \_claude\_code():
endpoints = ["us-east", "eu-west", "apac"]
for endpoint in endpoints:
status = await check\_health(endpoint)
if status == "healthy":
print(f"Found healthy endpoint: {endpoint}")
break # Stop early, don't check remaining
\_ = \_claude\_code
```
### Conditional tool selection
```python hidelines={1..15,-1}
async def get\_file\_info(p):
return {"size": 500}
async def read\_full\_file(p):
return "content"
async def read\_file\_summary(p):
return "summary"
path = "/tmp/example.txt"
async def \_claude\_code():
file\_info = await get\_file\_info(path)
if file\_info["size"] < 10000:
content = await read\_full\_file(path)
else:
content = await read\_file\_summary(path)
print(content)
\_ = \_claude\_code
```
### Data filtering
```python hidelines={1..7,-1}
async def fetch\_logs(sid):
return ["INFO: ok", "ERROR: failed"]
server\_id = "srv-01"
async def \_claude\_code():
logs = await fetch\_logs(server\_id)
errors = [log for log in logs if "ERROR" in log]
print(f"Found {len(errors)} errors")
for error in errors[-10:]: # Only return last 10 errors
print(error)
\_ = \_claude\_code
```
## Response format
### Programmatic tool call
When code execution calls a tool:
```json
{
"type": "tool\_use",
"id": "toolu\_abc123",
"name": "query\_database",
"input": { "sql": "" },
"caller": {
"type": "code\_execution\_20260120",
"tool\_id": "srvtoolu\_xyz789"
}
}
```
### Tool result handling
Your tool result is passed back to the running code:
```json
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_abc123",
"content": "[{\"customer\_id\": \"C1\", \"revenue\": 45000, \"orders\": 23}, {\"customer\_id\": \"C2\", \"revenue\": 38000, \"orders\": 18}, ...]"
}
]
}
```
### Code execution completion
When all tool calls are satisfied and code completes:
```json
{
"type": "code\_execution\_tool\_result",
"tool\_use\_id": "srvtoolu\_xyz789",
"content": {
"type": "code\_execution\_result",
"stdout": "Analysis complete. Top 5 customers identified from 847 total records.",
"stderr": "",
"return\_code": 0,
"content": []
}
}
```
## Error handling
### Common errors
| Error | Description | Solution |
|-------|-------------|----------|
| `invalid\_tool\_input` | Tool input doesn't match schema | Validate your tool's input\_schema |
| `tool\_not\_allowed` | Tool doesn't allow the requested caller type | Check `allowed\_callers` includes the right contexts |
| `missing\_beta\_header` | Required beta header not provided (Bedrock and Vertex AI only; programmatic tool calling is GA on the first-party Claude API) | Add the required beta headers to your request |
### Container expiration during tool call
If your tool takes too long to respond, the code execution receives a `TimeoutError`. Claude sees this in stderr and typically retries:
```json
{
"type": "code\_execution\_tool\_result",
"tool\_use\_id": "srvtoolu\_abc123",
"content": {
"type": "code\_execution\_result",
"stdout": "",
"stderr": "TimeoutError: Calling tool ['query\_database'] timed out.",
"return\_code": 0,
"content": []
}
}
```
To prevent timeouts:
- Monitor the `expires\_at` field in responses
- Implement timeouts for your tool execution
- Consider breaking long operations into smaller chunks
### Tool execution errors
If your tool returns an error:
```json
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_abc123",
"content": "Error: Query timeout - table lock exceeded 30 seconds"
}
```
Claude's code receives this error and can handle it appropriately.
## Constraints and limitations
### Feature incompatibilities
- \*\*Structured outputs:\*\* Tools with `strict: true` are not supported with programmatic calling
- \*\*Tool choice:\*\* You cannot force programmatic calling of a specific tool via `tool\_choice`
- \*\*Parallel tool use:\*\* `disable\_parallel\_tool\_use: true` is not supported with programmatic calling
### Tool restrictions
The following tools cannot currently be called programmatically, but support may be added in future releases:
- Tools provided by an [MCP connector](/docs/en/agents-and-tools/mcp-connector)
### Message formatting restrictions
When responding to programmatic tool calls, there are strict formatting requirements:
\*\*Tool result only responses:\*\* If there are pending programmatic tool calls waiting for results, your response message must contain \*\*only\*\* `tool\_result` blocks. You cannot include any text content, even after the tool results.
Invalid - Cannot include text when responding to programmatic tool calls:
```json
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01",
"content": "[{\"customer\_id\": \"C1\", \"revenue\": 45000}]"
},
{ "type": "text", "text": "What should I do next?" }
]
}
```
Valid - Only tool results when responding to programmatic tool calls:
```json
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01",
"content": "[{\"customer\_id\": \"C1\", \"revenue\": 45000}]"
}
]
}
```
This restriction only applies when responding to programmatic (code execution) tool calls. For regular client-side tool calls, you can include text content after tool results.
### Rate limits
Programmatic tool calls are subject to the same rate limits as regular tool calls. Each tool call from code execution counts as a separate invocation.
### Validate tool results before use
When implementing user-defined tools that will be called programmatically:
- \*\*Tool results are returned as strings:\*\* They can contain any content, including code snippets or executable commands that may be processed by the execution environment.
- \*\*Validate external tool results:\*\* If your tool returns data from external sources or accepts user input, be aware of code injection risks if the output will be interpreted or executed as code.
## Token efficiency
Programmatic tool calling can significantly reduce token consumption:
- \*\*Tool results from programmatic calls are not added to Claude's context\*\* - only the final code output is
- \*\*Intermediate processing happens in code\*\* - filtering, aggregation, etc. don't consume model tokens
- \*\*Multiple tool calls in one code execution\*\* - reduces overhead compared to separate model turns
For example, calling 10 tools directly uses ~10x the tokens of calling them programmatically and returning a summary.
## Usage and pricing
Programmatic tool calling uses the same pricing as code execution. See the [code execution pricing](/docs/en/agents-and-tools/tool-use/code-execution-tool#usage-and-pricing) for details.
Token counting for programmatic tool calls: Tool results from programmatic invocations do not count toward your input/output token usage. Only the final code execution result and Claude's response count.
## Best practices
### Tool design
- \*\*Provide detailed output descriptions:\*\* Since Claude deserializes tool results in code, clearly document the format (JSON structure, field types, etc.)
- \*\*Return structured data:\*\* JSON or other easily parseable formats work best for programmatic processing
- \*\*Keep responses concise:\*\* Return only necessary data to minimize processing overhead
### When to use programmatic calling
\*\*Good use cases:\*\*
- Processing large datasets where you only need aggregates or summaries
- Multi-step workflows with 3+ dependent tool calls
- Operations requiring filtering, sorting, or transformation of tool results
- Tasks where intermediate data shouldn't influence Claude's reasoning
- Parallel operations across many items (e.g., checking 50 endpoints)
\*\*Less ideal use cases:\*\*
- Single tool calls with simple responses
- Tools that need immediate user feedback
- Very fast operations where code execution overhead would outweigh the benefit
### Performance optimization
- \*\*Reuse containers\*\* when making multiple related requests to maintain state
- \*\*Batch similar operations\*\* in a single code execution when possible
## Troubleshooting
### Common issues
\*\*"Tool not allowed" error\*\*
- Verify your tool definition includes `"allowed\_callers": ["code\_execution\_20260120"]`
\*\*Container expiration\*\*
- Ensure you respond to tool calls before the container idles out (4.5 minutes of inactivity; 30-day hard maximum)
- Monitor the `expires\_at` field in responses
- Consider implementing faster tool execution
\*\*Tool result not parsed correctly\*\*
- Ensure your tool returns string data that Claude can deserialize
- Provide clear output format documentation in your tool description
### Debugging tips
1. \*\*Log all tool calls and results\*\* to track the flow
2. \*\*Check the `caller` field\*\* to confirm programmatic invocation
3. \*\*Monitor container IDs\*\* to ensure proper reuse
4. \*\*Test tools independently\*\* before enabling programmatic calling
## Why programmatic tool calling works
Claude's training includes extensive exposure to code, making it effective at reasoning through and chaining function calls. When tools are presented as callable functions within a code execution environment, Claude can leverage this strength to:
- \*\*Reason naturally about tool composition:\*\* Chain operations and handle dependencies as naturally as writing any Python code
- \*\*Process large results efficiently:\*\* Filter down large tool outputs, extract only relevant data, or write intermediate results to files before returning summaries to the context window
- \*\*Reduce latency significantly:\*\* Eliminate the overhead of re-sampling Claude between each tool call in multi-step workflows
This approach enables workflows that would be impractical with traditional tool use (such as processing files over 1M tokens) by allowing Claude to work with data programmatically rather than loading everything into the conversation context.
## Alternative implementations
Programmatic tool calling is a generalizable pattern that can be implemented outside of Anthropic's managed code execution. Here's an overview of the approaches:
### Client-side direct execution
Provide Claude with a code execution tool and describe what functions are available in that environment. When Claude invokes the tool with code, your application executes it locally where those functions are defined.
\*\*Advantages:\*\*
- Simple to implement with minimal re-architecting
- Full control over the environment and instructions
\*\*Disadvantages:\*\*
- Executes untrusted code outside of a sandbox
- Tool invocations can be vectors for code injection
\*\*Use when:\*\* Your application can safely execute arbitrary code, you want a simple solution, and Anthropic's managed offering doesn't fit your needs.
### Self-managed sandboxed execution
Same approach from Claude's perspective, but code runs in a sandboxed container with security restrictions (e.g., no network egress). If your tools require external resources, you'll need a protocol for executing tool calls outside the sandbox.
\*\*Advantages:\*\*
- Safe programmatic tool calling on your own infrastructure
- Full control over the execution environment
\*\*Disadvantages:\*\*
- Complex to build and maintain
- Requires managing both infrastructure and inter-process communication
\*\*Use when:\*\* Security is critical and Anthropic's managed solution doesn't fit your requirements.
### Anthropic-managed execution
Anthropic's programmatic tool calling is a managed version of sandboxed execution with an opinionated Python environment tuned for Claude. Anthropic handles container management, code execution, and secure tool invocation communication.
\*\*Advantages:\*\*
- Safe and secure by default
- Easy to enable with minimal configuration
- Environment and instructions optimized for Claude
Consider using Anthropic's managed solution if you're using the Claude API.
## Data retention
Programmatic tool calling is built on the code execution infrastructure and uses the same sandbox containers. Container data, including execution artifacts and outputs, is retained for up to 30 days.
For ZDR eligibility across all features, see [API and data retention](/docs/en/build-with-claude/api-and-data-retention).
## Related features

Learn about the underlying code execution capability that powers programmatic tool calling.

Understand the fundamentals of tool use with Claude.

Step-by-step guide for defining tools.