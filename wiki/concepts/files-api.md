# Files API

The Files API is a beta feature in Claude that enables uploading and managing files for use across multiple API requests without re-uploading content each time. This is particularly valuable for working with datasets, documents, and images in conjunction with tools like code execution.

## Core Capabilities

The Files API provides a create-once, use-many-times workflow:

- **Upload files** to Anthropic's secure storage and receive a unique `file_id`
- **Download files** created by skills or the code execution tool
- **Reference files** in Messages requests using the `file_id` instead of re-uploading
- **Manage files** with list, retrieve, and delete operations

## Supported File Types

Different file types correspond to different content block types:

| File Type | MIME Type | Content Block Type | Use Case |
|-----------|-----------|-------------------|----------|
| PDF | `application/pdf` | `document` | Text analysis, document processing |
| Plain text | `text/plain` | `document` | Text analysis, processing |
| Images | `image/jpeg`, `image/png`, `image/gif`, `image/webp` | `image` | Image analysis, visual tasks |
| Datasets | Varies | `container_upload` | Data analysis, visualizations |

## Usage Pattern

### Uploading Files

Files are uploaded once and assigned a `file_id`. The response includes metadata like filename, MIME type, size, and whether the file is downloadable.

### Referencing Files in Messages

Once uploaded, files can be referenced in Messages API calls using their `file_id`. The file type determines the content block structure:

**Document blocks** (PDFs, text):
```json
{
  "type": "document",
  "source": {
    "type": "file",
    "file_id": "file_011CNha8iCJcU1wXNR6q4V8w"
  },
  "title": "Document Title",
  "citations": {"enabled": true}
}
```

**Image blocks**:
```json
{
  "type": "image",
  "source": {
    "type": "file",
    "file_id": "file_011CPMxVD3fHLUhvTqtsQA5w"
  }
}
```

### File Management

The API provides operations to:
- List all files in a workspace
- Retrieve metadata for specific files
- Delete files when no longer needed
- Download files created by skills or code execution

## Storage and Limits

### Limits
- **Maximum file size**: 500 MB per file
- **Total storage**: 500 GB per organization
- **Rate limits**: ~100 requests per minute during beta

### File Lifecycle
- Files are scoped to the workspace (shared across API keys in same workspace)
- Files persist until explicitly deleted
- Deleted files cannot be recovered
- Files may persist briefly in active Messages API calls after deletion

## Model Compatibility

File references via `file_id` are supported in:
- **Images**: All Claude 3+ models
- **PDFs**: All Claude 3.5+ models
- **Code execution file types**: Claude Haiku 4.5 and all Claude 3.7+ models

Not currently available on Amazon Bedrock or Google Vertex AI.

## Pricing and Billing

File API operations (upload, download, list, metadata, delete) are **free**. However:
- File content used in Messages requests is priced as input tokens
- Only files created by skills or code execution tool can be downloaded
- Uploaded files cannot be downloaded

## Data Retention

**Important**: This feature is **not eligible for Zero Data Retention (ZDR)**. Files are retained according to standard retention policy until explicitly deleted.

Files uploaded via the Files API persist until deleted using the DELETE endpoint. They are stored for reuse across multiple API requests.

## Beta Status

The Files API requires the beta header: `anthropic-beta: files-api-2025-04-14`

Feedback can be submitted through the official feedback form.

## Common Error Scenarios

- **404 File not found**: Invalid `file_id` or no access
- **400 Invalid file type**: File type doesn't match content block type
- **400 Exceeds context window**: File too large for context window
- **400 Invalid filename**: Filename length (1-255 chars) or forbidden characters
- **413 File too large**: File exceeds 500 MB limit
- **403 Storage limit exceeded**: Organization reached 500 GB limit

## Working with Unsupported Formats

For file types not supported as document blocks (.csv, .docx, .xlsx, etc.):
- Convert files to plain text
- Include content directly in message text
- For .docx with images, convert to PDF first to leverage PDF support with image parsing and citations