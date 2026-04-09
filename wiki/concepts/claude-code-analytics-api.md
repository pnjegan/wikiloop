---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Analytics API

The Claude Code Analytics Admin API provides programmatic access to daily aggregated usage metrics for Claude Code users, enabling organizations to analyze developer productivity and build custom dashboards.

## Overview

This API bridges the gap between Anthropic's basic Analytics dashboard and complex OpenTelemetry integration. It's specifically designed for organizational use - individual accounts cannot access the Admin API.

## Key Features

### Analytics Capabilities
- **Developer Productivity Analysis**: Track sessions, lines of code added/removed, commits, and pull requests
- **Tool Usage Metrics**: Monitor acceptance and rejection rates for different Claude Code tools (Edit, Write, NotebookEdit)
- **Cost Analysis**: View estimated costs and token usage broken down by Claude model
- **Custom Reporting**: Export data for executive dashboards and management reports
- **Usage Justification**: Provide metrics to justify and expand Claude Code adoption

### Data Structure
- **Daily aggregation**: Returns metrics for single days specified by `starting_at` parameter
- **User-level data**: Each record represents one user's activity for the specified day
- **Real-time freshness**: Metrics available with up to 1-hour delay for consistency
- **Cursor-based pagination**: Handles large datasets with stable pagination

## Authentication

Requires an Admin API key (starting with `sk-ant-admin...`) that differs from standard API keys. Only organization members with admin role can provision Admin API keys through the Claude Console.

## Core Metrics

### Productivity Metrics
- **Sessions**: Number of distinct Claude Code sessions
- **Lines of code**: Added and removed across all files
- **Commits**: Git commits created through Claude Code
- **Pull requests**: PRs created through Claude Code

### Tool Action Breakdown
- **Edit tool**: Accepted/rejected edit proposals
- **Write tool**: Accepted/rejected write proposals 
- **NotebookEdit tool**: Accepted/rejected notebook edit proposals

### Model Breakdown
For each Claude model:
- Token counts (input/output)
- Cache usage (read/creation)
- Estimated costs in USD cents

## API Usage

### Basic Request
```bash
curl "https://api.anthropic.com/v1/organizations/usage_report/claude_code?starting_at=2025-09-08" \
  --header "anthropic-version: 2023-06-01" \
  --header "x-api-key: $ADMIN_API_KEY"
```

### Request Parameters
- `starting_at` (required): UTC date in YYYY-MM-DD format
- `limit` (optional): Records per page (default: 20, max: 1000)
- `page` (optional): Cursor token for pagination

## Use Cases

- **Executive dashboards**: High-level reports on development velocity impact
- **AI tool comparison**: Compare Claude Code with other AI coding tools
- **Cost tracking**: Monitor spending patterns and allocate costs by team
- **Adoption monitoring**: Identify teams getting most value
- **ROI justification**: Provide concrete metrics for expansion decisions

## Limitations

- Only tracks 1st party Claude API usage (not Bedrock, Vertex AI, etc.)
- Daily aggregation only - no real-time metrics
- Requires organizational setup with admin permissions
- Data appears with up to 1-hour delay

## Related APIs

- Usage and Cost API for general API usage tracking
- OpenTelemetry integration for custom metrics and alerting
- Administration API for broader organizational management