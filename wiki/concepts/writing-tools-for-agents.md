---
explored: false
confidence: high
wiki_role: article
---

# Writing Tools for Agents

A comprehensive guide to designing and optimizing tools for AI agents, particularly focusing on Model Context Protocol (MCP) implementations and agentic systems.

## Core Principles

### Tool-Agent Contract
Unlike traditional software where deterministic systems communicate with other deterministic systems, tools for agents establish contracts between deterministic systems and non-deterministic agents. This fundamental difference requires rethinking software design approaches.

### Evaluation-Driven Development
Effective tool development follows an iterative process:
1. Build prototypes quickly
2. Create comprehensive evaluations with real-world tasks
3. Collaborate with agents to analyze and improve tools
4. Measure performance on held-out test sets

## Development Process

### Prototyping
- Start with quick prototypes using Claude Code
- Provide LLM-friendly documentation (e.g., `llms.txt` files)
- Wrap tools in local MCP servers or Desktop extensions
- Test tools manually to identify rough edges

### Evaluation Design
**Strong evaluation tasks:**
- Require multiple tool calls
- Based on realistic data sources
- Inspired by real-world use cases
- Example: "Schedule a meeting with Jane next week to discuss our latest Acme Corp project. Attach notes from our last planning meeting and reserve a conference room."

**Weak evaluation tasks:**
- Overly simplistic
- Single-step operations
- Sandbox environments without complexity

### Metrics to Track
- Top-level accuracy
- Tool call runtime
- Total number of tool calls
- Token consumption
- Tool error rates

## Design Principles

### Tool Selection Strategy
**Choose thoughtful, high-impact tools over quantity:**
- Avoid wrapping existing APIs without consideration for agent affordances
- Consolidate functionality to handle multi-step operations
- Match agent context limitations (agents process information token-by-token)

**Examples of effective consolidation:**
- `schedule_event` instead of separate `list_users`, `list_events`, `create_event`
- `search_logs` instead of `read_logs` (returns only relevant entries)
- `get_customer_context` instead of separate customer, transaction, and notes tools

### Namespacing
- Group related tools under common prefixes
- Use service-based namespacing (e.g., `asana_search`, `jira_search`)
- Consider resource-based namespacing (e.g., `asana_projects_search`, `asana_users_search`)
- Choose prefix vs. suffix namespacing based on evaluation results

### Context Management

**Return meaningful information:**
- Prioritize contextual relevance over flexibility
- Use natural language names instead of cryptic identifiers
- Resolve UUIDs to semantic identifiers when possible
- Exclude low-level technical details (mime_type, pixel dimensions)

**Response format flexibility:**
```
enum ResponseFormat {
   DETAILED = "detailed",
   CONCISE = "concise"
}
```

### Token Efficiency
- Implement pagination, filtering, and truncation with sensible defaults
- Restrict tool responses (e.g., 25,000 tokens for Claude Code)
- Provide clear instructions when truncating responses
- Design error messages to be actionable rather than cryptic

## Tool Description Engineering

### Best Practices
- Write descriptions as if explaining to a new team member
- Make implicit context explicit (query formats, terminology, relationships)
- Use unambiguous parameter names (`user_id` instead of `user`)
- Clearly describe expected inputs and outputs
- Enforce specifications with strict data models

### Impact
Precise refinements to tool descriptions can yield dramatic improvements. Claude Sonnet 3.5 achieved state-of-the-art performance on SWE-bench Verified after tool description refinements.

## Future Considerations

As agent capabilities evolve, tools must adapt through:
- Systematic, evaluation-driven improvement processes
- Updates to protocols like MCP
- Upgrades to underlying LLMs
- Continued focus on intuitive, combinable tools that solve real-world tasks

## Related Concepts
- Model Context Protocol for standardized tool interfaces
- Agentic loops for iterative agent decision-making
- Context management for efficient information processing
- Prompt engineering for tool descriptions and specifications