# Claude Agent SDK Hosting

Deployment and hosting patterns for Claude Agent SDK in production environments.

## Overview

Unlike traditional stateless LLM APIs, the Claude Agent SDK maintains conversational state and executes commands in a persistent environment. It operates as a long-running process that:

- Executes commands in a persistent shell environment
- Manages file operations within a working directory
- Handles tool execution with context from previous interactions

## Hosting Requirements

### Container-Based Sandboxing

The SDK requires sandboxed container environments for security and isolation, providing:

- Process isolation
- Resource limits
- Network control
- Ephemeral filesystems

### System Requirements

Each SDK instance needs:

**Runtime dependencies:**
- Python 3.10+ (Python SDK) or Node.js 18+ (TypeScript SDK)
- Node.js (for bundled Claude Code CLI)

**Resource allocation:**
- Recommended: 1GiB RAM, 5GiB disk, 1 CPU
- Adjust based on specific task requirements

**Network access:**
- Outbound HTTPS to `api.anthropic.com`
- Optional: Access to MCP servers or external tools

## Sandbox Provider Options

Specialized providers for secure container environments:

- **Modal Sandbox** - with demo implementation
- **Cloudflare Sandboxes**
- **Daytona**
- **E2B**
- **Fly Machines**
- **Vercel Sandbox**

Self-hosted options include Docker, gVisor, and Firecracker.

## Production Deployment Patterns

### Pattern 1: Ephemeral Sessions

Create new containers per user task, destroy when complete.

**Best for:** One-off tasks with user interaction during execution

**Examples:**
- Bug investigation and fixes
- Invoice processing and data extraction
- Translation tasks
- Image/video processing

### Pattern 2: Long-Running Sessions

Maintain persistent container instances, often running multiple Claude Agent processes based on demand.

**Best for:** Proactive agents, content serving, high-volume message processing

**Examples:**
- Email agents (autonomous triage and response)
- Site builders (live editing capabilities)
- High-frequency chat bots (Slack, etc.)

### Pattern 3: Hybrid Sessions

Ephemeral containers hydrated with history and state from databases or session resumption features.

**Best for:** Intermittent user interaction with persistent context

**Examples:**
- Personal project managers
- Deep research tasks (multi-hour investigations)
- Customer support agents (multi-interaction tickets)

### Pattern 4: Single Containers

Run multiple Claude Agent SDK processes in one global container.

**Best for:** Closely collaborating agents (requires careful coordination to prevent conflicts)

**Examples:**
- Multi-agent simulations
- Interactive game environments

## Key Considerations

### Communication

Expose ports to communicate with SDK instances. Applications can expose HTTP/WebSocket endpoints for external clients while the SDK runs internally.

### Cost Structure

Dominant cost is token usage. Container costs vary by provisioning but typically start around $0.05/hour minimum.

### Idle Management

Idle timeout tuning is provider-dependent. Set based on expected user response frequency.

### Monitoring

Use standard backend logging infrastructure for container health and agent performance monitoring.

### Session Duration

Agent sessions do not timeout automatically. Consider setting `maxTurns` to prevent infinite loops.

### Updates

Claude Code CLI uses semantic versioning. Breaking changes are properly versioned.

## Security Considerations

For advanced security beyond basic sandboxing:
- Network controls
- Credential management
- Enhanced isolation options
- Programmatic sandbox configuration

See secure deployment documentation for detailed hardening practices.

## Related Concepts

- **Sessions** - State management across interactions
- **Permissions** - Tool access control
- **MCP Integration** - Custom tool extension
- **Cost Tracking** - API usage monitoring