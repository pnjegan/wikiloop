---
source: https://platform.claude.com/docs/en/build-with-claude/files.md
ingested_at: 2026-04-05T11:01:07.957812+00:00
file_type: url
word_count: 1912
compiled: true
compiled_at: 2026-04-09T13:20:48.867815+00:00
---

# [no-title]

# Files API
---
The Files API lets you upload and manage files to use with the Claude API without re-uploading content with each request. This is particularly useful when using the [code execution tool](/docs/en/agents-and-tools/tool-use/code-execution-tool) to provide inputs (e.g. datasets and documents) and then download outputs (e.g. charts). You can also use the Files API to prevent having to continually re-upload frequently used documents and images across multiple API calls. You can [explore the API reference directly](/docs/en/api/files-create), in addition to this guide.
The Files API is in beta. Reach out through the [feedback form](https://forms.gle/tisHyierGwgN4DUE9) to share your experience with the Files API.

This feature is \*\*not\*\* eligible for [Zero Data Retention (ZDR)](/docs/en/build-with-claude/api-and-data-retention). Data is retained according to the feature's standard retention policy.
## Supported models
Referencing a `file\_id` in a Messages request is supported in all models that support the given file type. For example, [images](/docs/en/build-with-claude/vision) are supported in all Claude 3+ models, [PDFs](/docs/en/build-with-claude/pdf-support) in all Claude 3.5+ models, and [various other file types](/docs/en/agents-and-tools/tool-use/code-execution-tool#supported-file-types) for the code execution tool in Claude Haiku 4.5 plus all Claude 3.7+ models.
The Files API is currently not supported on Amazon Bedrock or Google Vertex AI.
## How the Files API works
The Files API provides a simple create-once, use-many-times approach for working with files:
- \*\*Upload files\*\* to Anthropic's secure storage and receive a unique `file\_id`
- \*\*Download files\*\* that are created from skills or the code execution tool
- \*\*Reference files\*\* in [Messages](/docs/en/api/messages) requests using the `file\_id` instead of re-uploading content
- \*\*Manage your files\*\* with list, retrieve, and delete operations
## How to use the Files API
To use the Files API, you'll need to include the beta feature header: `anthropic-beta: files-api-2025-04-14`.
### Uploading a file
Upload a file to be referenced in future API calls:
````bash
curl -X POST https://api.anthropic.com/v1/files \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-H "anthropic-beta: files-api-2025-04-14" \
-F "file=@/path/to/document.pdf"
````
````python
uploaded = client.beta.files.upload(
file=("document.pdf", open("/path/to/document.pdf", "rb"), "application/pdf"),
)
````
````typescript
const uploaded = await anthropic.beta.files.upload({
file: await toFile(
fs.createReadStream("/path/to/document.pdf"),
undefined,
{ type: "application/pdf" },
),
betas: ["files-api-2025-04-14"],
});
````
````csharp
var uploaded = await client.Beta.Files.Upload(
new FileUploadParams
{
File = File.OpenRead("/path/to/document.pdf")
});
Console.WriteLine(uploaded.Id);
````
````go
f, err := os.Open("/path/to/document.pdf")
if err != nil {
log.Fatal(err)
}
defer f.Close()
response, err := client.Beta.Files.Upload(context.Background(),
anthropic.BetaFileUploadParams{
File: anthropic.File(f, "document.pdf", "application/pdf"),
Betas: []anthropic.AnthropicBeta{anthropic.AnthropicBetaFilesAPI2025\_04\_14},
})
if err != nil {
log.Fatal(err)
}
fmt.Println(response.ID)
````
````java
FileMetadata file = client.beta().files().upload(
FileUploadParams.builder()
.file(MultipartField.builder()
.value(Files.newInputStream(Path.of("/path/to/document.pdf")))
.filename("document.pdf")
.contentType("application/pdf")
.build())
.build()
);
System.out.println(file.id());
````
```php PHP nocheck hidelines={1..4}
beta->files->upload(
file: fopen('/path/to/document.pdf', 'r'),
betas: ['files-api-2025-04-14'],
);
echo $file->id;
```
````ruby
file = client.beta.files.upload(
file: Anthropic::FilePart.new(
Pathname("/path/to/document.pdf"),
content\_type: "application/pdf"
)
)
puts file.id
````
The response from uploading a file will include:
```json
{
"id": "file\_011CNha8iCJcU1wXNR6q4V8w",
"type": "file",
"filename": "document.pdf",
"mime\_type": "application/pdf",
"size\_bytes": 1024000,
"created\_at": "2025-01-01T00:00:00Z",
"downloadable": false
}
```
### Using a file in messages
Once uploaded, reference the file using its `file\_id`:
````bash
curl -X POST https://api.anthropic.com/v1/messages \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-H "anthropic-beta: files-api-2025-04-14" \
-H "content-type: application/json" \
-d @- <beta->messages->create(
maxTokens: 1024,
messages: [
[
'role' => 'user',
'content' => [
['type' => 'text', 'text' => 'Please summarize this document for me.'],
[
'type' => 'document',
'source' => [
'type' => 'file',
'file\_id' => $fileId
]
]
]
]
],
model: 'claude-opus-4-6',
betas: ['files-api-2025-04-14'],
);
print\_r($response);
````
````ruby
response = client.beta.messages.create(
model: "claude-opus-4-6",
max\_tokens: 1024,
betas: ["files-api-2025-04-14"],
messages: [
{
role: "user",
content: [
{ type: "text", text: "Please summarize this document for me." },
{
type: "document",
source: {
type: "file",
file\_id: file\_id
}
}
]
}
]
)
puts response
````
### File types and content blocks
The Files API supports different file types that correspond to different content block types:
| File Type | MIME Type | Content Block Type | Use Case |
| :--- | :--- | :--- | :--- |
| PDF | `application/pdf` | `document` | Text analysis, document processing |
| Plain text | `text/plain` | `document` | Text analysis, processing |
| Images | `image/jpeg`, `image/png`, `image/gif`, `image/webp` | `image` | Image analysis, visual tasks |
| [Datasets, others](/docs/en/agents-and-tools/tool-use/code-execution-tool#supported-file-types) | Varies | `container\_upload` | Analyze data, create visualizations |
### Working with other file formats
For file types that are not supported as `document` blocks (.csv, .txt, .md, .docx, .xlsx), convert the files to plain text, and include the content directly in your message:
```bash Shell hidelines={3..4}
# Example: Reading a text file and sending it as plain text
# Note: For files with special characters, consider base64 encoding
TEXT\_CONTENT="This is a sample document. It has multiple lines."
curl https://api.anthropic.com/v1/messages \
-H "content-type: application/json" \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-d @- < block.text().stream())
.forEach(textBlock -> System.out.println(textBlock.text()));
}
}
```
```php PHP hidelines={1..4} nocheck
messages->create(
maxTokens: 1024,
messages: [
[
'role' => 'user',
'content' => [
[
'type' => 'text',
'text' => "Here's the document content:\n\n{$textContent}\n\nPlease summarize this document."
]
]
]
],
model: 'claude-opus-4-6',
);
echo $message->content[0]->text;
```
```ruby Ruby nocheck hidelines={1..2}
require "anthropic"
client = Anthropic::Client.new
# Example: Reading a text file
text\_content = File.read("document.txt")
message = client.messages.create(
model: "claude-opus-4-6",
max\_tokens: 1024,
messages: [
{
role: "user",
content: [
{
type: "text",
text: "Here's the document content:\n\n#{text\_content}\n\nPlease summarize this document."
}
]
}
]
)
puts message.content.first.text
```

For .docx files containing images, convert them to PDF format first, then use [PDF support](/docs/en/build-with-claude/pdf-support) to take advantage of the built-in image parsing. This allows using citations from the PDF document.
#### Document blocks
For PDFs and text files, use the `document` content block:
```json
{
"type": "document",
"source": {
"type": "file",
"file\_id": "file\_011CNha8iCJcU1wXNR6q4V8w"
},
"title": "Document Title", // Optional
"context": "Context about the document", // Optional
"citations": { "enabled": true } // Optional, enables citations
}
```
#### Image blocks
For images, use the `image` content block:
```json
{
"type": "image",
"source": {
"type": "file",
"file\_id": "file\_011CPMxVD3fHLUhvTqtsQA5w"
}
}
```
### Managing files
#### List files
Retrieve a list of your uploaded files:
```bash Shell
curl https://api.anthropic.com/v1/files \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-H "anthropic-beta: files-api-2025-04-14"
```
```python Python hidelines={1..2}
import anthropic
client = anthropic.Anthropic()
files = client.beta.files.list()
```
```typescript TypeScript hidelines={1..2}
import Anthropic from "@anthropic-ai/sdk";
const anthropic = new Anthropic();
const files = await anthropic.beta.files.list({
betas: ["files-api-2025-04-14"]
});
```
```csharp C# nocheck
using System;
using System.Threading.Tasks;
using Anthropic;
using Anthropic.Models.Beta.Files;
class Program
{
static async Task Main(string[] args)
{
AnthropicClient client = new();
var files = await client.Beta.Files.List(new FileListParams
{
Betas = ["files-api-2025-04-14"]
});
Console.WriteLine(files);
}
}
```
```go Go hidelines={1..11,-1}
package main
import (
"context"
"fmt"
"log"
"github.com/anthropics/anthropic-sdk-go"
)
func main() {
client := anthropic.NewClient()
files, err := client.Beta.Files.List(context.TODO(), anthropic.BetaFileListParams{
Betas: []anthropic.AnthropicBeta{anthropic.AnthropicBetaFilesAPI2025\_04\_14},
})
if err != nil {
log.Fatal(err)
}
fmt.Println(files)
}
```
```java Java hidelines={1..2,4..6,-2..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.models.beta.files.FileListPage;
public class ListFiles {
public static void main(String[] args) {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
FileListPage files = client.beta().files().list();
System.out.println(files);
}
}
```
```php PHP hidelines={1..4}
beta->files->list(
betas: ['files-api-2025-04-14'],
);
print\_r($files);
```
```ruby Ruby hidelines={1..2}
require "anthropic"
client = Anthropic::Client.new
files = client.beta.files.list(
betas: ["files-api-2025-04-14"]
)
puts files
```
#### Get file metadata
Retrieve information about a specific file:
````bash
curl "https://api.anthropic.com/v1/files/$FILE\_ID" \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-H "anthropic-beta: files-api-2025-04-14"
````
````python
file = client.beta.files.retrieve\_metadata(file\_id)
````
````typescript
const file = await anthropic.beta.files.retrieveMetadata(uploaded.id, {
betas: ["files-api-2025-04-14"],
});
````
````csharp
var file = await client.Beta.Files.RetrieveMetadata(fileId);
Console.WriteLine(file);
````
````go
metadata, err := client.Beta.Files.GetMetadata(
context.TODO(),
fileID,
anthropic.BetaFileGetMetadataParams{
Betas: []anthropic.AnthropicBeta{anthropic.AnthropicBetaFilesAPI2025\_04\_14},
},
)
if err != nil {
log.Fatal(err)
}
fmt.Println(metadata)
````
````java
FileMetadata metadata = client.beta().files().retrieveMetadata(fileId);
System.out.println(metadata);
````
````php
$file = $client->beta->files->retrieveMetadata(
fileID: $fileId,
betas: ['files-api-2025-04-14'],
);
echo $file;
````
````ruby
file = client.beta.files.retrieve\_metadata(file\_id)
puts file
````
#### Delete a file
Remove a file from your workspace:
````bash
curl -X DELETE "https://api.anthropic.com/v1/files/$FILE\_ID" \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-H "anthropic-beta: files-api-2025-04-14"
````
````python
result = client.beta.files.delete(file\_id)
````
````typescript
await anthropic.beta.files.delete(uploaded.id, {
betas: ["files-api-2025-04-14"],
});
````
````csharp
await client.Beta.Files.Delete(fileId);
````
````go
\_, err = client.Beta.Files.Delete(
context.TODO(),
fileID,
anthropic.BetaFileDeleteParams{
Betas: []anthropic.AnthropicBeta{anthropic.AnthropicBetaFilesAPI2025\_04\_14},
},
)
if err != nil {
log.Fatal(err)
}
````
````java
client.beta().files().delete(fileId);
````
````php
$result = $client->beta->files->delete(
fileID: $fileId,
betas: ['files-api-2025-04-14'],
);
````
````ruby
result = client.beta.files.delete(file\_id)
````
### Downloading a file
Download files that have been created by skills or the code execution tool:
````bash
curl -X GET "https://api.anthropic.com/v1/files/$FILE\_ID/content" \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-H "anthropic-beta: files-api-2025-04-14" \
--output downloaded\_file.txt
````
````python
file\_content = client.beta.files.download(file\_id)
# Save to file
file\_content.write\_to\_file("downloaded\_file.txt")
````
````typescript
const content = await anthropic.beta.files.download(uploaded.id, {
betas: ["files-api-2025-04-14"],
});
const bytes = Buffer.from(await content.arrayBuffer());
await fsp.writeFile("downloaded\_file.txt", bytes);
````
````csharp
byte[] fileContent = await client.Beta.Files.Download(fileId);
await File.WriteAllBytesAsync("downloaded\_file.txt", fileContent);
````
````go
func downloadFile(client anthropic.Client, fileID string) error {
resp, err := client.Beta.Files.Download(
context.TODO(),
fileID,
anthropic.BetaFileDownloadParams{
Betas: []anthropic.AnthropicBeta{anthropic.AnthropicBetaFilesAPI2025\_04\_14},
},
)
if err != nil {
return err
}
defer resp.Body.Close()
fileContent, err := io.ReadAll(resp.Body)
if err != nil {
return err
}
return os.WriteFile("downloaded\_file.txt", fileContent, 0644)
}
````
````java
try (HttpResponse response = client.beta().files().download(fileId)) {
try (InputStream body = response.body()) {
Files.copy(body, Path.of("downloaded\_file.txt"),
StandardCopyOption.REPLACE\_EXISTING);
}
}
````
```php PHP hidelines={1..4} nocheck
beta->files->download(
fileID: 'file\_011CNha8iCJcU1wXNR6q4V8w',
betas: ['files-api-2025-04-14'],
);
file\_put\_contents("downloaded\_file.txt", $fileContent);
```
````ruby
file\_content = client.beta.files.download(file\_id)
File.binwrite("downloaded\_file.txt", file\_content.read)
````

You can only download files that were created by [skills](/docs/en/build-with-claude/skills-guide) or the [code execution tool](/docs/en/agents-and-tools/tool-use/code-execution-tool). Files that you uploaded cannot be downloaded.
---
## File storage and limits
### Storage limits
- \*\*Maximum file size:\*\* 500 MB per file
- \*\*Total storage:\*\* 500 GB per organization
### File lifecycle
- Files are scoped to the workspace of the API key. Other API keys can use files created by any other API key associated with the same workspace
- Files persist until you delete them
- Deleted files cannot be recovered
- Files are inaccessible via the API shortly after deletion, but they may persist in active `Messages` API calls and associated tool uses
- Files that users delete will be deleted in accordance with Anthropic's [data retention policy](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data).
---
## Data retention
Files uploaded via the Files API are retained until explicitly deleted using the `DELETE /v1/files/{file\_id}` endpoint. Files are stored for reuse across multiple API requests.
For ZDR eligibility across all features, see [API and data retention](/docs/en/build-with-claude/api-and-data-retention).
## Error handling
Common errors when using the Files API include:
- \*\*File not found (404):\*\* The specified `file\_id` doesn't exist or you don't have access to it
- \*\*Invalid file type (400):\*\* The file type doesn't match the content block type (e.g., using an image file in a document block)
- \*\*Exceeds context window size (400):\*\* The file is larger than the context window size (e.g. using a 500 MB plaintext file in a `/v1/messages` request)
- \*\*Invalid filename (400):\*\* Filename doesn't meet the length requirements (1-255 characters) or contains forbidden characters (`<`, `>`, `:`, `"`, `|`, `?`, `\*`, `\`, `/`, or unicode characters 0-31)
- \*\*File too large (413):\*\* File exceeds the 500 MB limit
- \*\*Storage limit exceeded (403):\*\* Your organization has reached the 500 GB storage limit
```json
{
"type": "error",
"error": {
"type": "invalid\_request\_error",
"message": "File not found: file\_011CNha8iCJcU1wXNR6q4V8w"
}
}
```
## Usage and billing
File API operations are \*\*free\*\*:
- Uploading files
- Downloading files
- Listing files
- Getting file metadata
- Deleting files
File content used in `Messages` requests are priced as input tokens. You can only download files created by [skills](/docs/en/build-with-claude/skills-guide) or the [code execution tool](/docs/en/agents-and-tools/tool-use/code-execution-tool).
### Rate limits
During the beta period:
- File-related API calls are limited to approximately 100 requests per minute
- [Contact us](mailto:sales@anthropic.com) if you need higher limits for your use case