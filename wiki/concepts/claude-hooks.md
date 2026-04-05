# Claude Hooks

Claude Hooks are user-defined shell commands that execute at specific points in Claude Code's lifecycle, providing deterministic control over agent behavior outside the LLM's reasoning chain. They represent a fundamental shift from probabilistic compliance (prompts) to guaranteed enforcement (system-level interceptors).

## Core Concept

Hooks operate as middleware for AI agents, intercepting decisions rather than network requests. While prompts suggest behavior ("always run the linter"), hooks enforce it (linter runs after every file write, no exceptions). This addresses the reliability gap where prompt-based instructions achieve 70-90% compliance, while hooks achieve 100% compliance.

## How Hooks Work

Hooks are configured in `.claude/settings.json` and execute as shell commands at predefined events. When an event fires, Claude Code pipes a JSON payload containing event context to the hook script's stdin. The script can:

- Inspect the payload
- Perform validation
- Return a JSON response that influences Claude's behavior

## Event Types

### PreToolUse
Fires before a tool call executes. Primary safety and gatekeeping event.

**Payload**: Includes `tool_name` and `tool_input`
**Responses**: 
- `allow`: Execute immediately
- `deny`: Block execution with optional reason
- `ask`: Require human confirmation
- No output: Proceed through normal permission system

**Common uses**: Blocking destructive commands, enforcing file ownership boundaries, preventing writes to protected files.

### PostToolUse
Fires after a tool call completes. Quality assurance and observability event.

**Payload**: Includes tool name, inputs, and outputs
**Response**: `additionalContext` string injected into agent's context

Creates powerful feedback loops where agents self-correct based on hook output (e.g., linter errors automatically flow back to agent for fixing).

### Session Events
- **SessionStart**: Inject initial context, project state, environment configuration
- **SessionEnd**: Write progress summaries, commit work, generate reports

### Other Events
- **PreCompact**: Fires before context summarization, reveals what information is being lost
- **Stop**: Can block agents from finishing if completion criteria aren't met
- **SubagentStart/Stop**: Track parallel agent lifecycle in teams
- **UserPromptSubmit, Notification, PermissionRequest**: Additional workflow control points

## Hook Types

### Command Hooks
Straightforward shell commands. Deterministic, fast, predictable.
```json
{
  "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/validators/lint_on_save.sh"
}
```

### Prompt-Based Hooks
Send event context to Claude model for single-turn evaluation. Provides intelligent evaluation for semantic analysis.
```json
{
  "prompt": "Review this computation output. Does it contain valid risk metrics?"
}
```

### Agent-Based Hooks
Spawn Claude model with tool access for multi-turn verification. Most powerful for comprehensive review gates.
```json
{
  "prompt": "Review this agent's complete output. Verify all features are implemented."
}
```

## Architectural Patterns

### Safety Layer Pattern
PreToolUse hooks create hard boundaries:
```
Agent Decision → PreToolUse Hook → Safety Check → Allow/Deny → Tool Execution
```

### Quality Feedback Loop Pattern
PostToolUse hooks create automated feedback:
```
Tool Execution → PostToolUse Hook → Quality Check → additionalContext → Agent Adapts
```

### Observability Pipeline Pattern
All hook events feed monitoring system for real-time agent behavior visualization.

### Completion Gates Pattern
Stop hooks prevent premature task completion, ensuring quality standards are met.

## Per-Agent Hook Embedding

Hooks can be embedded directly in agent definitions rather than global settings, enabling per-agent validation tailored to specific roles:

```json
{
  "name": "risk-analyst",
  "description": "Assesses portfolio risk exposure",
  "hooks": {
    "PostToolUse": {
      "command": "validate_risk_metrics.py"
    },
    "Stop": {
      "prompt": "Verify all portfolio positions are covered"
    }
  }
}
```

## Key Principles

### Deterministic vs Probabilistic
- Use command hooks for safety boundaries (deterministic)
- Use prompt/agent hooks for quality assessment (intelligent)
- Never rely on prompt-based hooks for hard safety constraints

### Feedback Over Blocking
The most powerful pattern is injecting `additionalContext` that helps agents self-correct, rather than simply denying actions.

### Performance Considerations
Hooks execute synchronously and can block agents. Keep hook scripts fast (<5 seconds for file-level validation).

## Production Best Practices

1. **Start with single agent**: Get validation infrastructure working before scaling to teams
2. **Match hooks to purpose**: Use per-agent hooks rather than global ones
3. **Log everything**: Forward all hook events to observability endpoints
4. **Use PreCompact hooks**: Most underutilized but reveals critical context loss information
5. **Separate concerns**: Prompts for guidance, hooks for enforcement

## Impact on Agent Reliability

Hooks transform agent systems from "vibe coding at scale" to reproducible, auditable, governable behavior. They enable the trust infrastructure necessary for autonomous agent teams by ensuring critical constraints are enforced regardless of the agent's reasoning state, context pressure, or session length.

The combination of creative LLM reasoning with deterministic hook enforcement represents a fundamental architectural pattern for production AI systems where autonomy and control coexist rather than conflict.