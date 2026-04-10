---
source: CCAF Exam Study Guide - Domain 2
ingested_at: 2026-04-04T11:00:00+00:00
compiled: true
compiled_at: 2026-04-04T11:03:59.002965+00:00
---

# CCAF Domain 2: Tool Design and MCP (18%)

Tool design determines how effectively Claude can interact with external systems. Poorly designed tools lead to hallucinated parameters, wasted tokens on retries, and unreliable agent behavior. The CCAF exam tests your ability to design tools that Claude can use correctly on the first attempt.

## Tool Description Quality

Claude reads tool descriptions to decide when and how to use each tool. The description is the single most important factor in tool reliability. Best practices:

- **Be specific about what the tool does**: "Search the PostgreSQL database for user records matching the given email" beats "Search for users"
- **Specify parameter constraints**: Include valid ranges, formats, and examples directly in parameter descriptions
- **Document side effects**: If a tool writes data, modifies state, or costs money, say so explicitly
- **Include failure modes**: Describe what the tool returns when it fails so Claude can handle errors

Claude does not guess tool behavior from the name alone. A tool named `process_data` with no description will be used incorrectly. A tool with a mediocre name but excellent description will be used correctly.

## MCP vs Regular Tool Use

**Regular tool use** (function calling) defines tools inline in each API request. The tool schemas travel with every message. This works for small tool sets but has limitations:

- Tools must be redefined on every API call
- No standardized discovery mechanism
- No persistent tool state between sessions

**Model Context Protocol (MCP)** is a standardized protocol for tool discovery and invocation. Key differences:

- **Discovery**: MCP servers advertise available tools via a standard endpoint. Claude can discover tools at runtime rather than having them hardcoded.
- **Persistence**: MCP servers maintain state across calls. A database MCP server keeps its connection pool alive.
- **Composition**: Multiple MCP servers can run simultaneously, each providing different capabilities.
- **Transport**: MCP supports stdio (local) and SSE (remote) transports. Stdio is used for local tools; SSE enables remote tool servers.

The exam tests understanding of when MCP adds value over inline tools. MCP is overkill for 2-3 simple tools but essential for dynamic tool ecosystems.

## Tool Schema Best Practices

JSON Schema defines tool parameters. Common mistakes:

- **Missing enum constraints**: If a parameter has 5 valid values, use an enum. Don't rely on the description alone.
- **Overly nested objects**: Claude handles flat schemas more reliably than deeply nested ones. Flatten when possible.
- **Optional parameters without defaults**: Every optional parameter should document its default behavior.
- **String-typed numbers**: If a value is numeric, use `type: number`. String parsing wastes tokens and introduces errors.

## When Tools Fail and Why

Tools fail for predictable reasons:

1. **Ambiguous descriptions**: Claude picks the wrong tool or passes wrong parameters
2. **Missing error handling**: Tool returns raw exceptions instead of structured error messages
3. **Timeout without feedback**: Long-running tools that don't stream progress cause Claude to assume failure
4. **Schema mismatch**: Tool expects a format the schema doesn't enforce (e.g., ISO dates but schema says string)

The fix is always the same: improve the tool description and schema. Never patch Claude's behavior to work around a bad tool definition.
