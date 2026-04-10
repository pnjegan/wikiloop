# Stop Reasons

Stop reasons indicate why Claude successfully completed its response generation in the Messages API. Unlike errors (which indicate failures), stop reasons are part of every successful API response and help applications handle different completion scenarios appropriately.

## Overview

The `stop_reason` field appears in every successful Messages API response. It tells you why Claude stopped generating its response, enabling robust handling of different response types.

## Stop Reason Types

### end_turn
The most common stop reason, indicating Claude finished its response naturally.

**Special case: Empty responses**
- Sometimes Claude returns an empty response (2-3 tokens with no content) with `stop_reason: "end_turn"`
- Common causes:
  - Adding text blocks immediately after tool results
  - Sending Claude's completed response back without adding anything
- Prevention: Never add text blocks immediately after tool results; send tool results directly without additional text
- Recovery: Add a continuation prompt in a NEW user message if needed

### max_tokens
Claude stopped because it reached the `max_tokens` limit specified in the request.

**Incomplete tool use blocks:**
- If truncated response contains incomplete tool use block, retry with higher `max_tokens`
- Check if last content block is type `tool_use` when `stop_reason == "max_tokens"`

### stop_sequence
Claude encountered one of the custom stop sequences provided in the request.

### tool_use
Claude is calling a tool and expects you to execute it. The tool runner can automatically handle tool execution, result formatting, and conversation management.

### pause_turn
Returned when the server-side sampling loop reaches its iteration limit (default 10) while executing server tools like web search or web fetch.

**Handling:**
- Response may contain `server_tool_use` block without corresponding `server_tool_result`
- Continue conversation by sending the response back as-is
- Implement retry logic with continuation limit (e.g., max 5 continuations)

### refusal
Claude refused to generate a response due to safety concerns.

**Mitigation:**
- Consider rephrasing or modifying the request
- For frequent refusals in Sonnet 4.5 or Opus 4.1, try Sonnet 4 (`claude-sonnet-4-20250514`) which has different usage restrictions

### model_context_window_exceeded
Claude stopped because it reached the model's context window limit. This allows requesting maximum possible tokens without knowing exact input size.

**Availability:**
- Default in Sonnet 4.5 and newer models
- For earlier models, use beta header `model-context-window-exceeded-2025-08-26`

## Best Practices

### Always check stop_reason
Implement explicit handling for each stop reason type in response logic.

### Handle truncated responses gracefully
For `max_tokens` or `model_context_window_exceeded`:
- Warn user about the specific limit
- Or continue generation with follow-up request

### Implement retry logic for pause_turn
When using server tools, handle `pause_turn` by continuing the conversation (maintain alternating roles, limit continuations).

### Request maximum tokens safely
Use `model_context_window_exceeded` to request maximum possible tokens without pre-calculating input size:
- Set `max_tokens` to practical ceiling (e.g., 64000 for non-streaming)
- Check stop reason to understand which limit was hit

## Stop Reasons vs. Errors

**Stop reasons (successful responses):**
- Part of response body
- Indicate why generation stopped normally
- Response contains valid content

**Errors (failed requests):**
- HTTP status codes 4xx or 5xx
- Indicate request processing failures
- Response contains error details

## Streaming Considerations

In streaming mode, `stop_reason` is:
- `null` in initial `message_start` event
- Provided in `message_delta` event
- Not provided in other events

## Common Patterns

### Tool use workflows
Loop until `stop_reason != "tool_use"`, executing tools and adding results to messages.

### Ensuring complete responses
Implement retry logic with continuation prompts when hitting `max_tokens`, limiting attempts to prevent infinite loops.

### Maximum token generation
Request high `max_tokens` value and check `model_context_window_exceeded` vs `max_tokens` to understand which limit was reached.

## Related Concepts

- [[tool-use]] — Understanding tool calling patterns
- [[claude-api]] — Messages API reference
- [[streaming]] — Handling streaming responses
- [[error-handling]] — Distinguishing errors from stop reasons
- [[context-management]] — Managing context window limits