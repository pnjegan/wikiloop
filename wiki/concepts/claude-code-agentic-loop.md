---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Agentic Loop

The Claude Code agentic loop is the core execution model that powers autonomous AI agents using the Claude Agent SDK. It implements a continuous cycle where Claude evaluates prompts, executes tools, processes results, and repeats until tasks are complete.

## Loop Architecture

The agentic loop follows a five-step cycle:

1. **Receive prompt** - Claude receives the user prompt plus system prompt, tool definitions, and conversation history
2. **Evaluate and respond** - Claude determines how to proceed, potentially requesting tool calls
3. **Execute tools** - The SDK runs requested tools and collects results
4. **Repeat** - Steps 2-3 cycle as "turns" until Claude produces a response without tool calls
5. **Return result** - Final response with text, usage, cost, and session metadata

## Turns and Messages

A **turn** is one round trip through the loop - Claude produces output with tool calls, the SDK executes them, and results feed back automatically. Turns continue until Claude produces text-only output with no tool calls.

The SDK yields a stream of typed messages:
- `SystemMessage` - Session lifecycle events (init, compaction)
- `AssistantMessage` - Claude's responses including tool call requests
- `UserMessage` - Tool execution results sent back to Claude
- `StreamEvent` - Real-time streaming data (when enabled)
- `ResultMessage` - Final output with cost, usage, and success status

## Tool Execution Model

Tools provide action capabilities beyond text generation:

### Built-in Tools
- **File operations**: `Read`, `Edit`, `Write`
- **Search**: `Glob`, `Grep`
- **Execution**: `Bash`
- **Web**: `WebSearch`, `WebFetch`
- **Orchestration**: `Agent`, `Skill`, `AskUserQuestion`

### Execution Patterns
- Read-only tools can run concurrently
- State-modifying tools run sequentially to avoid conflicts
- Tool permissions control auto-approval vs. required authorization

## Context Management

The context window accumulates across turns without resetting:
- System prompt and tool definitions (prompt-cached)
- Full conversation history
- All tool inputs and outputs
- Project files (CLAUDE.md) when loaded

### Automatic Compaction
When approaching context limits, the SDK automatically summarizes older history while preserving recent exchanges. This maintains continuity while preventing context overflow.

## Control Mechanisms

### Limits and Safety
- `maxTurns` - Maximum tool-use round trips
- `maxBudgetUsd` - Cost threshold before stopping
- `effort` - Reasoning depth ("low", "medium", "high", "max")
- Permission modes control tool execution approval

### Session Continuity
Sessions can be resumed, continued, or forked using session IDs, maintaining full context across interactions.

## Integration Points

The agentic loop integrates with:
- **Hooks** - Callbacks for tool validation, output processing, lifecycle events
- **MCP Servers** - External service connections
- **Subagents** - Isolated task execution with fresh context
- **Streaming** - Real-time progress updates

## Production Considerations

### Performance
- Lower effort levels reduce cost and latency for simple tasks
- Subagents prevent context bloat for isolated work
- Tool selection affects context consumption

### Safety
- Permission systems gate dangerous operations
- Hooks enable validation and intervention
- Automatic limits prevent runaway execution
- Compaction preserves essential context while managing window size

The Claude Code agentic loop provides a robust foundation for autonomous AI agents that can reason, plan, execute tools, and adapt based on results while maintaining safety and cost controls.