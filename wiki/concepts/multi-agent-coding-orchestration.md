---
explored: false
confidence: high
wiki_role: article
---

# Multi-Agent Coding Orchestration

Multi-agent coding orchestration represents a fundamental shift from single AI assistant interactions to coordinating multiple AI coding agents working asynchronously on different aspects of a software project. This approach transforms the developer from a conductor (managing one agent synchronously) to an orchestrator (coordinating an ensemble of specialized agents).

## Core Architecture

The orchestration model operates on three key layers:

1. **Team Lead/Orchestrator** - Decomposes work, creates task lists, synthesizes results
2. **Coordination Layer** - Shared task lists with dependency tracking, peer-to-peer messaging, file locking
3. **Specialized Agents** - Independent agents with their own context windows and areas of responsibility

## Three Primary Patterns

### 1. Subagents - Focused Delegation

Subagents use task delegation to spawn specialized child agents from a parent orchestrator. Each subagent receives:
- Specific briefs with clear scope
- File ownership boundaries
- Report requirements for coordination

The parent manages dependency graphs manually, enabling parallel execution for independent tasks while maintaining sequential dependencies.

### 2. Agent Teams - True Parallel Execution

Agent Teams add coordination primitives that subagents lack:
- **Shared task list** with statuses (pending, in_progress, completed, blocked)
- **Automatic dependency resolution** - blocked tasks auto-unblock when dependencies complete
- **Peer-to-peer messaging** - agents communicate directly without bottlenecking through the lead
- **File locking** - prevents conflicts when multiple agents work simultaneously

### 3. Hierarchical Orchestration

At scale, orchestration uses feature leads that spawn their own specialists, creating teams of teams. This prevents context fragmentation while enabling deeper decomposition.

## Quality Gates and Safety

Reliable multi-agent orchestration requires three critical quality gates:

### Plan Approval
Agents write implementation plans before coding. Leads review and approve/reject plans, catching architectural problems before code exists.

### Automated Hooks
Lifecycle hooks enforce checks at key events:
- `TaskCompleted` hooks run tests and linting before marking tasks done
- `TeammateIdle` hooks verify all tests pass before allowing agents to stop
- Failed hooks force agents to continue working until they pass

### Compound Learning
An `AGENTS.md` file captures patterns, gotchas, and style preferences. Every session reads it, every session updates it, creating compound learning across iterations.

## The Factory Model Production Line

1. **Plan** - Write precise specs with acceptance criteria
2. **Spawn** - Create team and assign agents with clear boundaries
3. **Monitor** - Check progress every 5-10 minutes, resolve blockers
4. **Verify** - Run tests, review code (verification is the bottleneck)
5. **Integrate** - Merge branches, resolve conflicts
6. **Retro** - Update `AGENTS.md` with new learnings

## Core Principles

### Delegation vs. Abdication
- **Delegate:** Scoped tasks with clear pass/fail criteria
- **Retain:** Architecture decisions, what NOT to build, full-context reviews

### Specification Quality
Vague specs multiply errors across parallel agents. Precise specifications with clear architecture, boundaries, and edge cases multiply into precise implementations.

### Token Economics
- 3-5 agents is the optimal team size
- Token costs scale linearly with team size
- Multi-model routing reduces costs (cheaper models for planning, premium models for implementation)

## Tool Ecosystem Tiers

### Tier 1: In-Process
- Claude Code subagents and Agent Teams
- Single terminal session, no extra tooling
- Best for getting started

### Tier 2: Local Orchestrators
- Tools like Conductor, Vibe Kanban, Gastown
- Multiple agents in isolated Git worktrees
- Visual dashboards and diff review
- Optimal for 3-10 agents on known codebases

### Tier 3: Cloud Async
- Claude Code Web, GitHub Copilot Coding Agent, Jules by Google
- Assign tasks, agents run in cloud VMs
- Return with pull requests
- Best for overnight backlog processing

## The Verification Bottleneck

The critical challenge has shifted from code generation to verification. Agents can produce impressive output rapidly, but determining correctness requires:
- Comprehensive testing strategies
- Human architectural review
- Understanding of system-wide constraints
- Recognition that impressive output isn't automatically correct output

## Implementation Best Practices

### Git Worktree Isolation
Each agent works in its own Git worktree, preventing merge conflicts and enabling clean integration.

### Loop Guardrails
Implement maximum iteration limits with forced reflection steps to prevent agents from getting stuck in ineffective loops.

### Human-Curated Documentation
Research shows LLM-generated `AGENTS.md` files provide no benefit and can reduce success rates. Human-written context files provide measurable improvements.

### The Ralph Loop
A pattern for continuous improvement:
1. Pick task from queue
2. Implement change
3. Validate with tests
4. Commit if passing
5. Reset context and repeat

This maintains continuity through external memory while avoiding context overflow.

## Strategic Implications

Multi-agent orchestration represents a fundamental shift in software development methodology. Success requires treating software development as factory operations with:
- Process documentation
- Quality control systems
- Precise input specifications
- Reliable production environments
- Continuous improvement mechanisms

The most effective practitioners combine agent speed with human judgment, using orchestration to amplify their architectural understanding across autonomous workers rather than replacing their decision-making role.