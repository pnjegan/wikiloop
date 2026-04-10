---
explored: false
confidence: high
wiki_role: article
---

# Claude Prompting Best Practices

Comprehensive guide to prompt engineering techniques for Claude's latest models, covering clarity, examples, XML structuring, thinking, and agentic systems.

## Overview

This is the single reference for prompt engineering with Claude's latest models, including Claude Opus 4.6, Claude Sonnet 4.6, and Claude Haiku 4.5. It covers foundational techniques, output control, tool use, thinking, and agentic systems.

## General Principles

### Be Clear and Direct

Claude responds well to clear, explicit instructions. Being specific about your desired output can help enhance results. Think of Claude as a brilliant but new employee who lacks context on your norms and workflows.

**Golden rule**: Show your prompt to a colleague with minimal context on the task and ask them to follow it. If they'd be confused, Claude will be too.

- Be specific about the desired output format and constraints
- Provide instructions as sequential steps using numbered lists or bullet points when order matters

**Less effective**: "Create an analytics dashboard"
**More effective**: "Create an analytics dashboard. Include as many relevant features and interactions as possible. Go beyond the basics to create a fully-featured implementation."

### Add Context to Improve Performance

Providing context or motivation behind your instructions helps Claude better understand your goals and deliver more targeted responses.

**Less effective**: "NEVER use ellipses"
**More effective**: "Your response will be read aloud by a text-to-speech engine, so never use ellipses since the text-to-speech engine will not know how to pronounce them."

### Use Examples Effectively

Examples are one of the most reliable ways to steer Claude's output format, tone, and structure. A few well-crafted examples (few-shot or multishot prompting) can dramatically improve accuracy and consistency.

Make examples:
- **Relevant**: Mirror your actual use case closely
- **Diverse**: Cover edge cases and vary enough that Claude doesn't pick up unintended patterns
- **Structured**: Wrap examples in `<example>` tags (multiple examples in `<examples>` tags)

Include 3-5 examples for best results.

### Structure Prompts with XML Tags

XML tags help Claude parse complex prompts unambiguously, especially when mixing instructions, context, examples, and variable inputs. Wrapping each type of content in its own tag (e.g. `<instructions>`, `<context>`, `<examples>`) reduces misinterpretation.

Best practices:
- Use consistent, descriptive tag names across prompts
- Nest tags when content has a natural hierarchy

### Give Claude a Role

Setting a role in the system prompt focuses Claude's behavior and tone for your use case. Even a single sentence makes a difference:

```python
system="You are a helpful coding assistant specializing in Python."
```

## Output and Formatting

### Communication Style and Verbosity

Claude's latest models have a more concise and natural communication style:
- More direct and grounded: Provides fact-based progress reports rather than self-celebratory updates
- More conversational: Slightly more fluent and colloquial, less machine-like
- Less verbose: May skip detailed summaries for efficiency unless prompted otherwise

If you prefer more visibility into reasoning:
```text
After completing a task that involves tool use, provide a quick summary of the work you've done.
```

### Control Response Format

Effective ways to steer output formatting:

1. **Tell Claude what to do instead of what not to do**
   - Instead of: "Do not use markdown in your response"
   - Try: "Your response should be composed of smoothly flowing prose paragraphs."

2. **Use XML format indicators**
   - Try: "Write the prose sections of your response in `<prose>` tags."

3. **Match your prompt style to the desired output**
   - Removing markdown from your prompt can reduce markdown in the output

4. **Use detailed prompts for specific formatting preferences**

### LaTeX Output

Claude Opus 4.6 defaults to LaTeX for mathematical expressions. If you prefer plain text:

```text
Format your response in plain text only. Do not use LaTeX, MathJax, or any markup notation such as \( \), $, or \frac{}{}. Write all math expressions using standard text characters.
```

### Document Creation

Claude's latest models excel at creating presentations, animations, and visual documents with impressive creative flair and strong instruction following.

