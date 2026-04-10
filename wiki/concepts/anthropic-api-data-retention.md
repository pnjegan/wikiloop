---
explored: false
confidence: high
wiki_role: article
---

# Anthropic API Data Retention

Anthropic provides two primary data handling arrangements for the Claude API: Zero Data Retention (ZDR) and HIPAA readiness, each designed for different compliance and privacy requirements.

## Zero Data Retention (ZDR)

ZDR ensures customer data is not stored at rest after the API response is returned, except where required by law or to combat misuse.

### ZDR Scope
- **Covered**: Claude Messages API, Token Counting API, Claude Code with Commercial organization API keys
- **Not covered**: Console/Workbench usage, Claude consumer products (Free/Pro/Max), Claude Teams/Enterprise product interfaces, third-party integrations

### ZDR Limitations
- CORS not supported for ZDR organizations
- Data may still be retained for Usage Policy violations (up to 2 years)
- Requires backend proxy for browser-based applications

## HIPAA Readiness

Provides comprehensive privacy and security safeguards for organizations handling Protected Health Information (PHI), with signed Business Associate Agreement (BAA).

### HIPAA Setup Process
1. Contact Anthropic sales team to sign BAA
2. Receive dedicated organization with HIPAA controls
3. Use only eligible features per feature table
4. Follow PHI handling guidelines

### PHI Handling Restrictions
- PHI acceptable in: message content, attached files, file metadata
- PHI prohibited in: JSON schema definitions, enum values, const values, pattern regex
- API automatically blocks non-eligible features with 400 errors

## Feature Eligibility Matrix

### ZDR and HIPAA Eligible
- Messages API
- Token counting
- Web search tool
- Memory tool (client-side)
- Fast mode
- 1M token context window
- Adaptive thinking
- Extended thinking
- PDF support
- Bash tool
- Text editor tool
- Prompt caching (qualified)
- Structured outputs (qualified)

### ZDR Only
- Web fetch tool
- Context management/compaction
- Context editing
- Computer use tool

### Neither ZDR nor HIPAA
- Batch processing (29-day retention)
- Code execution (30-day retention)
- Files API (until explicit deletion)
- Agent skills
- MCP connector

## Anthropic's Data Retention Philosophy

### Core Principles
1. **Minimal retention**: Only what's technically necessary
2. **No training use**: Retained data never used for model training without permission
3. **Shortest TTL**: Data purged on shortest practical timeline
4. **Customer control**: Aim to give customers retention control

### Qualified ZDR Features
Some features marked "qualified" retain narrow technical metadata required for performance:
- **Structured outputs**: JSON schemas cached up to 24 hours
- **Tool search**: Only tool catalog metadata stored server-side
- **Prompt caching**: KV cache representations and hashes in memory during TTL

## Error Handling

HIPAA-enabled organizations receive automatic feature restriction enforcement:
```json
{
  "type": "error",
  "error": {
    "type": "invalid_request_error",
    "message": "The requested features are not available for HIPAA-regulated organizations without Zero Data Retention: code_execution."
  }
}
```

## Implementation Considerations

### Architecture Patterns
- **HIPAA**: Organization-level enforcement, separate orgs for mixed workloads
- **ZDR**: Per-organization enablement, requires explicit setup
- **Hybrid**: Use separate organizations for different compliance requirements

### Security Boundaries
- Data residency controls available with geographic routing
- Transport security via TLS
- Access controls through API key management
- Audit logging for compliance tracking

## Related Concepts

This data retention framework integrates with Anthropic's broader enterprise security model, supporting both regulated and general-purpose AI applications while maintaining clear compliance boundaries.