---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Memory

Claude Code provides two complementary memory systems that carry knowledge across sessions:

- **CLAUDE.md files**: instructions you write to give Claude persistent context
- **Auto memory**: notes Claude writes itself based on corrections and preferences

## Memory System Comparison

| Aspect | CLAUDE.md files | Auto memory |
|--------|----------------|-------------|
| **Author** | You | Claude |
| **Content** | Instructions and rules | Learnings and patterns |
| **Scope** | Project, user, or org | Per working tree |
| **Loading** | Every session (full content) | Every session (first 200 lines/25KB) |
| **Use for** | Coding standards, workflows, project architecture | Build commands, debugging insights, discovered preferences |

## CLAUDE.md Files

### File Locations and Scope

CLAUDE.md files can be placed at different levels with specific precedence:

1. **Managed policy** (organization-wide):
   - macOS: `/Library/Application Support/ClaudeCode/CLAUDE.md`
   - Linux/WSL: `/etc/claude-code/CLAUDE.md` 
   - Windows: `C:\Program Files\ClaudeCode\CLAUDE.md`

2. **Project instructions** (team-shared):
   - `./CLAUDE.md` or `./.claude/CLAUDE.md`

3. **User instructions** (personal, all projects):
   - `~/.claude/CLAUDE.md`

4. **Local instructions** (personal, current project only):
   - `./CLAUDE.local.md` (add to `.gitignore`)

### Writing Effective Instructions

**Size**: Target under 200 lines per file. Longer files consume more context and reduce adherence.

**Structure**: Use markdown headers and bullets. Organized sections are easier for Claude to follow than dense paragraphs.

**Specificity**: Write concrete, verifiable instructions:
- ✅ "Use 2-space indentation"
- ❌ "Format code properly"
- ✅ "Run `npm test` before committing"
- ❌ "Test your changes"

**Consistency**: Review periodically to remove outdated or conflicting instructions.

### File Imports

CLAUDE.md files can import additional content using `@path/to/import` syntax:

```markdown
See @README for project overview and @package.json for available npm commands.

# Additional Instructions
- git workflow @docs/git-instructions.md
```

### Loading Behavior

Claude Code walks up the directory tree from your working directory, loading all discovered CLAUDE.md and CLAUDE.local.md files. Files are concatenated rather than overridden, with more specific locations taking precedence.

Subdirectory CLAUDE.md files load on-demand when Claude reads files in those directories.

### Rules Organization

For larger projects, use `.claude/rules/` directory to organize instructions:

```
your-project/
├── .claude/
│   ├── CLAUDE.md
│   └── rules/
│       ├── code-style.md
│       ├── testing.md
│       └── security.md
```

#### Path-Specific Rules

Rules can be scoped to specific files using YAML frontmatter:

```yaml
---
paths:
  - "src/api/**/*.ts"
  - "**/*.{tsx,jsx}"
---

# API Development Rules
- All endpoints must include input validation
```

Supported glob patterns:
- `**/*.ts` - All TypeScript files
- `src/**/*` - All files under src/
- `*.md` - Markdown files in project root

## Auto Memory

Auto memory lets Claude accumulate knowledge without manual intervention. Claude saves notes about:
- Build commands and workflows
- Debugging insights
- Architecture decisions
- Code style preferences
- Project-specific patterns

### Configuration

Enabled by default. To disable:

```json
{
  "autoMemoryEnabled": false
}
```

Or via environment variable: `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`

### Storage Location

Each project gets its own memory directory at `~/.claude/projects/<project>/memory/`:

```
~/.claude/projects/<project>/memory/
├── MEMORY.md          # Concise index (loaded every session)
├── debugging.md       # Detailed debugging patterns
├── api-conventions.md # API design decisions
└── ...               # Other topic files
```

The `<project>` path is derived from the git repository, so all worktrees share one auto memory directory.

### Loading Behavior

Only the first 200 lines or 25KB of `MEMORY.md` loads at session start. Claude keeps this file concise by moving detailed notes into separate topic files that load on-demand.

## Memory Management

### Viewing Memory

Use `/memory` command to:
- List all loaded CLAUDE.md files
- Toggle auto memory on/off
- Open auto memory folder
- Edit memory files

### Troubleshooting

**Claude not following CLAUDE.md**:
- Verify files are loaded via `/memory`
- Make instructions more specific
- Check for conflicting rules across files
- Ensure files are in correct locations

**CLAUDE.md too large**:
- Split into multiple files with imports
- Use `.claude/rules/` for organization
- Consider path-specific rules

**Instructions lost after `/compact`**:
- CLAUDE.md survives compaction (re-read from disk)
- Add instructions to CLAUDE.md for persistence
- Conversational instructions don't persist

### Team Management

**Organization deployment**:
- Use managed policy locations for organization-wide rules
- Deploy via MDM, Group Policy, or configuration management
- Cannot be excluded by individual settings

**Excluding irrelevant CLAUDE.md files**:
Use `claudeMdExcludes` in settings for monorepos:

```json
{
  "claudeMdExcludes": [
    "**/monorepo/CLAUDE.md",
    "/home/user/monorepo/other-team/.claude/rules/**"
  ]
}
```

Patterns match against absolute paths using glob syntax.

## Related Concepts

- **Skills**: Package repeatable workflows that load on demand
- **Settings**: Configure Claude Code behavior
- **Subagents**: Can maintain their own auto memory
- **Context management**: Memory files consume context window space
- **Session management**: Memory persists across sessions

Both memory systems work together to provide persistent context while keeping the most relevant information readily available in each session.