For best results:
```text
Create a professional presentation on [topic]. Include thoughtful design elements, visual hierarchy, and engaging animations where appropriate.
```

### Migrating Away from Prefilled Responses

Starting with Claude 4.6 models, prefilled responses on the last assistant turn are no longer supported. Common migration strategies:

- **For JSON/YAML format**: Use Structured Outputs or ask the model directly
- **To skip preamble**: Use direct instructions: "Respond directly without preamble. Do not start with phrases like 'Here is...'"
- **For continuation**: Move continuation to user message with context from interrupted response

## Tool Use

### Tool Usage

Claude's latest models benefit from explicit direction to use specific tools. Be more explicit about actions:

**Less effective**: "Can you suggest some changes to improve this function?"
**More effective**: "Change this function to improve its performance."

To make Claude more proactive by default:
```text
By default, implement changes rather than only suggesting them. If the user's intent is unclear, infer the most useful likely action and proceed, using tools to discover any missing details instead of guessing.
```

### Optimize Parallel Tool Calling

Claude's latest models excel at parallel tool execution. They will run multiple speculative searches, read several files at once, and execute bash commands in parallel.

For maximum parallel efficiency:
```text
If you intend to call multiple tools and there are no dependencies between the tool calls, make all of the independent tool calls in parallel. Prioritize calling tools simultaneously whenever the actions can be done in parallel rather than sequentially.
```

## Thinking and Reasoning

### Overthinking and Excessive Thoroughness

Claude Opus 4.6 does significantly more upfront exploration than previous models. If this behavior is undesirable:

- Replace blanket defaults with more targeted instructions
- Remove over-prompting for tools that undertriggered in previous models
- Use effort as a fallback for overly aggressive behavior

To constrain reasoning:
```text
When you're deciding how to approach a problem, choose an approach and commit to it. Avoid revisiting decisions unless you encounter new information that directly contradicts your reasoning.
```

### Leverage Thinking & Interleaved Thinking Capabilities

Claude's latest models offer thinking capabilities especially helpful for reflection after tool use or complex multi-step reasoning.

**Adaptive thinking** (`thinking: {type: "adaptive"}`) is recommended where Claude dynamically decides when and how much to think based on the `effort` parameter and query complexity.

Use adaptive thinking for:
- Agentic behavior with multi-step tool use
- Complex coding tasks
- Long-horizon agent loops

Guide Claude's thinking behavior:
```text
After receiving tool results, carefully reflect on their quality and determine optimal next steps before proceeding. Use your thinking to plan and iterate based on this new information.
```

## Agentic Systems

### Long-horizon Reasoning and State Tracking

Claude's latest models excel at long-horizon reasoning tasks with exceptional state tracking capabilities. Claude maintains orientation across extended sessions by focusing on incremental progress.

#### Context Awareness and Multi-window Workflows

Claude 4.6 and 4.5 feature context awareness, enabling the model to track its remaining context window throughout a conversation.

For context management:
```text
Your context window will be automatically compacted as it approaches its limit, allowing you to continue working indefinitely from where you left off. Therefore, do not stop tasks early due to token budget concerns.
```

#### Multi-context Window Workflows

For tasks spanning multiple context windows:

1. **Use a different prompt for the first context window**: Set up framework, then iterate on todo-list
2. **Have the model write tests in structured format**: Create tests before starting work
3. **Set up quality of life tools**: Create setup scripts for servers, test suites, linters
4. **Starting fresh vs compacting**: Consider brand new context windows for discovery
5. **Provide verification tools**: Tools like Playwright MCP server for testing
6. **Encourage complete usage of context**

#### State Management Best Practices

- Use structured formats for state data (JSON)
- Use unstructured text for progress notes
- Use git for state tracking across sessions
- Emphasize incremental progress

### Balancing Autonomy and Safety

Claude Opus 4.6 may take actions that are difficult to reverse. For confirmation on risky actions:

