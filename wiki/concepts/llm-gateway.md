---
explored: false
confidence: high
wiki_role: article
---

# LLM Gateway

An LLM gateway is a centralized proxy layer that sits between AI applications (like Claude Code) and model providers, offering unified access control, monitoring, and routing capabilities for language model interactions.

## Core Functions

### Authentication and Authorization
- **Centralized authentication**: Single point for API key management across teams
- **Dynamic key rotation**: Support for time-limited tokens and vault-based key retrieval
- **Per-user authentication**: Individual access control and tracking

### Usage Management
- **Usage tracking**: Monitor API calls across teams and projects
- **Cost controls**: Implement budgets and rate limits to prevent overuse
- **Audit logging**: Track all model interactions for compliance and debugging

### Routing and Reliability
- **Model routing**: Switch between providers without application code changes
- **Load balancing**: Distribute requests across multiple model endpoints
- **Fallbacks**: Automatic failover to backup providers or models

## API Requirements for Claude Code

For compatibility with Claude Code, LLM gateways must expose at least one of these API formats:

### 1. Anthropic Messages Format
- Endpoints: `/v1/messages`, `/v1/messages/count_tokens`
- Required headers: `anthropic-beta`, `anthropic-version`

### 2. Bedrock InvokeModel Format
- Endpoints: `/invoke`, `/invoke-with-response-stream`
- Required fields: `anthropic_beta`, `anthropic_version` in request body

### 3. Vertex rawPredict Format
- Endpoints: `:rawPredict`, `:streamRawPredict`, `/count-tokens:rawPredict`
- Required headers: `anthropic-beta`, `anthropic-version`

## Session Tracking

Claude Code includes a unique session identifier in every request:
- Header: `X-Claude-Code-Session-Id`
- Purpose: Aggregate API requests from single sessions without parsing request bodies
- Use case: Cost attribution and usage analysis per session

## Authentication Methods

### Static API Key
Simplest approach using fixed credentials:
```bash
export ANTHROPIC_AUTH_TOKEN=sk-litellm-static-key
```

### Dynamic API Key Helper
For rotating credentials or complex authentication:
1. Create helper script for key retrieval
2. Configure refresh interval via `CLAUDE_CODE_API_KEY_HELPER_TTL_MS`
3. Supports vault integration, JWT generation, or external auth systems

## LiteLLM Integration

LiteLLM is a popular third-party gateway solution supporting multiple providers:

### Unified Endpoint (Recommended)
- Uses Anthropic format with load balancing
- Consistent cost and user tracking
- Automatic failover capabilities

### Provider-Specific Pass-Through
- Direct routing to specific providers (Bedrock, Vertex, etc.)
- Requires provider-specific environment variables
- Less feature-rich than unified endpoint

### Security Considerations
- Versions 1.82.7 and 1.82.8 were compromised
- Require credential rotation if affected
- Third-party tool requiring independent security assessment

## Benefits

1. **Operational simplicity**: Single configuration point for multiple model providers
2. **Cost optimization**: Centralized budget controls and usage monitoring
3. **Security**: Unified authentication and audit trails
4. **Reliability**: Load balancing and automatic failover
5. **Compliance**: Comprehensive logging for regulatory requirements

## Related Concepts

LLM gateways complement other Claude Code features like prompt caching and context management by providing the infrastructure layer for reliable, monitored model access at scale.