# File Checkpointing

File checkpointing is a mechanism in the Claude Agent SDK that tracks file modifications during agent sessions and allows restoring files to previous states. It provides version control for agent-driven file operations.

## Overview

File checkpointing creates backups of files before the agent modifies them through specific tools. Each user message in the conversation creates a checkpoint with a UUID that serves as a restore point. This enables:

- **Undo unwanted changes** by restoring files to known good states
- **Explore alternatives** by restoring to a checkpoint and trying different approaches
- **Recover from errors** when the agent makes incorrect modifications

## Tracked Operations

Checkpointing only captures changes made through specific built-in tools:

- **Write**: Creates new files or overwrites existing files
- **Edit**: Makes targeted edits to specific parts of files
- **NotebookEdit**: Modifies cells in Jupyter notebooks (`.ipynb` files)

Changes made through Bash commands (`echo > file.txt`, `sed -i`, etc.) are not tracked by the checkpoint system.

## Architecture

The checkpoint system maintains:

- Files created during the session
- Files modified during the session
- Original content of modified files at each checkpoint

When rewinding to a checkpoint:

- Created files are deleted
- Modified files are restored to their content at that point
- The conversation history remains intact (only file state changes)

## Implementation Pattern

The basic workflow involves three steps:

### 1. Enable Checkpointing

Configure SDK options to track file changes:

```python
options = ClaudeAgentOptions(
    enable_file_checkpointing=True,
    permission_mode="acceptEdits",
    extra_args={"replay-user-messages": None}
)
```

The `replay-user-messages` option is required to receive checkpoint UUIDs in the response stream.

### 2. Capture Checkpoint Data

Extract checkpoint UUIDs and session IDs from the response stream:

```python
checkpoint_id = None
session_id = None

async for message in client.receive_response():
    if isinstance(message, UserMessage) and message.uuid:
        checkpoint_id = message.uuid
    if isinstance(message, ResultMessage):
        session_id = message.session_id
```

The first user message UUID serves as the initial restore point. Subsequent user messages create additional checkpoints.

### 3. Rewind Files

Restore files by resuming the session with an empty prompt:

```python
async with ClaudeSDKClient(
    ClaudeAgentOptions(enable_file_checkpointing=True, resume=session_id)
) as client:
    await client.query("")  # Empty prompt opens connection
    async for message in client.receive_response():
        await client.rewind_files(checkpoint_id)
        break
```

## Common Patterns

### Checkpoint Before Risky Operations

Keep only the most recent checkpoint, updating it before each agent turn:

```python
safe_checkpoint = None

async for message in client.receive_response():
    if isinstance(message, UserMessage) and message.uuid:
        safe_checkpoint = message.uuid  # Overwrites previous
    
    if your_revert_condition and safe_checkpoint:
        await client.rewind_files(safe_checkpoint)
        break
```

This pattern enables immediate rewind during processing without waiting for session completion.

### Multiple Restore Points

Store all checkpoint UUIDs with metadata for selective restoration:

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Checkpoint:
    id: str
    description: str
    timestamp: datetime

checkpoints = []

async for message in client.receive_response():
    if isinstance(message, UserMessage) and message.uuid:
        checkpoints.append(Checkpoint(
            id=message.uuid,
            description=f"After turn {len(checkpoints) + 1}",
            timestamp=datetime.now()
        ))
```

This enables rewinding to any intermediate state, not just the beginning.

## Limitations

- **Tool restriction**: Only tracks Write/Edit/NotebookEdit tools; Bash commands are not captured
- **Session scope**: Checkpoints are tied to the session that created them
- **File content only**: Directory operations (create, move, delete) are not tracked
- **Local files only**: Remote or network files are not supported

## Relationship to Conversation State

File rewinding restores files on disk but does not rewind the conversation itself. The conversation history and context remain intact after calling `rewindFiles()`. This means:

- The agent remembers all previous turns
- You can continue the conversation after rewinding
- The agent sees the restored file state in subsequent operations

## Technical Requirements

**SDK versions**: File checkpointing requires recent SDK versions:
- Python: `pip install --upgrade claude-agent-sdk`
- TypeScript: `npm install @anthropic-ai/claude-agent-sdk@latest`

**Configuration**: Must set both `enable_file_checkpointing=True` and `extra_args={"replay-user-messages": None}` to receive checkpoint UUIDs.

## See Also

- [[sessions]]: Required for resuming and rewinding after stream completion
- [[permissions]]: Controls which tools Claude can use and how file modifications are approved
- [[claude-agent-sdk]]: Parent framework providing checkpointing functionality
- [[version-control]]: Traditional file versioning compared to agent checkpointing