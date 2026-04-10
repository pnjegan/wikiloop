---
source: https://platform.claude.com/docs/en/build-with-claude/workspaces.md
ingested_at: 2026-04-05T11:01:20.656330+00:00
file_type: url
word_count: 1416
compiled: false
---

# [no-title]

# Workspaces
Organize API keys, manage team access, and control costs with workspaces.
---
Workspaces provide a way to organize your API usage within an organization. Use workspaces to separate different projects, environments, or teams while maintaining centralized billing and administration.
## How workspaces work
Every organization has a \*\*Default Workspace\*\* that cannot be renamed, archived, or deleted. When you create additional workspaces, you can assign API keys, members, and resource limits to each one.
Key characteristics:
- \*\*Workspace identifiers\*\* use the `wrkspc\_` prefix (e.g., `wrkspc\_01JwQvzr7rXLA5AGx3HKfFUJ`)
- \*\*Maximum 100 workspaces\*\* per organization (archived workspaces don't count)
- \*\*Default Workspace\*\* has no ID and doesn't appear in list endpoints
- \*\*API keys\*\* are scoped to a single workspace and can only access resources within that workspace
## Workspace roles and permissions
Members can have different roles in each workspace, allowing fine-grained access control.
| Role | Permissions |
|------|-------------|
| Workspace User | Use the Workbench only |
| Workspace Developer | Create and manage API keys, use the API |
| Workspace Admin | Full control over workspace settings and members |
| Workspace Billing | View workspace billing information (inherited from organization billing role) |
### Role inheritance
- \*\*Organization admins\*\* automatically receive Workspace Admin access to all workspaces
- \*\*Organization billing members\*\* automatically receive Workspace Billing access to all workspaces
- \*\*Organization users and developers\*\* must be explicitly added to each workspace
The Workspace Billing role cannot be manually assigned. It's inherited from having the organization billing role.
## Managing workspaces
Only organization admins can create workspaces. Organization users and developers must be added to workspaces by an admin.
### Via the Console
Create and manage workspaces in the [Claude Console](/settings/workspaces).
#### Create a workspace

In the Claude Console, go to \*\*Settings > Workspaces\*\*.

Click \*\*Add Workspace\*\*.

Enter a workspace name and select a color for visual identification.

Click \*\*Create\*\* to finalize.

To switch between workspaces in the Console, use the \*\*Workspaces\*\* selector in the top-left corner.
#### Edit workspace details
To modify a workspace's name or color:
1. Select the workspace from the list
2. Click the ellipsis menu (\*\*...\*\*) and choose \*\*Edit details\*\*
3. Update the name or color and save your changes
The Default Workspace cannot be renamed or deleted.
#### Add members to a workspace
1. Navigate to the workspace's \*\*Members\*\* tab
2. Click \*\*Add to Workspace\*\*
3. Select an organization member and assign them a [workspace role](#workspace-roles-and-permissions)
4. Confirm the addition
To remove a member, click the trash icon next to their name.
Organization admins and billing members cannot be removed from workspaces while they hold those organization roles.
#### Set workspace limits
In the \*\*Limits\*\* tab, you can configure:
- \*\*Rate limits\*\*: Set limits per model tier for requests per minute, input tokens, or output tokens
- \*\*Spend notifications\*\*: Configure alerts when spending reaches certain thresholds
#### Archive a workspace
To archive a workspace, click the ellipsis menu (\*\*...\*\*) and select \*\*Archive\*\*. Archiving:
- Preserves historical data for reporting
- Deactivates the workspace and all associated API keys
- Cannot be undone
Archiving a workspace immediately revokes all API keys in that workspace. This action cannot be undone.
### Via the Admin API
Programmatically manage workspaces using the [Admin API](/docs/en/build-with-claude/administration-api).
Admin API endpoints require an Admin API key (starting with `sk-ant-admin...`) that differs from standard API keys. Only organization members with the admin role can provision Admin API keys through the [Claude Console](/settings/admin-keys).
```bash
# Create a workspace
curl --request POST "https://api.anthropic.com/v1/organizations/workspaces" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY" \
--data '{"name": "Production"}'
# List workspaces
curl "https://api.anthropic.com/v1/organizations/workspaces?limit=10&include\_archived=false" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY"
# Archive a workspace
curl --request POST "https://api.anthropic.com/v1/organizations/workspaces/{workspace\_id}/archive" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY"
```
For complete parameter details and response schemas, see the [Workspaces API reference](/docs/en/api/admin-api/workspaces/get-workspace).
### Managing workspace members
Add, update, or remove members from a workspace:
```bash
# Add a member to a workspace
curl --request POST "https://api.anthropic.com/v1/organizations/workspaces/{workspace\_id}/members" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY" \
--data '{
"user\_id": "user\_xxx",
"workspace\_role": "workspace\_developer"
}'
# Update a member's role
curl --request POST "https://api.anthropic.com/v1/organizations/workspaces/{workspace\_id}/members/{user\_id}" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY" \
--data '{"workspace\_role": "workspace\_admin"}'
# Remove a member from a workspace
curl --request DELETE "https://api.anthropic.com/v1/organizations/workspaces/{workspace\_id}/members/{user\_id}" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ANTHROPIC\_ADMIN\_KEY"
```
For complete parameter details, see the [Workspace Members API reference](/docs/en/api/admin-api/workspace\_members/get-workspace-member).
## API keys and resource scoping
API keys are scoped to a specific workspace. When you create an API key in a workspace, it can only access resources within that workspace.
Resources scoped to workspaces include:
- \*\*Files\*\* created via the [Files API](/docs/en/build-with-claude/files)
- \*\*Message Batches\*\* created via the [Batch API](/docs/en/build-with-claude/batch-processing)
- \*\*Skills\*\* created via the [Skills API](/docs/en/build-with-claude/skills-guide)
Starting February 5, 2026, [prompt caches](/docs/en/build-with-claude/prompt-caching) will also be isolated per workspace (applies to the Claude API and Azure only).

To retrieve your organization's workspace IDs, use the [List Workspaces](/docs/en/api/admin-api/workspaces/list-workspaces) endpoint, or find them in the [Claude Console](/settings/workspaces).
## Workspace limits
You can set custom spend and rate limits for each workspace to protect against overuse and ensure fair resource distribution.
### Setting workspace limits
Workspace limits can be set lower than (but not higher than) your organization's limits:
- \*\*Spend limits\*\*: Cap monthly spending for a workspace
- \*\*Rate limits\*\*: Limit requests per minute, input tokens per minute, or output tokens per minute
- You cannot set limits on the Default Workspace
- If not set, workspace limits match the organization's limits
- Organization-wide limits always apply, even if workspace limits add up to more
For detailed information on rate limits and how they work, see [Rate limits](/docs/en/api/rate-limits).
## Usage and cost tracking
Track usage and costs by workspace using the [Usage and Cost API](/docs/en/build-with-claude/usage-cost-api):
```bash
curl "https://api.anthropic.com/v1/organizations/usage\_report/messages?\
starting\_at=2025-01-01T00:00:00Z&\
ending\_at=2025-01-08T00:00:00Z&\
workspace\_ids[]=wrkspc\_01JwQvzr7rXLA5AGx3HKfFUJ&\
group\_by[]=workspace\_id&\
bucket\_width=1d" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
Usage and costs attributed to the Default Workspace have a `null` value for `workspace\_id`.
## Common use cases
### Environment separation
Create separate workspaces for development, staging, and production:
| Workspace | Purpose |
|-----------|---------|
| Development | Testing and experimentation with lower rate limits |
| Staging | Pre-production testing with production-like limits |
| Production | Live traffic with full rate limits and monitoring |
### Team or department isolation
Assign workspaces to different teams for cost allocation and access control:
- \*\*Engineering team\*\* with developer access
- \*\*Data science team\*\* with their own API keys
- \*\*Support team\*\* with limited access for customer tools
### Project-based organization
Create workspaces for specific projects or products to track usage and costs separately.
## Best practices

Consider how you'll organize workspaces before creating them. Think about billing, access control, and usage tracking needs.

Name workspaces clearly to indicate their purpose (e.g., "Production - Customer Chatbot", "Dev - Internal Tools").

Configure spend and rate limits to prevent unexpected costs and ensure fair resource distribution.

Review workspace membership periodically to ensure only appropriate users have access.

Use the [Usage and Cost API](/docs/en/build-with-claude/usage-cost-api) to track workspace-level consumption.
## FAQ

Every organization has a "Default Workspace" that cannot be edited, renamed, or removed. This workspace has no ID and doesn't appear in workspace list endpoints. Usage attributed to the Default Workspace shows a `null` value for `workspace\_id` in API responses.

Yes, you can have a maximum of 100 workspaces per organization. Archived workspaces do not count towards this limit.

Organization admins automatically get the Workspace Admin role in all workspaces. Organization billing members automatically get the Workspace Billing role. Organization users and developers must be manually added to each workspace.

Organization users and developers can be assigned Workspace Admin, Workspace Developer, or Workspace User roles. The Workspace Billing role cannot be manually assigned; it's inherited from having the organization `billing` role.

Only organization billing members can have their workspace role upgraded to an admin role. Otherwise, organization admins and billing members cannot have their workspace roles changed or be removed from workspaces while they hold those organization roles. Their workspace access must be modified by changing their organization role first.

If an organization admin or billing member is demoted to user or developer, they lose access to all workspaces except ones where they were manually assigned roles. When users are promoted to admin or billing roles, they gain automatic access to all workspaces.

API keys persist in their current state as they are scoped to the organization and workspace, not to individual users.

## See also
- [Admin API overview](/docs/en/build-with-claude/administration-api)
- [Admin API reference](/docs/en/api/admin)
- [Rate limits](/docs/en/api/rate-limits)
- [Usage and Cost API](/docs/en/build-with-claude/usage-cost-api)