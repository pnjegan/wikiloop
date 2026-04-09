---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Multi-Agent Orchestration

Claude Code's multi-agent orchestration enables spawning multiple specialized Claude instances working in parallel through subagents. Instead of sequential processing, complex development tasks can be parallelized across multiple isolated Claude instances, each handling different aspects simultaneously.

## Core Architecture

### Subagent Characteristics

**Isolated Context Windows**: Each subagent operates with its own separate context window, preventing pollution of the main conversation thread with research artifacts or intermediate reasoning.

**Parallel Execution**: Multiple subagents can run simultaneously, enabling true parallel development workflows rather than sequential task processing.

**Distilled Results**: Subagents return only relevant summaries to the parent, not their entire conversation history, keeping the main thread focused.

**Task Tool Interface**: The Task tool serves as the mechanism for spawning subagents, visible as `Task(Performing task X)` output.

### Built-in Subagent Types

- **Explore Agent**: Read-only agent optimized for rapid codebase exploration and code analysis
- **Plan Agent**: Research and information gathering during planning phases
- **General Purpose Agent**: Handles complex, multi-step tasks that don't fit specialized categories

## Orchestration Patterns

### Parallel Research

Distribute codebase exploration across multiple agents:

```
Agent 1: Analyze src/api/
Agent 2: Analyze src/services/
Agent 3: Analyze src/models/
Agent 4: Analyze src/utils/
```

### The 7-Parallel-Task Method

For feature implementation, spawn specialized agents:

1. **Component Agent**: Main component files
2. **Styles Agent**: CSS/styling
3. **Tests Agent**: Test cases
4. **Types Agent**: TypeScript types/interfaces
5. **Hooks Agent**: Custom hooks
6. **Integration Agent**: API integration
7. **Cleanup Agent**: Final polish and remaining tasks

### Multi-Version Development

Create parallel implementations for comparison:

```
Version A: JWT with refresh tokens
Version B: Session-based authentication
Version C: OAuth2 with PKCE
```

## Custom Subagent Configuration

### Location and Structure

Place subagent definitions in `.claude/agents/`:

```
.claude/
└── agents/
    ├── security-reviewer.md
    ├── performance-analyzer.md
    └── documentation-generator.md
```

### Definition Template

```markdown
# Agent Name

## Description
Purpose and capabilities

## When to Use
Auto-delegation triggers

## Capabilities
Available tools and permissions

## Instructions
Step-by-step task execution
```

## Best Practices

### Explicit Delegation

Claude uses subagents conservatively by default. Specify exact delegation requirements:

```
"Implement feature using parallel tasks:
Task 1 (Frontend): Create components
Task 2 (API): Create endpoints
Task 3 (Database): Schema changes
Run all tasks in parallel."
```

### Task Grouping

Group related operations rather than spawning agents for every small task:

```
# Efficient
Task 1: Read and analyze all authentication files

# Less efficient
Task 1: Read user.ts
Task 2: Read auth.ts
Task 3: Read session.ts
```

### Dependency Management

Structure orchestration around task dependencies:

```
Phase 1 (parallel): Database models + SDK setup
Phase 2 (after Phase 1): Services + API endpoints
Phase 3 (after Phase 2): Tests + Frontend
```

## Context Window Economics

Subagents excel when tasks would overflow single context windows:

- **Large codebases**: Distribute exploration across agents
- **Research-heavy tasks**: Keep artifacts isolated from main thread
- **Complex implementations**: Specialist focus per agent

## Current Limitations

### Black Box Execution

No visibility into subagent activities during execution. Agents operate independently until completion.

### No Inter-Agent Communication

Subagents cannot communicate with parents or siblings during execution. Each operates in complete isolation.

### Resource Management

- **File Conflicts**: Multiple agents on same files can create conflicts
- **Cost Multiplication**: Each subagent consumes independent API tokens
- **Resource Contention**: Requires careful task partitioning

## Advanced Architectures

### Meta-Agent Pattern

```
Meta-Agent (Orchestrator)
├── Analyzes requirements
├── Creates execution plan
├── Spawns specialized workers
└── Synthesizes results

Worker Agents (Specialists)
├── Frontend Agent
├── Backend Agent
├── Database Agent
└── Testing Agent
```

### Real-World Example

Class-to-functional component refactoring:

```
Agent 1: src/components/auth/*
Agent 2: src/components/dashboard/*
Agent 3: src/components/settings/*
Agent 4: src/components/shared/*

Results: 12,000+ lines changed in 2 hours vs 2 days manual
```

## Community Tools

### Desktop Management

- **Maestro**: Cross-platform desktop app for unlimited parallel instances
- **Agent Flywheel**: Cloud server setup in 30 minutes

### Large-Scale Orchestration

- **Claude Code Agent Farm**: 20-50 parallel sessions with lock coordination
- **Swarm-Tools**: Resilient workflows with checkpointing and learning

### Multi-Model Integration

- **Oh My OpenCode**: TypeScript plugin for multi-model orchestration
- **Agent coordination protocols**: JSON-based work registries and queues

## Implementation Strategy

1. **Start Small**: Single subagent for codebase exploration
2. **Be Explicit**: Detailed delegation instructions
3. **Create Custom Agents**: Define workflows in `.claude/agents/`
4. **Monitor Costs**: Track token usage with parallel agents
5. **Iterate Patterns**: Document and refine orchestration approaches
6. **Explore Community**: Leverage existing tools and frameworks

Multi-agent orchestration transforms Claude Code from single-threaded assistance into parallel development teams, enabling projects that exceed single-agent capabilities through explicit parallel task coordination.