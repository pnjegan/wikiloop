# Claude Code Multi-Agent Orchestration

Claude Code's multi-agent orchestration enables spawning multiple specialized Claude instances working in parallel, each with isolated context windows, to handle different aspects of complex development tasks simultaneously.

## Core Concepts

### Subagents
A subagent is a lightweight, independent Claude Code instance with its own isolated context window. When spawned, it operates independently until completion and returns distilled results to the parent, not full conversation history.

**Key Characteristics:**
- **Isolated Context**: Each subagent maintains separate context from main conversation
- **Parallel Execution**: Multiple subagents run simultaneously
- **Distilled Results**: Returns only relevant summaries, not complete transcripts
- **Automatic Delegation**: Claude recognizes optimal subagent opportunities

### Built-in Subagent Types

**Explore Agent**: Read-only, optimized for rapid codebase exploration and file discovery

**Plan Agent**: Research-focused, gathers information during planning phases while keeping main context clean

**General Purpose Agent**: Handles complex, multi-step tasks not fitting other categories

## The Task Tool

The mechanism for spawning subagents. When you see `Task(Performing task X)`, that indicates a subagent at work.

```
Main Claude → Task Tool → Subagent Instance
                              ↓
                         Independent Context
                              ↓
                         Task Completion
                              ↓
Main Claude ← Distilled Results
```

## Parallel Execution Patterns

### 7-Parallel-Task Method
For feature implementation:
1. **Component Agent**: Main component files
2. **Styles Agent**: CSS/styling
3. **Tests Agent**: Test cases
4. **Types Agent**: TypeScript types/interfaces
5. **Hooks Agent**: Custom hooks
6. **Integration Agent**: API integration
7. **Cleanup Agent**: Polish and remaining tasks

### Multi-Version Development
Create multiple implementations to compare approaches:
- Version A: JWT with refresh tokens
- Version B: Session-based authentication
- Version C: OAuth2 with PKCE

### Basic Parallel Research
```
"Explore the codebase using 4 tasks in parallel:
- Agent 1: Analyze src/api/
- Agent 2: Analyze src/services/
- Agent 3: Analyze src/models/
- Agent 4: Analyze src/utils/"
```

## Custom Subagent Configuration

### Location
Place definitions in `.claude/agents/` directory:
```
.claude/
└── agents/
    ├── security-reviewer.md
    ├── performance-analyzer.md
    └── documentation-generator.md
```

### Definition Structure
```markdown
# Security Reviewer Agent

## Description
Analyzes code for security vulnerabilities, focusing on OWASP Top 10
issues, authentication flaws, and injection vulnerabilities.

## When to Use
Automatically engage when:
- New authentication or authorization code is written
- User input handling is modified
- Database queries are added or changed

## Capabilities
- Read source files
- Analyze code patterns
- Reference security best practices
- Generate vulnerability reports

## Instructions
[Detailed agent instructions]
```

## Best Practices

### Explicit Delegation
Be specific about what should be delegated:
```
"Implement user profile feature using parallel tasks:

Task 1 (Frontend): Create ProfileCard, ProfileEdit, AvatarUpload
Task 2 (API): Create profile API routes with GET, PUT, PATCH
Task 3 (Database): Add schema changes and migration
Task 4 (Tests): Unit tests for components, integration tests for API

Run all tasks in parallel."
```

### Efficient Task Grouping
Group related tasks rather than spawning agents for every small operation.

### Dependency Management
Structure orchestration around dependencies:
```
Phase 1 (parallel): Database models + SDK configuration
Phase 2 (after Phase 1): Processing service + API endpoints
Phase 3 (after Phase 2): Tests + Frontend forms
```

### Context Window Economics
Subagents excel when tasks would overflow single context window:
- Large codebase exploration
- Research-heavy tasks
- Complex implementations with specialized focus

## Current Limitations

### Black Box Execution
No visibility into subagent activities until completion - no progress monitoring or mid-task intervention.

### No Inter-Agent Communication
Subagents cannot communicate with parent or siblings during execution.

### Resource Contention
Multiple agents on same files can create conflicts. Requires file locking or careful task partitioning.

### Cost Multiplication
Each subagent consumes API tokens independently. 10 parallel agents = 10x token usage.

## Meta-Agent Architecture

For extremely complex projects:
```
Meta-Agent (Orchestrator)
├── Analyzes requirements
├── Creates execution plan
├── Spawns specialized worker agents
└── Synthesizes results

Worker Agents (Specialists)
├── Frontend Agent
├── Backend Agent
├── Database Agent
├── Testing Agent
└── Documentation Agent
```

## Community Tools

### Maestro
Cross-platform desktop application for autonomous AI coding agents with unlimited parallel instances, group chat, and remote access.

### Claude Code Agent Farm
Orchestration framework running 20-50 parallel Claude Code sessions with distributed coordination protocol and lock-based conflict prevention.

### Swarm-Tools
Monorepo providing advanced multi-agent coordination with task decomposition, parallel worker management, resilience through checkpointing, and learning systems.

## Real-World Example

Refactoring codebase from class components to functional components:

```
"Refactor React codebase using parallel agents:

Agent 1: Refactor src/components/auth/*
Agent 2: Refactor src/components/dashboard/*
Agent 3: Refactor src/components/settings/*
Agent 4: Refactor src/components/shared/*

Each agent should:
1. Convert class components to functional components
2. Replace lifecycle methods with useEffect hooks
3. Convert class state to useState
4. Maintain all existing functionality
5. Run relevant tests after changes"
```

**Results**: 2 hours vs. 2 days manual work, 12,000+ lines changed, 100% test pass rate.

## Getting Started

1. Start with single subagent for codebase exploration
2. Write explicit delegation instructions
3. Create custom agents for common workflows
4. Monitor token costs with parallel agents
5. Iterate and document successful patterns
6. Explore community tools for advanced orchestration

Multi-agent orchestration transforms Claude Code from single-threaded assistant into parallel development team, enabling projects that exceed any single agent's capabilities.