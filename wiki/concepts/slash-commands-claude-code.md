---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Skills

Claude Code Skills are custom commands that extend Claude's capabilities by providing specialized instructions and workflows. Skills follow the [Agent Skills](https://agentskills.io) open standard and can be invoked manually with slash commands (e.g., `/deploy`) or triggered automatically by Claude when relevant to the conversation.

## Architecture

Skills are defined in `SKILL.md` files within a directory structure:

```
skill-name/
├── SKILL.md           # Main instructions (required)
├── template.md        # Optional template files
├── examples/          # Example outputs
└── scripts/           # Executable scripts
```

### Skill Locations

Skills can be deployed at different scopes:
- **Enterprise**: Organization-wide via managed settings
- **Personal**: `~/.claude/skills/` (available across all projects)
- **Project**: `.claude/skills/` (project-specific)
- **Plugin**: Distributed as part of plugins

## Configuration

Skills are configured using YAML frontmatter in `SKILL.md`:

```yaml
---
name: deploy
description: Deploy the application to production
disable-model-invocation: true
allowed-tools: Bash Git
context: fork
---

Deploy the application:
1. Run tests
2. Build application
3. Deploy to target
```

### Key Frontmatter Fields

- **name**: Slash command identifier (becomes `/name`)
- **description**: When Claude should use this skill
- **disable-model-invocation**: Prevent automatic triggering
- **user-invocable**: Control menu visibility
- **allowed-tools**: Tools available without permission prompts
- **context**: Set to `fork` for subagent execution
- **paths**: Glob patterns for file-specific activation

## Invocation Control

Skills support granular control over who can invoke them:

- **Default**: Both user and Claude can invoke
- **Manual only**: `disable-model-invocation: true` - only user can trigger
- **Automatic only**: `user-invocable: false` - only Claude can trigger

This enables different patterns:
- **Reference skills**: Background knowledge Claude applies automatically
- **Action skills**: Explicit workflows triggered by users
- **Contextual skills**: Auto-triggered based on file patterns or conversation context

## Dynamic Features

### Argument Passing

Skills accept arguments via placeholders:
- `$ARGUMENTS` - all arguments
- `$ARGUMENTS[N]` or `$N` - specific arguments by index
- `${CLAUDE_SESSION_ID}` - current session identifier
- `${CLAUDE_SKILL_DIR}` - skill directory path

### Shell Execution

Skills support dynamic context injection through shell commands:

```markdown
## Pull Request Analysis
- Current diff: !`git diff HEAD~1`
- Modified files: !`git diff --name-only HEAD~1`

Analyze these changes...
```

Commands execute before Claude sees the content, providing live data.

### Subagent Execution

With `context: fork`, skills run in isolated subagent contexts:

```yaml
---
name: research
context: fork
agent: Explore
---

Research $ARGUMENTS thoroughly using read-only tools.
```

## Bundled Skills

Claude Code ships with several powerful bundled skills:

- **`/batch`**: Orchestrate large-scale parallel changes across codebases
- **`/claude-api`**: Load Claude API documentation and examples
- **`/debug`**: Enable debug logging and troubleshoot issues
- **`/loop`**: Run prompts on scheduled intervals
- **`/simplify`**: Review and optimize recently changed code

## Integration Patterns

### Visual Output Generation

Skills can bundle scripts that generate interactive HTML visualizations:

```python
# In skills/visualizer/scripts/generate.py
import json
from pathlib import Path

def create_interactive_chart(data):
    # Generate self-contained HTML with embedded data
    html = f"""<!DOCTYPE html>
    <script>const data = {json.dumps(data)};</script>
    <!-- Interactive visualization code -->
    """
    Path('output.html').write_text(html)
```

### Tool Integration

Skills can specify allowed tools to streamline workflows:

```yaml
allowed-tools: Read Grep Glob Git Bash(npm *)
```

This grants pre-approved access to specific tools when the skill is active.

### Enterprise Deployment

Skills support managed deployment through enterprise settings:

```json
{
  "managedSkills": {
    "compliance-checker": {
      "source": "internal-registry",
      "version": "1.2.0",
      "enforced": true
    }
  }
}
```

## Security Considerations

- Shell execution can be disabled via `disableSkillShellExecution`
- Tool access is governed by permission systems
- Subagent execution provides isolation for potentially risky operations
- Enterprise skills can override user-defined skills

## Related Concepts

- **Hooks**: Event-driven automation around skill lifecycle
- **Subagents**: Specialized execution contexts for skills
- **Model Context Protocol**: Standardized tool integration
- **Prompt Engineering**: Crafting effective skill instructions

Skills represent a powerful extension mechanism that bridges the gap between general AI capabilities and domain-specific workflows, enabling organizations to codify institutional knowledge and automate complex development tasks.