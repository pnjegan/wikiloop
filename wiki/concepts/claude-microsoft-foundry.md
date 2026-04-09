---
explored: false
confidence: high
wiki_role: article
---

# Claude in Microsoft Foundry

Claude models are available through Microsoft Foundry, Azure's AI model deployment platform. This integration provides Azure-native endpoints, authentication, and billing for Claude models.

## Overview

Microsoft Foundry uses a two-level hierarchy for Claude deployments:
- **Resources** contain security and billing configuration
- **Deployments** are the model instances accessed via API

Claude runs on Anthropic's infrastructure while providing Azure-integrated billing through the Microsoft Marketplace.

## Supported Models

| Model | Default Deployment Name | Context Window |
|-------|-------------------------|----------------|
| Claude Opus 4.6 | `claude-opus-4-6` | 1M tokens |
| Claude Sonnet 4.6 | `claude-sonnet-4-6` | 1M tokens |
| Claude Opus 4.5 | `claude-opus-4-5` | 200k tokens |
| Claude Sonnet 4.5 | `claude-sonnet-4-5` | 200k tokens |
| Claude Haiku 4.5 | `claude-haiku-4-5` | 200k tokens |
| Claude Opus 4.1 | `claude-opus-4-1` | 200k tokens |

Deployment names can be customized in the Foundry portal for managing different configurations or rate limits.

## Provisioning

### Creating Foundry Resources
1. Navigate to the Foundry portal (`ai.azure.com`)
2. Create a new Foundry resource or select existing
3. Configure access management (API keys or Entra ID)
4. Optionally configure private network integration
5. Note the resource name for API endpoints

### Creating Model Deployments
1. In Foundry portal, navigate to **Models + endpoints**
2. Select **+ Deploy model** > **Deploy base model**
3. Search for and select a Claude model
4. Configure deployment settings:
   - **Deployment name**: Defaults to model ID, can be customized
   - **Deployment type**: Select Global Standard
5. Deploy and wait for provisioning

## Authentication

Foundry supports two authentication methods for Claude:

### API Key Authentication
- Obtain API key from Foundry portal under **Keys and Endpoint**
- Use `api-key` or `x-api-key` header in requests
- SDK environment variables: `ANTHROPIC_FOUNDRY_API_KEY`, `ANTHROPIC_FOUNDRY_RESOURCE`

### Microsoft Entra ID Authentication
- Enable Entra authentication for enhanced security
- Obtain access token from Entra ID
- Use `Authorization: Bearer {TOKEN}` header
- Integrates with Azure RBAC for centralized access management

## API Endpoints

Endpoints follow the format: `https://{resource}.services.ai.azure.com/anthropic/v1/*`

Example request:
```bash
curl https://{resource}.services.ai.azure.com/anthropic/v1/messages \
  -H "content-type: application/json" \
  -H "api-key: YOUR_AZURE_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -d '{
    "model": "claude-opus-4-6",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

## SDK Support

Foundry is supported by multiple Anthropic SDKs:
- **Supported**: C#, Java, PHP, Python, TypeScript
- **Not supported**: Go, Ruby (limited functionality)

Installation examples:
- Python: `pip install -U "anthropic"`
- TypeScript: `npm install @anthropic-ai/foundry-sdk`
- C#: `dotnet add package Anthropic.Foundry`

## Features

### Supported
- All standard Claude API features
- Large context windows (1M tokens for latest models)
- Token usage tracking in responses
- Correlation request IDs for debugging

### Not Supported
- Admin API (`/v1/organizations/*` endpoints)
- Models API (`/v1/models`)
- Message Batch API (`/v1/messages/batches`)
- Standard Anthropic rate limit headers

## Monitoring and Cost Management

Azure provides comprehensive monitoring through:
- **Azure Monitor**: API usage, latency, error rates
- **Azure Log Analytics**: Request/response log analysis
- **Cost Management**: Usage forecasting and monitoring

Billing occurs through Microsoft Marketplace using Anthropic's standard API pricing.

## Common Issues

### Authentication Errors
- `401 Unauthorized`: Verify API key or Entra ID token validity
- `403 Forbidden`: Check Azure RBAC permissions

### Rate Limiting
- `429 Too Many Requests`: Implement exponential backoff
- Use Azure monitoring tools instead of Anthropic rate limit headers

### Model Deployment
- `Model not found`: Verify deployment name and regional availability
- Use deployment name (not necessarily model ID) in API requests

## Data and Security

As a preview integration:
- Claude models run on Anthropic's infrastructure
- Commercial integration for Azure billing and access
- Subject to Anthropic's data use terms
- Zero data retention available
- Azure Virtual Network support for enhanced security