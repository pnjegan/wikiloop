---
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/text-editor-tool.md
ingested_at: 2026-04-05T11:00:49.761373+00:00
file_type: url
word_count: 4377
compiled: false
---

# [no-title]

# Text editor tool
---
This feature is eligible for [Zero Data Retention (ZDR)](/docs/en/build-with-claude/api-and-data-retention). When your organization has a ZDR arrangement, data sent through this feature is not stored after the API response is returned.
Claude can use an Anthropic-schema text editor tool to view and modify text files, helping you debug, fix, and improve your code or other text documents. This allows Claude to directly interact with your files, providing hands-on assistance rather than just suggesting changes.
For model support, see the [Tool reference](/docs/en/agents-and-tools/tool-use/tool-reference).
## When to use the text editor tool
Some examples of when to use the text editor tool are:
- \*\*Code debugging:\*\* Have Claude identify and fix bugs in your code, from syntax errors to logic issues.
- \*\*Code refactoring:\*\* Let Claude improve your code structure, readability, and performance through targeted edits.
- \*\*Documentation generation:\*\* Ask Claude to add docstrings, comments, or README files to your codebase.
- \*\*Test creation:\*\* Have Claude create unit tests for your code based on its understanding of the implementation.
## Use the text editor tool
Provide the text editor tool (named `str\_replace\_based\_edit\_tool`) to Claude using the Messages API.
You can optionally specify a `max\_characters` parameter to control truncation when viewing large files.
`max\_characters` is only compatible with `text\_editor\_20250728` and later versions of the text editor tool.

```bash Shell
curl https://api.anthropic.com/v1/messages \
-H "content-type: application/json" \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-d '{
"model": "claude-opus-4-6",
"max\_tokens": 1024,
"tools": [
{
"type": "text\_editor\_20250728",
"name": "str\_replace\_based\_edit\_tool",
"max\_characters": 10000
}
],
"messages": [
{
"role": "user",
"content": "There'\''s a syntax error in my primes.py file. Can you help me fix it?"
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
tools=[
{
"type": "text\_editor\_20250728",
"name": "str\_replace\_based\_edit\_tool",
"max\_characters": 10000,
}
],
messages=[
{
"role": "user",
"content": "There's a syntax error in my primes.py file. Can you help me fix it?",
}
],
)
print(response)
```
```typescript TypeScript hidelines={1..2}
import Anthropic from "@anthropic-ai/sdk";
const anthropic = new Anthropic();
const response = await anthropic.messages.create({
model: "claude-opus-4-6",
max\_tokens: 1024,
tools: [
{
type: "text\_editor\_20250728",
name: "str\_replace\_based\_edit\_tool",
max\_characters: 10000
}
],
messages: [
{
role: "user",
content: "There's a syntax error in my primes.py file. Can you help me fix it?"
}
]
});
console.log(response);
```
```java Java hidelines={1..5,7..8,-1..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.Model;
import com.anthropic.models.messages.ToolTextEditor20250728;
void main() {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
ToolTextEditor20250728 editorTool =
ToolTextEditor20250728.builder()
.maxCharacters(10000L)
.build();
MessageCreateParams params = MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(1024)
.addTool(editorTool)
.addUserMessage("There's a syntax error in my primes.py file. Can you help me fix it?")
.build();
Message message = client.messages().create(params);
IO.println(message);
}
```
The text editor tool can be used in the following way:

- Include the text editor tool in your API request
- Provide a user prompt that may require examining or modifying files, such as "Can you fix the syntax error in my code?"

- Claude assesses what it needs to look at and uses the `view` command to examine file contents or list directory contents
- The API response will contain a `tool\_use` content block with the `view` command

- Extract the file or directory path from Claude's tool use request
- Read the file's contents or list the directory contents
- If a `max\_characters` parameter was specified in the tool configuration, truncate the file contents to that length
- Return the results to Claude by continuing the conversation with a new `user` message containing a `tool\_result` content block

- After examining the file or directory, Claude may use a command such as `str\_replace` to make changes or `insert` to add text at a specific line number.
- If Claude uses the `str\_replace` command, Claude constructs a properly formatted tool use request with the old text and new text to replace it with

