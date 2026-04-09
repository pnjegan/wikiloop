---
explored: false
confidence: high
wiki_role: article
---

# Skill Authoring Best Practices

Guidelines for writing effective Skills that Claude can discover and use successfully.

## Core Principles

### Conciseness is Key
The context window is a public good shared with system prompts, conversation history, other Skills' metadata, and user requests. Only metadata (name and description) loads initially — SKILL.md loads when relevant, additional files load as needed.

**Default assumption**: Claude is already smart. Challenge each piece of information:
- "Does Claude really need this explanation?"
- "Can I assume Claude knows this?"
- "Does this paragraph justify its token cost?"

**Good example (50 tokens)**:
```markdown
## Extract PDF text
Use pdfplumber for text extraction:
```python
import pdfplumber
with pdfplumber.open("file.pdf") as pdf:
    text = pdf.pages[0].extract_text()
```
```

### Set Appropriate Degrees of Freedom
Match specificity to task fragility and variability:

- **High freedom** (text-based instructions): Multiple approaches valid, context-dependent decisions
- **Medium freedom** (pseudocode/scripts with parameters): Preferred patterns exist, some variation acceptable
- **Low freedom** (specific scripts, few parameters): Fragile operations, consistency critical

### Test with All Target Models
Skill effectiveness depends on the underlying model:
- **Claude Haiku**: Does the Skill provide enough guidance?
- **Claude Sonnet**: Is the Skill clear and efficient?
- **Claude Opus**: Does the Skill avoid over-explaining?

## Skill Structure

### YAML Frontmatter Requirements
- `name`: Max 64 characters, lowercase/numbers/hyphens only, no XML tags, no reserved words
- `description`: Max 1024 characters, non-empty, no XML tags

### Naming Conventions
Use consistent patterns, preferably gerund form (verb + -ing):
- **Good**: `processing-pdfs`, `analyzing-spreadsheets`, `managing-databases`
- **Avoid**: `helper`, `utils`, `tools`, reserved words

### Writing Effective Descriptions
- **Always third person**: "Processes Excel files" not "I can help you"
- **Be specific**: Include what it does and when to use it
- **Include key terms**: Specific triggers/contexts for activation

## Progressive Disclosure Patterns

SKILL.md serves as a table of contents pointing to detailed materials as needed:
- Keep SKILL.md body under 500 lines
- Split content into separate files when approaching limit
- Structure from simple to complex

### Pattern 1: High-level Guide with References
```markdown
# PDF Processing
## Quick start
[Basic instructions in SKILL.md]

## Advanced features
**Form filling**: See [FORMS.md](FORMS.md)
**API reference**: See [REFERENCE.md](REFERENCE.md)
**Examples**: See [EXAMPLES.md](EXAMPLES.md)
```

### Pattern 2: Domain-specific Organization
Organize by domain to avoid loading irrelevant context:
```
bigquery-skill/
├── SKILL.md (overview and navigation)
└── reference/
    ├── finance.md (revenue, billing metrics)
    ├── sales.md (opportunities, pipeline)
    └── product.md (API usage, features)
```

### Avoid Deeply Nested References
Keep references one level deep from SKILL.md to ensure complete file reads.

## Workflows and Feedback Loops

### Use Workflows for Complex Tasks
Break complex operations into clear, sequential steps. Provide checklists for tracking progress:

```markdown
## Research synthesis workflow
Copy this checklist and track your progress:
```
Research Progress:
- [ ] Step 1: Read all source documents
- [ ] Step 2: Identify key themes
- [ ] Step 3: Cross-reference claims
- [ ] Step 4: Create structured summary
- [ ] Step 5: Verify citations
```
```

### Implement Feedback Loops
Use "Run validator → fix errors → repeat" patterns to improve output quality.

## Content Guidelines

### Avoid Time-sensitive Information
Don't include dates or versions that will become outdated. Use "old patterns" sections for historical context.

### Use Consistent Terminology
Choose one term and use it throughout:
- Always "API endpoint" (not "URL", "route", "path")
- Always "field" (not "box", "element", "control")

## Common Patterns

### Template Pattern
Provide output format templates matched to strictness needs:
- **Strict requirements**: "ALWAYS use this exact template structure"
- **Flexible guidance**: "Here is a sensible default format, but use judgment"

### Examples Pattern
For quality-dependent outputs, provide input/output pairs:
```markdown
**Example 1:**
Input: Added user authentication with JWT tokens
Output:
```
feat(auth): implement JWT-based authentication
Add login endpoint and token validation middleware
```
```

### Conditional Workflow Pattern
Guide through decision points:
```markdown
1. Determine the modification type:
   **Creating new content?** → Follow "Creation workflow"
   **Editing existing content?** → Follow "Editing workflow"
```

## Evaluation and Iteration

### Build Evaluations First
Create evaluations BEFORE extensive documentation:
1. Identify gaps by running Claude without Skill
2. Create three test scenarios
3. Establish baseline performance
4. Write minimal instructions to address gaps
5. Iterate based on evaluation results

### Develop Skills Iteratively with Claude
Most effective process involves Claude itself:
1. Complete task without Skill (Claude A)
2. Identify reusable patterns
3. Ask Claude A to create Skill
4. Test with fresh instance (Claude B)
5. Iterate based on observations

## Anti-patterns to Avoid

- **Windows-style paths**: Use forward slashes across all platforms
- **Too many options**: Provide defaults with escape hatches, not choice paralysis
- **Time-sensitive information**: Use "old patterns" sections instead
- **Deeply nested references**: Keep all references one level deep
- **Vague descriptions**: Include specific triggers and contexts

## Advanced: Skills with Executable Code

### Solve, Don't Punt
Handle error conditions in scripts rather than failing back to Claude:
```python
def process_file(path):
    try:
        with open(path) as f:
            return f.read()
    except FileNotFoundError:
        # Create file with default content
        with open(path, "w") as f:
            f.write("")
        return ""
```

### Provide Utility Scripts
Pre-made scripts offer reliability, token savings, time savings, and consistency over generated code.

### Runtime Environment
Skills run in code execution environment with:
- Metadata pre-loaded at startup
- Files read on-demand via filesystem access
- Scripts executed efficiently without context penalty
- No network access in API environments

## Technical Requirements

### Token Budgets
Keep SKILL.md body under 500 lines for optimal performance. Use progressive disclosure for larger content.

### MCP Tool References
Always use fully qualified tool names: `ServerName:tool_name`

### Package Dependencies
List required packages and verify availability in code execution environment.

## Quality Checklist

### Core Quality
- [ ] Specific description with key terms and usage contexts
- [ ] SKILL.md under 500 lines
- [ ] No time-sensitive information
- [ ] Consistent terminology
- [ ] Concrete examples
- [ ] One-level-deep file references

### Code and Scripts
- [ ] Explicit error handling
- [ ] No "voodoo constants"
- [ ] Required packages listed and verified
- [ ] Forward slash paths only
- [ ] Validation steps for critical operations

### Testing
- [ ] Three evaluations minimum
- [ ] Tested with Haiku, Sonnet, and Opus
- [ ] Real usage scenarios tested
- [ ] Team feedback incorporated