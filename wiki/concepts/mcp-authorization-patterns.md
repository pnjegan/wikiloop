---
explored: false
confidence: high
wiki_role: article
---

# MCP Authorization Patterns

Model Context Protocol (MCP) server authorization for downstream access addresses the critical security challenge of how MCP servers should authenticate and authorize requests to backend systems on behalf of users in enterprise environments.

## Core Problem

In enterprise MCP deployments, authentication at the MCP server level doesn't fully determine downstream authorization. The server must reach downstream systems with the correct credentials, appropriate scope, and clear attribution. This creates the primary enterprise risk and complexity in MCP implementations.

## Authentication vs Authorization

- **Authentication**: Determines whether a user can connect to the MCP server
- **Authorization**: Establishes which tools the user can use downstream through the server

Example: Both a CEO and intern can authenticate to a shared Google Drive MCP server, but they should have different downstream permissions based on their roles.

## Common Deployment Patterns

### Current Problematic Approaches

1. **Broad user credentials** - Passing through full user permissions
2. **Per-server authorization logic** - Each server implements its own auth
3. **Shared service accounts** - Single credential for all users

### Problems with Shared Credentials

- **Weak attribution**: Service account becomes only visible identity
- **Privilege escalation**: Accounts accumulate broad access over time
- **High-value targets**: Shared tokens become attractive attack vectors
- **Audit trail loss**: Cannot determine which user initiated actions

### Identity Passthrough Challenges

- **Token audience mismatch**: Tokens meant for target services presented to MCP server
- **Cross-system compatibility**: Different backends support different auth models
- **Attribution preservation**: Maintaining user context through proxy layers
- **Privilege scoping**: Ensuring minimal necessary permissions

## Enterprise Solution Framework

### Generalized Authorization Layer

**Core Components:**
- Separate authentication/authorization from server implementation
- Consistent framework across shared infrastructure
- Policy enforcement and credential translation
- Support for multiple backend identity models

### Separate Identity Patterns

**Human vs Agent Identity:**
- **Delegated auditability**: Agent identity with user attribution
- **Descoped tokens**: Task-specific privilege limitation
- **Clear request attribution**: Distinguish agent vs direct human access

### Implementation Strategy

1. **Authentication layer**: Verify user/client identity
2. **Authorization policies**: Determine permitted actions
3. **Credential translation**: Generate appropriate downstream tokens
4. **Attribution preservation**: Maintain audit trail through proxy

## Backend Authorization Patterns

### Direct External OAuth
- **Use case**: Services like GitHub with direct OAuth support
- **Pattern**: Direct token exchange with preserved user context
- **Benefits**: Removes shared credential pattern immediately

### Federated Identity (AWS Pattern)
- **Use case**: Cloud providers with federation support
- **Pattern**: Token exchange through identity federation
- **Benefits**: Leverages existing enterprise identity infrastructure

### SaaS API Integration
- **Use case**: Atlassian, Google Docs, other SaaS platforms
- **Pattern**: User-specific upstream access with internal token exchange
- **Benefits**: Maintains user-level permissions in SaaS systems

### Generic Token Exchange
- **Use case**: Internal services and custom backends
- **Pattern**: Standardized token translation flows
- **Benefits**: Consistent approach across heterogeneous systems

## Future Direction: Workload Identity

### SPIFFE and Workload-Specific Credentials
- **Cryptographically verifiable** agent identities
- **Dynamic provisioning** for machine-scale operations
- **Explicit workload identity** separate from human identity
- **Machine-to-machine** authentication patterns

## Security Considerations

### Avoid Human-in-the-Loop as Primary Control
- **Approval fatigue**: Users become desensitized to prompts
- **Unreliable enforcement**: Human behavior is inconsistent
- **Better approach**: Proper credential scoping and policy enforcement

### Token Delegation Benefits
- **Microsoft OBO pattern**: On-behalf-of credential delegation
- **Preserved attribution**: User context maintained
- **Agent visibility**: Clear identification of proxy vs direct access
- **Scoped privileges**: Task-specific permission limitation

## Implementation Questions

- How does your identity provider support token delegation?
- What backend systems need integration with MCP servers?
- How will you handle attribution and audit trails?
- What privilege scoping mechanisms are available?
- How will you manage credential lifecycle and rotation?

## Related Concepts

MCP authorization patterns intersect with broader enterprise security frameworks, token delegation patterns, and multi-tenant authorization models.