---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Subagents

Specialized AI assistants that handle specific types of tasks within Claude Code. Each subagent runs in its own context window with a custom system prompt, specific tool access, and independent permissions.

## Core Concepts

Subagents preserve context by keeping exploration and implementation out of the main conversation. They enable constraint enforcement by limiting which tools a subagent can use, and provide reusable configurations across projects.

**Key Benefits:**
- Preserve context by isolating work in separate windows
- Enforce constraints through tool restrictions
- Reuse configurations across projects
- Specialize behavior with focused system prompts
- Control costs by routing to faster, cheaper models

## Built-in Subagents

Claude Code includes several built-in subagents:

- **Explore**: Fast, read-only agent optimized for searching and analyzing codebases (Haiku model)
- **Plan**: Research agent used during plan mode to gather context before presenting plans
- **General-purpose**: Capable agent for complex, multi-step tasks requiring both exploration and action

## Subagent Scopes

Subagents can be defined at different scopes with priority ordering:

1. Managed settings (organization-wide, highest priority)
2. CLI flag definitions (current session)
3. Project subagents (`.claude/agents/`)
4. User subagents (`~/.claude/agents/`)
5. Plugin subagents (lowest priority)

## Configuration Options

### Required Fields
- `name`: Unique identifier using lowercase letters and hyphens
- `description`: When Claude should delegate to this subagent

### Tool Control
- `tools`: Allowlist of specific tools the subagent can use
- `disallowedTools`: Denylist to remove tools from inherited set
- `mcpServers`: MCP servers available to this subagent

### Model and Performance
- `model`: Model to use (sonnet, opus, haiku, full ID, or inherit)
- `effort`: Effort level override for this subagent
- `maxTurns`: Maximum agentic turns before stopping

### Memory and Persistence
- `memory`: Persistent memory scope (user, project, or local)
- `skills`: Skills to preload into subagent context

### Workflow Control
- `permissionMode`: Permission handling override
- `background`: Always run as background task
- `isolation`: Run in temporary git worktree
- `hooks`: Lifecycle hooks scoped to this subagent

## Invocation Patterns

### Automatic Delegation
Claude automatically delegates based on task description and subagent descriptions.

### Explicit Invocation
1. **Natural language**: Name the subagent in prompts
2. **@-mention**: Guarantee specific subagent runs (`@"code-reviewer (agent)"`)
3. **Session-wide**: Run entire session as subagent (`claude --agent code-reviewer`)

### Foreground vs Background
- **Foreground**: Block main conversation until complete, pass through permission prompts
- **Background**: Run concurrently, pre-approve permissions upfront

## Memory System

Subagents with persistent memory can accumulate knowledge across conversations:

- **User scope** (`~/.claude/agent-memory/<name>/`): Cross-project learning
- **Project scope** (`.claude/agent-memory/<name>/`): Project-specific, shareable via version control
- **Local scope** (`.claude/agent-memory-local/<name>/`): Project-specific, not version controlled

## Hook Integration

Subagents support lifecycle hooks for validation and automation:

- **Frontmatter hooks**: Run only while subagent is active
- **Project hooks**: Respond to `SubagentStart` and `SubagentStop` events
- **Common events**: `PreToolUse`, `PostToolUse`, `Stop`

## Best Practices

1. **Design focused subagents**: Each should excel at one specific task
2. **Write detailed descriptions**: Claude uses these for delegation decisions
3. **Limit tool access**: Grant only necessary permissions
4. **Use appropriate models**: Match model capabilities to task complexity
5. **Share project subagents**: Check into version control for team use

## Context Management

Subagents create fresh context for each invocation but can be resumed to continue work. Transcripts persist independently of main conversation and support auto-compaction.

## Common Use Cases

- **Isolate high-volume operations**: Keep verbose output out of main context
- **Parallel research**: Independent investigations with separate subagents
- **Sequential workflows**: Chain subagents for multi-step processes
- **Specialized domains**: Domain-specific expertise (data science, security review)
- **Constraint enforcement**: Read-only analysis, specific tool restrictions