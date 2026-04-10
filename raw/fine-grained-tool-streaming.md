---
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/fine-grained-tool-streaming.md
ingested_at: 2026-04-05T11:00:42.030375+00:00
file_type: url
word_count: 1204
compiled: true
compiled_at: 2026-04-09T13:21:27.139925+00:00
---

# [no-title]

# Fine-grained tool streaming
Stream tool inputs character-by-character for latency-sensitive applications.
---
This feature is eligible for [Zero Data Retention (ZDR)](/docs/en/build-with-claude/api-and-data-retention). When your organization has a ZDR arrangement, data sent through this feature is not stored after the API response is returned.
Fine-grained tool streaming is generally available on all models and all platforms. It enables [streaming](/docs/en/build-with-claude/streaming) of tool use parameter values without buffering or JSON validation, reducing the latency to begin receiving large parameters.
When using fine-grained tool streaming, you may potentially receive invalid or partial JSON inputs. Make sure to account for these edge cases in your code.
## How to use fine-grained tool streaming
Fine-grained tool streaming is available on all models and all platforms (Claude API, Amazon Bedrock, Google Vertex AI, and Microsoft Foundry). To use it, set `eager\_input\_streaming` to `true` on any user-defined tool where you want fine-grained streaming enabled, and enable streaming on your request.
Here's an example of how to use fine-grained tool streaming with the API:
```bash Shell
curl https://api.anthropic.com/v1/messages \
-H "content-type: application/json" \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-d '{
"model": "claude-opus-4-6",
"max\_tokens": 65536,
"tools": [
{
"name": "make\_file",
"description": "Write text to a file",
"eager\_input\_streaming": true,
"input\_schema": {
"type": "object",
"properties": {
"filename": {
"type": "string",
"description": "The filename to write text to"
},
"lines\_of\_text": {
"type": "array",
"description": "An array of lines of text to write to the file"
}
},
"required": ["filename", "lines\_of\_text"]
}
}
],
"messages": [
{
"role": "user",
"content": "Can you write a long poem and make a file called poem.txt?"
}
],
"stream": true
}'
```
```python Python hidelines={1..2}
import anthropic
client = anthropic.Anthropic()
with client.messages.stream(
max\_tokens=65536,
model="claude-opus-4-6",
tools=[
{
"name": "make\_file",
"description": "Write text to a file",
"eager\_input\_streaming": True,
"input\_schema": {
"type": "object",
"properties": {
"filename": {
"type": "string",
"description": "The filename to write text to",
},
"lines\_of\_text": {
"type": "array",
"description": "An array of lines of text to write to the file",
},
},
"required": ["filename", "lines\_of\_text"],
},
}
],
messages=[
{
"role": "user",
"content": "Can you write a long poem and make a file called poem.txt?",
}
],
) as stream:
for event in stream:
pass
final\_message = stream.get\_final\_message()
print(final\_message.usage)
```
```typescript TypeScript hidelines={1..2}
import Anthropic from "@anthropic-ai/sdk";
const anthropic = new Anthropic();
const stream = anthropic.messages.stream({
model: "claude-opus-4-6",
max\_tokens: 65536,
tools: [
{
name: "make\_file",
description: "Write text to a file",
eager\_input\_streaming: true,
input\_schema: {
type: "object",
properties: {
filename: {
type: "string",
description: "The filename to write text to"
},
lines\_of\_text: {
type: "array",
description: "An array of lines of text to write to the file"
}
},
required: ["filename", "lines\_of\_text"]
}
}
],
messages: [
{
role: "user",
content: "Can you write a long poem and make a file called poem.txt?"
}
]
});
const message = await stream.finalMessage();
console.log(message.usage);
```
In this example, fine-grained tool streaming enables Claude to stream the lines of a long poem into the tool call `make\_file` without buffering to validate if the `lines\_of\_text` parameter is valid JSON. This means you can see the parameter stream as it arrives, without having to wait for the entire parameter to buffer and validate.
With fine-grained tool streaming, tool use chunks start streaming faster, and are often longer and contain fewer word breaks. This is due to differences in chunking behavior.
Example:
Without fine-grained streaming (15s delay):
```text
Chunk 1: '{"'
Chunk 2: 'query": "Ty'
Chunk 3: 'peScri'
Chunk 4: 'pt 5.0 5.1 '
Chunk 5: '5.2 5'
Chunk 6: '.3'
Chunk 8: ' new f'
Chunk 9: 'eatur'
...
```
With fine-grained streaming (3s delay):
```text
Chunk 1: '{"query": "TypeScript 5.0 5.1 5.2 5.3'
Chunk 2: ' new features comparison'
```

