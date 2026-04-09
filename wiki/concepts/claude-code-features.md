---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Features in SDK

A comprehensive guide to enabling and using Claude Code's filesystem-based features (CLAUDE.md, skills, hooks) in Agent SDK applications.

## Overview

The Agent SDK is built on the same foundation as Claude Code, providing access to filesystem-based features including:
- Project instructions (`CLAUDE.md` and rules)
- Skills (on-demand knowledge and workflows)
- Hooks (execution control and auditing)
- Settings inheritance from user and project levels

By default, SDK agents run in isolation mode. To access Claude Code features, you must explicitly enable them via `settingSources`.

## Setting Sources

The `settingSources` option controls which filesystem-based settings the SDK loads:

| Source | Location | What it loads |
|--------|----------|---------------|
| `"project"` | `<cwd>/.claude/` and parent directories | Project CLAUDE.md, rules, skills, hooks, settings |
| `"user"` | `~/.claude/` | User CLAUDE.md, rules, skills, settings |
| `"local"` | `<cwd>/` | CLAUDE.local.md, local settings (gitignored) |

```python
options=ClaudeAgentOptions(
    setting_sources=["user", "project"],  # Load both user and project settings
    allowed_tools=["Read", "Edit", "Bash"],
)
```

To match full Claude Code CLI behavior, use `["user", "project", "local"]`.

## Project Instructions (CLAUDE.md)

### Load Hierarchy
- **Project root**: `<cwd>/CLAUDE.md` or `<cwd>/.claude/CLAUDE.md`
- **Project rules**: `<cwd>/.claude/rules/*.md`
- **Parent directories**: CLAUDE.md files above cwd (loaded at session start)
- **Child directories**: CLAUDE.md files in subdirectories (loaded on demand)
- **Local**: `<cwd>/CLAUDE.local.md` (gitignored)
- **User**: `~/.claude/CLAUDE.md`
- **User rules**: `~/.claude/rules/*.md`

### Precedence
All levels are additive. When instructions conflict, outcomes depend on Claude's interpretation. Best practice: write non-conflicting rules or state precedence explicitly.

## Skills Integration

### Discovery and Loading
- Skills load on demand when relevant to the task
- Agent receives skill descriptions at startup
- Full skill content loads when invoked
- Must be filesystem artifacts (`.claude/skills/<name>/SKILL.md`)
- No programmatic skill registration API

### Required Configuration
```python
options=ClaudeAgentOptions(
    setting_sources=["user", "project"],  # Discovers skills
    allowed_tools=["Skill", "Read", "Grep"],  # Enable skill tool
)
```

## Hooks System

The SDK supports two hook types that run side by side:

### Filesystem Hooks
- Shell commands defined in `settings.json`
- Same as interactive Claude Code sessions
- Loaded via `settingSources`
- Support types: `"command"`, `"http"`, `"prompt"`, `"agent"`
- Run in main agent and subagents

### Programmatic Hooks
- Callback functions passed to `query()`
- Run in application process
- Return structured decisions
- Scoped to main session only

```python
async def audit_bash(input_data, tool_use_id, context):
    command = input_data.get("tool_input", {}).get("command", "")
    if "rm -rf" in command:
        return {"decision": "block", "reason": "Destructive command blocked"}
    return {}  # Allow execution

options=ClaudeAgentOptions(
    setting_sources=["project"],  # Loads filesystem hooks
    hooks={
        "PreToolUse": [HookMatcher(matcher="Bash", hooks=[audit_bash])]
    }
)
```

## Feature Selection Guide

| Goal | Use | SDK Configuration |
|------|-----|------------------|
| Project conventions | CLAUDE.md | `settingSources: ["project"]` |
| Reference material | Skills | `settingSources` + `allowedTools: ["Skill"]` |
| Reusable workflows | User-invocable skills | `settingSources` + `allowedTools: ["Skill"]` |
| Isolated subtasks | Subagents | `agents` parameter |
| Tool call auditing | Hooks | `hooks` parameter or filesystem hooks |
| External service access | MCP | `mcpServers` parameter |

## Context Costs

Every enabled feature adds to the agent's context window:
- CLAUDE.md files: Variable based on content size
- Skills: Descriptions at startup, full content on demand
- Hooks: Minimal overhead for callback registration
- Settings: Configuration metadata

Monitor token usage when enabling multiple features simultaneously.

## Best Practices

1. **Minimal Configuration**: Only enable features you need
2. **Clear Instructions**: Write non-conflicting CLAUDE.md content
3. **Skill Organization**: Structure skills by domain/purpose
4. **Hook Testing**: Validate hook logic before deployment
5. **Setting Inheritance**: Understand user vs project vs local precedence

## Related Concepts

- **Agent SDK**: The programmatic interface for Claude Code functionality
- **Subagents**: Isolated task delegation with fresh context
- **MCP Servers**: External service integration protocol
- **Permission Systems**: Tool access control mechanisms
- **Context Management**: Token budgeting and window optimization