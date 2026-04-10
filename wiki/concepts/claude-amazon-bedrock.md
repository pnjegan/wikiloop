---
explored: false
confidence: high
wiki_role: article
---

# Claude on Amazon Bedrock

Claude models are available through Amazon Bedrock, AWS's fully managed foundation model service. This integration provides enterprise-grade access to Claude with AWS security, compliance, and billing infrastructure.

## Key Features

### Model Availability
Multiple Claude models are available through Bedrock with regional variations:
- **Claude Opus 4.6**: Available globally across all regions
- **Claude Sonnet 4.6**: Available in most regions except APAC
- **Claude Sonnet 4.5**: Latest model with global and regional endpoints
- **Claude Haiku models**: Various versions with region-specific availability

### Authentication Methods
- **AWS Credentials**: Standard IAM-based authentication
- **Bearer Tokens**: Corporate-friendly authentication without AWS credential management
- **Temporary Credentials**: Support for AWS STS and session tokens

## Global vs Regional Endpoints

Starting with Claude Sonnet 4.5, Bedrock offers two endpoint types:

### Global Endpoints
- **Dynamic routing** for maximum availability
- **No pricing premium**
- Best for applications where data residency is flexible
- Model IDs prefixed with `global.`

### Regional Endpoints (CRIS)
- **Guaranteed data routing** through specific geographic regions
- Required for **data residency and compliance** requirements
- **10% pricing premium** for dedicated regional capacity
- Available for US, EU, Japan, and Australia
- Model IDs without `global.` prefix or with regional prefixes like `us.`

## Technical Implementation

### SDK Support
Anthropic provides dedicated Bedrock SDKs for multiple languages:
- Python: `anthropic[bedrock]`
- TypeScript: `@anthropic-ai/bedrock-sdk`
- C#: `Anthropic.Bedrock`
- Go: `github.com/anthropics/anthropic-sdk-go/bedrock`
- Java: `com.anthropic:anthropic-java-bedrock`
- PHP, Ruby: Bedrock-compatible versions

### Context Windows
- **Claude Opus 4.6 and Sonnet 4.6**: 1M-token context window
- **Other models**: 200k-token context window
- **Request size limit**: 20 MB payload limit

### Special Features
- **PDF Support**: Available through both Converse API and InvokeModel API
- **Activity Logging**: Built-in invocation logging for audit and compliance
- **Bearer Token Authentication**: Available in C#, Go, and Java SDKs

## Enterprise Considerations

### Security and Compliance
- Integration with AWS IAM and security frameworks
- Data residency control through regional endpoints
- Audit logging capabilities
- No data access for AWS or Anthropic

### Cost Management
- Regional endpoint pricing premium (10% for newer models)
- Token-based billing through AWS
- Cost optimization through global endpoint selection

### Model Access
Models must be explicitly requested through the AWS Console > Bedrock > Model Access before use. Availability varies by AWS region.

## Use Cases

### When to Use Bedrock
- **Enterprise environments** requiring AWS integration
- **Compliance-sensitive applications** needing data residency controls
- **Multi-cloud strategies** where AWS is the primary cloud provider
- **Applications requiring bearer token authentication**

### Global vs Regional Choice
- **Choose Global** for maximum availability and cost efficiency
- **Choose Regional** for compliance, data residency, or regulatory requirements

The Bedrock integration represents a key enterprise deployment pattern for Claude, providing the security, compliance, and operational integration that large organizations require while maintaining access to Claude's full capabilities.