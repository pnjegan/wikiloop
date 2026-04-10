---
source: https://platform.claude.com/docs/en/build-with-claude/data-residency.md
ingested_at: 2026-04-05T11:01:04.004597+00:00
file_type: url
word_count: 1030
compiled: true
compiled_at: 2026-04-08T04:03:05.202183+00:00
---

# [no-title]

# Data residency
Manage where model inference runs and where data is stored with geographic controls.
---
This feature is eligible for [Zero Data Retention (ZDR)](/docs/en/build-with-claude/api-and-data-retention). When your organization has a ZDR arrangement, data sent through this feature is not stored after the API response is returned.
Data residency controls let you manage where your data is processed and stored. Two independent settings govern this:
- \*\*Inference geo:\*\* Controls where model inference runs, on a per-request basis. Set via the `inference\_geo` API parameter or as a workspace default.
- \*\*Workspace geo:\*\* Controls where data is stored at rest and where endpoint processing (image transcoding, code execution, etc.) happens. Configured at the workspace level in the [Console](https://platform.claude.com).
## Inference geo
The `inference\_geo` parameter controls where model inference runs for a specific API request. Add it to any `POST /v1/messages` call.
| Value | Description |
|:------|:------------|
| `"global"` | Default. Inference may run in any available geography for optimal performance and availability. |
| `"us"` | Inference runs only in US-based infrastructure. |
### API usage
```bash Shell
curl https://api.anthropic.com/v1/messages \
--header "x-api-key: $ANTHROPIC\_API\_KEY" \
--header "anthropic-version: 2023-06-01" \
--header "content-type: application/json" \
--data '{
"model": "claude-opus-4-6",
"max\_tokens": 1024,
"inference\_geo": "us",
"messages": [{
"role": "user",
"content": "Summarize the key points of this document."
}]
}'
```
```python Python hidelines={1..2}
import anthropic
client = anthropic.Anthropic()
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
inference\_geo="us",
messages=[
{"role": "user", "content": "Summarize the key points of this document."}
],
)
print(response.content[0].text)
# Check where inference actually ran
print(f"Inference geo: {response.usage.inference\_geo}")
```
```typescript TypeScript hidelines={1..2}
import Anthropic from "@anthropic-ai/sdk";
const client = new Anthropic();
const response = await client.messages.create({
model: "claude-opus-4-6",
max\_tokens: 1024,
inference\_geo: "us",
messages: [
{
role: "user",
content: "Summarize the key points of this document."
}
]
});
const textBlock = response.content.find(
(block): block is Anthropic.TextBlock => block.type === "text"
);
console.log(textBlock?.text);
// Check where inference actually ran
console.log(`Inference geo: ${response.usage.inference\_geo}`);
```
### Response
The response `usage` object includes an `inference\_geo` field indicating where inference ran:
```json
{
"usage": {
"input\_tokens": 25,
"output\_tokens": 150,
"inference\_geo": "us"
}
}
```
### Model availability
The `inference\_geo` parameter is supported on Claude Opus 4.6 and all subsequent models. Older models released before Opus 4.6 do not support the parameter. Requests with `inference\_geo` on legacy models return a 400 error.
The `inference\_geo` parameter is only available on the Claude API (1P). On third-party platforms (AWS Bedrock, Google Vertex AI), the inference region is determined by the endpoint URL or inference profile, so `inference\_geo` is not applicable. The `inference\_geo` parameter is also not available via the [OpenAI SDK compatibility endpoint](/docs/en/api/openai-sdk).
### Workspace-level restrictions
Workspace settings also support restricting which inference geos are available:
- \*\*`allowed\_inference\_geos`:\*\* Restricts which geos a workspace can use. If a request specifies an `inference\_geo` not in this list, the API returns an error.
- \*\*`default\_inference\_geo`:\*\* Sets the fallback geo when `inference\_geo` is omitted from a request. Individual requests can override this by setting `inference\_geo` explicitly.
These settings can be configured through the Console or the [Admin API](/docs/en/build-with-claude/administration-api) under the `data\_residency` field.
## Workspace geo
Workspace geo is set when you create a workspace and can't be changed afterwards. Currently, `"us"` is the only available workspace geo.
To set workspace geo, create a new workspace in the [Console](https://platform.claude.com):
1. Go to \*\*Settings\*\* > \*\*Workspaces\*\*.
2. Create a new workspace.
3. Select the workspace geo.
## Pricing
Data residency pricing varies by model generation:
- \*\*Claude Opus 4.6 and newer:\*\* US-only inference (`inference\_geo: "us"`) is priced at 1.1x the standard rate across all token pricing categories (input tokens, output tokens, cache writes, and cache reads).
- \*\*Global routing\*\* (`inference\_geo: "global"` or omitted): Standard pricing applies.
- \*\*Older models:\*\* Existing pricing is unchanged regardless of `inference\_geo` settings.
This pricing applies to the Claude API (1P) only. Third-party platforms (AWS Bedrock, Google Vertex AI) have their own regional pricing. See the [pricing page](/docs/en/about-claude/pricing#data-residency-pricing) for details.
If you use [Priority Tier](/docs/en/api/service-tiers), the 1.1x multiplier for US-only inference also affects how tokens are counted against your Priority Tier capacity. Each token consumed with `inference\_geo: "us"` draws down 1.1 tokens from your committed TPM, consistent with how other pricing multipliers (such as prompt caching) affect burndown rates.
## Batch API support
The `inference\_geo` parameter is supported on the [Batch API](/docs/en/build-with-claude/batch-processing). Each request in a batch can specify its own `inference\_geo` value.
## Migration from legacy opt-outs
If your organization previously opted out of global routing to keep inference in the US, your workspace has been automatically configured with `allowed\_inference\_geos: ["us"]` and `default\_inference\_geo: "us"`. No code changes are required. Your existing data residency requirements continue to be enforced through the new geo controls.
### What changed
The legacy opt-out was an organization-level setting that restricted all requests to US-based infrastructure. The new data residency controls replace this with two mechanisms:
- \*\*Per-request control:\*\* The `inference\_geo` parameter lets you specify `"us"` or `"global"` on each API call, giving you request-level flexibility.
- \*\*Workspace controls:\*\* The `default\_inference\_geo` and `allowed\_inference\_geos` settings in the Console let you enforce geo policies across all keys in a workspace.
### What happened to your workspace
Your workspace was migrated automatically:
| Legacy setting | New equivalent |
|:---------------|:---------------|
| Global routing opt-out (US only) | `allowed\_inference\_geos: ["us"]`, `default\_inference\_geo: "us"` |
All API requests using keys from your workspace continue to run on US-based infrastructure. No action is needed to maintain your current behavior.
### If you want to use global routing
If your data residency requirements have changed and you want to take advantage of global routing for better performance and availability, update your workspace's inference geo settings to include `"global"` in the allowed geos and set `default\_inference\_geo` to `"global"`. See [Workspace-level restrictions](#workspace-level-restrictions) for details.
### Pricing impact
Legacy models are unaffected by this migration. For current pricing on newer models, see [Pricing](#pricing).
## Current limitations
- \*\*Shared rate limits:\*\* Rate limits are shared across all geos.
- \*\*Inference geo:\*\* Only `"us"` and `"global"` are available at launch. Additional regions will be added over time.
- \*\*Workspace geo:\*\* Only `"us"` is currently available. Workspace geo can't be changed after workspace creation.
## Next steps

View data residency pricing details.

Learn about workspace configuration.

Track usage and costs by data residency.