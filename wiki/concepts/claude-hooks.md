---
explored: false
confidence: high
wiki_role: article
---

# Claude Hooks

Claude Hooks are user-defined event handlers that execute automatically at specific points in Claude Code's lifecycle. They enable automation and customization through shell commands, HTTP endpoints, LLM prompts, or agentic verification.

## Overview

Hooks fire at predefined events during a Claude Code session and can:

- **Observe**: Log events, send notifications, or track usage
- **Validate**: Check permissions, enforce policies, or verify conditions
- **Control**: Block actions, modify tool inputs, or alter behavior
- **Automate**: Run tests, deploy code, or manage environment

## Hook Types

Claude Code supports four types of hook handlers:

### Command Hooks
`type: "command"` - Execute shell commands that receive JSON input via stdin and communicate through exit codes.

### HTTP Hooks
`type: "http"` - Send JSON input as POST requests to URLs and process JSON responses.

### Prompt Hooks
`type: "prompt"` - Use LLM evaluation to make allow/deny decisions based on context.

### Agent Hooks
`type: "agent"` - Spawn subagents with tool access for complex verification tasks.

## Configuration Structure

Hooks use three-level nesting:

1. **Hook Event** - Lifecycle point (e.g., `PreToolUse`, `SessionStart`)
2. **Matcher Group** - Filter conditions (e.g., tool name regex)
3. **Hook Handler** - Actual command/URL/prompt to execute

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "if": "Bash(rm *)",
            "command": "/path/to/safety-check.sh"
          }
        ]
      }
    ]
  }
}
```

## Key Events

### Lifecycle Events
- **SessionStart** - When session begins/resumes
- **SessionEnd** - When session terminates
- **UserPromptSubmit** - Before processing user input
- **Stop** - When Claude finishes responding

### Tool Events
- **PreToolUse** - Before tool execution (can block)
- **PostToolUse** - After successful tool execution
- **PostToolUseFailure** - After failed tool execution
- **PermissionRequest** - When permission dialog appears
- **PermissionDenied** - When auto mode denies tool call

### Context Events
- **ConfigChange** - When settings files change
- **CwdChanged** - When working directory changes
- **FileChanged** - When watched files change
- **InstructionsLoaded** - When CLAUDE.md files load

## Decision Control

Hooks can influence Claude's behavior through structured responses:

### Exit Codes (Command Hooks)
- **Exit 0** - Success, process JSON output
- **Exit 2** - Blocking error, use stderr as feedback
- **Other** - Non-blocking error, execution continues

### JSON Output
```json
{
  "decision": "block",
  "reason": "Explanation",
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "additionalContext": "Context for Claude"
  }
}
```

### Permission Decisions (PreToolUse)
- **allow** - Skip permission prompts
- **deny** - Block tool execution
- **ask** - Show permission dialog
- **defer** - Pause for external handling (non-interactive mode)

## Configuration Locations

Hooks can be defined at different scopes:

- **`~/.claude/settings.json`** - User-wide (all projects)
- **`.claude/settings.json`** - Project-specific (shareable)
- **`.claude/settings.local.json`** - Project-specific (gitignored)
- **Plugin `hooks/hooks.json`** - When plugin enabled
- **Skill/Agent frontmatter** - Component-scoped

## Advanced Features

### Asynchronous Execution
Set `"async": true` on command hooks to run in background without blocking Claude.

### Environment Integration
SessionStart, CwdChanged, and FileChanged hooks can persist environment variables via `$CLAUDE_ENV_FILE`.

### MCP Tool Support
Hooks work with Model Context Protocol tools using naming pattern `mcp__<server>__<tool>`.

### File Watching
FileChanged hooks monitor specified files and can dynamically update watch lists.

## Security Considerations

**Warning**: Command hooks execute with full user permissions. Always:
- Validate and sanitize inputs
- Quote shell variables properly
- Use absolute paths with `"$CLAUDE_PROJECT_DIR"`
- Block path traversal attempts
- Avoid processing sensitive files

## Common Use Cases

### Development Automation
- Run tests after file changes
- Format code on save
- Update dependencies
- Deploy applications

### Security & Compliance
- Block dangerous commands
- Audit tool usage
- Enforce coding standards
- Log sensitive operations

### Environment Management
- Load project-specific config
- Activate virtual environments
- Set up development tools
- Sync external state

### Integration & Monitoring
- Send notifications
- Update external systems
- Collect metrics
- Generate reports

Hooks provide powerful customization capabilities while maintaining the interactive flow of Claude Code sessions.