---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Architecture Analysis

## Overview

Claude Code is a governed execution environment that places an AI model within a structured control plane, not simply "Claude plus bash." This analysis examines its layered architecture based on technical documentation and security research.

## Core Architecture

Claude Code operates through five primary layers:

### Agent Loop Layer
Controls task decomposition and next-step selection. This is where Claude transitions from text generation to action through tool calls, file reads, shell commands, and retries.

### Context and Memory Layer
Manages what Claude knows within sessions and across sessions through:
- **CLAUDE.md files**: Stable rules, architecture notes, workflows loaded from directory hierarchy
- **Auto memory**: Claude-generated learned patterns, build commands, debugging approaches
- **Context loading**: Conversation history, tool outputs, skill descriptions, MCP tool names

### Execution Surface Layer
Defines how work touches code and systems through bounded tools:
- File operations (Read, Edit, Write)
- Search and navigation (Grep, Glob, LSP)
- Execution (Bash with persistence rules)
- Web tools (WebFetch with isolated context)
- Code intelligence plugins

### Governance and Safety Layer
Provides the actual control plane through:
- **Permission modes**: default (read-only), acceptEdits, plan, auto, bypassPermissions, dontAsk
- **Rule evaluation**: allow/ask/deny patterns with tool specifiers
- **Sandboxing**: OS-level enforcement via Seatbelt (macOS) or bubblewrap (Linux)
- **Hooks**: Runtime policy through shell commands, HTTP endpoints, or LLM prompts

### Extensibility Layer
Enables new capabilities through:
- **Skills**: Methodology and playbook definitions in SKILL.md
- **Plugins**: Bundled skills, agents, hooks, and MCP servers
- **MCP servers**: External tools, data sources, and workflows
- **Agent SDK**: Programmatic access to the same tool loop

## Security Architecture

Claude Code implements defense-in-depth through complementary mechanisms:

### Permission-Based Controls
- Strict read-only default posture
- Explicit tool allowlists with pattern matching
- Hierarchical settings scopes (Managed > User > Project > Local)
- Auto mode with separate classifier model for action review

### OS-Level Sandboxing
- Filesystem and network access restrictions
- Child process inheritance of sandbox boundaries
- Configurable allow/deny paths and domains
- Auto-allow mode for commands that can run safely sandboxed

### Runtime Policy Hooks
- PreToolUse: Inspection and modification before execution
- PermissionRequest: Automated approval/denial logic
- ConfigChange: Audit of settings and skill modifications
- Agent and prompt hooks for complex policy evaluation

### Context Isolation
- Web fetch uses separate context window to reduce injection risk
- Subagents maintain isolated context and tool permissions
- Worktree isolation for risky operations
- Tool result clearing and context compaction

## Memory and Context Management

### Session Persistence
- CLAUDE.md files loaded hierarchically from working directory upward
- Auto memory maintains learned build patterns and debugging approaches
- Subagents can maintain separate auto memory instances
- Context compaction preserves CLAUDE.md while summarizing conversation

### Context Window Optimization
- Startup content includes CLAUDE.md, auto memory, MCP tool names, skill descriptions
- Tool outputs cleared first during compaction
- MCP tool definitions loaded on-demand through tool search
- Subagent results return summaries rather than full working context

### Checkpointing vs Compaction
- Checkpointing: File state snapshots before edits, restorable across sessions
- Compaction: Conversation summarization to free context budget
- Bash-driven file modifications not tracked by checkpoint system

## Subagent Architecture

### Isolation Properties
- Separate context windows with independent tool access
- Configurable model selection and permission modes
- Optional worktree isolation for filesystem boundaries
- Summary-only return to parent session

### Security Controls
- Tool allowlists and denylists per subagent
- Permission mode inheritance restrictions
- Plugin subagents cannot define hooks or MCP servers
- Managed-only restrictions can prevent unauthorized subagent creation

## Extension Security Model

### Skills (Lowest Risk)
- Pure prompt/methodology definitions
- No external capability addition
- Loaded into existing tool context

### Hooks (Policy Control)
- Runtime interception points
- Can allow/deny/modify tool execution
- Support shell, HTTP, LLM, and agent evaluation modes
- Apply to both local and MCP tools uniformly

### MCP Servers (Highest Risk)
- Add external system access
- User-managed trust decisions
- OAuth 2.0 authorization framework
- Tool definitions loaded on-demand

### Plugins (Composite Risk)
- Bundle multiple extension types
- May include hooks, MCP servers, subagents
- Subject to managed-only restrictions in enterprise settings

## Known Security Vulnerabilities

Recent CVEs in MCP infrastructure illustrate common agent security patterns:

### CVE-2025-68143 (Path Traversal)
- `git_init` accepted arbitrary filesystem paths
- Could create repositories anywhere server process could access
- Fixed by removing dangerous tool entirely

### CVE-2025-68144 (Command Injection)
- `git_diff` and `git_checkout` passed unsanitized arguments to Git CLI
- Flag-like values interpreted as command options
- Fixed with argument validation and Git ref verification

### CVE-2025-68145 (Path Validation)
- `repo_path` arguments not validated against configured repository boundaries
- Could access files outside intended repository
- Fixed with symlink-resolving path validation

## Threat Model

Claude Code operates at the intersection of text processing and system execution, creating risks where:

### Repository Content
- May contain malicious scripts, configs, or prompt injection text
- Build systems can execute repository-controlled configuration
- Git submodules and hooks create execution opportunities during clone

### Configuration Files
- `.claude/` directory shapes behavior and policy
- `CLAUDE.md` provides persistent instructions that survive compaction
- MCP server configurations extend external system access

### Tool Outputs
- Can contain hostile instructions or misleading context
- Web content particularly risky for prompt injection
- External API responses may influence subsequent actions

### Extension Supply Chain
- MCP servers provide arbitrary external capabilities
- Plugin bundles may include privileged hooks or subagents
- Skills can encode methodology that influences decision-making

## Operational Security Recommendations

### Progressive Trust Model
1. Start sensitive repositories in plan mode (read-only exploration)
2. Use subagents with minimal tool access for focused tasks
3. Treat `.claude/` and related configs as executable policy
4. Verify claims through external evidence, not agent self-certification

### Configuration Hardening
- Enable sandboxing with restricted filesystem and network access
- Use managed settings to prevent unauthorized capability expansion
- Implement hooks for policy enforcement and audit logging
- Maintain allowlists for MCP servers and dangerous commands

### Verification Disciplines
- Review generated changes before execution
- Use VMs or containers for untrusted content
- Validate security findings through independent reproduction
- Maintain separation between hypothesis and verified behavior

## Architecture Significance

Claude Code represents a significant evolution in AI agent design by:

1. **Governance Integration**: Policy controls are architectural, not prompt-based
2. **Modular Extensibility**: Multiple extension paths with different risk profiles
3. **Context Management**: Sophisticated memory and session handling
4. **Security by Design**: Defense-in-depth with multiple complementary controls
5. **Operational Maturity**: Designed for team use with managed settings and audit trails

The system demonstrates how AI agents can be made operable through structured control planes rather than relying solely on model capabilities or prompt engineering.

## References

- [Claude Code Documentation](https://code.claude.com/docs/en/overview)
- [Model Context Protocol Specification](https://modelcontextprotocol.io/docs/getting-started/intro)
- [CVE-2025-68143 Advisory](https://github.com/advisories/GHSA-5cgr-j3jf-jw3v)
- [Git CVE-2024-32002 Advisory](https://github.com/git/git/security/advisories/GHSA-8h77-4q3w-gfgv)