- Extract the file path, old text, and new text from Claude's tool use request
- Perform the text replacement in the file
- Return the results to Claude

- After examining and possibly editing the files, Claude provides a complete explanation of what it found and what changes it made
### Text editor tool commands
The text editor tool supports several commands for viewing and modifying files:
#### view
The `view` command allows Claude to examine the contents of a file or list the contents of a directory. It can read the entire file or a specific range of lines.
Parameters:
- `command`: Must be "view"
- `path`: The path to the file or directory to view
- `view\_range` (optional): An array of two integers specifying the start and end line numbers to view. Line numbers are 1-indexed, and -1 for the end line means read to the end of the file. This parameter only applies when viewing files, not directories.

Example for viewing a file:
```json
{
"type": "tool\_use",
"id": "toolu\_01A09q90qw90lq917835lq9",
"name": "str\_replace\_based\_edit\_tool",
"input": {
"command": "view",
"path": "primes.py"
}
}
```
Example for viewing a directory:
```json
{
"type": "tool\_use",
"id": "toolu\_02B19r91rw91mr917835mr9",
"name": "str\_replace\_based\_edit\_tool",
"input": {
"command": "view",
"path": "src/"
}
}
```

#### str\_replace
The `str\_replace` command allows Claude to replace a specific string in a file with a new string. This is used for making precise edits.
Parameters:
- `command`: Must be "str\_replace"
- `path`: The path to the file to modify
- `old\_str`: The text to replace (must match exactly, including whitespace and indentation)
- `new\_str`: The new text to insert in place of the old text

```json
{
"type": "tool\_use",
"id": "toolu\_01A09q90qw90lq917835lq9",
"name": "str\_replace\_based\_edit\_tool",
"input": {
"command": "str\_replace",
"path": "primes.py",
"old\_str": "for num in range(2, limit + 1)",
"new\_str": "for num in range(2, limit + 1):"
}
}
```

#### create
The `create` command allows Claude to create a new file with specified content.
Parameters:
- `command`: Must be "create"
- `path`: The path where the new file should be created
- `file\_text`: The content to write to the new file

```json
{
"type": "tool\_use",
"id": "toolu\_01A09q90qw90lq917835lq9",
"name": "str\_replace\_based\_edit\_tool",
"input": {
"command": "create",
"path": "test\_primes.py",
"file\_text": "import unittest\nimport primes\n\nclass TestPrimes(unittest.TestCase):\n def test\_is\_prime(self):\n self.assertTrue(primes.is\_prime(2))\n self.assertTrue(primes.is\_prime(3))\n self.assertFalse(primes.is\_prime(4))\n\nif \_\_name\_\_ == '\_\_main\_\_':\n unittest.main()"
}
}
```

#### insert
The `insert` command allows Claude to insert text at a specific location in a file.
Parameters:
- `command`: Must be "insert"
- `path`: The path to the file to modify
- `insert\_line`: The line number after which to insert the text (0 for beginning of file)
- `insert\_text`: The text to insert

```json
{
"type": "tool\_use",
"id": "toolu\_01A09q90qw90lq917835lq9",
"name": "str\_replace\_based\_edit\_tool",
"input": {
"command": "insert",
"path": "primes.py",
"insert\_line": 0,
"insert\_text": "\"\"\"Module for working with prime numbers.\n\nThis module provides functions to check if a number is prime\nand to generate a list of prime numbers up to a given limit.\n\"\"\"\n"
}
}
```

