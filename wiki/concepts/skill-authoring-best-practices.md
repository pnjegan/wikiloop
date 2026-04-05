# Skill Authoring Best Practices

Best practices for writing effective Skills that Claude can discover and use successfully in agentic workflows.

## Core Principles

### Concise is Key
The context window is a shared resource. Skills compete with:
- System prompts
- Conversation history
- Other Skills metadata
- User requests

Only metadata loads at startup. The SKILL.md content loads on-demand when relevant. Challenge every token:
- "Does Claude really need this explanation?"
- "Can I assume Claude knows this?"
- "Does this paragraph justify its token cost?"

### Set Appropriate Degrees of Freedom
Match specificity to task fragility:

**High Freedom** - Multiple valid approaches:
```markdown
## Code review process
1. Analyze code structure
2. Check for bugs
3. Suggest improvements
4. Verify conventions
```

**Low Freedom** - Fragile operations requiring exact sequence:
```markdown
## Database migration
Run exactly: `python scripts/migrate.py --verify --backup`
Do not modify flags.
```

### Test with Target Models
Skill effectiveness varies by model:
- **Haiku**: Needs more guidance
- **Sonnet**: Balanced clarity
- **Opus**: Avoid over-explaining

## Skill Structure

### YAML Frontmatter
Required fields:
- `name`: max 64 chars, lowercase/numbers/hyphens only
- `description`: max 1024 chars, third person, specific

### Naming Conventions
Use gerund form (verb + -ing):
- `processing-pdfs`
- `analyzing-spreadsheets`
- `managing-databases`

Avoid: `helper`, `utils`, reserved words

### Writing Effective Descriptions
Always third person. Include what and when:
```yaml
description: Extract text and tables from PDF files, fill forms, merge documents. Use when working with PDF files or when the user mentions PDFs, forms, or document extraction.
```

## Progressive Disclosure Patterns

Keep SKILL.md under 500 lines. Split complex content:

### Pattern 1: High-level Guide with References
```markdown
# PDF Processing
## Quick start
Extract text with pdfplumber:
[basic code]

## Advanced features
**Form filling**: See [FORMS.md](FORMS.md)
**API reference**: See [REFERENCE.md](REFERENCE.md)
```

### Pattern 2: Domain-specific Organization
```text
bigquery-skill/
├── SKILL.md
└── reference/
    ├── finance.md
    ├── sales.md
    └── product.md
```

### Avoid Deep Nesting
Keep references one level deep from SKILL.md. Claude may partially read nested references.

## Workflows and Feedback Loops

### Use Workflows for Complex Tasks
Provide checklists Claude can track:
```markdown
Copy this checklist:
- [ ] Step 1: Analyze form
- [ ] Step 2: Create mapping
- [ ] Step 3: Validate
- [ ] Step 4: Execute
```

### Implement Feedback Loops
Common pattern: Run validator → fix errors → repeat

## Content Guidelines

### Avoid Time-sensitive Information
Bad: "Before August 2025, use old API"
Good: Create "old patterns" section for deprecated approaches

### Use Consistent Terminology
Choose one term throughout:
- Always "API endpoint" (not URL, route, path)
- Always "field" (not box, element, control)

## Common Patterns

### Template Pattern
For strict requirements:
```markdown
ALWAYS use this exact template:
[strict template]
```

For flexible guidance:
```markdown
Default format (adapt as needed):
[flexible template]
```

### Examples Pattern
Provide input/output pairs:
```markdown
**Example 1:**
Input: Added user authentication
Output:
```
feat(auth): implement JWT authentication
Add login endpoint and token middleware
```
```

### Conditional Workflow Pattern
Guide through decision points:
```markdown
1. Determine modification type:
**Creating new?** → Creation workflow
**Editing existing?** → Editing workflow
```

## Evaluation and Iteration

### Build Evaluations First
Evaluation-driven development:
1. Identify gaps in Claude performance
2. Create test scenarios
3. Establish baseline
4. Write minimal instructions
5. Iterate based on results

### Develop Skills Iteratively with Claude
Use "Claude A" to design Skills that "Claude B" tests:
1. Complete task without Skill (with Claude A)
2. Identify reusable patterns
3. Ask Claude A to create Skill
4. Test with Claude B on similar tasks
5. Iterate based on observations

## Skills with Executable Code

### Solve, Don't Punt
Handle error conditions explicitly:
```python
def process_file(path):
    try:
        with open(path) as f:
            return f.read()
    except FileNotFoundError:
        # Create default instead of failing
        with open(path, "w") as f:
            f.write("")
        return ""
```

### Provide Utility Scripts
Benefits:
- More reliable than generated code
- Save tokens and time
- Ensure consistency

### Create Verifiable Intermediate Outputs
Use plan-validate-execute pattern for complex operations:
1. Create plan file
2. Validate plan
3. Execute
4. Verify results

### Package Dependencies
List required packages and verify availability in execution environment.

## Runtime Environment

Skills run in code execution environment with:
- Filesystem access
- Bash commands
- On-demand file loading
- Script execution without context penalty

Implications:
- Use forward slashes in paths
- Name files descriptively
- Organize by domain
- Prefer scripts for deterministic operations

### MCP Tool References
Use fully qualified names: `ServerName:tool_name`

## Anti-patterns to Avoid

- Windows-style paths (use forward slashes)
- Too many options (provide default with escape hatch)
- Assuming tools are installed
- Deep nested references
- Time-sensitive information
- Inconsistent terminology
- Vague descriptions
- Magic numbers without explanation

## Quality Checklist

### Core Quality
- [ ] Specific description with key terms
- [ ] SKILL.md under 500 lines
- [ ] No time-sensitive information
- [ ] Consistent terminology
- [ ] Concrete examples
- [ ] One-level deep references

### Code and Scripts
- [ ] Explicit error handling
- [ ] No magic constants
- [ ] Required packages listed
- [ ] Forward slash paths
- [ ] Validation steps included

### Testing
- [ ] At least three evaluations
- [ ] Tested with target models
- [ ] Real usage scenarios
- [ ] Team feedback incorporated