---
explored: false
confidence: high
wiki_role: article
---

# CCAF Exam Domains

The Claude Certified Architect Foundations (CCAF) exam consists of five distinct domains that test comprehensive knowledge of Claude architecture and implementation. Each domain carries a specific weight and covers essential competencies for Claude architects.

## Domain 1: Agentic Loop Lifecycle (27%)

This domain represents the largest portion of the exam and focuses on Claude's iterative processing capabilities:

- **Tool Call Processing**: Understanding how Claude processes tool calls iteratively
- **Hooks**: Implementation of PreToolUse and PostToolUse hooks
- **Orchestration Patterns**: Subagent orchestration strategies and design patterns
- **Architecture Decisions**: When to use orchestrators versus subagents

## Domain 2: Tool Design and MCP (18%)

This domain covers tool creation and the Model Context Protocol:

- **Tool Quality**: Best practices for tool description and implementation
- **JSON Schema**: Proper schema design and validation practices
- **MCP Architecture**: Model Context Protocol client-server architecture
- **Transport Methods**: stdio and HTTP SSE transport implementations
- **Value Assessment**: Determining when MCP provides advantages over inline tools

## Domain 3: Claude Code Configuration (20%)

This domain addresses configuration and development environment setup:

- **Project Instructions**: CLAUDE.md file structure and implementation
- **Memory Systems**: Memory management and persistence strategies
- **Slash Commands**: Command interface design and usage
- **Settings Hierarchy**: Configuration precedence and management
- **IDE Integrations**: Development environment setup and optimization

## Domain 4: Prompt Engineering (20%)

This domain focuses on effective prompt design and optimization:

- **System Prompts**: System-level prompt design and implementation
- **Prompt Caching**: Cache breakpoint strategies and optimization
- **XML Structuring**: Structured markup for prompt organization
- **Chain-of-Thought**: Reasoning technique implementation
- **Few-Shot Examples**: Example-based learning strategies

## Domain 5: Context Management (15%)

This domain addresses context handling and resource optimization:

- **Resource Management**: Understanding context window limitations
- **Server-Side Compaction**: Context compression and optimization techniques
- **Context Isolation**: Subagent context separation strategies
- **Retrieval Patterns**: Just-in-time information retrieval
- **Progressive Disclosure**: Graduated information presentation patterns

## Key Takeaways

The CCAF exam emphasizes practical Claude architecture skills with the heaviest weight on agentic processing (27%) and equal emphasis on configuration, prompt engineering (20% each). Context management, while smallest (15%), remains critical for efficient Claude implementations. Success requires balanced knowledge across all domains, from low-level tool design to high-level orchestration patterns.