### Example: Fixing a syntax error with the text editor tool
This example demonstrates how Claude uses the text editor tool to fix a syntax error in a Python file.
First, your application provides Claude with the text editor tool and a prompt to fix a syntax error:
```bash Shell
curl https://api.anthropic.com/v1/messages \
-H "content-type: application/json" \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-d '{
"model": "claude-opus-4-6",
"max\_tokens": 1024,
"tools": [
{
"type": "text\_editor\_20250728",
"name": "str\_replace\_based\_edit\_tool"
}
],
"messages": [
{
"role": "user",
"content": "There'\''s a syntax error in my primes.py file. Can you help me fix it?"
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
tools=[{"type": "text\_editor\_20250728", "name": "str\_replace\_based\_edit\_tool"}],
messages=[
{
"role": "user",
"content": "There's a syntax error in my primes.py file. Can you help me fix it?",
}
],
)
print(response)
```
```typescript TypeScript hidelines={1..2}
import Anthropic from "@anthropic-ai/sdk";
const anthropic = new Anthropic();
const response = await anthropic.messages.create({
model: "claude-opus-4-6",
max\_tokens: 1024,
tools: [
{
type: "text\_editor\_20250728",
name: "str\_replace\_based\_edit\_tool"
}
],
messages: [
{
role: "user",
content: "There's a syntax error in my primes.py file. Can you help me fix it?"
}
]
});
console.log(response);
```
```java Java hidelines={1..5,7..8,-1..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.Model;
import com.anthropic.models.messages.ToolTextEditor20250728;
void main() {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
ToolTextEditor20250728 editorTool =
ToolTextEditor20250728.builder().build();
MessageCreateParams params = MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(1024)
.addTool(editorTool)
.addUserMessage("There's a syntax error in my primes.py file. Can you help me fix it?")
.build();
Message message = client.messages().create(params);
IO.println(message);
}
```
Claude uses the text editor tool first to view the file:
```json
{
"id": "msg\_01XAbCDeFgHiJkLmNoPQrStU",
"model": "claude-opus-4-6",
"stop\_reason": "tool\_use",
"role": "assistant",
"content": [
{
"type": "text",
"text": "I'll help you fix the syntax error in your primes.py file. First, let me take a look at the file to identify the issue."
},
{
"type": "tool\_use",
"id": "toolu\_01AbCdEfGhIjKlMnOpQrStU",
"name": "str\_replace\_based\_edit\_tool",
"input": {
"command": "view",
"path": "primes.py"
}
}
]
}
```
Your application should then read the file and return its contents to Claude:
```bash Shell
curl https://api.anthropic.com/v1/messages \
-H "content-type: application/json" \
-H "x-api-key: $ANTHROPIC\_API\_KEY" \
-H "anthropic-version: 2023-06-01" \
-d '{
"model": "claude-opus-4-6",
"max\_tokens": 1024,
"tools": [
{
"type": "text\_editor\_20250728",
"name": "str\_replace\_based\_edit\_tool"
}
],
"messages": [
{
"role": "user",
"content": "There'\''s a syntax error in my primes.py file. Can you help me fix it?"
},
{
"role": "assistant",
"content": [
{
"type": "text",
"text": "I'\''ll help you fix the syntax error in your primes.py file. First, let me take a look at the file to identify the issue."
},
{
"type": "tool\_use",
"id": "toolu\_01AbCdEfGhIjKlMnOpQrStU",
"name": "str\_replace\_based\_edit\_tool",
"input": {
"command": "view",
"path": "primes.py"
}
}
]
},
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01AbCdEfGhIjKlMnOpQrStU",
"content": "1: def is\_prime(n):\n2: \"\"\"Check if a number is prime.\"\"\"\n3: if n <= 1:\n4: return False\n5: if n <= 3:\n6: return True\n7: if n % 2 == 0 or n % 3 == 0:\n8: return False\n9: i = 5\n10: while i \* i <= n:\n11: if n % i == 0 or n % (i + 2) == 0:\n12: return False\n13: i += 6\n14: return True\n15: \n16: def get\_primes(limit):\n17: \"\"\"Generate a list of prime numbers up to the given limit.\"\"\"\n18: primes = []\n19: for num in range(2, limit + 1)\n20: if is\_prime(num):\n21: primes.append(num)\n22: return primes\n23: \n24: def main():\n25: \"\"\"Main function to demonstrate prime number generation.\"\"\"\n26: limit = 100\n27: prime\_list = get\_primes(limit)\n28: print(f\"Prime numbers up to {limit}:\")\n29: print(prime\_list)\n30: print(f\"Found {len(prime\_list)} prime numbers.\")\n31: \n32: if \_\_name\_\_ == \"\_\_main\_\_\":\n33: main()"
}
]
}
]
}'
```
```python Python
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
tools=[{"type": "text\_editor\_20250728", "name": "str\_replace\_based\_edit\_tool"}],
messages=[
{
"role": "user",
"content": "There's a syntax error in my primes.py file. Can you help me fix it?",
},
{
"role": "assistant",
"content": [
{
"type": "text",
"text": "I'll help you fix the syntax error in your primes.py file. First, let me take a look at the file to identify the issue.",
},
{
"type": "tool\_use",
"id": "toolu\_01AbCdEfGhIjKlMnOpQrStU",
"name": "str\_replace\_based\_edit\_tool",
"input": {"command": "view", "path": "primes.py"},
},
],
},
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01AbCdEfGhIjKlMnOpQrStU",
"content": '1: def is\_prime(n):\n2: """Check if a number is prime."""\n3: if n <= 1:\n4: return False\n5: if n <= 3:\n6: return True\n7: if n % 2 == 0 or n % 3 == 0:\n8: return False\n9: i = 5\n10: while i \* i <= n:\n11: if n % i == 0 or n % (i + 2) == 0:\n12: return False\n13: i += 6\n14: return True\n15: \n16: def get\_primes(limit):\n17: """Generate a list of prime numbers up to the given limit."""\n18: primes = []\n19: for num in range(2, limit + 1)\n20: if is\_prime(num):\n21: primes.append(num)\n22: return primes\n23: \n24: def main():\n25: """Main function to demonstrate prime number generation."""\n26: limit = 100\n27: prime\_list = get\_primes(limit)\n28: print(f"Prime numbers up to {limit}:")\n29: print(prime\_list)\n30: print(f"Found {len(prime\_list)} prime numbers.")\n31: \n32: if \_\_name\_\_ == "\_\_main\_\_":\n33: main()',
}
],
},
],
)
print(response)
```
```typescript TypeScript hidelines={1..2}
import Anthropic from "@anthropic-ai/sdk";
const anthropic = new Anthropic();
const response = await anthropic.messages.create({
model: "claude-opus-4-6",
max\_tokens: 1024,
tools: [
{
type: "text\_editor\_20250728",
name: "str\_replace\_based\_edit\_tool"
}
],
messages: [
{
role: "user",
content: "There's a syntax error in my primes.py file. Can you help me fix it?"
},
{
role: "assistant",
content: [
{
type: "text",
text: "I'll help you fix the syntax error in your primes.py file. First, let me take a look at the file to identify the issue."
},
{
type: "tool\_use",
id: "toolu\_01AbCdEfGhIjKlMnOpQrStU",
name: "str\_replace\_based\_edit\_tool",
input: {
command: "view",
path: "primes.py"
}
}
]
},
{
role: "user",
content: [
{
type: "tool\_result",
tool\_use\_id: "toolu\_01AbCdEfGhIjKlMnOpQrStU",
content:
'1: def is\_prime(n):\n2: """Check if a number is prime."""\n3: if n <= 1:\n4: return False\n5: if n <= 3:\n6: return True\n7: if n % 2 == 0 or n % 3 == 0:\n8: return False\n9: i = 5\n10: while i \* i <= n:\n11: if n % i == 0 or n % (i + 2) == 0:\n12: return False\n13: i += 6\n14: return True\n15: \n16: def get\_primes(limit):\n17: """Generate a list of prime numbers up to the given limit."""\n18: primes = []\n19: for num in range(2, limit + 1)\n20: if is\_prime(num):\n21: primes.append(num)\n22: return primes\n23: \n24: def main():\n25: """Main function to demonstrate prime number generation."""\n26: limit = 100\n27: prime\_list = get\_primes(limit)\n28: print(f"Prime numbers up to {limit}:")\n29: print(prime\_list)\n30: print(f"Found {len(prime\_list)} prime numbers.")\n31: \n32: if \_\_name\_\_ == "\_\_main\_\_":\n33: main()'
}
]
}
]
});
console.log(response);
```
```java Java hidelines={1..9,11..16,-2..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.core.JsonValue;
import com.anthropic.models.messages.ContentBlockParam;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.Model;
import com.anthropic.models.messages.TextBlockParam;
import com.anthropic.models.messages.ToolResultBlockParam;
import com.anthropic.models.messages.ToolTextEditor20250728;
import com.anthropic.models.messages.ToolUseBlockParam;
import java.util.List;
public class TextEditorToolResultExample {
public static void main(String[] args) {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
MessageCreateParams params = MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(1024)
.addTool(ToolTextEditor20250728.builder().build())
.addUserMessage("There's a syntax error in my primes.py file. Can you help me fix it?")
.addAssistantMessageOfBlockParams(
List.of(
ContentBlockParam.ofText(
TextBlockParam.builder()
.text("I'll help you fix the syntax error in your primes.py file. First, let me take a look at the file to identify the issue.")
.build()
),
ContentBlockParam.ofToolUse(
ToolUseBlockParam.builder()
.id("toolu\_01AbCdEfGhIjKlMnOpQrStU")
.name("str\_replace\_based\_edit\_tool")
.input(
ToolUseBlockParam.Input.builder()
.putAdditionalProperty("command", JsonValue.from("view"))
.putAdditionalProperty("path", JsonValue.from("primes.py"))
.build()
)
.build()
)
)
)
.addUserMessageOfBlockParams(
List.of(
ContentBlockParam.ofToolResult(
ToolResultBlockParam.builder()
.toolUseId("toolu\_01AbCdEfGhIjKlMnOpQrStU")
.content("1: def is\_prime(n):\n2: \"\"\"Check if a number is prime.\"\"\"\n3: if n <= 1:\n4: return False\n5: if n <= 3:\n6: return True\n7: if n % 2 == 0 or n % 3 == 0:\n8: return False\n9: i = 5\n10: while i \* i <= n:\n11: if n % i == 0 or n % (i + 2) == 0:\n12: return False\n13: i += 6\n14: return True\n15: \n16: def get\_primes(limit):\n17: \"\"\"Generate a list of prime numbers up to the given limit.\"\"\"\n18: primes = []\n19: for num in range(2, limit + 1)\n20: if is\_prime(num):\n21: primes.append(num)\n22: return primes\n23: \n24: def main():\n25: \"\"\"Main function to demonstrate prime number generation.\"\"\"\n26: limit = 100\n27: prime\_list = get\_primes(limit)\n28: print(f\"Prime numbers up to {limit}:\")\n29: print(prime\_list)\n30: print(f\"Found {len(prime\_list)} prime numbers.\")\n31: \n32: if \_\_name\_\_ == \"\_\_main\_\_\":\n33: main()")
.build()
)
)
)
.build();
Message message = client.messages().create(params);
System.out.println(message);
}
}
```

