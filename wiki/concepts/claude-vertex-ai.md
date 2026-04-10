---
explored: false
confidence: high
wiki_role: article
---

# Claude on Vertex AI

Claude models are available through Google Cloud's Vertex AI platform, providing an alternative deployment option to Anthropic's direct API.

## API Differences from Direct Claude API

While nearly identical to the Messages API, Vertex AI has two key differences:

1. **Model specification**: The `model` parameter is specified in the Google Cloud endpoint URL rather than the request body
2. **Version header**: `anthropic_version` is passed in the request body (set to `vertex-2023-10-16`) rather than as a header

## Model Availability

Model availability varies by region. Current models include:

- Claude Opus 4.6 (`claude-opus-4-6`)
- Claude Sonnet 4.6 (`claude-sonnet-4-6`) 
- Claude Sonnet 4.5 (`claude-sonnet-4-5@20250929`)
- Claude Haiku 4.5 (`claude-haiku-4-5@20251001`)
- Legacy models (Claude 3.x series)

## Context Windows

- **Claude Opus 4.6 & Sonnet 4.6**: 1M-token context window
- **Other models**: 200k-token context window
- **Payload limit**: 30 MB request size limit

## Global vs Regional Endpoints

Starting with Claude Sonnet 4.5, Vertex AI offers two endpoint types:

### Global Endpoints (Recommended)
- Dynamic routing for maximum availability
- No pricing premium
- Best for applications with flexible data residency requirements
- Only supports pay-as-you-go traffic

### Regional Endpoints
- Traffic routed through specific geographic regions
- Required for data residency and compliance requirements
- Support both pay-as-you-go and provisioned throughput
- 10% pricing premium for dedicated regional capacity

## Implementation

Claude on Vertex AI is supported by Anthropic's official client SDKs across multiple languages:

- Python: `pip install google-cloud-aiplatform "anthropic[vertex]"`
- TypeScript: `npm install @anthropic-ai/vertex-sdk`
- C#: `dotnet add package Anthropic.Vertex`
- Go: `github.com/anthropics/anthropic-sdk-go`
- Java: `com.anthropic:anthropic-java-vertex`
- PHP: `composer require anthropic-ai/sdk google/auth`
- Ruby: `gem "anthropic"` and `gem "googleauth"`

## Activity Logging

Vertex AI provides request-response logging services for monitoring usage and investigating potential misuse. Anthropic recommends logging activity on at least a 30-day rolling basis.

## Authentication

Requires Google Cloud authentication, typically through:
- `gcloud auth application-default login` for development
- Default Google Cloud credentials in production environments