# Modifying System Prompts

Modifying system prompts allows you to customize Claude's behavior and capabilities. There are four approaches to modifying system prompts: CLAUDE.md files, output styles, using `systemPrompt` with append, and custom system prompts.
## CLAUDE.md Files
CLAUDE.md files provide project-specific context and instructions that are automatically read by the Agent SDK when it runs in a directory. They serve as persistent "memory" for your project.
## Output Styles
Output styles are saved configurations that modify Claude's system prompt. They're stored as markdown files and can be reused across sessions and projects.
## Using `systemPrompt` with Append
You can use the Claude Code preset with an `append` property to add your custom instructions while preserving all built-in functionality.
## Custom System Prompts
You can provide a custom string as `systemPrompt` to replace the default entirely with your own instructions.
## Comparison of Approaches
| Feature | CLAUDE.md | Output Styles | `systemPrompt` with append | Custom `systemPrompt` |
| --- | --- | --- | --- | --- |
| Persistence | Per-project file | Saved as files | Session only | Session only |
| Reusability | Per-project | Across projects | Code duplication | Code duplication |
| Management | On filesystem | CLI + files | In code | In code |
| Default tools | Preserved | Preserved | Preserved | Lost (unless included) |
| Built-in safety | Maintained | Maintained | Maintained | Must be added |
| Environment context | Automatic | Automatic | Automatic | Must be provided |
| Customization level | Additions only | Replace default | Additions only | Complete control |
| Version control | With project | Yes | With code | With code |
| Scope | Project-specific | User or project | Code session | Code session |
## Use Cases and Best Practices
### When to use CLAUDE.md
* Project-specific coding standards and conventions
* Documenting project structure and architecture
* Listing common commands (build, test, deploy)
* Team-shared context that should be version controlled
* Instructions that apply to all SDK usage in a project
### When to use Output Styles
* Persistent behavior changes across sessions
* Team-shared configurations
* Specialized assistants (code reviewer, data scientist, DevOps)
* Complex prompt modifications that need versioning
### When to use `systemPrompt` with Append
* Adding specific coding standards or preferences
* Customizing output formatting
* Adding domain-specific knowledge
* Modifying response verbosity
* Enhancing Claude Code's default behavior without losing tool instructions
### When to use Custom `systemPrompt`
* Complete control over Claude's behavior
* Specialized single-session tasks
* Testing new prompt strategies
* Situations where default tools aren't needed
* Building specialized agents with unique behavior
## Combining Approaches
You can combine these methods for maximum flexibility.