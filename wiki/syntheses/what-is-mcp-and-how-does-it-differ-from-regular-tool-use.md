---
explored: false
confidence: high
wiki_role: article
---

# Model Context Protocol (MCP)

## Overview

Model Context Protocol (MCP) is an open standard for connecting AI models to external data sources and tools through a standardized client-server architecture. It provides a structured alternative to inline tool definitions, enabling more sophisticated and scalable AI integrations.

## How MCP Works

MCP operates on a client-server model where:
- **MCP servers** expose tools, resources, and capabilities
- **AI models** act as clients that discover and interact with these servers
- **Communication** occurs through standardized protocols and message formats

## Key Differences from Regular Tool Use

### Regular Tool Use (Function Calling)
- Tool schemas are defined inline with each API request
- Tools must be redefined for every call
- No persistent state between calls
- Tools are hardcoded into the application

### MCP Advantages

#### 1. Dynamic Discovery
MCP servers advertise available tools through standard endpoints, allowing runtime discovery instead of hardcoded tool definitions.

#### 2. Persistent State
Servers maintain state across calls, keeping database connections and other resources alive between interactions.

#### 3. Composition
Multiple MCP servers can run simultaneously, each providing different specialized capabilities that can be combined.

#### 4. Flexible Transport
Supports multiple transport mechanisms:
- **stdio**: For local processes
- **HTTP SSE**: For remote server connections

#### 5. Extended Capabilities
Beyond tools, MCP provides:
- URI-based resource access
- Prompt templates
- Structured data sources

## When to Use Each Approach

### Use MCP When:
- Building dynamic tool ecosystems
- Requiring shared infrastructure across applications
- Tools need to be reusable across multiple AI applications
- Persistent state or connections are necessary
- Complex tool composition is required

### Use Inline Tools When:
- Working with simple, static tool sets (2-3 tools)
- Tools are application-specific
- No state persistence is needed
- Rapid prototyping or simple implementations

## Key Takeaways

MCP transforms AI tool integration from static, per-request definitions to dynamic, persistent, and composable ecosystems. It enables more sophisticated AI applications while promoting tool reusability and infrastructure sharing, making it ideal for complex, multi-tool environments where traditional function calling falls short.