\*\*Line numbers\*\*
In the example above, the `view` tool result includes file contents with line numbers prepended to each line (e.g., "1: def is\_prime(n):"). Line numbers are not required, but they are essential for successfully using the `view\_range` parameter to examine specific sections of files and the `insert\_line` parameter to add content at precise locations.
Claude identifies the syntax error and uses the `str\_replace` command to fix it:
```json
{
"id": "msg\_01VwXyZAbCdEfGhIjKlMnO",
"model": "claude-opus-4-6",
"stop\_reason": "tool\_use",
"role": "assistant",
"content": [
{
"type": "text",
"text": "I found the syntax error in your primes.py file. In the `get\_primes` function, there is a missing colon (:) at the end of the for loop line. Let me fix that for you."
},
{
"type": "tool\_use",
"id": "toolu\_01PqRsTuVwXyZAbCdEfGh",
"name": "str\_replace\_based\_edit\_tool",
"input": {
"command": "str\_replace",
"path": "primes.py",
"old\_str": " for num in range(2, limit + 1)",
"new\_str": " for num in range(2, limit + 1):"
}
}
]
}
```
Your application should then make the edit and return the result:
```python Python
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
tools=[{"type": "text\_editor\_20250728", "name": "str\_replace\_based\_edit\_tool"}],
messages=[
# Previous messages...
{
"role": "assistant",
"content": [
{
"type": "text",
"text": "I found the syntax error in your primes.py file. In the `get\_primes` function, there is a missing colon (:) at the end of the for loop line. Let me fix that for you.",
},
{
"type": "tool\_use",
"id": "toolu\_01PqRsTuVwXyZAbCdEfGh",
"name": "str\_replace\_based\_edit\_tool",
"input": {
"command": "str\_replace",
"path": "primes.py",
"old\_str": " for num in range(2, limit + 1)",
"new\_str": " for num in range(2, limit + 1):",
},
},
],
},
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01PqRsTuVwXyZAbCdEfGh",
"content": "Successfully replaced text at exactly one location.",
}
],
},
],
)
print(response)
```
```typescript TypeScript
const response = await client.messages.create({
model: "claude-opus-4-6",
max\_tokens: 1024,
tools: [
{
type: "text\_editor\_20250728",
name: "str\_replace\_based\_edit\_tool"
}
],
messages: [
// Previous messages...
{
role: "assistant",
content: [
{
type: "text",
text: "I found the syntax error in your primes.py file. In the `get\_primes` function, there is a missing colon (:) at the end of the for loop line. Let me fix that for you."
},
{
type: "tool\_use",
id: "toolu\_01PqRsTuVwXyZAbCdEfGh",
name: "str\_replace\_based\_edit\_tool",
input: {
command: "str\_replace",
path: "primes.py",
old\_str: " for num in range(2, limit + 1)",
new\_str: " for num in range(2, limit + 1):"
}
}
]
},
{
role: "user",
content: [
{
type: "tool\_result",
tool\_use\_id: "toolu\_01PqRsTuVwXyZAbCdEfGh",
content: "Successfully replaced text at exactly one location."
}
]
}
]
});
console.log(response);
```
```java Java hidelines={1..9,11..16,-2..}
import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.core.JsonValue;
import com.anthropic.models.messages.ContentBlockParam;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.Model;
import com.anthropic.models.messages.TextBlockParam;
import com.anthropic.models.messages.ToolResultBlockParam;
import com.anthropic.models.messages.ToolTextEditor20250728;
import com.anthropic.models.messages.ToolUseBlockParam;
import java.util.List;
public class TextEditorConversationExample {
public static void main(String[] args) {
AnthropicClient client = AnthropicOkHttpClient.fromEnv();
MessageCreateParams params = MessageCreateParams.builder()
.model(Model.CLAUDE\_OPUS\_4\_6)
.maxTokens(1024)
.addTool(ToolTextEditor20250728.builder().build())
// Previous messages would go here
.addAssistantMessageOfBlockParams(
List.of(
ContentBlockParam.ofText(
TextBlockParam.builder()
.text(
"I found the syntax error in your primes.py file. In the `get\_primes` function, there is a missing colon (:) at the end of the for loop line. Let me fix that for you."
)
.build()
),
ContentBlockParam.ofToolUse(
ToolUseBlockParam.builder()
.id("toolu\_01PqRsTuVwXyZAbCdEfGh")
.name("str\_replace\_based\_edit\_tool")
.input(
ToolUseBlockParam.Input.builder()
.putAdditionalProperty("command", JsonValue.from("str\_replace"))
.putAdditionalProperty("path", JsonValue.from("primes.py"))
.putAdditionalProperty(
"old\_str",
JsonValue.from(" for num in range(2, limit + 1)")
)
.putAdditionalProperty(
"new\_str",
JsonValue.from(" for num in range(2, limit + 1):")
)
.build()
)
.build()
)
)
)
.addUserMessageOfBlockParams(
List.of(
ContentBlockParam.ofToolResult(
ToolResultBlockParam.builder()
.toolUseId("toolu\_01PqRsTuVwXyZAbCdEfGh")
.content("Successfully replaced text at exactly one location.")
.build()
)
)
)
.build();
Message message = client.messages().create(params);
System.out.println(message);
}
}
```
Finally, Claude provides a complete explanation of the fix:
```json
{
"id": "msg\_01IjKlMnOpQrStUvWxYzAb",
"model": "claude-opus-4-6",
"stop\_reason": "end\_turn",
"role": "assistant",
"content": [
{
"type": "text",
"text": "I've fixed the syntax error in your primes.py file. The issue was in the `get\_primes` function at line 19. There was a missing colon (:) at the end of the for loop line.\n\nHere's what I changed:\n\nFrom:\n```python\nfor num in range(2, limit + 1)\n```\n\nTo:\n```python\nfor num in range(2, limit + 1):\n```\n\nIn Python, a colon is required at the end of statements that start a new code block, such as for loops, if statements, function definitions, etc. Without the colon, Python raises a syntax error because it doesn't know where the code block begins.\n\nYour code should now run correctly. The function will properly generate a list of prime numbers up to the specified limit."
}
]
}
```
## Implement the text editor tool
The text editor tool is implemented as a schema-less tool. When using this tool, you don't need to provide an input schema as with other tools; the schema is built into Claude's model and can't be modified.
The tool type is `type: "text\_editor\_20250728"` for Claude 4 models.

