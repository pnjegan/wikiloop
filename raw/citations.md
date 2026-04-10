---
source: https://platform.claude.com/docs/en/build-with-claude/citations.md
ingested_at: 2026-04-05T11:00:58.608572+00:00
file_type: url
word_count: 2255
compiled: true
compiled_at: 2026-04-08T02:02:57.271476+00:00
---

# [no-title]

# Citations
---
This feature is eligible for [Zero Data Retention (ZDR)](/docs/en/build-with-claude/api-and-data-retention). When your organization has a ZDR arrangement, data sent through this feature is not stored after the API response is returned.
Claude is capable of providing detailed citations when answering questions about documents, helping you track and verify information sources in responses.
All [active models](/docs/en/about-claude/models/overview) support citations, with the exception of Haiku 3.
Share your feedback and suggestions about the citations feature using this [form](https://forms.gle/9n9hSrKnKe3rpowH9).
Here's an example of how to use citations with the Messages API:
```bash Shell
curl https://api.anthropic.com/v1/messages \
-H "content-type: application/json" \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-d '{
"model": "claude-opus-4-6",
"max\_tokens": 1024,
"messages": [
{
"role": "user",
"content": [
{
"type": "document",
"source": {
"type": "text",
"media\_type": "text/plain",
"data": "The grass is green. The sky is blue."
},
"title": "My Document",
"context": "This is a trustworthy document.",
"citations": {"enabled": true}
},
{
"type": "text",
"text": "What color is the grass and sky?"
}
]
}
]
}'
```
```python Python hidelines={1..2}
import anthropic
client = anthropic.Anthropic()
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
messages=[
{
"role": "user",
"content": [
{
"type": "document",
"source": {
"type": "text",
"media\_type": "text/plain",
"data": "The grass is green. The sky is blue.",
},
"title": "My Document",
"context": "This is a trustworthy document.",
"citations": {"enabled": True},
},
{"type": "text", "text": "What color is the grass and sky?"},
],
}
],
)
print(response)
```
```java Java hidelines={1..8,-2..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.models.messages.\*;
import java.util.List;
public class DocumentExample {
public static void main(String[] args) {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
PlainTextSource source = PlainTextSource.builder()
.data("The grass is green. The sky is blue.")
.build();
DocumentBlockParam documentParam = DocumentBlockParam.builder()
.source(source)
.title("My Document")
.context("This is a trustworthy document.")
.citations(CitationsConfigParam.builder().enabled(true).build())
.build();
TextBlockParam textBlockParam = TextBlockParam.builder()
.text("What color is the grass and sky?")
.build();
MessageCreateParams params = MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(1024)
.addUserMessageOfBlockParams(
List.of(
ContentBlockParam.ofDocument(documentParam),
ContentBlockParam.ofText(textBlockParam)
)
)
.build();
Message message = client.messages().create(params);
System.out.println(message);
}
}
```

\*\*Comparison with prompt-based approaches\*\*
In comparison with prompt-based citations solutions, the citations feature has the following advantages:
- \*\*Cost savings:\*\* If your prompt-based approach asks Claude to output direct quotes, you may see cost savings due to the fact that `cited\_text` does not count towards your output tokens.
- \*\*Better citation reliability:\*\* Because citations are parsed into the respective response formats mentioned above and `cited\_text` is extracted, citations are guaranteed to contain valid pointers to the provided documents.
- \*\*Improved citation quality:\*\* In evaluations, the citations feature was found to be significantly more likely to cite the most relevant quotes from documents as compared to purely prompt-based approaches.
---
## How citations work
Integrate citations with Claude in these steps:

- Include documents in any of the supported formats: [PDFs](#pdf-documents), [plain text](#plain-text-documents), or [custom content](#custom-content-documents) documents
- Set `citations.enabled=true` on each of your documents. Currently, citations must be enabled on all or none of the documents within a request.
- Note that only text citations are currently supported and image citations are not yet possible.

- Document contents are "chunked" in order to define the minimum granularity of possible citations. For example, sentence chunking would allow Claude to cite a single sentence or chain together multiple consecutive sentences to cite a paragraph (or longer)!
- \*\*For PDFs:\*\* Text is extracted as described in [PDF Support](/docs/en/build-with-claude/pdf-support) and content is chunked into sentences. Citing images from PDFs is not currently supported.
- \*\*For plain text documents:\*\* Content is chunked into sentences that can be cited from.
- \*\*For custom content documents:\*\* Your provided content blocks are used as-is and no further chunking is done.

- Responses may now include multiple text blocks where each text block can contain a claim that Claude is making and a list of citations that support the claim.
- Citations reference specific locations in source documents. The format of these citations are dependent on the type of document being cited from.
- \*\*For PDFs:\*\* Citations include the page number range (1-indexed).
- \*\*For plain text documents:\*\* Citations include the character index range (0-indexed).
- \*\*For custom content documents:\*\* Citations include the content block index range (0-indexed) corresponding to the original content list provided.
- Document indices are provided to indicate the reference source and are 0-indexed according to the list of all documents in your original request.

\*\*Automatic chunking vs custom content\*\*
By default, plain text and PDF documents are automatically chunked into sentences. If you need more control over citation granularity (e.g., for bullet points or transcripts), use custom content documents instead. See [Document Types](#document-types) for more details.
For example, if you want Claude to be able to cite specific sentences from your RAG chunks, you should put each RAG chunk into a plain text document. Otherwise, if you do not want any further chunking to be done, or if you want to customize any additional chunking, you can put RAG chunks into custom content document(s).
### Citable vs non-citable content
- Text found within a document's `source` content can be cited from.
- `title` and `context` are optional fields that will be passed to the model but not used towards cited content.
- `title` is limited in length so you may find the `context` field to be useful in storing any document metadata as text or stringified json.
### Citation indices
- Document indices are 0-indexed from the list of all document content blocks in the request (spanning across all messages).
- Character indices are 0-indexed with exclusive end indices.
- Page numbers are 1-indexed with exclusive end page numbers.
- Content block indices are 0-indexed with exclusive end indices from the `content` list provided in the custom content document.
### Token costs
- Enabling citations incurs a slight increase in input tokens due to system prompt additions and document chunking.
- However, the citations feature is very efficient with output tokens. Under the hood, the model is outputting citations in a standardized format that are then parsed into cited text and document location indices. The `cited\_text` field is provided for convenience and does not count towards output tokens.
- When passed back in subsequent conversation turns, `cited\_text` is also not counted towards input tokens.
### Feature compatibility
Citations works in conjunction with other API features including [prompt caching](/docs/en/build-with-claude/prompt-caching), [token counting](/docs/en/build-with-claude/token-counting) and [batch processing](/docs/en/build-with-claude/batch-processing).
\*\*Citations and Structured Outputs are incompatible\*\*
Citations cannot be used together with [Structured Outputs](/docs/en/build-with-claude/structured-outputs). If you enable citations on any user-provided document (Document blocks or RequestSearchResultBlock) and also include the `output\_config.format` parameter (or the deprecated `output\_format` parameter), the API will return a 400 error.
This is because citations require interleaving citation blocks with text output, which is incompatible with the strict JSON schema constraints of structured outputs.
#### Using Prompt Caching with Citations
Citations and prompt caching can be used together effectively.
The citation blocks generated in responses cannot be cached directly, but the source documents they reference can be cached. To optimize performance, apply `cache\_control` to your top-level document content blocks.
```bash Shell
curl https://api.anthropic.com/v1/messages \
--header "x-api-key: $ANTHROPIC\_API\_KEY" \
--header "anthropic-version: 2023-06-01" \
--header "content-type: application/json" \
--data '{
"model": "claude-opus-4-6",
"max\_tokens": 1024,
"messages": [
{
"role": "user",
"content": [
{
"type": "document",
"source": {
"type": "text",
"media\_type": "text/plain",
"data": "This is a very long document with thousands of words..."
},
"citations": {"enabled": true},
"cache\_control": {"type": "ephemeral"}
},
{
"type": "text",
"text": "What does this document say about API features?"
}
]
}
]
}'
```
```python Python hidelines={1..2}
import anthropic
client = anthropic.Anthropic()
# Long document content (e.g., technical documentation)
long\_document = (
"This is a very long document with thousands of words..." + " ... " \* 1000
) # Minimum cacheable length
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
messages=[
{
"role": "user",
"content": [
{
"type": "document",
"source": {
"type": "text",
"media\_type": "text/plain",
"data": long\_document,
},
"citations": {"enabled": True},
"cache\_control": {
"type": "ephemeral"
}, # Cache the document content
},
{
"type": "text",
"text": "What does this document say about API features?",
},
],
}
],
)
print(response)
```
```typescript TypeScript hidelines={1..2}
import Anthropic from "@anthropic-ai/sdk";
const client = new Anthropic();
// Long document content (e.g., technical documentation)
const longDocument =
"This is a very long document with thousands of words..." + " ... ".repeat(1000); // Minimum cacheable length
const response = await client.messages.create({
model: "claude-opus-4-6",
max\_tokens: 1024,
messages: [
{
role: "user",
content: [
{
type: "document",
source: {
type: "text",
media\_type: "text/plain",
data: longDocument
},
citations: { enabled: true },
cache\_control: { type: "ephemeral" } // Cache the document content
},
{
type: "text",
text: "What does this document say about API features?"
}
]
}
]
});
```
In this example:
- The document content is cached using `cache\_control` on the document block
- Citations are enabled on the document
- Claude can generate responses with citations while benefiting from cached document content
- Subsequent requests using the same document will benefit from the cached content
## Document Types
### Choosing a document type
Three document types are supported for citations. Documents can be provided directly in the message (base64, text, or URL) or uploaded via the [Files API](/docs/en/build-with-claude/files) and referenced by `file\_id`:
| Type | Best for | Chunking | Citation format |
| :--- | :--- | :--- | :--- |
| Plain text | Simple text documents, prose | Sentence | Character indices (0-indexed) |
| PDF | PDF files with text content | Sentence | Page numbers (1-indexed) |
| Custom content | Lists, transcripts, special formatting, more granular citations | No additional chunking | Block indices (0-indexed) |
.csv, .xlsx, .docx, .md, and .txt files are not supported as document blocks. Convert these to plain text and include directly in message content. See [Working with other file formats](/docs/en/build-with-claude/files#working-with-other-file-formats).
### Plain text documents
Plain text documents are automatically chunked into sentences. You can provide them inline or by reference with their `file\_id`:

```python
{
"type": "document",
"source": {
"type": "text",
"media\_type": "text/plain",
"data": "Plain text content...",
},
"title": "Document Title", # optional
"context": "Context about the document that will not be cited from", # optional
"citations": {"enabled": True},
}
```

```python
{
"type": "document",
"source": {"type": "file", "file\_id": "file\_011CNvxoj286tYUAZFiZMf1U"},
"title": "Document Title", # optional
"context": "Context about the document that will not be cited from", # optional
"citations": {"enabled": True},
}
```

```python
{
"type": "char\_location",
"cited\_text": "The exact text being cited", # not counted towards output tokens
"document\_index": 0,
"document\_title": "Document Title",
"start\_char\_index": 0, # 0-indexed
"end\_char\_index": 50, # exclusive
}
```

### PDF documents
PDF documents can be provided as base64-encoded data or by `file\_id`. PDF text is extracted and chunked into sentences. As image citations are not yet supported, PDFs that are scans of documents and do not contain extractable text will not be citable.

```python
{
"type": "document",
"source": {
"type": "base64",
"media\_type": "application/pdf",
"data": base64\_encoded\_pdf\_data,
},
"title": "Document Title", # optional
"context": "Context about the document that will not be cited from", # optional
"citations": {"enabled": True},
}
```

```python
{
"type": "document",
"source": {"type": "file", "file\_id": "file\_011CNvxoj286tYUAZFiZMf1U"},
"title": "Document Title", # optional
"context": "Context about the document that will not be cited from", # optional
"citations": {"enabled": True},
}
```

```python
{
"type": "page\_location",
"cited\_text": "The exact text being cited", # not counted towards output tokens
"document\_index": 0,
"document\_title": "Document Title",
"start\_page\_number": 1, # 1-indexed
"end\_page\_number": 2, # exclusive
}
```

### Custom content documents
Custom content documents give you control over citation granularity. No additional chunking is done and chunks are provided to the model according to the content blocks provided.
```python
{
"type": "document",
"source": {
"type": "content",
"content": [
{"type": "text", "text": "First chunk"},
{"type": "text", "text": "Second chunk"},
],
},
"title": "Document Title", # optional
"context": "Context about the document that will not be cited from", # optional
"citations": {"enabled": True},
}
```

```python
{
"type": "content\_block\_location",
"cited\_text": "The exact text being cited", # not counted towards output tokens
"document\_index": 0,
"document\_title": "Document Title",
"start\_block\_index": 0, # 0-indexed
"end\_block\_index": 1, # exclusive
}
```

---
## Response Structure
When citations are enabled, responses include multiple text blocks with citations:
```python
{
"content": [
{"type": "text", "text": "According to the document, "},
{
"type": "text",
"text": "the grass is green",
"citations": [
{
"type": "char\_location",
"cited\_text": "The grass is green.",
"document\_index": 0,
"document\_title": "Example Document",
"start\_char\_index": 0,
"end\_char\_index": 20,
}
],
},
{"type": "text", "text": " and "},
{
"type": "text",
"text": "the sky is blue",
"citations": [
{
"type": "char\_location",
"cited\_text": "The sky is blue.",
"document\_index": 0,
"document\_title": "Example Document",
"start\_char\_index": 20,
"end\_char\_index": 36,
}
],
},
{
"type": "text",
"text": ". Information from page 5 states that ",
},
{
"type": "text",
"text": "water is essential",
"citations": [
{
"type": "page\_location",
"cited\_text": "Water is essential for life.",
"document\_index": 1,
"document\_title": "PDF Document",
"start\_page\_number": 5,
"end\_page\_number": 6,
}
],
},
{
"type": "text",
"text": ". The custom document mentions ",
},
{
"type": "text",
"text": "important findings",
"citations": [
{
"type": "content\_block\_location",
"cited\_text": "These are important findings.",
"document\_index": 2,
"document\_title": "Custom Content Document",
"start\_block\_index": 0,
"end\_block\_index": 1,
}
],
},
]
}
```
### Streaming Support
For streaming responses, a `citations\_delta` type is included that contains a single citation to be added to the `citations` list on the current `text` content block.

```sse
event: message\_start
data: {"type": "message\_start", ...}
event: content\_block\_start
data: {"type": "content\_block\_start", "index": 0, ...}
event: content\_block\_delta
data: {"type": "content\_block\_delta", "index": 0,
"delta": {"type": "text\_delta", "text": "According to..."}}
event: content\_block\_delta
data: {"type": "content\_block\_delta", "index": 0,
"delta": {"type": "citations\_delta",
"citation": {
"type": "char\_location",
"cited\_text": "...",
"document\_index": 0,
...
}}}
event: content\_block\_stop
data: {"type": "content\_block\_stop", "index": 0}
event: message\_stop
data: {"type": "message\_stop"}
```