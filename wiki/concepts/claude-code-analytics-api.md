# Claude Code Analytics API

The Claude Code Analytics API provides programmatic access to daily aggregated usage metrics for Claude Code users, enabling organizations to analyze developer productivity and build custom dashboards.

## Overview

This Admin API bridges the gap between basic Analytics dashboards and complex OpenTelemetry integration, offering comprehensive insights into Claude Code usage patterns and developer productivity metrics.

**Note**: The Admin API is unavailable for individual accounts. Organizations must be set up in Console → Settings → Organization to access these features.

## Core Capabilities

### Analytics Features
- **Developer Productivity Analysis**: Track sessions, lines of code added/removed, commits, and pull requests
- **Tool Usage Metrics**: Monitor acceptance/rejection rates for Claude Code tools (Edit, Write, NotebookEdit)
- **Cost Analysis**: View estimated costs and token usage by Claude model
- **Custom Reporting**: Export data for executive dashboards and management reports
- **Usage Justification**: Provide metrics to justify and expand Claude Code adoption

### Authentication
Requires an Admin API key (starting with `sk-ant-admin...`) that differs from standard API keys. Only organization members with admin role can provision these keys through the Claude Console.

## API Structure

### Endpoint
`GET /v1/organizations/usage_report/claude_code`

### Key Concepts
- **Daily aggregation**: Returns metrics for a single day specified by `starting_at` parameter
- **User-level data**: Each record represents one user's activity for the specified day
- **Cursor-based pagination**: Handle large datasets with stable pagination using opaque cursors
- **Data freshness**: Metrics available with up to 1-hour delay for consistency

### Request Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `starting_at` | string | Yes | UTC date in YYYY-MM-DD format |
| `limit` | integer | No | Records per page (default: 20, max: 1000) |
| `page` | string | No | Opaque cursor token from previous response |

## Metrics Categories

### Dimensions
- **date**: RFC 3339 format UTC timestamp
- **actor**: User (email) or API key that performed actions
- **organization_id**: Organization UUID
- **customer_type**: Account type (`api` or `subscription`)
- **terminal_type**: Environment type (e.g., `vscode`, `iTerm.app`, `tmux`)

### Core Metrics
- **num_sessions**: Distinct Claude Code sessions initiated
- **lines_of_code**: Added and removed lines across all files
- **commits_by_claude_code**: Git commits created through Claude Code
- **pull_requests_by_claude_code**: PRs created through Claude Code

### Tool Action Metrics
Breakdown by tool type with acceptance/rejection counts:
- **edit_tool**: Edit proposals accepted/rejected
- **write_tool**: Write proposals accepted/rejected
- **notebook_edit_tool**: NotebookEdit proposals accepted/rejected

### Model Breakdown
For each Claude model used:
- **tokens**: Input/output/cache_read/cache_creation counts
- **estimated_cost**: Cost in cents USD with currency code

## Usage Examples

### Basic Query
```bash
curl "https://api.anthropic.com/v1/organizations/usage_report/claude_code?\
starting_at=2025-09-08" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN_API_KEY"
```

### With Pagination
```bash
# First request
curl "https://api.anthropic.com/v1/organizations/usage_report/claude_code?\
starting_at=2025-09-08&\
limit=20" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN_API_KEY"

# Subsequent request using cursor
curl "https://api.anthropic.com/v1/organizations/usage_report/claude_code?\
starting_at=2025-09-08&\
page=page_MjAyNS0wNS0xNFQwMDowMDowMFo=" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN_API_KEY"
```

## Common Use Cases

### Organizational Analytics
- **Executive dashboards**: High-level Claude Code impact reports
- **AI tool comparison**: Compare Claude Code with other AI coding tools
- **Developer productivity analysis**: Track individual and team metrics over time
- **Cost tracking**: Monitor spending patterns and allocate costs by team/project
- **Adoption monitoring**: Identify teams getting the most value
- **ROI justification**: Provide concrete metrics for expansion decisions

### Calculations
- **Tool acceptance rate**: `accepted / (accepted + rejected)` for each tool type
- **Productivity metrics**: Lines of code per session, commits per day
- **Cost per user**: Estimated costs divided by active users

## Technical Considerations

### Data Characteristics
- **Retention**: Historical data retained indefinitely
- **Freshness**: Up to 1-hour delay for consistency
- **Scope**: Only tracks 1st party Claude API usage (not Bedrock/Vertex AI)
- **Cost**: Free to use for organizations with Admin API access
- **Time zone**: All dates in UTC

### Pagination Strategy
Cursor-based pagination ensures:
- Stable results during data updates
- No missed or duplicated records
- Consistent data boundary per pagination session

### Integration Best Practices
- Set User-Agent header for integrations: `YourApp/1.0.0 (https://yourapp.com)`
- Handle pagination gracefully with `has_more` and `next_page` fields
- Cache results appropriately given 1-hour data delay
- Monitor API rate limits and implement retry logic

## Response Structure

The API returns structured JSON with:
- `data`: Array of daily user metrics
- `has_more`: Boolean indicating more pages available
- `next_page`: Cursor token for next page (null if no more data)

Each data record contains dimensions, core metrics, tool actions, and model breakdown for a single user on a single day.

## Limitations

- Daily aggregation only (no real-time metrics)
- Admin API key required (organization admins only)
- 1st party Claude API usage only
- 1-hour data delay for consistency
- Maximum 1000 records per page

For real-time monitoring needs, consider the OpenTelemetry integration instead.