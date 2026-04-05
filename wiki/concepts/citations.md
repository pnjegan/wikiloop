# Citations

Claude's citations feature provides detailed source tracking when answering questions about documents, helping verify information sources in responses. Citations are supported by all active models except Haiku 3.

## Overview

Citations offer significant advantages over prompt-based approaches:
- **Cost savings**: `cited_text` doesn't count toward output tokens
- **Better reliability**: Citations are parsed into structured formats with guaranteed valid document pointers
- **Improved quality**: Evaluations show the feature is significantly more likely to cite the most relevant quotes compared to prompt-based approaches

## How Citations Work

### Document Integration

1. **Include documents** in supported formats: PDFs, plain text, or custom content
2. **Enable citations** by setting `citations.enabled=true` on documents (must be enabled on all or none)
3. **Text-only support**: Only text citations are currently supported; image citations are not yet available

### Document Chunking

Content is chunked to define citation granularity:
- **PDFs**: Text extracted and chunked into sentences
- **Plain text**: Content chunked into sentences
- **Custom content**: Uses provided content blocks as-is without further chunking

### Citation Formats

Citations reference specific document locations:
- **PDFs**: Page number ranges (1-indexed)
- **Plain text**: Character index ranges (0-indexed)
- **Custom content**: Content block index ranges (0-indexed)
- **Document indices**: 0-indexed according to all documents in request

## Document Types

### Plain Text Documents

Automatically chunked into sentences. Can be provided inline or by `file_id`:

```python
{
  "type": "document",
  "source": {
    "type": "text",
    "media_type": "text/plain",
    "data": "Plain text content..."
  },
  "citations": {"enabled": True}
}
```

Citations use character locations:

```python
{
  "type": "char_location",
  "cited_text": "The exact text being cited",
  "document_index": 0,
  "start_char_index": 0,
  "end_char_index": 50
}
```

### PDF Documents

Text is extracted and chunked into sentences. Scanned PDFs without extractable text cannot be cited:

```python
{
  "type": "document",
  "source": {
    "type": "base64",
    "media_type": "application/pdf",
    "data": base64_encoded_pdf_data
  },
  "citations": {"enabled": True}
}
```

Citations use page locations:

```python
{
  "type": "page_location",
  "cited_text": "The exact text being cited",
  "document_index": 0,
  "start_page_number": 1,
  "end_page_number": 2
}
```

### Custom Content Documents

Provide control over citation granularity with no additional chunking:

```python
{
  "type": "document",
  "source": {
    "type": "content",
    "content": [
      {"type": "text", "text": "First chunk"},
      {"type": "text", "text": "Second chunk"}
    ]
  },
  "citations": {"enabled": True}
}
```

Citations use content block locations:

```python
{
  "type": "content_block_location",
  "cited_text": "The exact text being cited",
  "document_index": 0,
  "start_block_index": 0,
  "end_block_index": 1
}
```

## Response Structure

Citation-enabled responses contain multiple text blocks with embedded citations:

```python
{
  "content": [
    {"type": "text", "text": "According to the document, "},
    {
      "type": "text",
      "text": "the grass is green",
      "citations": [
        {
          "type": "char_location",
          "cited_text": "The grass is green.",
          "document_index": 0,
          "start_char_index": 0,
          "end_char_index": 20
        }
      ]
    }
  ]
}
```

### Streaming Support

Streaming responses include `citations_delta` events that add citations to the current text block.

## Technical Considerations

### Token Costs
- Slight increase in input tokens due to system prompts and chunking
- Efficient output tokens: `cited_text` doesn't count toward output tokens
- `cited_text` also not counted when passed back in subsequent turns

### Feature Compatibility
- **Compatible with**: Prompt caching, token counting, batch processing
- **Incompatible with**: Structured Outputs (returns 400 error)
- **Prompt caching**: Apply `cache_control` to document content blocks for optimization

### Content Rules
- **Citable content**: Text within document `source` content
- **Non-citable content**: `title` and `context` fields (passed to model but not cited)
- **File format limitations**: .csv, .xlsx, .docx, .md, .txt files not supported as document blocks

## Use Cases

### RAG Optimization
- For sentence-level citations from RAG chunks: use plain text documents
- For custom chunking control: use custom content documents
- For document analysis: combine with prompt caching for cost efficiency

### Document Analysis
Ideal for applications requiring verified source tracking:
- Research assistance
- Legal document analysis
- Technical documentation queries
- Content verification workflows