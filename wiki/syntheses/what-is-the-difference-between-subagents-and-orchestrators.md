---
explored: false
confidence: high
wiki_role: article
---

# Agent Coordination Patterns: Subagents vs Orchestrators

## Overview

Agent coordination patterns define how multiple AI agents work together to complete complex tasks. Two primary patterns emerge: **subagents** and **orchestrators**, each suited for different coordination requirements and task dependencies.

## Orchestrators

Orchestrators coordinate multiple agents through shared state and explicit coordination mechanisms. They maintain a centralized view of the overall task and direct the flow of work between specialized agents.

### Key Characteristics

- **Global task visibility**: Maintains comprehensive view of the entire workflow
- **Routing logic**: Directs subtasks to appropriate specialized agents
- **Result aggregation**: Collects and processes outputs from multiple agents
- **Decision making**: Determines next steps based on intermediate results
- **Dependency management**: Handles task ordering and prerequisites

### Use Cases

Orchestrators are ideal when:
- Tasks have interdependencies
- Execution order matters
- Agents need to share intermediate results

**Example**: A code review pipeline where linting must complete before security review can begin.

## Subagents

Subagents are independent agent instances spawned by a parent agent, each operating with isolated context and resources.

### Key Properties

1. **Context isolation**: Subagent context remains separate from parent, preventing token budget exhaustion
2. **Tool restriction**: Can be limited to specific tool sets (e.g., read-only operations)
3. **Failure isolation**: Subagent failures do not crash the parent agent
4. **Fire-and-forget execution**: Parent spawns subagent, collects result, and continues independently

### Use Cases

Subagents are optimal when:
- Tasks are independent
- Parallel execution is beneficial
- Context isolation is required

**Example**: Simultaneously searching multiple files for specific information.

## Common Patterns

### Hub-and-Spoke Architecture

A prevalent pattern combines both approaches:
- **Hub**: Orchestrator managing overall coordination
- **Spokes**: Subagents executing specialized tasks

## Key Takeaways

- **Use orchestrators** when agents need to share intermediate results and task dependencies exist
- **Use subagents** when tasks are independent and can execute in parallel
- Context isolation and failure resilience make subagents suitable for risky or resource-intensive operations
- Orchestrators excel at managing complex workflows with ordering requirements