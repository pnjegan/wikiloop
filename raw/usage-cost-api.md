---
source: https://platform.claude.com/docs/en/build-with-claude/usage-cost-api.md
ingested_at: 2026-04-05T11:01:18.328663+00:00
file_type: url
word_count: 1416
compiled: true
compiled_at: 2026-04-10T12:49:54.650169+00:00
---

# [no-title]

# Usage and Cost API
Programmatically access your organization's API usage and cost data with the Usage & Cost Admin API.
---
\*\*The Admin API is unavailable for individual accounts.\*\* To collaborate with teammates and add members, set up your organization in \*\*Console → Settings → Organization\*\*.
The Usage & Cost Admin API provides programmatic and granular access to historical API usage and cost data for your organization. This data is similar to the information available in the [Usage](/usage) and [Cost](/cost) pages of the Claude Console.
This API enables you to better monitor, analyze, and optimize your Claude implementations:
\* \*\*Accurate Usage Tracking:\*\* Get precise token counts and usage patterns instead of relying solely on response token counting
\* \*\*Cost Reconciliation:\*\* Match internal records with Anthropic billing for finance and accounting teams
\* \*\*Product performance and improvement:\*\* Monitor product performance while measuring if changes to the system have improved it, or setup alerting
\* \*\*[Rate limit](/docs/en/api/rate-limits) and [Priority Tier](/docs/en/api/service-tiers#get-started-with-priority-tier) optimization:\*\* Optimize features like [prompt caching](/docs/en/build-with-claude/prompt-caching) or specific prompts to make the most of one’s allocated capacity, or purchase dedicated capacity.
\* \*\*Advanced Analysis:\*\* Perform deeper data analysis than what's available in Console
\*\*Admin API key required\*\*
This API is part of the [Admin API](/docs/en/build-with-claude/administration-api). These endpoints require an Admin API key (starting with `sk-ant-admin...`) that differs from standard API keys. Only organization members with the admin role can provision Admin API keys through the [Claude Console](/settings/admin-keys).
## Partner solutions
Leading observability platforms offer ready-to-use integrations for monitoring your Claude API usage and cost, without writing custom code. These integrations provide dashboards, alerting, and analytics to help you manage your API usage effectively.

Cloud intelligence platform for tracking and forecasting costs

LLM Observability with automatic tracing and monitoring

Agentless integration for easy LLM observability with out-of-the-box dashboards and alerts

Advanced querying and visualization through OpenTelemetry

FinOps platform for LLM cost & usage observability
## Quick start
Get your organization's daily usage for the last 7 days:
```bash
curl "https://api.anthropic.com/v1/organizations/usage\_report/messages?\
starting\_at=2025-01-08T00:00:00Z&\
ending\_at=2025-01-15T00:00:00Z&\
bucket\_width=1d" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
\*\*Set a User-Agent header for integrations\*\*
If you're building an integration, set your User-Agent header to help us understand usage patterns:
```text
User-Agent: YourApp/1.0.0 (https://yourapp.com)
```
## Usage API
Track token consumption across your organization with detailed breakdowns by model, workspace, and service tier with the `/v1/organizations/usage\_report/messages` endpoint.
### Key concepts
- \*\*Time buckets\*\*: Aggregate usage data in fixed intervals (`1m`, `1h`, or `1d`)
- \*\*Token tracking\*\*: Measure uncached input, cached input, cache creation, and output tokens
- \*\*Filtering & grouping\*\*: Filter by API key, workspace, model, service tier, context window, [data residency](/docs/en/build-with-claude/data-residency), or speed (beta), and group results by these dimensions
- \*\*Server tool usage\*\*: Track usage of server-side tools like web search
For complete parameter details and response schemas, see the [Usage API reference](/docs/en/api/admin-api/usage-cost/get-messages-usage-report).
### Basic examples
#### Daily usage by model
```bash
curl "https://api.anthropic.com/v1/organizations/usage\_report/messages?\
starting\_at=2025-01-01T00:00:00Z&\
ending\_at=2025-01-08T00:00:00Z&\
group\_by[]=model&\
bucket\_width=1d" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
#### Hourly usage with filtering
```bash
curl "https://api.anthropic.com/v1/organizations/usage\_report/messages?\
starting\_at=2025-01-15T00:00:00Z&\
ending\_at=2025-01-15T23:59:59Z&\
models[]=claude-opus-4-6&\
service\_tiers[]=batch&\
context\_window[]=0-200k&\
bucket\_width=1h" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
#### Filter usage by API keys and workspaces
```bash
curl "https://api.anthropic.com/v1/organizations/usage\_report/messages?\
starting\_at=2025-01-01T00:00:00Z&\
ending\_at=2025-01-08T00:00:00Z&\
api\_key\_ids[]=apikey\_01Rj2N8SVvo6BePZj99NhmiT&\
api\_key\_ids[]=apikey\_01ABC123DEF456GHI789JKL&\
workspace\_ids[]=wrkspc\_01JwQvzr7rXLA5AGx3HKfFUJ&\
workspace\_ids[]=wrkspc\_01XYZ789ABC123DEF456MNO&\
bucket\_width=1d" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
To retrieve your organization's API key IDs, use the [List API Keys](/docs/en/api/admin-api/apikeys/list-api-keys) endpoint.
To retrieve your organization's workspace IDs, use the [List Workspaces](/docs/en/api/admin-api/workspaces/list-workspaces) endpoint, or find your organization's workspace IDs in the Anthropic Console.
#### Data residency
Track your [data residency controls](/docs/en/build-with-claude/data-residency) by grouping and filtering usage with the `inference\_geo` dimension. This is useful for verifying geographic routing across your organization.
```bash
curl "https://api.anthropic.com/v1/organizations/usage\_report/messages?\
starting\_at=2026-02-01T00:00:00Z&\
ending\_at=2026-02-08T00:00:00Z&\
group\_by[]=inference\_geo&\
group\_by[]=model&\
bucket\_width=1d" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
You can also filter to a specific geo. Valid values are `global`, `us`, and `not\_available`:
```bash
curl "https://api.anthropic.com/v1/organizations/usage\_report/messages?\
starting\_at=2026-02-01T00:00:00Z&\
ending\_at=2026-02-08T00:00:00Z&\
inference\_geos[]=us&\
group\_by[]=model&\
bucket\_width=1d" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
Models released before February 2026 (prior to Claude Opus 4.6) don't support the `inference\_geo` request parameter, so their usage reports return `"not\_available"` for this dimension. You can use `not\_available` as a filter value in `inference\_geos[]` to target those models.
#### Fast mode (beta: research preview)
Track [fast mode](/docs/en/build-with-claude/fast-mode) usage by grouping and filtering with the `speed` dimension. This is useful for monitoring standard vs. fast mode usage.
```bash
curl "https://api.anthropic.com/v1/organizations/usage\_report/messages?\
starting\_at=2026-02-01T00:00:00Z&\
ending\_at=2026-02-08T00:00:00Z&\
group\_by[]=speed&\
group\_by[]=model&\
bucket\_width=1d" \
--header "anthropic-version: 2023-06-01" \
--header "anthropic-beta: fast-mode-2026-02-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
You can also filter to a specific speed. Valid values are `standard` and `fast`:
```bash
curl "https://api.anthropic.com/v1/organizations/usage\_report/messages?\
starting\_at=2026-02-01T00:00:00Z&\
ending\_at=2026-02-08T00:00:00Z&\
speeds[]=fast&\
group\_by[]=model&\
bucket\_width=1d" \
--header "anthropic-version: 2023-06-01" \
--header "anthropic-beta: fast-mode-2026-02-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
Both the `speeds[]` filter and the `speed` group\_by value require the `fast-mode-2026-02-01` beta header.
### Time granularity limits
| Granularity | Default Limit | Maximum Limit | Use Case |
|-------------|---------------|---------------|----------|
| `1m` | 60 buckets | 1440 buckets | Real-time monitoring |
| `1h` | 24 buckets | 168 buckets | Daily patterns |
| `1d` | 7 buckets | 31 buckets | Weekly/monthly reports |
## Cost API
Retrieve service-level cost breakdowns in USD with the `/v1/organizations/cost\_report` endpoint.
### Key concepts
- \*\*Currency\*\*: All costs in USD, reported as decimal strings in lowest units (cents)
- \*\*Cost types\*\*: Track token usage, web search, and code execution costs
- \*\*Grouping\*\*: Group costs by workspace or description for detailed breakdowns. When grouping by `description`, responses include parsed fields like `model` and `inference\_geo`
- \*\*Time buckets\*\*: Daily granularity only (`1d`)
For complete parameter details and response schemas, see the [Cost API reference](/docs/en/api/admin-api/usage-cost/get-cost-report).
Priority Tier costs use a different billing model and are not included in the cost endpoint. Track Priority Tier usage through the usage endpoint instead.
### Basic example
```bash
curl "https://api.anthropic.com/v1/organizations/cost\_report?\
starting\_at=2025-01-01T00:00:00Z&\
ending\_at=2025-01-31T00:00:00Z&\
group\_by[]=workspace\_id&\
group\_by[]=description" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
## Pagination
Both endpoints support pagination for large datasets:
1. Make your initial request
2. If `has\_more` is `true`, use the `next\_page` value in your next request
3. Continue until `has\_more` is `false`
```bash
# First request
curl "https://api.anthropic.com/v1/organizations/usage\_report/messages?\
starting\_at=2025-01-01T00:00:00Z&\
ending\_at=2025-01-31T00:00:00Z&\
limit=7" \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
# Response includes: "has\_more": true, "next\_page": "page\_xyz..."
# Next request with pagination
curl "https://api.anthropic.com/v1/organizations/usage\_report/messages?\
starting\_at=2025-01-01T00:00:00Z&\
ending\_at=2025-01-31T00:00:00Z&\
limit=7&\
page=page\_xyz..." \
--header "anthropic-version: 2023-06-01" \
--header "x-api-key: $ADMIN\_API\_KEY"
```
## Common use cases
Explore detailed implementations in [Claude Cookbook](https://platform.claude.com/cookbooks):
- \*\*Daily usage reports\*\*: Track token consumption trends
- \*\*Cost attribution\*\*: Allocate expenses by workspace for chargebacks
- \*\*Cache efficiency\*\*: Measure and optimize prompt caching
- \*\*Budget monitoring\*\*: Set up alerts for spending thresholds
- \*\*CSV export\*\*: Generate reports for finance teams
## Frequently asked questions
### How fresh is the data?
Usage and cost data typically appears within 5 minutes of API request completion, though delays may occasionally be longer.
### What's the recommended polling frequency?
The API supports polling once per minute for sustained use. For short bursts (e.g., downloading paginated data), more frequent polling is acceptable. Cache results for dashboards that need frequent updates.
### How do I track code execution usage?
Code execution costs appear in the cost endpoint grouped under `Code Execution Usage` in the description field. Code execution is not included in the usage endpoint.
### How do I track Priority Tier usage?
Filter or group by `service\_tier` in the usage endpoint and look for the `priority` value. Priority Tier costs are not available in the cost endpoint.
### What happens with Workbench usage?
API usage from the Workbench is not associated with an API key, so `api\_key\_id` will be `null` even when grouping by that dimension.
### How is the default workspace represented?
Usage and costs attributed to the default workspace have a `null` value for `workspace\_id`.
### How do I get per-user cost breakdowns for Claude Code?
Use the [Claude Code Analytics API](/docs/en/build-with-claude/claude-code-analytics-api), which provides per-user estimated costs and productivity metrics without the performance limitations of breaking down costs by many API keys. For general API usage with many keys, use the [Usage API](#usage-api) to track token consumption as a cost proxy.
## See also
The Usage and Cost APIs can be used to help you deliver a better experience for your users, help you manage costs, and preserve your rate limit. Learn more about some of these other features:
- [Admin API overview](/docs/en/build-with-claude/administration-api)
- [Admin API reference](/docs/en/api/admin)
- [Pricing](/docs/en/about-claude/pricing)
- [Prompt caching](/docs/en/build-with-claude/prompt-caching) - Optimize costs with caching
- [Batch processing](/docs/en/build-with-claude/batch-processing) - 50% discount on batch requests
- [Rate limits](/docs/en/api/rate-limits) - Understand usage tiers
- [Data residency](/docs/en/build-with-claude/data-residency) - Control inference geography