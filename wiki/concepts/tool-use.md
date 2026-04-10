# Tool Use

Tool use is a contract between an application and Claude where the application specifies available operations and their input/output schemas, and Claude decides when and how to call them. The model never executes operations directly—it emits structured requests that the application (or Anthropic's servers) executes, with results flowing back into the conversation.

## Core Contract

The tool-use contract transforms Claude from a text generator into a function-calling interface:
- **Application responsibility**: Define schemas, handle execution, return results
- **Claude's responsibility**: Decide which tools to invoke based on conversation context
- **No autonomous execution**: Claude requests operations but never runs code itself

Engineers can integrate tool use like any typed API: define the schema, handle the callback, return a result. The difference is that the caller is a language model making context-aware decisions about which function to invoke.

## Where Tools Execute

Every tool falls into one of three execution categories:

### User-Defined Tools (Client-Executed)

The application writes the schema, executes the code, and returns results. This represents the vast majority of tool-use traffic.

**Flow**:
1. Claude responds with `tool_use` block containing tool name and JSON arguments
2. Application extracts arguments and runs the operation
3. Application sends output back in a `tool_result` block
4. Claude continues conversation with the result

Claude never sees the implementation—only the schema provided and the results returned.

### Anthropic-Schema Tools (Client-Executed)

For common operations (`bash`, `text_editor`, `computer`, `memory`), Anthropic publishes the tool schema while the application handles execution.

**Why use Anthropic schemas**:
- Trained-in reliability: Claude has been optimized on thousands of successful trajectories using these exact signatures
- Better error recovery: The model expects these specific interfaces
- Improved calling accuracy: More reliable than equivalent custom tools

Execution model is identical to user-defined tools, but the schema is the interface Claude already knows.

### Server-Executed Tools

For `web_search`, `web_fetch`, `code_execution`, and `tool_search`, Anthropic runs the code server-side.

**Characteristics**:
- Application enables the tool in the request
- Server handles execution loop before returning response
- No `tool_result` blocks needed from application
- Response contains `server_tool_use` blocks showing what ran and what returned
- Execution is complete by the time application receives response

## The Agentic Loop (Client Tools)

Client-executed tools require the application to drive an execution loop keyed on `stop_reason`:

```
while stop_reason == "tool_use":
    1. Send request with tools array and messages
    2. Receive response with tool_use blocks
    3. Execute each tool
    4. Format outputs as tool_result blocks
    5. Continue conversation with tool_result
```

The loop exits when `stop_reason` changes to:
- `"end_turn"` — Claude produced a final answer
- `"max_tokens"` — Token limit reached
- `"stop_sequence"` — Stop sequence encountered
- `"refusal"` — Claude refused the request

## The Server-Side Loop

Server-executed tools run their own iteration loop inside Anthropic's infrastructure. A single request might trigger multiple web searches or code executions before returning a response.

**Iteration limit handling**:
- Internal loop has a maximum iteration count
- If limit reached before completion: `stop_reason: "pause_turn"`
- Paused turn requires continuation: resend conversation including paused response
- Model continues from where it left off

## When to Use Tools

**Tool use fits when tasks require capabilities beyond text generation**:

- **Actions with side effects**: Sending emails, writing files, updating records
- **Fresh or external data**: Current prices, real-time information, database contents
- **Structured outputs**: JSON objects with guaranteed field shapes
- **System integration**: Databases, internal APIs, file systems

**Key indicator**: If you're writing regex to extract decisions from model output, that decision should have been a tool call. Parsing free-form text to recover structured intent indicates the structure belongs in the schema.

**Tool use doesn't fit when**:

- Model can answer from training alone (summarization, translation, general knowledge)
- Interaction is one-shot Q&A with no side effects
- Tool-calling latency would exceed the work itself

## Execution Approach Comparison

| Approach | Use Case | Execution Model |
|----------|----------|----------------|
| User-defined client tools | Custom business logic, internal APIs, proprietary data | Application handles execution and agentic loop |
| Anthropic-schema client tools | Standard dev operations (bash, file editing, browser control) | Application handles execution; trained-in schemas improve reliability |
| Server-executed tools | Web search, code sandbox, web fetch | Anthropic handles execution; application receives results directly |

## Related Concepts

- **Agentic workflows**: Tool use enables Claude to take autonomous actions based on conversation context
- **Streaming**: Tool use blocks can be streamed incrementally to reduce latency
- **Stop reasons**: Different stop reasons signal different continuation strategies
- **Schema design**: Tool effectiveness depends on clear, well-structured schemas

## References

- [Claude Platform Docs: How Tool Use Works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works.md)