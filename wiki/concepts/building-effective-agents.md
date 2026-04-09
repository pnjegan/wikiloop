---
explored: false
confidence: high
wiki_role: article
---

# Building Effective AI Agents

A comprehensive guide to building production-ready AI agents, covering the spectrum from simple workflows to autonomous systems. Based on Anthropic's experience working with dozens of teams building LLM agents across industries.

## Core Definitions

**Agentic Systems**: All systems where LLMs are used to accomplish complex tasks, encompassing both workflows and agents.

**Workflows**: Systems where LLMs and tools are orchestrated through predefined code paths.

**Agents**: Systems where LLMs dynamically direct their own processes and tool usage, maintaining control over how they accomplish tasks.

## When to Use Agents

Agentic systems trade latency and cost for better task performance. Consider this progression:

1. **Start Simple**: Optimize single LLM calls with retrieval and in-context examples
2. **Add Workflows**: When tasks can be decomposed into predictable steps
3. **Build Agents**: When flexibility and model-driven decision-making are needed at scale

## Building Blocks

### Augmented LLM
The foundational component enhanced with:
- **Retrieval**: Access to external information sources
- **Tools**: Ability to execute actions in the environment
- **Memory**: Persistent state across interactions

Implementation through Model Context Protocol provides standardized integration with third-party tools.

## Workflow Patterns

### Prompt Chaining
Decomposes tasks into sequential steps where each LLM call processes the previous output.

**Use Cases**:
- Marketing copy generation followed by translation
- Document outlining with validation before full writing

**Benefits**: Higher accuracy through task decomposition
**Trade-off**: Increased latency

### Routing
Classifies inputs and directs them to specialized follow-up tasks.

**Use Cases**:
- Customer service query classification
- Model selection based on complexity (Haiku for simple, Sonnet for complex)

**Benefits**: Separation of concerns, specialized optimization
**Requirements**: Accurate classification capability

### Parallelization
Two variations:
- **Sectioning**: Independent subtasks run simultaneously
- **Voting**: Same task run multiple times for consensus

**Sectioning Use Cases**:
- Guardrails processing (content screening + response generation)
- Multi-aspect evaluation

**Voting Use Cases**:
- Code vulnerability review
- Content appropriateness evaluation

### Orchestrator-Workers
Central LLM dynamically breaks down tasks and delegates to worker LLMs.

**Use Cases**:
- Complex coding changes across multiple files
- Multi-source information gathering

**Benefits**: Flexible task decomposition
**Distinction from Parallelization**: Subtasks determined dynamically, not pre-defined

### Evaluator-Optimizer
Iterative refinement through evaluation and feedback loops.

**Use Cases**:
- Literary translation with nuance evaluation
- Complex search with iterative refinement

**Requirements**: Clear evaluation criteria and demonstrable improvement from iteration

## Autonomous Agents

Agents operate independently using tools based on environmental feedback in loops. Key characteristics:

- **Initiation**: Command from or discussion with human user
- **Planning**: Independent operation with environmental feedback
- **Checkpoints**: Human feedback at decision points or blockers
- **Termination**: Task completion or stopping conditions

**When to Use**:
- Open-ended problems with unpredictable step counts
- Environments where fixed paths cannot be hardcoded
- Trusted environments where autonomy provides scaling benefits

**Examples**:
- SWE-bench coding task resolution
- Computer use demonstrations

**Considerations**:
- Higher costs due to autonomy
- Potential for compounding errors
- Requires extensive sandboxed testing and guardrails

## Tool Design Principles

Agent-Computer Interface (ACI) design requires as much attention as Human-Computer Interface (HCI) design:

### Format Selection
- Provide sufficient tokens for model "thinking"
- Use formats similar to natural internet text
- Avoid formatting overhead (line counting, string escaping)

### Documentation Standards
- Clear tool descriptions with examples
- Edge case specifications
- Input format requirements
- Boundaries between similar tools

### Implementation Best Practices
- Test extensively in workbench environments
- Apply poka-yoke principles (error-prevention design)
- Iterate based on model usage patterns

**Example**: Requiring absolute filepaths instead of relative paths prevents navigation errors.

## Framework Considerations

Frameworks (Claude Agent SDK, AWS Strands, Rivet, Vellum) provide benefits:
- Simplified standard tasks
- Faster initial implementation
- Reduced boilerplate code

Potential drawbacks:
- Abstraction layers obscure debugging
- Temptation to add unnecessary complexity
- Hidden assumptions about underlying behavior

**Recommendation**: Start with direct LLM API usage, understand underlying patterns before adding abstraction layers.

## Core Principles

1. **Simplicity**: Avoid complexity without demonstrated benefit
2. **Transparency**: Explicitly show agent planning steps
3. **Tool Quality**: Invest heavily in agent-computer interface design

## Success Applications

### Customer Support
Natural fit for agentic systems:
- Conversation + action requirements
- Tool integration for data access
- Programmatic action capabilities
- Clear success metrics

### Coding Agents
Verifiable outputs enable effective agents:
- Automated test feedback
- Objective quality measurement
- Well-defined problem spaces
- Iterative improvement capability

## Implementation Strategy

1. Start with comprehensive evaluation of simple approaches
2. Add multi-step complexity only when simpler solutions fail
3. Measure performance at each complexity level
4. Prioritize transparency and debuggability
5. Invest in tool design as much as prompt engineering

The most successful implementations use simple, composable patterns rather than complex frameworks or specialized libraries.