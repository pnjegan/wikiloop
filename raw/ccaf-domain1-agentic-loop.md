---
source: CCAF Exam Study Guide - Domain 1
ingested_at: 2026-04-04T11:00:00+00:00
compiled: true
compiled_at: 2026-04-04T11:03:35.855675+00:00
---

# CCAF Domain 1: Agentic Loop Lifecycle (27%)

The agentic loop is the core execution pattern that enables Claude to operate autonomously. It accounts for the largest portion of the CCAF exam because understanding this lifecycle is fundamental to building, debugging, and optimizing AI agent systems.

## What the Agentic Loop Is

The agentic loop is an iterative cycle where Claude reads context, decides what to do, executes a tool call, evaluates the result, and decides whether to continue or stop. This is not a single request-response — it is a multi-turn autonomous process where Claude maintains state across iterations.

The canonical cycle: **Read → Decide → Execute → Evaluate → Continue/Stop**

Each iteration produces observable side effects (file writes, API calls, messages) and Claude uses the accumulated results to inform subsequent decisions. The loop terminates when Claude determines the task is complete or when it hits a resource limit.

## How Claude Processes Tool Calls Iteratively

When Claude receives a task, it does not plan all steps upfront. Instead it:
1. Analyzes the current context (user message + tool results so far)
2. Selects the most relevant tool from available tools
3. Constructs tool input parameters based on context
4. Receives the tool result as new context
5. Decides whether another tool call is needed

This iterative approach means Claude adapts to unexpected results. A file read that returns an error causes Claude to try an alternative path rather than failing the entire sequence.

## PreToolUse and PostToolUse Hooks

Hooks are shell commands that execute automatically at specific points in the agentic loop. They provide human oversight without breaking autonomy:

- **PreToolUse hooks** fire before a tool executes. They can block dangerous operations (e.g., preventing `rm -rf /`), modify parameters, or log the action for audit.
- **PostToolUse hooks** fire after a tool returns. They can validate results, trigger notifications, or transform output before Claude sees it.

Hooks are configured in `.claude/settings.json` and execute in the user's shell environment. They receive the tool name, parameters, and (for PostToolUse) the result as environment variables.

## Subagent Isolation Patterns

Subagents are independent Claude instances spawned by a parent agent. Each subagent has its own context window, tool set, and lifecycle. Key isolation patterns:

- **Context isolation**: Subagent context does not pollute the parent. This prevents token budget exhaustion on exploratory tasks.
- **Tool restriction**: Subagents can be limited to read-only tools, preventing unintended mutations.
- **Failure isolation**: A subagent crash does not kill the parent loop.

## When to Use Orchestrators vs Subagents

**Orchestrators** manage multiple agents with shared state and explicit coordination. Use when tasks have dependencies and ordering matters.

**Subagents** are fire-and-forget with results collected afterward. Use when tasks are independent and can run in parallel.

The exam tests the ability to choose the right pattern for a given scenario. Rule of thumb: if agents need to share intermediate results, use an orchestrator. If they don't, use subagents.
