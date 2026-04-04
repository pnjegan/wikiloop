# WikiLoop Index

## Backlink Graph
<!-- Maintained by index.py — do not edit manually -->

## Entries
- [wiki/concepts/agentic-loop.md](wiki/concepts/agentic-loop.md) — Core iterative decision-making cycle enabling autonomous tool use in AI agents through read-decide-execute-evaluate-continue steps | concepts: agentic-loop, tool-design, prompt-engineering | confidence: 0.95
<!-- No entries yet — compile.py + index.py will populate this -->

- [wiki/concepts/claude-agentic-loop.md](wiki/concepts/claude-agentic-loop.md) — Claude's specific iterative mechanism for autonomous tool use through read-decide-execute-evaluate-continue cycles | concepts: agentic-loop, tool-design, prompt-engineering, autonomous-systems, decision-theory | confidence: 0.93

- [wiki/syntheses/how-does-prompt-caching-reduce-costs.md](wiki/syntheses/how-does-prompt-caching-reduce-costs.md) — Cost optimization technique storing frequently used prompt prefixes to reduce LLM computational overhead by up to 90% | concepts: prompt-engineering | confidence: 0.88

- [wiki/syntheses/what-are-claude-hooks.md](wiki/syntheses/what-are-claude-hooks.md) — Event-driven shell commands automatically triggered by Claude Code events for development workflow automation | concepts: tool-design | confidence: 0.78

- [wiki/concepts/ccaf-domain1-agentic-loop-lifecycle.md](wiki/concepts/ccaf-domain1-agentic-loop-lifecycle.md) — CCAF exam domain covering agentic loop lifecycle patterns, tool processing, hooks, and subagent architectures | concepts: agentic-loop, tool-design, autonomous-systems | confidence: 0.91

- [wiki/concepts/ccaf-domain2-tool-design.md](wiki/concepts/ccaf-domain2-tool-design.md) — CCAF exam domain covering tool design principles and Model Context Protocol for reliable Claude-tool interactions | concepts: ccaf-domain2-tool-design, tool-design, mcp, json-schema | confidence: 0.94

- [wiki/concepts/ccaf-domain5-context-management.md](wiki/concepts/ccaf-domain5-context-management.md) — CCAF exam domain covering context window resource management, prompt caching optimization, and strategic information disclosure patterns for efficient Claude usage at scale | concepts: ccaf-domain5-context-management, context-management, prompt-caching, progressive-disclosure, subagent-patterns | confidence: 0.94

## Edges
- ccaf-domain5-context-management → context-management [EXTENDS]
- ccaf-domain5-context-management → prompt-caching [EXTENDS]
- ccaf-domain5-context-management → progressive-disclosure [EXTENDS]
- ccaf-domain5-context-management → subagent-patterns [EXTENDS]
- prompt-caching → prompt-engineering [EXTENDS]
- progressive-disclosure → tool-design [REQUIRES]
- subagent-patterns → autonomous-systems [EXTENDS]
- ccaf-domain2-tool-design → tool-design [EXTENDS]
- ccaf-domain2-tool-design → mcp [EXTENDS]
- ccaf-domain2-tool-design → json-schema [REQUIRES]
- mcp → tool-design [EXTENDS]
- ccaf-domain1-agentic-loop-lifecycle → agentic-loop [EXTENDS]
- ccaf-domain1-agentic-loop-lifecycle → tool-design [EXTENDS]
- ccaf-domain1-agentic-loop-lifecycle → autonomous-systems [EXTENDS]
- claude-hooks → tool-design [EXTENDS]
- prompt-caching → prompt-engineering [EXTENDS]
- claude-agentic-loop → agentic-loop [EXTENDS]
- claude-agentic-loop → tool-design [REQUIRES]
- claude-agentic-loop → prompt-engineering [REQUIRES]
- claude-agentic-loop → autonomous-systems [EXTENDS]
- claude-agentic-loop → decision-theory [EXTENDS]
- agentic-loop → tool-design [REQUIRES]
- agentic-loop → prompt-engineering [REQUIRES]

## Gaps
- cost-optimization
- latency-management
- token-budgeting
- cache-invalidation
- information-retrieval
- ccaf-certification
- function-calling
- tool-discovery
- error-handling
- schema-design
- stdio-transport
- sse-transport
- postgresql
- database-integration
- ccaf-certification
- exam-preparation
- agent-orchestration
- subagent-patterns
- hook-system
- claude-code
- event-driven-programming
- development-automation
- shell-scripting
- llm-optimization
- cost-optimization
- caching-strategies
- computational-efficiency
- human-computer-interaction
- ai-agent-architectures
- iterative-algorithms
- claude-code
- context-management
- autonomous-systems
- decision-theory
- human-computer-interaction