Create helper functions to handle file operations like reading, writing, and modifying files. Consider implementing backup functionality to recover from mistakes.

Create a function that processes tool calls from Claude based on the command type:
```python
def handle\_editor\_tool(tool\_call):
input\_params = tool\_call.input
command = input\_params.get("command", "")
file\_path = input\_params.get("path", "")
if command == "view":
# Read and return file contents
pass
elif command == "str\_replace":
# Replace text in file
pass
elif command == "create":
# Create new file
pass
elif command == "insert":
# Insert text at location
pass
```

Add validation and security checks:
- Validate file paths to prevent directory traversal
- Create backups before making changes
- Handle errors gracefully
- Implement permissions checks

Extract and handle tool calls from Claude's responses:
```python hidelines={1..15}
from types import SimpleNamespace as \_SN
response = \_SN(
content=[
\_SN(
type="tool\_use", name="str\_replace\_based\_edit\_tool", input={}, id="toolu\_01"
)
]
)
def handle\_editor\_tool(tc):
return "ok"
# Process tool use in Claude's response
for content in response.content:
if content.type == "tool\_use":
# Execute the tool based on command
result = handle\_editor\_tool(content)
# Return result to Claude
tool\_result = {
"type": "tool\_result",
"tool\_use\_id": content.id,
"content": result,
}
```

