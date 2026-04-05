---
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/bash-tool.md
ingested_at: 2026-04-05T11:00:38.249253+00:00
file_type: url
word_count: 1539
compiled: true
compiled_at: 2026-04-05T11:10:54.432756+00:00
---

# [no-title]

# Bash tool
---
This feature is eligible for [Zero Data Retention (ZDR)](/docs/en/build-with-claude/api-and-data-retention). When your organization has a ZDR arrangement, data sent through this feature is not stored after the API response is returned.
The bash tool enables Claude to execute shell commands in a persistent bash session, allowing system operations, script execution, and command-line automation. Shell access is a foundational agent capability. On [Terminal-Bench 2.0](https://github.com/terminal-bench/terminal-bench), a benchmark that evaluates real-world terminal tasks using shell-only validation, Claude shows strong performance gains with access to a persistent bash session.
## Overview
The bash tool provides Claude with:
- Persistent bash session that maintains state
- Ability to run any shell command
- Access to environment variables and working directory
- Command chaining and scripting capabilities
For model support, see the [Tool reference](/docs/en/agents-and-tools/tool-use/tool-reference).
## Use cases
- \*\*Development workflows:\*\* Run build commands, tests, and development tools
- \*\*System automation:\*\* Execute scripts, manage files, automate tasks
- \*\*Data processing:\*\* Process files, run analysis scripts, manage datasets
- \*\*Environment setup:\*\* Install packages, configure environments
## Quick start
```python Python
import anthropic
client = anthropic.Anthropic()
response = client.messages.create(
model="claude-opus-4-6",
max\_tokens=1024,
tools=[{"type": "bash\_20250124", "name": "bash"}],
messages=[
{"role": "user", "content": "List all Python files in the current directory."}
],
)
print(response)
```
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
"type": "bash\_20250124",
"name": "bash"
}
],
"messages": [
{
"role": "user",
"content": "List all Python files in the current directory."
}
]
}'
```
## How it works
The bash tool maintains a persistent session:
1. Claude determines what command to run
2. You execute the command in a bash shell
3. Return the output (stdout and stderr) to Claude
4. Session state persists between commands (environment variables, working directory)
## Parameters
| Parameter | Required | Description |
|-----------|----------|-------------|
| `command` | Yes\* | The bash command to run |
| `restart` | No | Set to `true` to restart the bash session |
\*Required unless using `restart`

Run a command:
```json
{
"command": "ls -la \*.py"
}
```
Restart the session:
```json
{
"restart": true
}
```

## Example: Multi-step automation
Claude can chain commands to complete complex tasks:
```text
User request:
"Install the requests library and create a simple Python script that
fetches a joke from an API, then run it."
Claude's tool uses:
1. Install package
{"command": "pip install requests"}
2. Create script
{"command": "cat > fetch\_joke.py << 'EOF'\nimport requests\nresponse = requests.get('https://official-joke-api.appspot.com/random\_joke')\njoke = response.json()\nprint(f\"Setup: {joke['setup']}\")\nprint(f\"Punchline: {joke['punchline']}\")\nEOF"}
3. Run script
{"command": "python fetch\_joke.py"}
```
The session maintains state between commands, so files created in step 2 are available in step 3.
## Implement the bash tool
The bash tool is implemented as a schema-less tool. When using this tool, you don't need to provide an input schema as with other tools; the schema is built into Claude's model and can't be modified.

Create a persistent bash session that Claude can interact with:
```python hidelines={-2..-1}
import subprocess
import threading
import queue
class BashSession:
def \_\_init\_\_(self):
self.process = subprocess.Popen(
["/bin/bash"],
stdin=subprocess.PIPE,
stdout=subprocess.PIPE,
stderr=subprocess.PIPE,
text=True,
bufsize=0,
)
self.output\_queue = queue.Queue()
self.error\_queue = queue.Queue()
self.\_start\_readers()
def \_start\_readers(self): ...
```

Create a function to execute commands and capture output:
```python hidelines={1..2,-1}
class BashSession:
def \_read\_output(self, timeout): ...
def execute\_command(self, command):
# Send command to bash
self.process.stdin.write(command + "\n")
self.process.stdin.flush()
# Capture output with timeout
output = self.\_read\_output(timeout=10)
return output
process = None
```

Extract and execute commands from Claude's responses:
```python hidelines={1..6}
from types import SimpleNamespace as \_SN
response = \_SN(
content=[\_SN(type="tool\_use", name="bash", input={"command": "ls"}, id="toolu\_01")]
)
bash\_session = \_SN(restart=lambda: None, execute\_command=lambda c: "output")
for content in response.content:
if content.type == "tool\_use" and content.name == "bash":
if content.input.get("restart"):
bash\_session.restart()
result = "Bash session restarted"
else:
command = content.input.get("command")
result = bash\_session.execute\_command(command)
# Return result to Claude
tool\_result = {
"type": "tool\_result",
"tool\_use\_id": content.id,
"content": result,
}
```

Add validation and restrictions. Use an allowlist rather than a blocklist, since blocklists are easy to bypass. Reject shell operators so chained commands can't slip past the allowlist:
```python
import shlex
ALLOWED\_COMMANDS = {"ls", "cat", "echo", "pwd", "grep", "find", "wc", "head", "tail"}
SHELL\_OPERATORS = {"&&", "||", "|", ";", "&", ">", "<", ">>"}
def validate\_command(command):
# Allow only commands from an explicit allowlist
try:
tokens = shlex.split(command)
except ValueError:
return False, "Could not parse command"
if not tokens:
return False, "Empty command"
executable = tokens[0]
if executable not in ALLOWED\_COMMANDS:
return False, f"Command '{executable}' is not in the allowlist"
# Reject shell operators that would chain additional commands
for token in tokens[1:]:
if token in SHELL\_OPERATORS or token.startswith(("$", "`")):
return False, f"Shell operator '{token}' is not allowed"
return True, None
```
This check is a first line of defense. For stronger isolation, run validated commands with `shell=False` and pass `shlex.split(command)` as the argument list, so the shell never interprets the string.
### Handle errors
When implementing the bash tool, handle various error scenarios:

If a command takes too long to execute:
```json
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01A09q90qw90lq917835lq9",
"content": "Error: Command timed out after 30 seconds",
"is\_error": true
}
]
}
```

If a command doesn't exist:
```json
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01A09q90qw90lq917835lq9",
"content": "bash: nonexistentcommand: command not found",
"is\_error": true
}
]
}
```

If there are permission issues:
```json
{
"role": "user",
"content": [
{
"type": "tool\_result",
"tool\_use\_id": "toolu\_01A09q90qw90lq917835lq9",
"content": "bash: /root/sensitive-file: Permission denied",
"is\_error": true
}
]
}
```

### Follow implementation best practices

Implement timeouts to prevent hanging commands:
```python hidelines={1..3}
import subprocess
def execute\_with\_timeout(command, timeout=30):
try:
result = subprocess.run(
command, shell=True, capture\_output=True, text=True, timeout=timeout
)
return result.stdout + result.stderr
except subprocess.TimeoutExpired:
return f"Command timed out after {timeout} seconds"
```

Keep the bash session persistent to maintain environment variables and working directory:
```python
# Commands run in the same session maintain state
commands = [
"cd /tmp",
"echo 'Hello' > test.txt",
"cat test.txt", # This works because we're still in /tmp
]
```

Truncate very large outputs to prevent token limit issues:
```python
def truncate\_output(output, max\_lines=100):
lines = output.split("\n")
if len(lines) > max\_lines:
truncated = "\n".join(lines[:max\_lines])
return f"{truncated}\n\n... Output truncated ({len(lines)} total lines) ..."
return output
```

Keep an audit trail of executed commands:
```python
import logging
def log\_command(command, output, user\_id):
logging.info(f"User {user\_id} executed: {command}")
logging.info(f"Output: {output[:200]}...") # Log first 200 chars
```

Remove sensitive information from command outputs:
```python
def sanitize\_output(output):
# Remove potential secrets or credentials
import re
# Example: Remove AWS credentials
output = re.sub(r"aws\_access\_key\_id\s\*=\s\*\S+", "aws\_access\_key\_id=\*\*\*", output)
output = re.sub(
r"aws\_secret\_access\_key\s\*=\s\*\S+", "aws\_secret\_access\_key=\*\*\*", output
)
return output
```

## Security
The bash tool provides direct system access. Implement these essential safety measures:
- Running in isolated environments (Docker/VM)
- Implementing command filtering and allowlists
- Setting resource limits (CPU, memory, disk)
- Logging all executed commands
### Key recommendations
- Use `ulimit` to set resource constraints
- Filter dangerous commands (`sudo`, `rm -rf`, etc.)
- Run with minimal user permissions
- Monitor and log all command execution
## Pricing
The bash tool adds \*\*245 input tokens\*\* to your API calls.
Additional tokens are consumed by:
- Command outputs (stdout/stderr)
- Error messages
- Large file contents
See [tool use pricing](/docs/en/agents-and-tools/tool-use/overview#pricing) for complete pricing details.
## Common patterns
### Development workflows
- Running tests: `pytest && coverage report`
- Building projects: `npm install && npm run build`
- Git operations: `git status && git add . && git commit -m "message"`
#### Git-based checkpointing
Git serves as a structured recovery mechanism in long-running agent workflows, not just a way to save changes:
- \*\*Capture a baseline:\*\* Before any agent work begins, commit the current state. This is the known-good starting point.
- \*\*Commit per feature:\*\* Each completed feature gets its own commit. These serve as rollback points if something goes wrong later.
- \*\*Reconstruct state at session start:\*\* Read `git log` alongside a progress file to understand what has already been done and what comes next.
- \*\*Revert on failure:\*\* If work goes sideways, `git checkout` reverts to the last good commit instead of trying to debug a broken state.
### File operations
- Processing data: `wc -l \*.csv && ls -lh \*.csv`
- Searching files: `find . -name "\*.py" | xargs grep "pattern"`
- Creating backups: `tar -czf backup.tar.gz ./data`
### System tasks
- Checking resources: `df -h && free -m`
- Process management: `ps aux | grep python`
- Environment setup: `export PATH=$PATH:/new/path && echo $PATH`
## Limitations
- \*\*No interactive commands:\*\* Cannot handle `vim`, `less`, or password prompts
- \*\*No GUI applications:\*\* Command-line only
- \*\*Session scope:\*\* Bash session state is client-side. The API is stateless. Your application is responsible for maintaining the shell session between turns.
- \*\*Output limits:\*\* Large outputs may be truncated
- \*\*No streaming:\*\* Results returned after completion
## Combining with other tools
The bash tool is most powerful when combined with the [text editor](/docs/en/agents-and-tools/tool-use/text-editor-tool) and other tools.
If you're also using the [code execution tool](/docs/en/agents-and-tools/tool-use/code-execution-tool), Claude has access to two separate execution environments: your local bash session and Anthropic's sandboxed container. State is not shared between them. See [Using code execution with other execution tools](/docs/en/agents-and-tools/tool-use/code-execution-tool#using-code-execution-with-other-execution-tools) for guidance on prompting Claude to distinguish between environments.
## Next steps

Learn about tool use with Claude

View and edit text files with Claude