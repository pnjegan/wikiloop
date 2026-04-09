---
explored: false
confidence: medium
wiki_role: article
---

# CCAF Domain 2: Tool Design and MCP

CCAF exam domain covering tool design principles, Model Context Protocol (MCP), and best practices for enabling reliable Claude-tool interactions. Represents 18% of the CCAF certification exam.

## Overview

Tool design determines how effectively Claude can interact with external systems. Poor tool design leads to hallucinated parameters, wasted tokens on retries, and unreliable agent behavior. This domain tests ability to design tools that Claude can use correctly on the first attempt.

## Tool Description Quality

Claude reads tool descriptions to decide when and how to use each tool. The description is the single most important factor in tool reliability.

### Best Practices

- **Be specific about functionality**: "Search the PostgreSQL database for user records matching the given email" beats "Search for users"
- **Specify parameter constraints**: Include valid ranges, formats, and examples directly in parameter descriptions
- **Document side effects**: If a tool writes data, modifies state, or costs money, state this explicitly
- **Include failure modes**: Describe what the tool returns when it fails so Claude can handle errors

Claude does not infer tool behavior from names alone. A tool named `process_data` with no description will be used incorrectly, while a tool with a mediocre name but excellent description will be used correctly.

## MCP vs Regular Tool Use

### Regular Tool Use (Function Calling)

- Tools defined inline in each API request
- Tool schemas travel with every message
- Works for small tool sets but has limitations:
  - Tools must be redefined on every API call
  - No standardized discovery mechanism
  - No persistent tool state between sessions

### Model Context Protocol (MCP)

Standardized protocol for tool discovery and invocation with key differences:

- **Discovery**: MCP servers advertise available tools via standard endpoints, enabling runtime tool discovery
- **Persistence**: MCP servers maintain state across calls (e.g., database connection pools)
- **Composition**: Multiple MCP servers can run simultaneously, each providing different capabilities
- **Transport**: Supports stdio (local) and SSE (remote) transports

MCP is overkill for 2-3 simple tools but essential for dynamic tool ecosystems.

## Tool Schema Best Practices

JSON Schema defines tool parameters. Common mistakes to avoid:

- **Missing enum constraints**: If a parameter has limited valid values, use an enum rather than relying on description alone
- **Overly nested objects**: Claude handles flat schemas more reliably than deeply nested ones
- **Optional parameters without defaults**: Every optional parameter should document its default behavior
- **String-typed numbers**: If a value is numeric, use `type: number` to avoid parsing errors

## Tool Failure Patterns

Tools fail for predictable reasons:

1. **Ambiguous descriptions**: Claude picks wrong tool or passes wrong parameters
2. **Missing error handling**: Tool returns raw exceptions instead of structured error messages
3. **Timeout without feedback**: Long-running tools without progress streaming cause Claude to assume failure
4. **Schema mismatch**: Tool expects format the schema doesn't enforce (e.g., ISO dates with string schema)

The solution is always improving tool description and schema, never patching Claude's behavior to work around bad tool definitions.