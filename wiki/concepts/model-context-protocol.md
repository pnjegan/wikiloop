# Model Context Protocol

**Model Context Protocol (MCP)** is a standardized protocol for AI applications to securely connect to diverse context sources through a client-server architecture. It enables LLM-powered applications to access external tools, data, and services through a consistent JSON-RPC 2.0 interface.

## Core Architecture

### Participants
MCP follows a client-server model with three key participants:
- **MCP Host**: The AI application that coordinates connections (e.g., Claude Code, Claude Desktop)
- **MCP Client**: A component within the host that maintains connections to MCP servers
- **MCP Server**: A program providing context or functionality to clients

### Dual-Layer Design
MCP separates concerns into two distinct layers:

#### Data Layer (Inner)
- Implements JSON-RPC 2.0 protocol for client-server communication
- Defines lifecycle management and capability negotiation
- Specifies core primitives (tools, resources, prompts)
- Handles notifications and real-time updates

#### Transport Layer (Outer)
- Manages communication channels and authentication
- Supports two transport mechanisms:
  - **Stdio Transport**: Standard input/output for local processes
  - **Streamable HTTP Transport**: HTTP POST with optional Server-Sent Events for remote servers
- Abstracts communication details from protocol layer

## Core Primitives

### Server Primitives
MCP servers can expose three types of primitives:

#### Tools
Executable functions that AI applications can invoke:
- Support discovery via `tools/list`
- Execution through `tools/call`
- Include JSON Schema for input validation
- Examples: file operations, API calls, database queries

#### Resources
Data sources providing contextual information:
- Accessible via `resources/list` and `resources/read`
- Support multiple content types
- Examples: file contents, database records, API responses

#### Prompts
Reusable templates for structured LLM interactions:
- Available through `prompts/list` and `prompts/get`
- Support parameterization
- Examples: system prompts, few-shot examples

### Client Primitives
MCP clients can expose capabilities to servers:

#### Sampling
Allows servers to request LLM completions via `sampling/complete`:
- Enables model-independent server development
- Provides access to host application's language model

#### Elicitation
Enables servers to request user input via `elicitation/request`:
- Supports confirmations and additional information gathering
- Maintains user interaction within host application

#### Logging
Provides debugging and monitoring capabilities:
- Centralizes log aggregation in host application

## Protocol Lifecycle

### Initialization Sequence
1. **Capability Negotiation**: Client sends `initialize` request with supported capabilities
2. **Server Response**: Server responds with its capabilities and metadata
3. **Ready Signal**: Client sends `notifications/initialized` to complete handshake

### Runtime Operations
1. **Discovery**: Client lists available primitives (`*/list` methods)
2. **Execution**: Client invokes tools or retrieves resources
3. **Updates**: Server sends notifications for dynamic changes

## Real-Time Notifications

MCP supports event-driven updates through JSON-RPC 2.0 notifications:
- **No Response Required**: Notifications don't expect replies
- **Capability-Based**: Only available if declared during initialization
- **Dynamic Synchronization**: Keeps clients informed of server changes

Example notification for tool changes:
```json
{
  "jsonrpc": "2.0",
  "method": "notifications/tools/list_changed"
}
```

## Security Considerations

MCP addresses security through multiple mechanisms:
- **Transport-Level Security**: HTTPS for remote connections, process isolation for local
- **Authentication**: Bearer tokens, API keys, OAuth integration
- **Capability Scoping**: Granular permission systems
- **Input Validation**: JSON Schema enforcement for tool parameters

## Implementation Example

A typical MCP interaction follows this pattern:

```json
// Tool Discovery
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list"
}

// Tool Execution
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "weather_current",
    "arguments": {
      "location": "San Francisco",
      "units": "imperial"
    }
  }
}
```

## Scope and Positioning

MCP focuses exclusively on context exchange protocol design. It does not:
- Dictate how AI applications use LLMs
- Manage provided context within applications
- Implement specific transport mechanisms (left to SDKs)

This focused scope enables broad adoption across different AI platforms while maintaining protocol consistency.

## References
- [Official MCP Specification](https://modelcontextprotocol.io/specification/)
- [Language-Specific SDKs](https://modelcontextprotocol.io/docs/sdk/)
- [Example MCP Servers](https://github.com/modelcontextprotocol/servers)