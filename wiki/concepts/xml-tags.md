---
explored: false
confidence: high
wiki_role: article
---

# XML Tags

XML tags are a prompt engineering technique that helps Claude parse complex prompts unambiguously. By wrapping different types of content (instructions, context, examples, inputs) in distinct XML tags, users can reduce misinterpretation and improve response quality.

## Core Benefits

XML tags provide structure and clarity when prompts mix multiple content types:

- **Clear separation**: Distinguishes instructions from examples from variable inputs
- **Reduced ambiguity**: Prevents Claude from misinterpreting content types
- **Better parsing**: Helps Claude understand the hierarchical structure of information

## Best Practices

### Use Descriptive Tag Names
```xml
<instructions>
Analyze the following documents for key themes
</instructions>

<context>
These documents are from a product research study
</context>

<documents>
[Document content here]
</documents>
```

### Nest Tags for Hierarchy
When content has natural hierarchical structure:

```xml
<documents>
  <document index="1">
    <title>Research Report A</title>
    <content>...</content>
  </document>
  <document index="2">
    <title>Research Report B</title>
    <content>...</content>
  </document>
</documents>
```

### Maintain Consistency
Use the same tag naming conventions across all prompts in your system to establish patterns Claude can recognize.

## Common Tag Patterns

- `<instructions>` - Main task directions
- `<context>` - Background information
- `<examples>` - Few-shot examples
- `<input>` - Variable content to process
- `<document>` - Individual documents or files
- `<thinking>` - For manual chain-of-thought reasoning
- `<criteria>` - Success criteria or evaluation standards

## Integration with Other Techniques

XML tags work particularly well with:

- **Few-shot prompting**: Wrap examples in `<example>` tags
- **Long documents**: Structure multi-document inputs clearly
- **Chain-of-thought**: Use `<thinking>` tags for reasoning steps
- **Tool use**: Separate tool instructions from general context

## When to Use XML Tags

XML tags are especially valuable for:

- Complex prompts with multiple content types
- Multi-document processing tasks
- Prompts with both instructions and examples
- Situations requiring clear content boundaries
- Long-form inputs where context might be ambiguous

The structured approach helps Claude understand exactly what role each piece of content plays in the overall prompt, leading to more accurate and consistent responses.