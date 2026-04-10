---
explored: false
confidence: high
wiki_role: article
---

# Code Agent Orchestration: From Conductor to Orchestra

## Overview
Addy Osmani's comprehensive framework for transitioning from single-agent pair programming to multi-agent orchestration. This synthesis covers the practical patterns, tools, and discipline required for coordinating AI coding agents at scale.

## The Fundamental Shift

### Conductor Model → Orchestrator Model
The evolution from managing one AI assistant to coordinating multiple autonomous agents:

**Conductor Model (Legacy):**
- Single agent, synchronous interaction
- Context window as hard ceiling
- Real-time guidance required
- Tools: Claude Code CLI, Cursor in-editor agent mode

**Orchestrator Model (Current):**
- Multiple agents with separate context windows
- Asynchronous coordination
- Planning and periodic check-ins
- Tools: Agent Teams, Conductor, Codex, Copilot Coding Agent

### The 8 Levels of AI-Assisted Coding
Osmani builds on Steve Yegge's framework, with orchestration beginning at Level 6. Most developers remain stuck at Levels 3-4, requiring fundamentally different skills to reach orchestration tier.

## Core Multi-Agent Patterns

### Pattern 1: Subagents - Focused Delegation

**Mechanism:** Parent orchestrator uses Task tool to spawn specialized child agents with explicit dependencies.

**Example Workflow:**
1. Data Layer subagent → builds `db.js`, writes `DATA.md` report
2. Business Logic subagent → builds `validation.js`, writes `LOGIC.md` report
3. API Routes subagent → reads both reports, builds `server.js`

**Benefits:**
- Context isolation per agent
- Specialization advantages
- Parallel execution for independent tasks
- Cost-neutral (~220k tokens total)

**Limitations:**
- Manual dependency graph management
- No peer messaging between agents
- Risk of file conflicts without proper scoping

### Pattern 2: Agent Teams - True Parallel Execution

**Architecture:**
- Team Lead (orchestration layer)
- Shared Task List (coordination layer)
- Teammates (execution layer)

**Key Mechanisms:**
- **Shared task list** with dependency tracking and file locking
- **Peer-to-peer messaging** bypassing the lead
- **Automatic dependency resolution** when tasks complete
- **tmux split panes** for parallel execution

Enable with: `export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`

**Optimal Configuration:**
- 3-5 teammates (sweet spot)
- Linear token cost scaling
- Plan approval for risky tasks
- `Ctrl+T` task list overlay

### Pattern 3: Orchestration at Scale

**Three-Tier Tool Landscape:**

**Tier 1: In-process (Start Here)**
- Claude Code subagents and Agent Teams
- Single terminal session
- No additional tooling

**Tier 2: Local Orchestrators (3-10 agents)**
- Tools: Conductor, Vibe Kanban, Gastown, OpenClaw + Antfarm
- Isolated worktrees with dashboard oversight
- Human remains in control loop

**Tier 3: Cloud Async Agents (Delegation Model)**
- Tools: Claude Code Web, GitHub Copilot Coding Agent, Jules
- Assign task, close laptop, return to PR
- Cloud VM execution

## Quality Gates and Reliability Patterns

### Three Essential Quality Gates

**1. Plan Approval**
Require teammates to write implementation plans before coding. Lead reviews and approves/rejects architectural approaches before code exists.

**2. Automated Hooks**
- `TeammateIdle` hook: verify tests pass before stopping
- `TaskCompleted` hook: run lint and tests before marking done
- Failed hooks force continued work until passing

**3. AGENTS.md Compound Learning**
Human-curated knowledge base that:
- Captures patterns, gotchas, style preferences
- Read by every agent at session start
- Updated after each session
- **Critical:** Never let agents write to AGENTS.md directly

### Reliability Improvements

**Loop Guardrails:**
- Hard `MAX_ITERATIONS=8` per teammate
- Forced reflection before each retry
- Self-correction prompts prevent endless loops

**Dedicated @reviewer Teammate:**
- Claude Opus 4.6 (read-only)
- Auto-triggers on every TaskCompleted event
- 1 reviewer per 3-4 builders
- Lead only sees green-reviewed code

## Advanced Orchestration Patterns

