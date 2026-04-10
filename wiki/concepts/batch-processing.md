---
explored: false
confidence: high
wiki_role: article
---

# Batch Processing

Batch processing is a powerful approach for handling large volumes of requests efficiently by submitting multiple requests together for asynchronous processing, rather than processing them one at a time with immediate responses.

## When to Use Batch Processing

Batch processing is particularly useful when:
- You need to process large volumes of data
- Immediate responses are not required
- You want to optimize for cost efficiency (50% cost reduction)
- You're running large-scale evaluations or analyses
- You need to process thousands of test cases efficiently
- You're doing content moderation on large volumes of user-generated content
- You're generating insights or summaries for large datasets
- You're creating bulk content (product descriptions, article summaries)

## Message Batches API

Anthropic's Message Batches API is the first implementation of this pattern, offering:
- **Cost savings**: 50% discount on all usage compared to standard API prices
- **High throughput**: Most batches complete within 1 hour
- **Flexibility**: Support for all Messages API features including vision, tool use, system messages, multi-turn conversations, and beta features

### Key Limitations

- Maximum 100,000 Message requests or 256 MB per batch
- 24-hour processing window before expiration
- Results available for 29 days after creation
- Not eligible for Zero Data Retention (ZDR)
- Rate limits apply to both batch creation and request processing

## Technical Implementation

### Batch Structure

Each batch consists of:
- A list of requests with unique `custom_id` identifiers
- Standard Messages API parameters for each request
- Asynchronous processing with independent request handling

### Result Types

| Result Type | Description | Billing |
|-------------|-------------|----------|
| `succeeded` | Request processed successfully | Billed |
| `errored` | Request encountered validation or server error | Not billed |
| `canceled` | User canceled batch before processing | Not billed |
| `expired` | Batch expired before processing | Not billed |

### Processing Flow

1. Submit batch with multiple requests
2. System creates batch with `in_progress` status
3. Requests processed asynchronously and independently
4. Poll for completion using batch ID
5. Download results from `results_url` when status becomes `ended`
6. Stream results in memory-efficient chunks

## Optimization Strategies

### Prompt Caching Integration

Batch processing can be combined with prompt caching for additional cost savings:
- Cache hits provided on best-effort basis (30-98% hit rates typical)
- Include identical `cache_control` blocks across batch requests
- Maintain steady request streams to prevent cache expiration
- Structure requests to maximize shared cached content

### Extended Output (Beta)

The `output-300k-2026-03-24` beta header enables up to 300,000 tokens output for:
- Claude Opus 4.6 and Claude Sonnet 4.6
- Book-length drafts and technical documentation
- Exhaustive structured data extraction
- Large code-generation scaffolds
- Long reasoning chains

## Best Practices

### Batch Management
- Use meaningful `custom_id` values for request tracking
- Monitor processing status regularly
- Implement retry logic for failed requests
- Break large datasets into manageable batches
- Test request shapes with Messages API before batching

### Error Handling
- Results may not match input order - always use `custom_id` for matching
- Validate request parameters to avoid batch-wide validation errors
- Handle different result types appropriately
- Implement cancellation logic for long-running batches

### Security and Privacy
- Batches isolated within workspace boundaries
- Independent processing prevents data leakage between requests
- 29-day result retention period
- Console download permissions configurable per organization/workspace

## Pricing Model

All batch processing usage charged at 50% of standard API prices:

| Model | Batch Input | Batch Output |
|-------|-------------|---------------|
| Claude Opus 4.6 | $2.50/MTok | $12.50/MTok |
| Claude Sonnet 4.6 | $1.50/MTok | $7.50/MTok |
| Claude Haiku 4.5 | $0.50/MTok | $2.50/MTok |

## Technical Considerations

### Rate Limits
- HTTP request-based limits for batch creation
- Separate limits for requests awaiting processing
- Batch API usage doesn't affect Messages API rate limits
- Processing may slow during high demand periods

### Data Retention
- Request and response data stored up to 29 days
- Batches can be deleted using `DELETE /v1/messages/batches/{batch_id}`
- In-progress batches must be canceled before deletion
- Server-side storage required for asynchronous processing

### Workspace Integration
- Batches scoped to creation workspace
- API key workspace determines access permissions
- Results accessible through Console (if permitted)
- Spend limits may be slightly exceeded due to concurrent processing

## Use Cases

### Large-Scale Evaluation
- Process thousands of test cases efficiently
- A/B testing of prompt variations
- Model performance benchmarking
- Quality assurance workflows

### Content Operations
- Bulk content generation and summarization
- Large-scale content moderation
- Multi-language content translation
- SEO content optimization

### Data Analysis
- Batch document analysis and extraction
- Large dataset insight generation
- Structured data transformation
- Report generation workflows

Batch processing represents a fundamental shift from synchronous to asynchronous AI processing, enabling cost-effective scaling of AI workloads while maintaining flexibility and feature completeness.