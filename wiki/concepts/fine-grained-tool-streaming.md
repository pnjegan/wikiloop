# Fine-Grained Tool Streaming

Fine-grained tool streaming is a capability in Claude's tool use system that enables character-by-character streaming of tool input parameters without buffering or JSON validation. This dramatically reduces latency for applications that need to react to tool parameters as they arrive, rather than waiting for complete, validated JSON objects.

## Overview

When using standard tool streaming, Claude buffers and validates JSON parameters before sending them. Fine-grained tool streaming bypasses this validation step, allowing parameters to stream immediately as they're generated. This is particularly valuable for tools with large parameters like file content, search queries, or generated text.

## Key Characteristics

### Latency Reduction
Fine-grained streaming can reduce the time to first parameter by 80-90% in some cases. For example:

- **Without fine-grained streaming**: 15s delay, small fragmented chunks
- **With fine-grained streaming**: 3s delay, larger coherent chunks

### Trade-offs
The speed comes with reduced guarantees:
- **No JSON validation** during streaming
- **Potentially incomplete** parameters if `max_tokens` is reached
- **Client-side handling** required for malformed JSON

## Implementation

Fine-grained tool streaming is available on all Claude models and platforms (Claude API, Amazon Bedrock, Google Vertex AI, Microsoft Foundry).

### Enabling the Feature
Set `eager_input_streaming: true` on any tool definition:

```python
tools=[
    {
        "name": "make_file",
        "description": "Write text to a file",
        "eager_input_streaming": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string"},
                "lines_of_text": {"type": "array"}
            },
            "required": ["filename", "lines_of_text"]
        }
    }
]
```

### Accumulating Input Deltas
The streaming contract requires manual accumulation:

1. **On `content_block_start`**: Initialize empty string for the tool input
2. **On `content_block_delta`** with `input_json_delta`: Append `partial_json` fragment
3. **On `content_block_stop`**: Parse accumulated JSON string

```python
import json

tool_inputs = {}

for event in stream:
    if event.type == "content_block_start" and event.content_block.type == "tool_use":
        tool_inputs[event.index] = ""
    elif event.type == "content_block_delta" and event.delta.type == "input_json_delta":
        tool_inputs[event.index] += event.delta.partial_json
    elif event.type == "content_block_stop" and event.index in tool_inputs:
        parsed = json.loads(tool_inputs[event.index])
```

### SDK Helpers
The Python and TypeScript SDKs provide high-level helpers that perform accumulation automatically:
- Python: `stream.get_final_message()`
- TypeScript: `stream.finalMessage()`

Use manual accumulation only when you need to react to partial input before completion.

## Error Handling

### Invalid JSON
When fine-grained streaming produces invalid JSON (due to `max_tokens` cutoff or generation errors), wrap it for error responses:

```json
{
  "INVALID_JSON": "<escaped malformed content>"
}
```

This preserves the malformed data for debugging while maintaining valid JSON structure.

### Edge Cases
- **Mid-parameter cutoff**: Handle `max_tokens` stop reason specifically
- **Incomplete arrays/objects**: Expect unclosed brackets or braces
- **Escape character issues**: Partial escape sequences may appear

## Use Cases

### Ideal Applications
- **Real-time file generation**: Stream long-form content as it's written
- **Progressive search queries**: Display queries as they're formulated
- **Interactive code generation**: Show code blocks while they're being generated
- **Streaming translations**: Display translated text incrementally

### When to Avoid
- Small, simple parameters (overhead not worth it)
- Strict JSON validation requirements
- Systems without robust error handling

## Streaming Behavior Differences

### Chunking Patterns
Fine-grained streaming produces:
- **Longer chunks**: More tokens per delta event
- **Fewer word breaks**: More coherent text fragments
- **Faster delivery**: Reduced time to first chunk

### Type Mismatch by Design
The initial `content_block_start` contains `input: {}` (empty object), while deltas provide strings. This is intentional:
- Empty object marks the slot in the content array
- Delta strings build the actual parameter value
- Final parsing happens on `content_block_stop`

## Zero Data Retention

Fine-grained tool streaming is eligible for Zero Data Retention (ZDR). When your organization has a ZDR arrangement, data sent through this feature is not stored after the API response is returned.

## Best Practices

1. **Always handle incomplete JSON**: Implement robust parsing with try-catch
2. **Monitor max_tokens**: Track when generation is truncated
3. **Buffer for UI consistency**: Even with streaming, consider buffering for display
4. **Test edge cases**: Simulate truncation and malformation scenarios
5. **Use SDK helpers when possible**: Let the SDK handle accumulation unless you need real-time access

## Related Concepts

- **Streaming**: The underlying capability that fine-grained tool streaming extends
- **Tool use**: The broader system for Claude to call external functions
- **Server-sent events**: The protocol used for streaming communication
- **Stop reasons**: Understanding why generation ended (especially `max_tokens`)