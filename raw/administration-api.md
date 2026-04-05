---
source: https://platform.claude.com/docs/en/build-with-claude/administration-api.md
ingested_at: 2026-04-05T11:00:56.490621+00:00
file_type: url
word_count: 806
compiled: true
compiled_at: 2026-04-05T11:08:27.498027+00:00
---

# [no-title]

# Admin API overview
---
\*\*The Admin API is unavailable for individual accounts.\*\* To collaborate with teammates and add members, set up your organization in \*\*Console → Settings → Organization\*\*.
The [Admin API](/docs/en/api/admin) allows you to programmatically manage your organization's resources, including organization members, workspaces, and API keys. This provides programmatic control over administrative tasks that would otherwise require manual configuration in the [Claude Console](/).
\*\*The Admin API requires special access\*\*
The Admin API requires a special Admin API key (starting with `sk-ant-admin...`) that differs from standard API keys. Only organization members with the admin role can provision Admin API keys through the Claude Console.
## How the Admin API works
When you use the Admin API:
1. You make requests using your Admin API key in the `x-api-key` header
2. The API allows you to manage:
- Organization members and their roles
- Organization member invites
- Workspaces and their members
- API keys
This is useful for:
- Automating user onboarding/offboarding
- Programmatically managing workspace access
- Monitoring and managing API key usage
## Organization roles and permissions
There are five organization-level roles. See more details in the [API Console roles and permissions](https://support.claude.com/en/articles/10186004-api-console-roles-and-permissions) article.
| Role | Permissions |
|------|-------------|
| user | Can use Workbench |
| claude\_code\_user | Can use Workbench and [Claude Code](https://code.claude.com/docs/en/overview) |
| developer | Can use Workbench and manage API keys |
| billing | Can use Workbench and manage billing details |
| admin | Can do all of the above, plus manage users |
## Key concepts
### Organization Members
You can list [organization members](/docs/en/api/admin-api/users/get-user), update member roles, and remove members.
```bash Shell
# List organization members
curl "https://api.anthropic.com/v1/organizations/users?limit=10" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY"
# Update member role
curl "https://api.anthropic.com/v1/organizations/users/{user\_id}" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY" \
--data '{"role": "developer"}'
# Remove member
curl --request DELETE "https://api.anthropic.com/v1/organizations/users/{user\_id}" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY"
```
### Organization Invites
You can invite users to organizations and manage those [invites](/docs/en/api/admin-api/invites/get-invite).
```bash Shell
# Create invite
curl --request POST "https://api.anthropic.com/v1/organizations/invites" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY" \
--data '{
"email": "newuser@domain.com",
"role": "developer"
}'
# List invites
curl "https://api.anthropic.com/v1/organizations/invites?limit=10" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY"
# Delete invite
curl --request DELETE "https://api.anthropic.com/v1/organizations/invites/{invite\_id}" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY"
```
### Workspaces
For a comprehensive guide to workspaces, including Console and API examples, see [Workspaces](/docs/en/build-with-claude/workspaces).
### Workspace Members
Manage [user access to specific workspaces](/docs/en/api/admin-api/workspace\_members/get-workspace-member):
```bash Shell
# Add member to workspace
curl --request POST "https://api.anthropic.com/v1/organizations/workspaces/{workspace\_id}/members" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY" \
--data '{
"user\_id": "user\_xxx",
"workspace\_role": "workspace\_developer"
}'
# List workspace members
curl "https://api.anthropic.com/v1/organizations/workspaces/{workspace\_id}/members?limit=10" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY"
# Update member role
curl --request POST "https://api.anthropic.com/v1/organizations/workspaces/{workspace\_id}/members/{user\_id}" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY" \
--data '{
"workspace\_role": "workspace\_admin"
}'
# Remove member from workspace
curl --request DELETE "https://api.anthropic.com/v1/organizations/workspaces/{workspace\_id}/members/{user\_id}" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY"
```
### API Keys
Monitor and manage [API keys](/docs/en/api/admin-api/apikeys/get-api-key):
```bash Shell
# List API keys
curl "https://api.anthropic.com/v1/organizations/api\_keys?limit=10&status=active&workspace\_id=wrkspc\_xxx" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY"
# Update API key
curl --request POST "https://api.anthropic.com/v1/organizations/api\_keys/{api\_key\_id}" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY" \
--data '{
"status": "inactive",
"name": "New Key Name"
}'
```
## Accessing organization info
Get information about your organization programmatically with the `/v1/organizations/me` endpoint.
For example:
```bash
curl "https://api.anthropic.com/v1/organizations/me" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
```json
{
"id": "12345678-1234-5678-1234-567812345678",
"type": "organization",
"name": "Organization Name"
}
```
This endpoint is useful for programmatically determining which organization an Admin API key belongs to.
For complete parameter details and response schemas, see the [Organization Info API reference](/docs/en/api/admin-api/organization/get-me).
## Usage and cost reports
Track your organization's usage and costs with the [Usage and Cost API](/docs/en/build-with-claude/usage-cost-api).
## Claude Code analytics
Monitor developer productivity and Claude Code adoption with the [Claude Code Analytics API](/docs/en/build-with-claude/claude-code-analytics-api).
## Best practices
To effectively use the Admin API:
- Use meaningful names and descriptions for workspaces and API keys
- Implement proper error handling for failed operations
- Regularly audit member roles and permissions
- Clean up unused workspaces and expired invites
- Monitor API key usage and rotate keys periodically
## FAQ

Only organization members with the admin role can use the Admin API. They must also have a special Admin API key (starting with `sk-ant-admin`).

No, new API keys can only be created through the Claude Console for security reasons. The Admin API can only manage existing API keys.

API keys persist in their current state as they are scoped to the Organization, not to individual users.

No, organization members with the admin role cannot be removed via the API for security reasons.

Organization invites expire after 21 days. There is currently no way to modify this expiration period.

For workspace-specific questions, see the [Workspaces FAQ](/docs/en/build-with-claude/workspaces#faq).