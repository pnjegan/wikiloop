---
explored: false
confidence: high
wiki_role: article
---

# Citations

Citations is a Claude API feature that enables automatic generation of detailed source references when Claude answers questions about documents, helping track and verify information sources in responses.

## Overview

Citations provides structured, reliable source attribution for document-based queries. When enabled, Claude automatically identifies and references specific locations in source documents that support its claims, offering superior reliability compared to prompt-based citation approaches.

## Key Benefits

### Cost Efficiency
- `cited_text` fields do not count toward output tokens, reducing costs compared to prompt-based approaches that output direct quotes
- When passed back in subsequent conversation turns, `cited_text` is also not counted toward input tokens

### Reliability
- Citations are parsed into structured response formats with guaranteed valid pointers to provided documents
- Eliminates unreliable or hallucinated citations common in prompt-based approaches

### Quality
- Evaluations show significantly higher likelihood of citing the most relevant quotes compared to purely prompt-based approaches
- Automatic chunking ensures appropriate citation granularity

## Document Types

### Plain Text Documents
- **Chunking**: Automatic sentence-level chunking
- **Citation Format**: Character indices (0-indexed)
- **Best For**: Simple text documents, prose content

### PDF Documents
- **Chunking**: Text extraction followed by sentence-level chunking
- **Citation Format**: Page numbers (1-indexed)
- **Best For**: PDF files with extractable text content
- **Limitation**: Image citations not supported; scanned PDFs without extractable text are not citable

### Custom Content Documents
- **Chunking**: No additional chunking; uses provided content blocks as-is
- **Citation Format**: Block indices (0-indexed)
- **Best For**: Lists, transcripts, special formatting, granular citation control

## How Citations Work

### Implementation Steps
1. Include documents in supported formats (PDF, plain text, or custom content)
2. Set `citations.enabled=true` on each document (must be enabled on all or none)
3. Document contents are chunked to define citation granularity
4. Responses include multiple text blocks with claims and supporting citations

### Citation Structure
Citations reference specific locations using format appropriate to document type:
- **PDFs**: Page number ranges (1-indexed)
- **Plain text**: Character index ranges (0-indexed)
- **Custom content**: Content block index ranges (0-indexed)

### Response Format
Responses contain multiple text blocks where each block may include:
- Text claim made by Claude
- List of citations supporting the claim
- Structured citation objects with document references

## Citable vs Non-Citable Content

### Citable
- Text found within a document's `source` content
- Actual document body text that can be referenced

### Non-Citable
- `title` field: Passed to model but not used for citations
- `context` field: Provides document metadata as text or stringified JSON

## Feature Compatibility

### Compatible Features
- **Prompt Caching**: Can cache source documents for performance optimization
- **Token Counting**: Works with token counting API
- **Batch Processing**: Supports batch request processing
- **Zero Data Retention**: Eligible for ZDR arrangements

### Incompatible Features
- **Structured Outputs**: Cannot be used together due to citation block interleaving requirements
- Returns 400 error if both citations and `output_config.format` are specified

## Model Support

- **Supported**: All active Claude models
- **Exception**: Haiku 3 does not support citations

## Token Costs

### Input Tokens
- Slight increase due to system prompt additions and document chunking
- Document content can be cached for subsequent requests

### Output Tokens
- Highly efficient: `cited_text` does not count toward output tokens
- Model outputs citations in standardized format that gets parsed into structured response

## Streaming Support

For streaming responses, citations are delivered via `citations_delta` events that add individual citations to the current text content block's citations list.

## File Format Limitations

- **.csv, .xlsx, .docx, .md, .txt files**: Not supported as document blocks
- **Workaround**: Convert to plain text and include directly in message content
- **Alternative**: Upload via Files API and reference by `file_id`