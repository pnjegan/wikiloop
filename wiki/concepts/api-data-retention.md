---
explored: false
confidence: high
wiki_role: article
---

# API Data Retention

Anthropic provides comprehensive data retention policies for the Claude API, offering zero data retention (ZDR) and HIPAA-ready options for organizations with specific compliance needs.

## Overview

Anthropic offers two primary data handling arrangements:

- **Zero Data Retention (ZDR)**: Customer data is not stored at rest after the API response is returned, except where needed to comply with law or combat misuse
- **HIPAA Readiness**: For organizations handling protected health information (PHI), with signed Business Associate Agreement (BAA)

## Anthropic's Data Retention Philosophy

### Core Principles

- Retained data is never used for model training without express permission
- Only technically necessary data for API functionality is retained
- Conversation content (prompts and outputs) is never retained unless explicitly noted
- Data is purged on the shortest practical TTL
- Customers receive control over retention duration where possible

### Feature-Specific Approach

APIs and features are categorized based on storage requirements:
- **ZDR-eligible**: Features that don't require storage of customer prompts or responses
- **Qualified ZDR**: Features that retain minimal technical metadata but not conversation content
- **Non-ZDR**: Features that fundamentally require data storage

## Zero Data Retention (ZDR)

### What ZDR Covers

- **Claude Messages API**: Standard API calls (`/v1/messages`)
- **Token Counting API**: Token counting before requests (`/v1/messages/count_tokens`)
- **Claude Code**: When used with Commercial organization API keys or Claude Enterprise

### What ZDR Does NOT Cover

- Console and Workbench usage
- Claude consumer products (Free, Pro, Max)
- Claude Teams and Enterprise interfaces (except Claude Code with ZDR enabled)
- Third-party integrations

### Technical Limitations

**CORS Restrictions**: Cross-Origin Resource Sharing is not supported for ZDR organizations. Browser-based applications must use backend proxy servers.

## HIPAA Readiness

### Setup Process

1. Contact Anthropic sales team to sign BAA covering API usage
2. Receive dedicated organization with HIPAA controls enabled
3. Use feature eligibility guidelines for supported features
4. Follow PHI handling guidelines for specific restrictions

### Scope and Coverage

**Covered**:
- Claude API (`api.anthropic.com`) for eligible features
- Message content, attached files, file metadata

**Not Covered**:
- Consumer products (Free, Pro, Max)
- Console and Workbench
- Third-party platforms (AWS Bedrock, Google Vertex AI)
- Claude Code
- Beta features (unless explicitly listed)

### PHI Handling Guidelines

**Protected Information Includes**:
- Message content (prompts and responses)
- Attached files (images, PDFs)
- File names and metadata

**Schema Restrictions**: PHI must not appear in JSON schema definitions, including:
- Schema property names
- Enum values
- Const values
- Pattern regular expressions

### Error Handling

HIPAA-enabled organizations receive `400` errors when using non-eligible features:

```json
{
  "type": "error",
  "error": {
    "type": "invalid_request_error",
    "message": "The requested features are not available for HIPAA-regulated organizations..."
  }
}
```

## Feature Eligibility Matrix

### ZDR and HIPAA Eligible

- Messages API
- Token counting
- Web search (with restrictions)
- Memory tool (client-side)
- Fast mode
- 1M token context window
- Adaptive thinking
- Citations
- Data residency
- Extended thinking
- PDF support
- Search results
- Bash tool
- Text editor tool
- Fine-grained tool streaming
- Prompt caching

### ZDR Eligible, HIPAA Restricted

- Web fetch
- Context management (compaction)
- Context editing
- Computer use
- Tool search (qualified)

### Neither ZDR nor HIPAA Eligible

- Batch processing (29-day retention)
- Code execution (30-day container retention)
- Programmatic tool calling
- Files API (retained until deletion)
- Agent skills
- MCP connector

## Data Retention Exceptions

### Legal and Policy Compliance

Even with ZDR or HIPAA arrangements, Anthropic may retain data:
- Where required by law
- To combat Usage Policy violations
- For malicious use prevention
- Up to 2 years for flagged sessions

## Implementation Considerations

### Organization-Level Enforcement

- ZDR and HIPAA controls apply at organization level
- Separate organizations needed for different compliance requirements
- Controls automatically block non-eligible features

### Claude Code Specifics

**ZDR Paths**:
- Pay-as-you-go API keys from Commercial organizations
- Claude Enterprise with ZDR enabled

**Limitations**:
- Metrics logging exempted from ZDR
- Productivity data may be retained
- Per-organization enablement required

## Migration and Setup

### ZDR Implementation

1. Contact Anthropic sales team
2. Configure Commercial organization
3. Enable ZDR per organization
4. Implement backend proxy for browser applications
5. Review feature eligibility for workflows

### HIPAA Implementation

1. Execute BAA with Anthropic
2. Receive HIPAA-enabled organization
3. Configure PHI handling procedures
4. Implement schema design restrictions
5. Test error handling for blocked features

## Best Practices

### Architecture Design

- Design for feature eligibility constraints
- Implement proper error handling for blocked features
- Use separate organizations for different compliance needs
- Plan for CORS limitations in ZDR setups

### PHI Protection

- Keep PHI out of schema definitions
- Use message content for patient-specific data
- Implement proper audit trails
- Monitor for compliance violations

### Cost Optimization

- Leverage prompt caching within retention constraints
- Use qualified features appropriately
- Balance compliance needs with functionality

## Related Concepts

- [[prompt-caching]] for performance within retention constraints
- [[structured-outputs]] with schema restrictions
- [[context-management]] for ZDR-eligible compaction
- [[enterprise-security-policies]] for organizational controls
- [[authentication]] for API access patterns