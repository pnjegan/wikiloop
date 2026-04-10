---
explored: false
confidence: medium
wiki_role: article
---

# CCAF Domain 1: Agentic Loop Lifecycle

The agentic loop lifecycle represents the largest domain (27%) of the Claude Certified Agent Framework (CCAF) exam, focusing on the core execution patterns that enable autonomous AI agent operation.

## Core Agentic Loop Pattern

The agentic loop is an iterative cycle where Claude reads context, decides on actions, executes tool calls, evaluates results, and determines whether to continue or terminate. This multi-turn autonomous process maintains state across iterations:

**Read → Decide → Execute → Evaluate → Continue/Stop**

Unlike single request-response patterns, the agentic loop enables adaptive behavior where each iteration produces observable side effects (file writes, API calls, messages) that inform subsequent decisions. The loop terminates when Claude determines task completion or hits resource limits.

## Iterative Tool Call Processing

Claude's tool processing follows an adaptive rather than pre-planned approach:

1. **Context Analysis** — Evaluates user message plus accumulated tool results
2. **Tool Selection** — Chooses the most relevant tool from available options
3. **Parameter Construction** — Builds tool inputs based on current context
4. **Result Integration** — Incorporates tool output as new context
5. **Continuation Decision** — Determines if additional tool calls are needed

This iterative approach enables error recovery and path adaptation when unexpected results occur, maintaining autonomy while handling edge cases.

## Hook System Architecture

Hooks provide human oversight without breaking agent autonomy through shell commands that execute at specific lifecycle points:

### PreToolUse Hooks
- Fire before tool execution
- Can block dangerous operations (e.g., preventing `rm -rf /`)
- Modify parameters or log actions for audit trails
- Configured in `.claude/settings.json`

### PostToolUse Hooks
- Fire after tool completion
- Validate results and trigger notifications
- Transform output before Claude processes it
- Receive tool name, parameters, and results as environment variables

## Subagent Isolation Patterns

Subagents are independent Claude instances spawned by parent agents, each with isolated execution environments:

### Context Isolation
Subagent context windows remain separate from parents, preventing token budget exhaustion during exploratory tasks.

### Tool Restriction
Subagents can be limited to read-only operations, preventing unintended system mutations.

### Failure Isolation
Subagent crashes do not terminate parent loops, maintaining overall system stability.

## Orchestration vs Subagent Patterns

### When to Use Orchestrators
- Tasks have dependencies and require specific ordering
- Agents need shared state and explicit coordination
- Intermediate results must be exchanged between agents

### When to Use Subagents
- Tasks are independent and can run in parallel
- Fire-and-forget execution with result collection afterward
- No need for intermediate result sharing

**Decision Rule**: If agents need to share intermediate results, use orchestrators. If they operate independently, use subagents.

## CCAF Exam Focus Areas

This domain tests understanding of:
- Lifecycle phase transitions and state management
- Hook configuration and safety patterns
- Subagent isolation architecture
- Orchestration pattern selection
- Error handling and recovery mechanisms