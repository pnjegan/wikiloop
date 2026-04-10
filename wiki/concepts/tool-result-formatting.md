# Tool Result Formatting

Tool result formatting defines how to structure responses when Claude requests tool execution, including handling success cases, errors, and multi-modal content.

## Overview

When Claude uses a tool, the developer must execute the tool and return results in a specific format. The formatting requirements differ between client tools (executed by the developer) and server tools (executed by Claude internally).

## Client Tool Result Structure

After Claude sends a `tool_use` block, respond with a user message containing a `tool_result` block:

```json
{
  "role": "user",
  "content": [
    {
      "type": "tool_result",
      "tool_use_id": "toolu_01A09q90qw90lq917835lq9",
      "content": "15 degrees",
      "is_error": false
    }
  ]
}
```

### Required Fields

- **tool_use_id**: Must match the `id` from the corresponding `tool_use` block
- **content**: The tool execution result (string, content blocks, or document blocks)

### Optional Fields

- **is_error**: Set to `true` when tool execution fails

## Content Format Options

### Simple String
```json
"content": "15 degrees"
```

### Content Block Array
```json
"content": [
  { "type": "text", "text": "15 degrees" },
  {
    "type": "image",
    "source": {
      "type": "base64",
      "media_type": "image/jpeg",
      "data": "/9j/4AAQSkZJRg..."
    }
  }
]
```

### Document Blocks
```json
"content": [
  { "type": "text", "text": "The weather is" },
  {
    "type": "document",
    "source": {
      "type": "text",
      "media_type": "text/plain",
      "data": "15 degrees"
    }
  }
]
```

### Empty Result
```json
"content": []
```

## Critical Formatting Requirements

### Tool Result Ordering

Tool result blocks **must** appear first in the content array, before any text:

```json
// ❌ INCORRECT - causes 400 error
{
  "role": "user",
  "content": [
    { "type": "text", "text": "Here are the results:" },
    { "type": "tool_result", "tool_use_id": "toolu_01" }
  ]
}

// ✅ CORRECT
{
  "role": "user",
  "content": [
    { "type": "tool_result", "tool_use_id": "toolu_01" },
    { "type": "text", "text": "What should I do next?" }
  ]
}
```

### Message Adjacency

Tool result messages must immediately follow the assistant's tool use message. No messages can appear between them.

## Error Handling

### Tool Execution Errors

When a tool fails during execution (network errors, API failures), return the error with `is_error: true`:

```json
{
  "type": "tool_result",
  "tool_use_id": "toolu_01A09q90qw90lq917835lq9",
  "content": "ConnectionError: the weather service API is not available (HTTP 500)",
  "is_error": true
}
```

Claude incorporates these errors into its response naturally: "I'm sorry, I was unable to retrieve the current weather because the weather service API is not available."

### Invalid Tool Use Errors

When Claude's tool request is malformed (missing parameters, wrong types):

```json
{
  "type": "tool_result",
  "tool_use_id": "toolu_01A09q90qw90lq917835lq9",
  "content": "Error: Missing required 'location' parameter",
  "is_error": true
}
```

Claude will retry 2-3 times with corrections. To eliminate invalid calls entirely, use strict tool use.

### Error Message Best Practices

Write instructive error messages:
- ❌ Generic: `"failed"`
- ✅ Specific: `"Rate limit exceeded. Retry after 60 seconds."`

Include what went wrong and what to try next.

## Server Tool Results

Server tools (like Web Search) are executed internally by Claude. Results are incorporated automatically without requiring tool_result formatting from the developer.

Server tool errors Claude handles transparently:
- `too_many_requests`: Rate limit exceeded
- `invalid_input`: Invalid search query
- `max_uses_exceeded`: Usage limit reached
- `query_too_long`: Query exceeds length limit
- `unavailable`: Internal error

## API Differences

Unlike other APIs that use special roles (`tool`, `function`) or separate tool messages, Claude integrates tools into the standard `user` and `assistant` message structure:

- **user messages**: Client content + `tool_result` blocks
- **assistant messages**: AI content + `tool_use` blocks

## Complete Tool Call Lifecycle

1. **Assistant sends tool_use**: Contains `id`, `name`, `input`
2. **Developer executes tool**: Runs corresponding function with provided input
3. **User sends tool_result**: Formatted response with matching `tool_use_id`
4. **Claude continues**: Uses result to complete the original user request

## Related Concepts

- [[tool-use]] — Core tool use framework
- [[tool-runner]] — SDK abstraction that automates this loop
- [[parallel-tool-use]] — Running multiple tools in one turn
- [[strict-tool-use]] — Eliminating invalid tool calls
- [[tool-definition]] — Defining tools for Claude to use