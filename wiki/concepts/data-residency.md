---
explored: false
confidence: high
wiki_role: article
---

# Data Residency

Data residency controls let you manage where your Claude API data is processed and stored through geographic controls. This is a key feature for organizations with compliance requirements around data sovereignty and geographic restrictions.

## Overview

Data residency is governed by two independent settings:
- **Inference geo**: Controls where model inference runs on a per-request basis
- **Workspace geo**: Controls where data is stored at rest and where endpoint processing happens

## Inference Geo

The `inference_geo` parameter controls where model inference runs for specific API requests. It can be added to any `POST /v1/messages` call.

### Available Values
- `"global"` (default): Inference may run in any available geography for optimal performance
- `"us"`: Inference runs only in US-based infrastructure

### API Usage Example

```bash
curl https://api.anthropic.com/v1/messages \
--header "x-api-key: $ANTHROPIC_API_KEY" \
--header "anthropic-version: 2023-06-01" \
--header "content-type: application/json" \
--data '{
  "model": "claude-opus-4-6",
  "max_tokens": 1024,
  "inference_geo": "us",
  "messages": [{
    "role": "user",
    "content": "Summarize the key points of this document."
  }]
}'
```

### Response Validation

The API response includes an `inference_geo` field in the usage object to confirm where inference actually ran:

```json
{
  "usage": {
    "input_tokens": 25,
    "output_tokens": 150,
    "inference_geo": "us"
  }
}
```

## Model Compatibility

The `inference_geo` parameter is supported on:
- Claude Opus 4.6 and all subsequent models
- Claude API (1P) only - not available on AWS Bedrock, Google Vertex AI, or OpenAI SDK compatibility endpoint

Older models released before Opus 4.6 return a 400 error when this parameter is used.

## Workspace-Level Controls

Workspaces can enforce data residency policies through:
- **`allowed_inference_geos`**: Restricts which geos a workspace can use
- **`default_inference_geo`**: Sets fallback geo when parameter is omitted

These settings are configured via the Console or Administration API under the `data_residency` field.

## Workspace Geo

Workspace geo is set during workspace creation and cannot be changed afterward. Currently, only `"us"` is available as a workspace geo option.

## Pricing

Data residency pricing varies by model generation:

### Claude Opus 4.6 and Newer
- US-only inference (`inference_geo: "us"`): 1.1x standard rate across all pricing categories
- Global routing: Standard pricing

### Legacy Models
- Pricing unchanged regardless of `inference_geo` settings

For Priority Tier customers, the 1.1x multiplier also affects token burndown rates - each token with `inference_geo: "us"` consumes 1.1 tokens from committed TPM.

## Batch API Support

The `inference_geo` parameter is fully supported on the Batch API, with each request in a batch able to specify its own geo preference.

## Migration from Legacy Opt-Outs

Organizations with previous global routing opt-outs were automatically migrated to:
- `allowed_inference_geos: ["us"]`
- `default_inference_geo: "us"`

No code changes are required - existing behavior is preserved.

## Current Limitations

- Rate limits are shared across all geos
- Only `"us"` and `"global"` inference geos available at launch
- Only `"us"` workspace geo currently available
- Workspace geo cannot be changed after creation

## Zero Data Retention Compatibility

Data residency is eligible for Zero Data Retention (ZDR). When your organization has a ZDR arrangement, data sent through this feature is not stored after the API response is returned.