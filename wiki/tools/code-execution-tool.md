---
explored: false
confidence: high
wiki_role: article
---

# Code Execution Tool

The code execution tool allows Claude to run Python code and bash commands in a secure, sandboxed container environment. This enables Claude to analyze data, create visualizations, perform calculations, manipulate files, and process uploaded documents directly within API conversations.

## Core Capabilities

The code execution tool provides two primary sub-tools:
- **Bash execution** (`bash_code_execution`): Run shell commands for system operations and package management
- **Text editor** (`text_editor_code_execution`): Create, view, and edit files directly, including writing code

## Model Compatibility

The tool is available across Claude's latest models:
- Claude Opus 4.6, 4.5, 4.1, and 4.0
- Claude Sonnet 4.6, 4.5, 4.0, and 3.7
- Claude Haiku 4.5 and 3.5

The current tool version `code_execution_20250825` supports both bash commands and file operations. For models supporting programmatic tool calling, version `code_execution_20260120` adds REPL state persistence and the ability to call tools from within the sandbox.

## Container Environment

### Runtime Specifications
- **Python version**: 3.11.12
- **Operating system**: Linux-based container (x86_64 architecture)
- **Memory**: 5GiB RAM
- **Disk space**: 5GiB workspace storage
- **CPU**: 1 CPU core

### Security and Isolation
- **Internet access**: Completely disabled
- **External connections**: No outbound network requests permitted
- **Sandbox isolation**: Full isolation from host system and other containers
- **File access**: Limited to workspace directory only
- **Workspace scoping**: Containers are scoped to the workspace of the API key
- **Expiration**: Containers expire 30 days after creation

### Pre-installed Libraries

The environment includes comprehensive libraries for:
- **Data Science**: pandas, numpy, scipy, scikit-learn, statsmodels
- **Visualization**: matplotlib, seaborn
- **File Processing**: pyarrow, openpyxl, xlsxwriter, xlrd, pillow, python-pptx, python-docx, pypdf, pdfplumber, pypdfium2, pdf2image, pdfkit, tabula-py, reportlab[pycairo], Img2pdf
- **Math & Computing**: sympy, mpmath
- **Utilities**: tqdm, python-dateutil, pytz, joblib, unzip, unrar, 7zip, bc, rg (ripgrep), fd, sqlite

## Tool Integration

### With Web Tools
Code execution is **free** when used with web search (`web_search_20260209`) or web fetch (`web_fetch_20260209`) tools. This enables dynamic filtering where Claude can process web results before they reach the context window, improving accuracy while reducing token consumption.

### With Files API
The tool integrates with the Files API for uploading and analyzing data files:
- **Supported formats**: CSV, Excel (.xlsx, .xls), JSON, XML, images (JPEG, PNG, GIF, WebP), text files
- **Upload process**: Use Files API to upload, then reference via `container_upload` content blocks
- **File retrieval**: Generated files can be downloaded using the Files API

### Container Reuse
Containers can be reused across multiple API requests by providing the container ID from a previous response. This maintains created files and state between requests, enabling persistent workflows.

## Response Format

The tool returns different response types based on the operation:

### Bash Command Response
```json
{
  "type": "bash_code_execution_tool_result",
  "content": {
    "type": "bash_code_execution_result",
    "stdout": "command output",
    "stderr": "error messages",
    "return_code": 0
  }
}
```

### File Operation Responses
- **View**: Returns file content with metadata (`file_type`, `content`, `numLines`, etc.)
- **Create**: Indicates successful file creation with `is_file_update` flag
- **Edit**: Provides diff information (`oldStart`, `oldLines`, `newStart`, `newLines`, `lines`)

## Usage and Pricing

### Free Tier
Code execution is free when used with web search or web fetch tools - no additional charges beyond standard input/output token costs.

### Paid Usage
When used without web tools:
- **Minimum billing**: 5 minutes execution time
- **Free allowance**: 1,550 hours per month per organization
- **Additional usage**: $0.05 per hour, per container
- **File preloading**: Execution time is billed even if tool isn't invoked when files are included

## Data Retention

Container data including execution artifacts, uploaded files, and outputs is retained for up to 30 days. Files created via the Files API persist until explicitly deleted. The code execution feature is **not eligible** for Zero Data Retention (ZDR).

## Multi-Environment Considerations

When using code execution alongside client-provided execution tools (like custom bash tools), Claude operates in a multi-computer environment. Variables, files, and state do NOT persist between different execution environments. Clear system prompts should distinguish between Anthropic's sandboxed environment and the user's local system.

## Streaming and Batch Support

The tool supports both streaming responses (receiving execution events as they occur) and batch processing through the Messages Batches API with the same pricing as regular Messages API requests.

## Platform Availability

Currently available on:
- Claude API (Anthropic)
- Microsoft Azure AI Foundry

Not available on:
- Amazon Bedrock
- Google Vertex AI