Because fine-grained streaming sends parameters without buffering or JSON validation, there is no guarantee that the resulting stream will complete in a valid JSON string.
Particularly, if the [stop reason](/docs/en/build-with-claude/handling-stop-reasons) `max\_tokens` is reached, the stream may end midway through a parameter and may be incomplete. You generally have to write specific support to handle when `max\_tokens` is reached.
## Accumulating tool input deltas
When a `tool\_use` content block streams, the initial `content\_block\_start` event contains `input: {}` (an empty object). This is a placeholder. The actual input arrives as a series of `input\_json\_delta` events, each carrying a `partial\_json` string fragment. Your code must concatenate these fragments and parse the result once the block closes.
The accumulation contract:
1. On `content\_block\_start` with `type: "tool\_use"`, initialize an empty string: `input\_json = ""`
2. For each `content\_block\_delta` with `type: "input\_json\_delta"`, append: `input\_json += event.delta.partial\_json`
3. On `content\_block\_stop`, parse the accumulated string: `json.loads(input\_json)`
The type mismatch between the initial `input: {}` (object) and `partial\_json` (string) is by design. The empty object marks the slot in the content array; the delta strings build the real value.
```python Python
import json
import anthropic
client = anthropic.Anthropic()
tool\_inputs = {} # index -> accumulated JSON string
with client.messages.stream(
model="claude-opus-4-6",
max\_tokens=1024,
tools=[
{
"name": "get\_weather",
"description": "Get current weather for a city",
"eager\_input\_streaming": True,
"input\_schema": {
"type": "object",
"properties": {"city": {"type": "string"}},
"required": ["city"],
},
}
],
messages=[{"role": "user", "content": "Weather in Paris?"}],
) as stream:
for event in stream:
if (
event.type == "content\_block\_start"
and event.content\_block.type == "tool\_use"
):
tool\_inputs[event.index] = ""
elif (
event.type == "content\_block\_delta"
and event.delta.type == "input\_json\_delta"
):
tool\_inputs[event.index] += event.delta.partial\_json
elif event.type == "content\_block\_stop" and event.index in tool\_inputs:
parsed = json.loads(tool\_inputs[event.index])
print(f"Tool input: {parsed}")
```
```typescript TypeScript hidelines={1..4}
import Anthropic from "@anthropic-ai/sdk";
const anthropic = new Anthropic();
const toolInputs: Record = {};
const stream = anthropic.messages.stream({
model: "claude-opus-4-6",
max\_tokens: 1024,
tools: [
{
name: "get\_weather",
description: "Get current weather for a city",
eager\_input\_streaming: true,
input\_schema: {
type: "object",
properties: { city: { type: "string" } },
required: ["city"]
}
}
],
messages: [{ role: "user", content: "Weather in Paris?" }]
});
for await (const event of stream) {
if (event.type === "content\_block\_start" && event.content\_block.type === "tool\_use") {
toolInputs[event.index] = "";
} else if (event.type === "content\_block\_delta" && event.delta.type === "input\_json\_delta") {
toolInputs[event.index] += event.delta.partial\_json;
} else if (event.type === "content\_block\_stop" && event.index in toolInputs) {
const parsed = JSON.parse(toolInputs[event.index]);
console.log("Tool input:", parsed);
}
}
```

The Python and TypeScript SDKs provide higher-level stream helpers (`stream.get\_final\_message()`, `stream.finalMessage()`) that perform this accumulation for you. Use the manual pattern above only when you need to react to partial input before the block closes, such as rendering a progress indicator or starting a downstream request early.
## Handling invalid JSON in tool responses
When using fine-grained tool streaming, you may receive invalid or incomplete JSON from the model. If you need to pass this invalid JSON back to the model in an error response block, you may wrap it in a JSON object to ensure proper handling (with a reasonable key). For example:
```json
{
"INVALID\_JSON": ""
}
```
This approach helps the model understand that the content is invalid JSON while preserving the original malformed data for debugging purposes.
When wrapping invalid JSON, make sure to properly escape any quotes or special characters in the invalid JSON string to maintain valid JSON structure in the wrapper object.
## Next steps

Full reference for server-sent events and stream event types.

Execute tools and return results in the required message format.

Full directory of Anthropic-schema tools and their version strings.