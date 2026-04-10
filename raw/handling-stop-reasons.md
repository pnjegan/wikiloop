---
source: https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons.md
ingested_at: 2026-04-05T11:01:08.709847+00:00
file_type: url
word_count: 2497
compiled: true
compiled_at: 2026-04-09T13:22:48.294504+00:00
---

# [no-title]

# Handling stop reasons
---
When you make a request to the Messages API, Claude's response includes a `stop\_reason` field that indicates why the model stopped generating its response. Understanding these values is crucial for building robust applications that handle different response types appropriately.
For details about `stop\_reason` in the API response, see the [Messages API reference](/docs/en/api/messages).
## The stop\_reason field
The `stop\_reason` field is part of every successful Messages API response. Unlike errors, which indicate failures in processing your request, `stop\_reason` tells you why Claude successfully completed its response generation.
```json Example response
{
"id": "msg\_01234",
"type": "message",
"role": "assistant",
"content": [
{
"type": "text",
"text": "Here's the answer to your question..."
}
],
"stop\_reason": "end\_turn",
"stop\_sequence": null,
"usage": {
"input\_tokens": 100,
"output\_tokens": 50
}
}
```
## Stop reason values
### end\_turn
The most common stop reason. Indicates Claude finished its response naturally.
```python
from anthropic import Anthropic
client = Anthropic()
response = client.messages.create(
model="claude-sonnet-4-20250514",
max\_tokens=1024,
messages=[{"role": "user", "content": "Hello!"}],
)
if response.stop\_reason == "end\_turn":
# Process the complete response
print(response.content[0].text)
```
#### Empty responses with end\_turn
Sometimes Claude returns an empty response (exactly 2-3 tokens with no content) with `stop\_reason: "end\_turn"`. This typically happens when Claude interprets that the assistant turn is complete, particularly after tool results.
\*\*Common causes:\*\*
- Adding text blocks immediately after tool results (Claude learns to expect the user to always insert text after tool results, so it ends its turn to follow the pattern)
- Sending Claude's completed response back without adding anything (Claude already decided it's done, so it will remain done)
\*\*How to prevent empty responses:\*\*
```python nocheck
# INCORRECT: Adding text immediately after tool\_result
messages = [
{"role": "user", "content": "Calculate the sum of 1234 and 5678"},
{
"role": "assistant",
"content": [
{
"type": "tool\_use",
"id": "toolu\_123",
"name": "calculator",
"input": {"operation": "add", "a": 1234, "b": 5678},
}
],
},
{
"role": "user",
"content": [
{"type": "tool\_result", "tool\_use\_id": "toolu\_123", "content": "6912"},
{
"type": "text",
"text": "Here's the result", # Don't add text after tool\_result
},
],
},
]
# CORRECT: Send tool results directly without additional text
messages = [
{"role": "user", "content": "Calculate the sum of 1234 and 5678"},
{
"role": "assistant",
"content": [
{
"type": "tool\_use",
"id": "toolu\_123",
"name": "calculator",
"input": {"operation": "add", "a": 1234, "b": 5678},
}
],
},
{
"role": "user",
"content": [
{"type": "tool\_result", "tool\_use\_id": "toolu\_123", "content": "6912"}
],
}, # Just the tool\_result, no additional text
]
# If you still get empty responses after fixing the above:
def handle\_empty\_response(client, messages):
response = client.messages.create(
model="claude-opus-4-6", max\_tokens=1024, messages=messages
)
# Check if response is empty
if response.stop\_reason == "end\_turn" and not response.content:
# INCORRECT: Don't just retry with the empty response
# This won't work because Claude already decided it's done
# CORRECT: Add a continuation prompt in a NEW user message
messages.append({"role": "user", "content": "Please continue"})
response = client.messages.create(
model="claude-opus-4-6", max\_tokens=1024, messages=messages
)
return response
```
\*\*Best practices:\*\*
1. \*\*Never add text blocks immediately after tool results\*\* - This teaches Claude to expect user input after every tool use
2. \*\*Don't retry empty responses without modification\*\* - Simply sending the empty response back won't help
3. \*\*Use continuation prompts as a last resort\*\* - Only if the above fixes don't resolve the issue
### max\_tokens
Claude stopped because it reached the `max\_tokens` limit specified in your request.
```python
# Request with limited tokens
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=10,
messages=[{"role": "user", "content": "Explain quantum physics"}],
)
if response.stop\_reason == "max\_tokens":
# Response was truncated
print("Response was cut off at token limit")
# Consider making another request to continue
```
#### Incomplete tool use blocks
If Claude's response is cut off due to hitting the `max\_tokens` limit, and the truncated response contains an incomplete tool use block, you'll need to retry the request with a higher `max\_tokens` value to get the full tool use.
```python Python nocheck hidelines={1..8}
import anthropic
client = anthropic.Anthropic()
tools: list[dict] = []
messages: list[dict] = []
response = client.messages.create(
model="claude-opus-4-6", max\_tokens=1024, tools=tools, messages=messages
)
# Check if response was truncated during tool use
if response.stop\_reason == "max\_tokens":
# Check if the last content block is an incomplete tool\_use
last\_block = response.content[-1]
if last\_block.type == "tool\_use":
# Send the request with higher max\_tokens
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=4096, # Increased limit
messages=messages,
tools=tools,
)
```
```typescript TypeScript nocheck
// Check if response was truncated during tool use
if (response.stop\_reason === "max\_tokens") {
// Check if the last content block is an incomplete tool\_use
const lastBlock = response.content[response.content.length - 1];
if (lastBlock.type === "tool\_use") {
// Send the request with higher max\_tokens
response = await client.messages.create({
model: "claude-opus-4-6",
max\_tokens: 4096, // Increased limit
messages: messages,
tools: tools
});
}
}
```
```csharp C# nocheck
using System;
using System.Linq;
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
Messages = messages,
Tools = tools
};
var response = await client.Messages.Create(parameters);
if (response.StopReason == "max\_tokens")
{
var lastBlock = response.Content.Last();
if (lastBlock.Type == "tool\_use")
{
parameters.MaxTokens = 4096;
response = await client.Messages.Create(parameters);
}
}
}
}
```
```go Go hidelines={1..15,-3..-1}
package main
import (
"context"
"fmt"
"log"
"github.com/anthropics/anthropic-sdk-go"
)
func main() {
client := anthropic.NewClient()
tools := []anthropic.ToolUnionParam{}
messages := []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("test"))}
response, err := client.Messages.New(context.TODO(), anthropic.MessageNewParams{
Model: anthropic.ModelClaudeOpus4\_6,
MaxTokens: 1024,
Messages: messages,
Tools: tools,
})
if err != nil {
log.Fatal(err)
}
if response.StopReason == "max\_tokens" {
lastBlock := response.Content[len(response.Content)-1]
switch lastBlock.AsAny().(type) {
case anthropic.ToolUseBlock:
response, err = client.Messages.New(context.TODO(), anthropic.MessageNewParams{
Model: anthropic.ModelClaudeOpus4\_6,
MaxTokens: 4096,
Messages: messages,
Tools: tools,
})
if err != nil {
log.Fatal(err)
}
}
}
fmt.Println(response)
}
```
```java Java nocheck hidelines={1..13}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.Model;
import com.anthropic.models.messages.Tool;
import com.anthropic.models.messages.ContentBlock;
import java.util.List;
import com.anthropic.models.messages.StopReason;
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
List messages = List.of();
List tools = List.of();
Message response = client.messages().create(MessageCreateParams.builder().model(Model.CLAUDE\_OPUS\_4\_6).maxTokens(1024L).addUserMessage("test").build());
// Check if response was truncated during tool use
if (response.stopReason().isPresent() && response.stopReason().get().equals(StopReason.MAX\_TOKENS)) {
ContentBlock lastBlock = response.content().get(response.content().size() - 1);
if (lastBlock.toolUse().isPresent()) {
// Send the request with higher max\_tokens
response = client.messages().create(
MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(4096L) // Increased limit
.messages(messages)
.tools(tools)
.build()
);
}
}
```
```php PHP hidelines={1..6} nocheck
messages->create(
maxTokens: 1024,
messages: $messages,
model: 'claude-opus-4-6',
tools: $tools,
);
if ($response->stopReason === 'max\_tokens') {
$lastBlock = end($response->content);
if ($lastBlock->type === 'tool\_use') {
$response = $client->messages->create(
maxTokens: 4096,
messages: $messages,
model: 'claude-opus-4-6',
tools: $tools,
);
}
}
```
```ruby Ruby hidelines={1..15}
require "anthropic"
client = Anthropic::Client.new
tools = [
{
name: "get\_weather",
description: "Get the current weather in a given location",
input\_schema: { type: "object", properties: { location: { type: "string" } }, required: ["location"] }
}
]
messages = [
{ role: "user", content: "What's the weather in San Francisco?" }
]
response = client.messages.create(
model: "claude-opus-4-6",
max\_tokens: 1024,
messages: messages,
tools: tools
)
if response.stop\_reason == :max\_tokens
last\_block = response.content.last
if last\_block.type == :tool\_use
response = client.messages.create(
model: "claude-opus-4-6",
max\_tokens: 4096,
messages: messages,
tools: tools
)
end
end
```
### stop\_sequence
Claude encountered one of your custom stop sequences.
```python
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
stop\_sequences=["END", "STOP"],
messages=[{"role": "user", "content": "Generate text until you say END"}],
)
if response.stop\_reason == "stop\_sequence":
print(f"Stopped at sequence: {response.stop\_sequence}")
```
### tool\_use
Claude is calling a tool and expects you to execute it.
For most tool use implementations, we recommend using the [tool runner](/docs/en/agents-and-tools/tool-use/tool-runner) which automatically handles tool execution, result formatting, and conversation management.
```python nocheck
from anthropic import Anthropic
client = Anthropic()
weather\_tool = {
"name": "get\_weather",
"description": "Get the current weather in a given location",
"input\_schema": {
"type": "object",
"properties": {
"location": {"type": "string", "description": "City and state"},
},
"required": ["location"],
},
}
def execute\_tool(name, tool\_input):
"""Execute a tool and return the result."""
return f"Weather in {tool\_input.get('location', 'unknown')}: 72°F"
response = client.messages.create(
model="claude-sonnet-4-20250514",
max\_tokens=1024,
tools=[weather\_tool],
messages=[{"role": "user", "content": "What's the weather?"}],
)
if response.stop\_reason == "tool\_use":
# Extract and execute the tool
for content in response.content:
if content.type == "tool\_use":
result = execute\_tool(content.name, content.input)
# Return result to Claude for final response
```
### pause\_turn
Returned when the server-side sampling loop reaches its iteration limit while executing [server tools](/docs/en/agents-and-tools/tool-use/server-tools) like web search or web fetch. The default limit is 10 iterations per request.
When this happens, the response may contain a `server\_tool\_use` block without a corresponding `server\_tool\_result`. To let Claude finish processing, continue the conversation by sending the response back as-is.
```python nocheck
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
tools=[{"type": "web\_search\_20250305", "name": "web\_search"}],
messages=[{"role": "user", "content": "Search for latest AI news"}],
)
if response.stop\_reason == "pause\_turn":
# Continue the conversation by sending the response back
messages = [
{"role": "user", "content": original\_query},
{"role": "assistant", "content": response.content},
]
continuation = client.messages.create(
model="claude-opus-4-6",
messages=messages,
tools=[{"type": "web\_search\_20250305", "name": "web\_search"}],
)
```
Your application should handle `pause\_turn` in any agent loop that uses server tools. Simply add the assistant's response to your messages array and make another API request to let Claude continue.
### refusal
Claude refused to generate a response due to safety concerns.
```python
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
messages=[{"role": "user", "content": "[Unsafe request]"}],
)
if response.stop\_reason == "refusal":
# Claude declined to respond
print("Claude was unable to process this request")
# Consider rephrasing or modifying the request
```
If you encounter `refusal` stop reasons frequently while using Claude Sonnet 4.5 or Opus 4.1, you can try updating your API calls to use Sonnet 4 (`claude-sonnet-4-20250514`), which has different usage restrictions. Learn more about [understanding Sonnet 4.5's API safety filters](https://support.claude.com/en/articles/12449294-understanding-sonnet-4-5-s-api-safety-filters).

To learn more about refusals triggered by API safety filters for Claude Sonnet 4.5, see [Understanding Sonnet 4.5's API Safety Filters](https://support.claude.com/en/articles/12449294-understanding-sonnet-4-5-s-api-safety-filters).
### model\_context\_window\_exceeded
Claude stopped because it reached the model's context window limit. This allows you to request the maximum possible tokens without knowing the exact input size.
```python nocheck
# Request with maximum tokens to get as much as possible
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=64000, # Practical non-streaming ceiling (Opus 4.6 supports 128K with streaming)
messages=[
{"role": "user", "content": "Large input that uses most of context window..."}
],
)
if response.stop\_reason == "model\_context\_window\_exceeded":
# Response hit context window limit before max\_tokens
print("Response reached model's context window limit")
# The response is still valid but was limited by context window
```
This stop reason is available by default in Sonnet 4.5 and newer models. For earlier models, use the beta header `model-context-window-exceeded-2025-08-26` to enable this behavior.
## Best practices for handling stop reasons
### 1. Always check stop\_reason
Make it a habit to check the `stop\_reason` in your response handling logic:
```python nocheck
def handle\_response(response):
if response.stop\_reason == "tool\_use":
return handle\_tool\_use(response)
elif response.stop\_reason == "max\_tokens":
return handle\_truncation(response)
elif response.stop\_reason == "model\_context\_window\_exceeded":
return handle\_context\_limit(response)
elif response.stop\_reason == "pause\_turn":
return handle\_pause(response)
elif response.stop\_reason == "refusal":
return handle\_refusal(response)
else:
# Handle end\_turn and other cases
return response.content[0].text
```
### 2. Handle truncated responses gracefully
When a response is truncated due to token limits or context window:
```python nocheck
def handle\_truncated\_response(response):
if response.stop\_reason in ["max\_tokens", "model\_context\_window\_exceeded"]:
# Option 1: Warn the user about the specific limit
if response.stop\_reason == "max\_tokens":
message = "[Response truncated due to max\_tokens limit]"
else:
message = "[Response truncated due to context window limit]"
return f"{response.content[0].text}\n\n{message}"
# Option 2: Continue generation
messages = [
{"role": "user", "content": original\_prompt},
{"role": "assistant", "content": response.content[0].text},
]
continuation = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
messages=messages + [{"role": "user", "content": "Please continue"}],
)
return response.content[0].text + continuation.content[0].text
```
### 3. Implement retry logic for pause\_turn
When using [server tools](/docs/en/agents-and-tools/tool-use/server-tools), the API may return `pause\_turn` if the server-side sampling loop reaches its iteration limit (default 10). Handle this by continuing the conversation:
```python nocheck
def handle\_server\_tool\_conversation(client, user\_query, tools, max\_continuations=5):
"""
Handle server tool conversations that may require multiple continuations.
The server runs a sampling loop when executing server tools. If the loop
reaches its iteration limit, the API returns pause\_turn. Continue the
conversation by sending the response back to let Claude finish.
"""
messages = [{"role": "user", "content": user\_query}]
for \_ in range(max\_continuations):
response = client.messages.create(
model="claude-opus-4-6", messages=messages, tools=tools
)
if response.stop\_reason != "pause\_turn":
# Claude finished processing - return the final response
return response
# pause\_turn: replace the full message list to maintain alternating roles
messages = [
{"role": "user", "content": user\_query},
{"role": "assistant", "content": response.content},
]
# Reached max continuations - return the last response
return response
```
## Stop reasons vs. errors
It's important to distinguish between `stop\_reason` values and actual errors:
### Stop reasons (successful responses)
- Part of the response body
- Indicate why generation stopped normally
- Response contains valid content
### Errors (failed requests)
- HTTP status codes 4xx or 5xx
- Indicate request processing failures
- Response contains error details
```python
import anthropic
from anthropic import Anthropic
client = Anthropic()
try:
response = client.messages.create(
model="claude-sonnet-4-20250514",
max\_tokens=1024,
messages=[{"role": "user", "content": "Hello!"}],
)
# Handle successful response with stop\_reason
if response.stop\_reason == "max\_tokens":
print("Response was truncated")
except anthropic.APIError as e:
# Handle actual errors
if e.status\_code == 429:
print("Rate limit exceeded")
elif e.status\_code == 500:
print("Server error")
```
## Streaming considerations
When using streaming, `stop\_reason` is:
- `null` in the initial `message\_start` event
- Provided in the `message\_delta` event
- Not provided in any other events
```python
from anthropic import Anthropic
client = Anthropic()
with client.messages.stream(
model="claude-sonnet-4-20250514",
max\_tokens=1024,
messages=[{"role": "user", "content": "Hello!"}],
) as stream:
for event in stream:
if event.type == "message\_delta":
stop\_reason = event.delta.stop\_reason
if stop\_reason:
print(f"Stream ended with: {stop\_reason}")
```
## Common patterns
### Handling tool use workflows
\*\*Simpler with tool runner\*\*: The example below shows manual tool handling. For most use cases, the [tool runner](/docs/en/agents-and-tools/tool-use/tool-runner) automatically handles tool execution with much less code.
```python nocheck
def complete\_tool\_workflow(client, user\_query, tools):
messages = [{"role": "user", "content": user\_query}]
while True:
response = client.messages.create(
model="claude-opus-4-6", messages=messages, tools=tools
)
if response.stop\_reason == "tool\_use":
# Execute tools and continue
tool\_results = execute\_tools(response.content)
messages.append({"role": "assistant", "content": response.content})
messages.append({"role": "user", "content": tool\_results})
else:
# Final response
return response
```
### Ensuring complete responses
```python nocheck
def get\_complete\_response(client, prompt, max\_attempts=3):
messages = [{"role": "user", "content": prompt}]
full\_response = ""
for \_ in range(max\_attempts):
response = client.messages.create(
model="claude-opus-4-6", messages=messages, max\_tokens=4096
)
full\_response += response.content[0].text
if response.stop\_reason != "max\_tokens":
break
# Continue from where it left off
messages = [
{"role": "user", "content": prompt},
{"role": "assistant", "content": full\_response},
{"role": "user", "content": "Please continue from where you left off."},
]
return full\_response
```
### Getting maximum tokens without knowing input size
With the `model\_context\_window\_exceeded` stop reason, you can request the maximum possible tokens without calculating input size:
```python nocheck
def get\_max\_possible\_tokens(client, prompt):
"""
Get as many tokens as possible within the model's context window
without needing to calculate input token count
"""
response = client.messages.create(
model="claude-opus-4-6",
messages=[{"role": "user", "content": prompt}],
max\_tokens=64000, # Practical non-streaming ceiling (Opus 4.6 supports 128K with streaming)
)
if response.stop\_reason == "model\_context\_window\_exceeded":
# Got the maximum possible tokens given input size
print(
f"Generated {response.usage.output\_tokens} tokens (context limit reached)"
)
elif response.stop\_reason == "max\_tokens":
# Got exactly the requested tokens
print(f"Generated {response.usage.output\_tokens} tokens (max\_tokens reached)")
else:
# Natural completion
print(f"Generated {response.usage.output\_tokens} tokens (natural completion)")
return response.content[0].text
```
By properly handling `stop\_reason` values, you can build more robust applications that gracefully handle different response scenarios and provide better user experiences.