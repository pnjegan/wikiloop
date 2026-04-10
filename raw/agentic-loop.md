---
source: manual-entry
ingested_at: 2025-01-01T00:00:00Z
file_type: md
word_count: 120
compiled: true
compiled_at: 2026-04-04T08:29:00.631125+00:00
---

# The Agentic Loop in Claude

The agentic loop is the core mechanism by which Claude processes tool calls iteratively. When a user sends a message, Claude reads it, decides which tool to call, executes the tool, reads the result, and decides whether to call another tool or respond directly.

This loop continues until Claude has enough information to provide a complete answer. The agentic loop is central to Claude Code's architecture and enables autonomous multi-step problem solving.

Key aspects:
- Tool selection happens at each step based on current context
- Results accumulate across iterations
- The loop terminates when the task is complete or a limit is reached
- Prompt engineering affects how efficiently the loop converges