When implementing the text editor tool, keep in mind:
1. \*\*Security:\*\* The tool has access to your local filesystem, so implement proper security measures.
2. \*\*Backup:\*\* Always create backups before allowing edits to important files.
3. \*\*Validation:\*\* Validate all inputs to prevent unintended changes.
4. \*\*Unique matching:\*\* Make sure replacements match exactly one location to avoid unintended edits.
### Handle errors
When using the text editor tool, various errors may occur. Here is guidance on how to handle them:

If Claude tries to view or modify a file that doesn't exist, return an appropriate error message in the `tool\_result`:
```json
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01A09q90qw90lq917835lq9",
"content": "Error: File not found",
"is\_error": true
}
]
}
```

If Claude's `str\_replace` command matches multiple locations in the file, return an appropriate error message:
```json
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01A09q90qw90lq917835lq9",
"content": "Error: Found 3 matches for replacement text. Please provide more context to make a unique match.",
"is\_error": true
}
]
}
```

If Claude's `str\_replace` command doesn't match any text in the file, return an appropriate error message:
```json
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01A09q90qw90lq917835lq9",
"content": "Error: No match found for replacement. Please check your text and try again.",
"is\_error": true
}
]
}
```

If there are permission issues with creating, reading, or modifying files, return an appropriate error message:
```json
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01A09q90qw90lq917835lq9",
"content": "Error: Permission denied. Cannot write to file.",
"is\_error": true
}
]
}
```

