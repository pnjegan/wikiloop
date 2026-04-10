---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Settings

Claude Code provides extensive configuration capabilities through a hierarchical settings system that allows for user, project, and enterprise-managed customization. Settings control everything from model selection and authentication to security policies and user experience preferences.

## Settings Hierarchy

Settings are applied in order of precedence:
1. **Managed settings** - Enterprise/organization level (highest priority)
2. **User settings** - Individual user preferences
3. **Project settings** - Repository-specific configuration
4. **Default values** - Built-in defaults (lowest priority)

## Core Configuration Areas

### Model and Authentication
- **Model selection**: Configure default models, restrict available models, and set up model overrides for different providers
- **Authentication**: Set up API key helpers, AWS credential management, and organization-specific login requirements
- **Provider integration**: Support for Anthropic direct, Amazon Bedrock, Google Vertex AI, and custom providers

### Security and Permissions
- **MCP server management**: Allowlists and denylists for Model Context Protocol servers
- **Hook configuration**: Control which HTTP endpoints hooks can target and what environment variables they can access
- **Permission rules**: Managed-only settings for enterprise security
- **Marketplace restrictions**: Control which plugin sources users can access

### User Experience
- **Language preferences**: Set Claude's response language and voice dictation language
- **Output styles**: Configure system prompt adjustments for different communication styles
- **UI customization**: Spinner tips, status lines, and accessibility options
- **Memory management**: Configure auto-memory storage locations and cleanup policies

### Development Workflow
- **Git integration**: Attribution settings for commits and pull requests
- **Shell configuration**: Default shell selection and PowerShell support
- **File suggestions**: Custom scripts for `@` file autocomplete
- **Plan storage**: Customize where plan files are stored

### Enterprise Management
- **Channel plugins**: Control external integrations and message delivery
- **Announcement system**: Display company-wide messages to users
- **Telemetry**: OpenTelemetry headers and monitoring configuration
- **Update management**: Control release channel selection

## Key Settings Examples

### Security Configuration
```json
{
  "allowManagedPermissionRulesOnly": true,
  "allowedMcpServers": [{"serverName": "github"}],
  "deniedMcpServers": [{"serverName": "filesystem"}],
  "allowedHttpHookUrls": ["https://hooks.example.com/*"]
}
```

### User Experience Customization
```json
{
  "language": "spanish",
  "outputStyle": "Explanatory",
  "alwaysThinkingEnabled": true,
  "prefersReducedMotion": true
}
```

### Enterprise Deployment
```json
{
  "forceLoginOrgUUID": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "forceRemoteSettingsRefresh": true,
  "channelsEnabled": true,
  "companyAnnouncements": ["Review our code guidelines at docs.acme.com"]
}
```

## Managed Settings

Enterprise deployments can use managed settings to enforce organization-wide policies:
- **Fail-closed enforcement**: Block startup until remote settings are fetched
- **Restricted permissions**: Prevent users from overriding security rules
- **Marketplace control**: Limit plugin sources to approved repositories
- **Feature gates**: Enable or disable specific functionality across the organization

## Attribution Settings

Customize how Claude Code attributes its contributions in version control:
- **Commit messages**: Custom text added to git commits
- **Pull requests**: Attribution for automated PR creation
- **Co-authoring**: Control whether "co-authored-by Claude" appears in commits

## File Suggestion Settings

Configure custom scripts for `@` file autocomplete to integrate with project-specific tooling:
- **Command-based**: Execute shell scripts to generate file suggestions
- **Context-aware**: Provide dynamic suggestions based on current project state
- **Integration**: Hook into existing development tools and IDEs

## Hook Configuration

Control the security and functionality of Claude Code's hook system:
- **URL restrictions**: Allowlist specific endpoints for HTTP hooks
- **Environment variables**: Control which env vars hooks can access
- **Managed-only mode**: Restrict to administrator-defined hooks only
- **Lifecycle events**: Configure custom commands for session events

The settings system provides fine-grained control over Claude Code's behavior while maintaining security and consistency across different deployment scenarios.