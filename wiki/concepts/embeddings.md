---
explored: false
confidence: high
wiki_role: article
---

# Embeddings

Text embeddings are numerical representations of text that enable measuring semantic similarity. They transform text into vectors that can be used for search, recommendations, anomaly detection, and other AI applications.

## Overview

Anthropic does not provide its own embedding models but partners with Voyage AI, which offers state-of-the-art embedding models including domain-specific variants for finance, legal, and code applications.

## Key Considerations for Embedding Providers

When selecting an embeddings provider, consider:

- **Dataset size & domain specificity**: Larger, domain-specific training data generally produces better in-domain embeddings
- **Inference performance**: Embedding lookup speed and latency, critical for production deployments
- **Customization**: Options for continued training on private data or domain specialization

## Voyage AI Models

### General Purpose Models

- **voyage-3-large**: Best general-purpose and multilingual retrieval quality (32K context, 1024-2048 dimensions)
- **voyage-3.5**: Optimized for general-purpose retrieval (32K context, 1024-2048 dimensions)
- **voyage-3.5-lite**: Optimized for latency and cost (32K context, 1024-2048 dimensions)

### Domain-Specific Models

- **voyage-code-3**: Optimized for code retrieval (32K context, 1024-2048 dimensions)
- **voyage-finance-2**: Finance-specific embeddings (32K context, 1024 dimensions)
- **voyage-law-2**: Legal and long-context retrieval (16K context, 1024 dimensions)

### Multimodal Models

- **voyage-multimodal-3**: Handles interleaved text and images (32K context, 1024 dimensions)

## Implementation

### Python Integration

```python
import voyageai

vo = voyageai.Client()

# Embed documents
documents = ["Sample text 1", "Sample text 2"]
result = vo.embed(documents, model="voyage-3.5", input_type="document")

# Query embedding
query = "Sample query"
query_embd = vo.embed([query], model="voyage-3.5", input_type="query").embeddings[0]
```

### HTTP API

```bash
curl https://api.voyageai.com/v1/embeddings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $VOYAGE_API_KEY" \
  -d '{
    "input": ["Sample text 1", "Sample text 2"],
    "model": "voyage-3.5"
  }'
```

## Key Features

### Input Types

Specify `input_type` for better retrieval quality:
- `"document"`: For texts being indexed/searched
- `"query"`: For search queries

This prepends specialized prompts to optimize embeddings for retrieval tasks.

### Similarity Metrics

Voyage embeddings are normalized to length 1, enabling:
- **Dot-product similarity**: Fastest computation
- **Cosine similarity**: Equivalent to dot-product for normalized vectors
- **Euclidean distance**: Produces identical rankings to cosine similarity

### Quantization Options

- **float**: 32-bit floating-point (default, highest precision)
- **int8/uint8**: 8-bit integers (4x storage reduction)
- **binary/ubinary**: 1-bit values (32x storage reduction)

### Matryoshka Embeddings

Some models support multiple output dimensions through truncation:

```python
# Truncate 1024-dimensional vectors to 256 dimensions
resized_embd = normalize(np.array(embd)[:, :short_dim])
```

## Use Cases

- **Semantic search**: Finding relevant documents based on meaning
- **Recommendation systems**: Suggesting similar content
- **Clustering**: Grouping similar texts
- **Anomaly detection**: Identifying outliers
- **RAG systems**: Retrieval-augmented generation workflows

## Integration Options

- **Direct API**: HTTP requests to Voyage endpoints
- **Python SDK**: Official voyageai package
- **AWS Marketplace**: Available through AWS infrastructure

Embeddings serve as the foundation for many AI applications requiring semantic understanding and similarity matching.