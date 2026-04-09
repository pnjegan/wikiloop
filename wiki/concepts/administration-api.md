---
explored: false
confidence: high
wiki_role: article
---

# Administration API

The Administration API is Claude's programmatic interface for managing organizational resources, including members, workspaces, and API keys. This API requires special admin privileges and provides automation capabilities for enterprise Claude deployments.

## Overview

The Admin API allows programmatic control over administrative tasks that would otherwise require manual configuration in the Claude Console. It's designed for enterprise organizations that need to automate user management, workspace administration, and API key lifecycle management.

**Key Restriction**: The Admin API is unavailable for individual accounts and requires special Admin API keys (prefix: `sk-ant-admin...`).

## Core Capabilities

The Admin API provides four main areas of functionality:

### Organization Member Management
- List organization members with filtering and pagination
- Update member roles across five organizational levels
- Remove members (except admin role members)
- Audit member permissions and access levels

### Organization Invite Management
- Create invites with specified roles and email addresses
- List pending invites with status tracking
- Delete expired or unnecessary invites
- Monitor invite lifecycle (21-day expiration)

### Workspace Administration
- Add members to specific workspaces with role assignment
- Update workspace member roles and permissions
- Remove members from workspace access
- List workspace members with filtering capabilities

### API Key Management
- Monitor API key usage and status
- Update API key metadata (name, status)
- Filter keys by workspace, status, and other attributes
- Audit API key lifecycle and rotation

**Security Note**: New API keys can only be created through the Claude Console, not via the API.

## Organizational Roles

The Admin API operates within Claude's five-tier role hierarchy:

- **user**: Workbench access only
- **claude_code_user**: Workbench + Claude Code access
- **developer**: Workbench + API key management
- **billing**: Workbench + billing management
- **admin**: Full organizational control + user management

## Authentication and Security

Admin API access requires:
- Organization admin role assignment
- Special Admin API key (distinct from standard API keys)
- Proper header configuration (`x-api-key` and `anthropic-version`)

Security constraints include:
- Admin role members cannot be removed via API
- API key creation is Console-only for security
- Organization-scoped permissions and key persistence

## Integration Patterns

Common Admin API use cases:

### Automated Onboarding/Offboarding
- Streamline new employee workspace access
- Automate role assignments based on organizational hierarchy
- Clean up access when employees leave

### Workspace Access Control
- Programmatically manage project-based workspace access
- Implement just-in-time workspace permissions
- Audit and report on workspace membership

### API Key Governance
- Monitor key usage across teams and projects
- Implement key rotation policies
- Track API consumption by workspace

## Best Practices

- **Naming Conventions**: Use descriptive names for workspaces and API keys
- **Error Handling**: Implement robust error handling for network and permission failures
- **Regular Auditing**: Periodically review member roles and permissions
- **Cleanup Routines**: Remove unused workspaces and expired invites
- **Key Rotation**: Establish regular API key rotation schedules
- **Monitoring**: Track usage patterns and cost allocation

## Related APIs

The Admin API integrates with other Claude enterprise APIs:

- **Usage and Cost API**: Track organizational consumption and billing
- **Claude Code Analytics API**: Monitor developer productivity metrics
- **Organization Info API**: Retrieve organizational metadata

## Limitations

- Individual accounts cannot access Admin API functionality
- API key creation requires Console interface
- Admin role members have removal protection
- Invite expiration period (21 days) is non-configurable
- Workspace-specific constraints apply (see Workspaces documentation)

The Administration API serves as the foundation for enterprise Claude deployment automation, enabling organizations to scale their AI operations while maintaining proper governance and security controls.