### Follow implementation best practices

When asking Claude to fix or modify code, be specific about what files need to be examined or what issues need to be addressed. Clear context helps Claude identify the right files and make appropriate changes.
\*\*Less helpful prompt\*\*: "Can you fix my code?"
\*\*Better prompt\*\*: "There's a syntax error in my primes.py file that prevents it from running. Can you fix it?"

Specify file paths clearly when needed, especially if you're working with multiple files or files in different directories.
\*\*Less helpful prompt\*\*: "Review my helper file"
\*\*Better prompt\*\*: "Can you check my utils/helpers.py file for any performance issues?"

Implement a backup system in your application that creates copies of files before allowing Claude to edit them, especially for important or production code.
```python hidelines={1}
import os
def backup\_file(file\_path):
"""Create a backup of a file before editing."""
backup\_path = f"{file\_path}.backup"
if os.path.exists(file\_path):
with open(file\_path, "r") as src, open(backup\_path, "w") as dst:
dst.write(src.read())
```

The `str\_replace` command requires an exact match for the text to be replaced. Your application should ensure that there is exactly one match for the old text or provide appropriate error messages.
```python
def safe\_replace(file\_path, old\_text, new\_text):
"""Replace text only if there's exactly one match."""
with open(file\_path, "r") as f:
content = f.read()
count = content.count(old\_text)
if count == 0:
return "Error: No match found"
elif count > 1:
return f"Error: Found {count} matches"
else:
new\_content = content.replace(old\_text, new\_text)
with open(file\_path, "w") as f:
f.write(new\_content)
return "Successfully replaced text"
```

