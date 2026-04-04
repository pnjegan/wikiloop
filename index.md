# WikiLoop Index

## Backlink Graph
<!-- Maintained by index.py — do not edit manually -->

## Entries
<!-- See registry.md for full article list -->
<!-- No entries yet — compile.py + index.py will populate this -->

























- [wiki/concepts/claude-code-1m-context.md](wiki/concepts/claude-code-1m-context.md) — Claude Code's 1M token context window enables full repository analysis and cross-file reasoning without manual context management | concepts: claude-code-1m-context, context-window-management, prompt-caching, token-budgeting | confidence: 0.95

- [wiki/concepts/claude-code-agentic-loop.md](wiki/concepts/claude-code-agentic-loop.md) — Claude Code operates as an agentic loop system with transparent tool execution, configuration-driven behavior, and support for subagents, Skills, and process control hooks | concepts: claude-code-agentic-loop, agentic-loop, tool-design, claude-code, autonomous-systems, model-context-protocol, context-management | confidence: 0.92

- [wiki/concepts/claude-certified-architect.md](wiki/concepts/claude-certified-architect.md) — Claude Certified Architect (CCA) is Anthropic's first official technical certification for production-scale Claude AI system architects | concepts: claude-certified-architect, anthropic-certification, ai-architecture-certification, claude-partner-network, production-ai-systems | confidence: 0.95

- [wiki/concepts/model-context-protocol.md](wiki/concepts/model-context-protocol.md) — The Model Context Protocol (MCP) is an open standard that solves the N×M integration problem by enabling AI applications to connect seamlessly with external data sources through a standardized client-server architecture with runtime capability discovery | concepts: model-context-protocol, n-m-integration-problem, client-server-architecture, runtime-capability-discovery, json-rpc-messaging, bidirectional-communication, tool-discovery, agentic-workflows | confidence: 0.95

- [wiki/concepts/mcp-security-considerations.md](wiki/concepts/mcp-security-considerations.md) — Security threats and mitigations for Model Context Protocol implementations including confused deputy, token passthrough, session hijacking, prompt injection, and tool poisoning attacks | concepts: mcp-security-considerations, confused-deputy-problem, token-passthrough-vulnerability, session-hijacking, prompt-injection, tool-poisoning, supply-chain-attacks, defense-in-depth | confidence: 0.92

- [wiki/concepts/claude-code-multi-agent-orchestration.md](wiki/concepts/claude-code-multi-agent-orchestration.md) — Claude Code's multi-agent orchestration enables parallel specialized Claude instances through subagents with isolated contexts, supporting complex development workflows | concepts: claude-code-multi-agent-orchestration, subagent-orchestration, parallel-task-execution, context-isolation, agent-coordination-protocols | confidence: 0.92

- [wiki/concepts/cost-optimization-in-claude-code.md](wiki/concepts/cost-optimization-in-claude-code.md) — Cost optimization strategies for Claude Code including token management, context optimization, model selection, and team usage patterns with specific TPM/RPM recommendations by team size | concepts: cost-optimization, token-budgeting, context-management, prompt-caching, claude-code, agent-teams, mcp-server-optimization | confidence: 0.93