### The Ralph Loop
Five-step stateless-but-iterative development cycle:
1. Pick task from `tasks.json`
2. Implement change
3. Validate (tests, types, lint)
4. Commit if checks pass
5. Reset context and repeat

**Memory Channels:**
- Git commit history
- Progress log
- Task state file
- AGENTS.md semantic memory

### Multi-Model Routing
Cost optimization through task-appropriate model selection:
- Planning → Gemini (cheaper)
- Implementation → Claude Opus/Sonnet (quality)
- Review → Specialized security models
- Tests → Task-appropriate models

### Hierarchical Subagents
Teams of teams pattern:
- Parent spawns feature leads (not individual specialists)
- Feature leads spawn their own subagents
- Prevents context fragmentation at parent level
- Mimics real engineering organization structure

## The Discipline Framework

### The Factory Model
Six-step production line:
1. **Plan** - Write precise specs with acceptance criteria
2. **Spawn** - Create teams and assign agents
3. **Monitor** - Check progress every 5-10 minutes
4. **Verify** - Run tests, review code (bottleneck)
5. **Integrate** - Merge branches, resolve conflicts
6. **Retro** - Update AGENTS.md with new patterns

### Critical Constraints
- **WIP Limits:** 3-5 agents maximum for meaningful review
- **Kill Criteria:** Stop agents stuck 3+ iterations
- **One File, One Owner:** Prevent merge conflicts
- **Human Review Required:** Verification is the bottleneck

### Delegation Boundaries

**Delegate to Agents:**
- Scoped tasks with clear pass/fail criteria
- Boilerplate and migrations
- Test scaffolding
- Exploratory implementations

**Keep for Humans:**
- Architecture and API design
- Deciding what NOT to build
- System-wide context review
- Quality judgment and taste

## Key Insights

### The Specification Leverage Effect
With parallel agent fleets, vague thinking multiplies errors. Strong engineers get MORE leverage from agents because:
- Precise specs → precise implementations everywhere
- Ambiguous requirements → propagated errors across fleet
- Spec quality determines output quality at scale

### The Human Bottleneck Was a Feature
At human coding pace:
- Errors compound slowly
- Pain forces early correction
- Natural feedback loops exist

With agent armies:
- Small mistakes compound faster than detection
- No natural pain until too late
- Quality gates become essential, not optional

### Verification as the New Bottleneck
"The bottleneck is no longer generation. It's verification."
- Agents produce impressive output at speed
- Determining correctness remains hard
- Tests may pass but miss important cases
- Human architectural understanding still critical

## Practical Implementation Guide

### Start Today (5 Essential Patterns)
1. **Subagents for decomposition** - Use Task tool, zero setup
2. **Agent Teams for parallelism** - Enable experimental flag
3. **Git worktrees for isolation** - One worktree per agent
4. **Quality gates for trust** - Plan approval + hooks
5. **AGENTS.md for learning** - Human-curated knowledge base

### Tool-Specific Configurations

**Conductor (Melty Labs):**
- Visual dashboard for 3-8 parallel features
- Git worktree automation
- macOS-optimized
- Free (BYOK)

**Vibe Kanban:**
- Solves "doomscrolling gap"
- Cross-platform task management
- In-board diff review
- Multi-agent tool support

**Claude Code Web:**
- Browser-based, no terminal
- GitHub integration
- Cloud VM execution
- iOS app access

### Research-Backed Best Practices

**AGENTS.md Quality:**
- Human-written: ~4% improvement
- LLM-generated: no benefit, 20%+ cost increase
- Keep concise with clear sections (STYLE, GOTCHAS, ARCH_DECISIONS, TEST_STRATEGY)

**Team Size Optimization:**
- 3-5 teammates consistently outperform larger teams
- Linear token cost scaling
- Focus beats breadth

**Worktree Lifecycle Automation:**
```bash
agent-spin <feature>   # create worktree + branch + start agent
agent-merge <feature>  # rebase + review + open PR
agent-clean           # remove finished worktrees
```

## Future Implications

The orchestration model represents a fundamental shift in software development:
- From writing code to building code-generating factories
- From individual craft to industrial process management
- From tactical implementation to strategic system architecture

Success requires developing new skills: decomposition, specification writing, verification systems, and the discipline to maintain understanding of increasingly complex systems built at machine speed.