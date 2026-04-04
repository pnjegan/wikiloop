# Claude Code Agentic Loop

Claude Code operates as an agentic loop system rather than a traditional code completion engine. This fundamental architecture shapes how developers should interact with and configure the tool for maximum effectiveness.

## The Core Loop

Every Claude Code session executes the same five-step cycle:

1. **Receive** a task or message
2. **Decide** which tool to use
3. **Execute** the tool
4. **Observe** the output
5. **Decide** next step — repeat until completion

This loop continues until Claude determines the task is complete, context limits are reached, or the user interrupts. Complex tasks may involve dozens of iterations across multiple files and tools.

## Available Tools

Claude Code can invoke several tool categories within the loop:
- File operations (read, write, search)
- Bash command execution
- Web search capabilities
- External API calls via MCP connections
- Subagent spawning for parallel work

Each tool execution is transparent and visible in the terminal, making the decision process observable rather than opaque.

## Configuration Architecture

### CLAUDE.md Files

The most critical configuration element is the `CLAUDE.md` file placed in repository roots. This file:
- Contains machine-readable instructions, not documentation
- Encodes team judgment and codebase conventions
- Is read at the start of every session
- Should evolve with the codebase and team knowledge

Essential CLAUDE.md content includes:
- Testing conventions and runners
- Code style deviations from language defaults
- Protected directories
- Migration, secrets, and environment handling
- Architectural decisions

### Skills System

Skills are specialized behaviors triggered by `/command` syntax. They transform process knowledge into executable instructions:
- `/deploy` — standardized deployment workflows
- `/review` — consistent code review processes
- `/debug` — structured investigation patterns

Skills ensure consistent execution of team processes rather than ad-hoc prompting.

## Advanced Capabilities

### Subagent Execution

Claude Code can spawn independent Claude instances for parallel task execution:
- Parent agent defines overall objectives
- Tasks decompose into independent subtasks
- Subagents execute simultaneously
- Results merge back into parent context

This architecture enables complex workflows and reduces calendar time for parallelizable work.

### MCP Integration

Model Context Protocol connections extend Claude's reach to external systems:
- Databases and APIs become accessible tools
- Internal systems integrate seamlessly
- External data appears as local information
- Production workflows incorporate naturally

### Hooks for Process Control

Hooks execute shell commands at specific lifecycle moments:
- Before/after tool execution
- Session start/end events
- Policy enforcement points
- Audit trail generation

Hooks provide organizational control independent of individual prompting.

## Engineering Team Implications

Effective Claude Code usage prioritizes configuration over prompting:

**High-leverage activities:**
- Maintaining comprehensive CLAUDE.md files
- Defining reusable Skills for common processes
- Implementing appropriate Hooks for governance
- Establishing MCP connections for system integration

**Common anti-patterns:**
- Treating Claude Code as intelligent autocomplete
- Using vague prompts suited for completion engines
- Ignoring configuration in favor of prompt engineering
- Expecting consistent results without structured context

The agentic loop's effectiveness is bounded by the quality of configuration provided, not the sophistication of individual prompts.

## See Also

- [Tool Design](tool-design.md)
- [Model Context Protocol](model-context-protocol.md)
- [Autonomous Systems](autonomous-systems.md)
- [Context Management](context-management.md)