## Edges
- cost-optimization → token-budgeting [REQUIRES]
- cost-optimization → context-management [REQUIRES]
- cost-optimization → prompt-caching [EXTENDS]
- cost-optimization → claude-code [EXTENDS]
- agent-teams → cost-optimization [REQUIRES]
- mcp-server-optimization → cost-optimization [EXTENDS]
- claude-code-multi-agent-orchestration → claude-code-subagents [EXTENDS]
- claude-code-multi-agent-orchestration → autonomous-task-delegation [EXTENDS]
- claude-code-multi-agent-orchestration → context-isolation [REQUIRES]
- subagent-orchestration → specialized-agents [EXTENDS]
- subagent-orchestration → parallel-task-execution [REQUIRES]
- parallel-task-execution → context-window-management [EXTENDS]
- parallel-task-execution → task-delegation [REQUIRES]
- agent-coordination-protocols → lock-based-coordination [EXTENDS]
- agent-coordination-protocols → distributed-systems [REQUIRES]
- mcp-security-considerations → model-context-protocol [EXTENDS]
- confused-deputy-problem → authentication [REQUIRES]
- token-passthrough-vulnerability → authentication [REQUIRES]
- session-hijacking → security-protocols [REQUIRES]
- prompt-injection → prompt-engineering [CONTRASTS]
- tool-poisoning → supply-chain-attacks [EXTENDS]
- defense-in-depth → security-protocols [EXTENDS]
- mcp-security-considerations → authentication [REQUIRES]
- mcp-security-considerations → security-protocols [REQUIRES]
- model-context-protocol → tool-design [EXTENDS]
- model-context-protocol → autonomous-systems [REQUIRES]
- model-context-protocol → json-rpc-messaging [REQUIRES]
- model-context-protocol → runtime-capability-discovery [REQUIRES]
- model-context-protocol → client-server-architecture [REQUIRES]
- model-context-protocol → bidirectional-communication [REQUIRES]
- n-m-integration-problem → model-context-protocol [REQUIRES]
- runtime-capability-discovery → tool-discovery [EXTENDS]
- agentic-workflows → model-context-protocol [REQUIRES]
- agentic-workflows → autonomous-systems [EXTENDS]
- claude-certified-architect → anthropic-certification [EXTENDS]
- claude-certified-architect → ai-architecture-certification [EXTENDS]
- claude-certified-architect → claude-partner-network [REQUIRES]
- claude-certified-architect → production-ai-systems [REQUIRES]
- claude-certified-architect → agentic-loop [REQUIRES]
- claude-certified-architect → tool-design [REQUIRES]
- claude-certified-architect → prompt-engineering [REQUIRES]
- claude-certified-architect → context-management [REQUIRES]
- claude-certified-architect → model-context-protocol [REQUIRES]
- claude-code-agentic-loop → agentic-loop [EXTENDS]
- claude-code-agentic-loop → tool-design [REQUIRES]
- claude-code-agentic-loop → claude-code [EXTENDS]
- claude-code-agentic-loop → autonomous-systems [EXTENDS]
- claude-code-agentic-loop → model-context-protocol [REQUIRES]
- claude-code-agentic-loop → context-management [REQUIRES]
- claude-code-1m-context → context-window-management [EXTENDS]
- claude-code-1m-context → prompt-caching [REQUIRES]
- claude-code-1m-context → token-budgeting [REQUIRES]
- claude-code-1m-context → claude-code [EXTENDS]
- cca-f-exam-structure → ccaf-certification [EXTENDS]
- cca-f-exam-structure → anthropic-certification [EXTENDS]
- cca-f-exam-structure → agentic-loop [REQUIRES]
- cca-f-exam-structure → tool-design [REQUIRES]
- cca-f-exam-structure → prompt-engineering [REQUIRES]
- cca-f-exam-structure → context-management [REQUIRES]
- cca-f-exam-structure → model-context-protocol [REQUIRES]
- parental-ai-literacy → prompt-engineering [REQUIRES]
- cognitive-offloading → context-management [CONTRASTS]
- validation-feedback-loops → evaluation-driven-development [CONTRASTS]
- human-ai-collaboration → tool-design [REQUIRES]
- prompt-injection-defense → security-protocols [EXTENDS]
- ai-browser-agents → autonomous-systems [EXTENDS]
- security-benchmarking → evaluation-driven-development [EXTENDS]
- defense-in-depth → security-protocols [EXTENDS]
- prompt-injection-defense → prompt-engineering [CONTRASTS]
- smol-ai-news-newsletter-format → ai-news-aggregation [EXTENDS]
- smol-ai-news-newsletter-format → information-synthesis [REQUIRES]
- ai-news-aggregation → community-curation [REQUIRES]
- claude-code-subagents-task-delegation → claude-code-subagents [EXTENDS]
- claude-code-subagents-task-delegation → autonomous-task-delegation [EXTENDS]
- claude-code-subagents-task-delegation → context-isolation [REQUIRES]
- claude-code-subagents-task-delegation → specialized-agents [EXTENDS]
- autonomous-task-delegation → context-management [REQUIRES]
- context-isolation → token-budgeting [EXTENDS]
- specialized-agents → tool-design [REQUIRES]
- context-window-management → token-budgeting [REQUIRES]
- context-window-management → context-awareness [EXTENDS]
- context-window-management → server-side-compaction [REQUIRES]
- context-window-management → thinking-block-management [REQUIRES]
- context-awareness → token-budgeting [EXTENDS]
- server-side-compaction → context-management [EXTENDS]
- claude-hooks → claude-code [REQUIRES]
- claude-hooks → event-driven-programming [EXTENDS]
- claude-hooks → development-automation [EXTENDS]
- writing-tools-for-agents → tool-design [EXTENDS]
- writing-tools-for-agents → model-context-protocol [REQUIRES]
- writing-tools-for-agents → agentic-loop [REQUIRES]
- writing-tools-for-agents → context-management [EXTENDS]
- writing-tools-for-agents → prompt-engineering [REQUIRES]
- writing-tools-for-agents → evaluation-driven-development [EXTENDS]
- tool-use → agentic-loop [EXTENDS]
- tool-use → autonomous-systems [EXTENDS]
- tool-use → model-context-protocol [EXTENDS]
- tool-use → claude-api [REQUIRES]
- claude-code-subagents → tool-design [REQUIRES]
- claude-code-subagents → context-management [EXTENDS]
- claude-code-subagents → autonomous-systems [EXTENDS]
- claude-code-subagents → permission-systems [REQUIRES]
- sdk-mcp-integration → model-context-protocol [REQUIRES]
- sdk-mcp-integration → tool-design [EXTENDS]
- sdk-mcp-integration → authentication [REQUIRES]
- sdk-mcp-integration → permission-systems [EXTENDS]
- mcp-repository → model-context-protocol [EXTENDS]
- mcp-repository → json-schema [REQUIRES]
- mcp-repository → typescript-schema [REQUIRES]
- prompt-caching → cost-optimization [EXTENDS]
- prompt-caching → prompt-engineering [REQUIRES]
- prompt-caching → api-integration [REQUIRES]
- prompt-engineering → success-criteria [REQUIRES]
- prompt-engineering → empirical-testing [REQUIRES]
- model-context-protocol-definition → tool-design [EXTENDS]
- model-context-protocol-definition → autonomous-systems [REQUIRES]
- llm-gateway → cost-optimization [EXTENDS]
- llm-gateway → api-integration [REQUIRES]
- llm-gateway → authentication [EXTENDS]
- llm-gateway → security-protocols [REQUIRES]
- model-context-protocol → tool-design [EXTENDS]
- model-context-protocol → autonomous-systems [REQUIRES]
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
- litellm
- team-usage-analytics
- workspace-spend-limits
- background-token-monitoring
- sonnet-4-6
- claude-max-subscription
- claude-pro-subscription
- vertex-ai
- bedrock
- foundry
- task-delegation
- lock-based-coordination
- distributed-systems
- agent-communication-protocols
- multi-agent-cost-optimization
- agent-performance-monitoring
- workflow-checkpointing
- agent-learning-systems
- resource-contention-management
- file-conflict-resolution
- maestro-desktop-app
- agent-flywheel
- swarm-tools
- oh-my-opencode
- work-registries
- oauth-security
- transport-security
- supply-chain-attacks
- tls-configuration
- certificate-validation
- rbac-patterns
- just-in-time-access
- anomaly-detection
- incident-response
- security-architecture-reviews
- json-rpc-messaging
- runtime-capability-discovery
- n-m-integration-problem
- client-server-architecture
- bidirectional-communication
- transport-layer-security
- schema-validation
- streaming-semantics
- capability-surface
- provenance-metadata
- ai-architecture-certification
- claude-partner-network
- production-ai-systems
- anthropic-skilljar
- enterprise-claude-adoption
- claude-md-best-practices
- skills-development
- hook-implementation-patterns
- subagent-orchestration
- cross-file-reasoning
- large-codebase-analysis
- rag-replacement-patterns
- context-degradation-analysis
- anthropic-certification
- exam-preparation-strategies
- production-architecture-patterns
- enterprise-claude-deployment
- teenage-brain-development
- ai-pattern-matching
- social-skill-atrophy
- reality-calibration
- optimal-frustration
- distress-tolerance
- emotional-regulatory-feedback
- multi-layered-security
- web-agent-vulnerabilities
- html-payload-analysis
- browser-security-architecture
- contextual-threat-detection
- browsesafe
- technical-community-monitoring
- social-media-intelligence
- ai-discourse-analysis
- agent-chaining-patterns
- custom-agent-creation
- subagent-security-model
- agent-performance-monitoring
- context-editing
- multi-session-workflows
- context-recovery-patterns
- tool-result-clearing
- token-counting-api
- claude-opus-models
- claude-sonnet-models
- extended-thinking
- cryptographic-signatures
- shell-scripting
- permission-systems
- json-schema
- http-webhooks
- llm-evaluation
- session-management
- swe-bench-verified
- agent-affordances
- token-efficiency-optimization
- tool-consolidation-patterns
- strict-tool-use
- tool-schema-design
- tool-execution-security
- lab-bench
- swe-bench
- json-schema
- bash-tools
- text-editor-tools
- web-search
- code-execution
- web-fetch
- tool-search
- background-tasks
- subagent-delegation
- git-worktree-isolation
- agent-memory-persistence
- hook-validation-patterns
- claude-code
- mcp-servers
- haiku-model
- sonnet-model
- opus-model
- stdio-transport
- sse-transport
- oauth-integration
- context-window-optimization
- mintlify
- mit-license
- open-source-protocols
- cache-invalidation
- token-budgeting
- performance-monitoring
- workspace-isolation
- xml-structuring
- role-prompting
- thinking-techniques
- prompt-chaining
- claude-console
- prompt-generator
- latency-optimization
- model-selection
- protocol-specifications
- mcp-implementation
- security-patterns
- vault-integration
- jwt-authentication
- compliance-logging
- litellm
- load-balancing
- failover-mechanisms
- api-integration
- security-protocols
- transport-mechanisms
- agent-development
- third-party-integrations
- anthropic-documentation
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
