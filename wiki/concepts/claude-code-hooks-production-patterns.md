---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Hooks: Production Patterns

Claude Code hooks are user-defined commands that fire automatically at specific lifecycle points, transforming prompt-based suggestions into guaranteed execution patterns. They provide deterministic control over probabilistic AI behavior in production environments.

## Core Architecture

Hooks intercept Claude Code at 13 lifecycle events, running with full system user permissions outside any sandbox. Three hook types exist:

- **Command hooks** — shell scripts receiving JSON on stdin, communicating via exit codes
- **Prompt hooks** — single-turn yes/no decisions sent to Claude
- **Agent hooks** — spawn subagents with Read/Grep/Glob access for complex verification

Configuration hierarchy:
- `~/.claude/settings.json` — user-wide defaults
- `.claude/settings.json` — project-specific, version controlled
- `.claude/settings.local.json` — personal overrides, not committed
- Agent/skill frontmatter — portable governance (v2.1+)

## Lifecycle Events

**Session Management:**
- Setup — before session starts (--init/--maintenance flags)
- SessionStart — session opens or resumes
- SessionEnd — session terminates

**Conversation Turns:**
- UserPromptSubmit — user input received, before processing
- PreToolUse — before any tool executes (can block/modify)
- PermissionRequest — when Claude requests approval (can auto-approve)
- PostToolUse — after successful tool execution
- PostToolUseFailure — after tool failure
- Stop — when Claude finishes responding

**Agent Coordination:**
- SubagentStart/SubagentStop — subagent lifecycle

**System Events:**
- Notification — permission prompts, idle alerts
- PreCompact — before context window compaction

Exit codes: 0 (continue), 2 (block action), other (error).

## Production Patterns

### Auto-Format on Write
PostToolUse hook on `Write|Edit|MultiEdit` operations automatically runs Prettier/ESLint on modified files. Eliminates the gap between "please format" and guaranteed formatting.

### Security Blocking
PreToolUse hook on `Bash` commands checks against blocklist (`rm -rf /`, `DROP TABLE`, `git push --force`) and returns exit 2 to prevent execution. Prevents confidently-wrong dangerous operations.

### Auto-Approval for Safe Operations
PermissionRequest hook with matcher `Bash(npm test*)|Bash(npm run lint*)` automatically approves pre-vetted commands, eliminating repetitive approval dialogs.

### Async Test Runner (v2.1)
PostToolUse hook with `"async": true` triggers test suites without blocking Claude's execution. Tests run in background, results appear on next conversation turn.

### One-Command Onboarding
Setup hooks triggered by `claude --init` handle dependency installation, database setup, environment configuration. The `--init-only` flag supports CI/CD integration.

### Context Window Backup
PreCompact hook saves full conversation transcript before automatic compaction, preventing loss of debugging context.

### SessionStart Context Injection
SessionStart hook loads git status, recent commits, open issues into Claude's initial context, eliminating "let me check" preambles.

### Completion Enforcement
Stop hook runs test suite and returns exit 2 if tests fail, forcing Claude to continue until objective criteria pass. Creates self-correcting system behavior.

### Tool Input Modification (v2.0.10+)
PreToolUse hooks can silently modify tool inputs via `updatedInput` field. Use cases: forcing `--dry-run` flags, redirecting paths to sandboxes, redacting secrets.

### Skill-Scoped Hooks (v2.1)
Hooks embedded in agent/skill frontmatter travel with the skill, providing portable governance. Database migration skills include SQL safety checks, deployment skills enforce staging-first workflows.

## Type Selection Guidelines

**Command hooks (90% of use cases):** Deterministic operations like formatting, security blocking, test running. Fast and predictable.

**Prompt hooks (8% of use cases):** Judgment calls requiring LLM evaluation. "Does this contain secrets?" "Is this commit message descriptive?"

**Agent hooks (2% of use cases):** Complex verification requiring file inspection and pattern matching through Read/Grep/Glob tools.

## Limitations and Security

**Technical Constraints:**
- PostToolUse hooks cannot undo completed actions
- Async hooks cannot block by design
- Stop hooks fire on every response, not just task completion
- No deduplication for rapid successive operations
- SubagentStop prompt hooks have known bugs

**Security Model:**
Hooks execute with full user permissions. No sandbox exists. One safety mechanism: direct settings file modifications require review before taking effect.

**Best Practices:**
- Validate and sanitize all stdin inputs
- Quote shell variables and use absolute paths
- Block path traversal attempts
- Skip operations on sensitive files

## Impact on Development Workflows

Hooks transform AI-assisted development from "Claude usually does X" to "X always happens." They provide the deterministic control layer necessary for production AI workflows, eliminating the reliability gap between prompts and guarantees.

The v2.1 additions (async execution, setup hooks, skill-scoped governance) elevate hooks from convenience feature to production infrastructure tool, enabling team-wide standards and automated environment configuration.