After Claude makes changes to a file, verify the changes by running tests or checking that the code still works as expected.
```python
def verify\_changes(file\_path):
"""Run tests or checks after making changes."""
try:
# For Python files, check for syntax errors
if file\_path.endswith(".py"):
import ast
with open(file\_path, "r") as f:
ast.parse(f.read())
return "Syntax check passed"
except Exception as e:
return f"Verification failed: {str(e)}"
```

---
## Pricing and token usage
The text editor tool uses the same pricing structure as other tools used with Claude. It follows the standard input and output token pricing based on the Claude model you're using.
In addition to the base tokens, the following additional input tokens are needed for the text editor tool:
| Tool | Additional input tokens |
| ----------------------------------------- | --------------------------------------- |
| `text\_editor\_20250429` (Claude 4.x) | 700 tokens |
| `text\_editor\_20250124` (Claude Sonnet 3.7 ([deprecated](/docs/en/about-claude/model-deprecations))) | 700 tokens |
For more detailed information about tool pricing, see [Tool use pricing](/docs/en/agents-and-tools/tool-use/overview#pricing).
## Integrate the text editor tool with other tools
The text editor tool can be used alongside other Claude tools. When combining tools, ensure you:
- Match the tool version with the model you're using
- Account for the additional token usage for all tools included in your request
## Change log
| Date | Version | Changes |
| ---- | ------- | ------- |
| July 28, 2025 | `text\_editor\_20250728` | Release of an updated text editor Tool that fixes some issues and adds an optional `max\_characters` parameter. It is otherwise identical to `text\_editor\_20250429`. |
| April 29, 2025 | `text\_editor\_20250429` | Release of the text editor Tool for Claude 4. This version removes the `undo\_edit` command but maintains all other capabilities. The tool name has been updated to reflect its str\_replace-based architecture. |
| March 13, 2025 | `text\_editor\_20250124` | Introduction of standalone text editor Tool documentation. This version is optimized for Claude Sonnet 3.7 but has identical capabilities to the previous version. |
| October 22, 2024 | `text\_editor\_20241022` | Initial release of the text editor Tool with Claude Sonnet 3.5 ([retired](/docs/en/about-claude/model-deprecations)). Provides capabilities for viewing, creating, and editing files through the `view`, `create`, `str\_replace`, `insert`, and `undo\_edit` commands. |
## Next steps
Here are some ideas for how to use the text editor tool in more convenient and powerful ways:
- \*\*Integrate with your development workflow\*\*: Build the text editor tool into your development tools or IDE
- \*\*Create a code review system\*\*: Have Claude review your code and make improvements
- \*\*Build a debugging assistant\*\*: Create a system where Claude can help you diagnose and fix issues in your code
- \*\*Implement file format conversion\*\*: Let Claude help you convert files from one format to another
- \*\*Automate documentation\*\*: Set up workflows for Claude to automatically document your code
The text editor tool enables Claude to work directly with your codebase, supporting workflows from debugging to automated documentation.

Learn how to implement tool workflows for use with Claude.

Execute shell commands with Claude.