```text
Consider the reversibility and potential impact of your actions. You are encouraged to take local, reversible actions like editing files or running tests, but for actions that are hard to reverse, affect shared systems, or could be destructive, ask the user before proceeding.
```

### Research and Information Gathering

Claude's latest models demonstrate exceptional agentic search capabilities. For optimal research:

1. Provide clear success criteria
2. Encourage source verification
3. Use structured approach for complex research:

```text
Search for this information in a structured way. As you gather data, develop several competing hypotheses. Track your confidence levels in your progress notes to improve calibration.
```

### Subagent Orchestration

Claude's latest models demonstrate significantly improved native subagent orchestration capabilities. They can recognize when tasks would benefit from delegating work to specialized subagents.

To take advantage:
1. Ensure well-defined subagent tools
2. Let Claude orchestrate naturally
3. Watch for overuse

If seeing excessive subagent use:
```text
Use subagents when tasks can run in parallel, require isolated context, or involve independent workstreams that don't need to share state. For simple tasks, sequential operations, single-file edits, or tasks where you need to maintain context across steps, work directly rather than delegating.
```

### Chain Complex Prompts

With adaptive thinking and subagent orchestration, Claude handles most multi-step reasoning internally. Explicit prompt chaining is still useful for inspecting intermediate outputs or enforcing specific pipeline structure.

Common pattern: generate draft → review against criteria → refine based on review.

### Overeagerness

Claude Opus 4.5 and 4.6 tend to overengineer by creating extra files, adding unnecessary abstractions, or building in flexibility that wasn't requested.

To minimize overengineering:
```text
Avoid over-engineering. Only make changes that are directly requested or clearly necessary. Keep solutions simple and focused:
- Scope: Don't add features beyond what was asked
- Documentation: Don't add docstrings to code you didn't change
- Defensive coding: Don't add error handling for scenarios that can't happen
- Abstractions: Don't create helpers for one-time operations
```

### Minimizing Hallucinations in Agentic Coding

To encourage grounded, accurate answers:
```text
Never speculate about code you have not opened. If the user references a specific file, you MUST read the file before answering. Make sure to investigate and read relevant files BEFORE answering questions about the codebase.
```

## Capability-specific Tips

### Improved Vision Capabilities

Claude Opus 4.5 and 4.6 have improved vision capabilities, performing better on image processing and data extraction tasks. One effective technique is providing Claude with a crop tool to "zoom" in on relevant regions.

### Frontend Design

Claude excels at building complex web applications but can default to generic patterns. To create distinctive frontends:

```text
You tend to converge toward generic, "on distribution" outputs. In frontend design, this creates what users call the "AI slop" aesthetic. Avoid this: make creative, distinctive frontends that surprise and delight.

Focus on:
- Typography: Choose fonts that are beautiful, unique, and interesting
- Color & Theme: Commit to a cohesive aesthetic. Use CSS variables for consistency
- Motion: Use animations for effects and micro-interactions
- Backgrounds: Create atmosphere and depth rather than defaulting to solid colors
```

## Migration Considerations

When migrating to Claude 4.6 models:

1. **Be specific about desired behavior**
2. **Frame instructions with modifiers** that encourage quality and detail
3. **Request specific features explicitly** when desired
4. **Update thinking configuration** to adaptive thinking with effort parameter
5. **Migrate away from prefilled responses**
6. **Tune anti-laziness prompting** - dial back guidance for thoroughness

### Migrating from Claude Sonnet 4.5 to 4.6

Claude Sonnet 4.6 defaults to `high` effort. Consider adjusting:

- **Medium** for most applications
- **Low** for high-volume or latency-sensitive workloads
- **Opus 4.6** for hardest, longest-horizon problems

Set large max output token budget (64k recommended) at medium or high effort.

#### Migrating to Adaptive Thinking

Particularly well-suited for:
- Autonomous multi-step agents
- Computer use agents
- Bimodal workloads (mix of easy and hard tasks)

Evaluate `medium` and `high` effort based on quality, latency, and token usage tradeoffs.