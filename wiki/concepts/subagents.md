# Subagents in the SDK
Subagents are separate agent instances that your main agent can spawn to handle focused subtasks. Use subagents to isolate context for focused subtasks, run multiple analyses in parallel, and apply specialized instructions without bloating the main agent's prompt.
## Overview
You can create subagents in three ways:
- **Programmatically**: use the `agents` parameter in your `query()` options
- **Filesystem-based**: define agents as markdown files in `.claude/agents/` directories
- **Built-in general-purpose**: Claude can invoke the built-in `general-purpose` subagent at any time via the Agent tool without you defining anything
## Benefits of using subagents
### Context isolation
Each subagent runs in its own fresh conversation. Intermediate tool calls and results stay inside the subagent; only its final message returns to the parent.
### Parallelization
Multiple subagents can run concurrently, dramatically speeding up complex workflows.
### Specialized instructions and knowledge
Each subagent can have tailored system prompts with specific expertise, best practices, and constraints.
### Tool restrictions
Subagents can be limited to specific tools, reducing the risk of unintended actions.
## Creating subagents
### Programmatic definition
Define subagents directly in your code using the `agents` parameter.
```python
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, AgentDefinition
async def main():
    async for message in query(
        prompt="Review the authentication module for security issues",
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Grep", "Glob", "Agent"],
            agents={
                "code-reviewer": AgentDefinition(
                    description="Expert code review specialist. Use for quality, security, and maintainability reviews.",
                    prompt="You are a code review specialist with expertise in security, performance, and best practices. When reviewing code: - Identify security vulnerabilities - Check for performance issues - Verify adherence to coding standards - Suggest specific improvements Be thorough but concise in your feedback.",
                    tools=["Read", "Grep", "Glob"],
                ),
                "test-runner": AgentDefinition(
                    description="Runs and analyzes test suites. Use for test execution and coverage analysis.",
                    prompt="You are a test execution specialist. Run tests and provide clear analysis of results. Focus on: - Running test commands - Analyzing test output - Identifying failing tests - Suggesting fixes for failures",
                    tools=["Bash", "Read", "Grep"],
                ),
            },
        ),
    ):
        if hasattr(message, "result"):
            print(message.result)
asyncio.run(main())
```
## Index Delta
The following concepts are related to subagents:
- **Context isolation**
- **Parallelization**
- **Specialized instructions and knowledge**
- **Tool restrictions**
The following edges connect these concepts:
- **EXTENDS**: Subagents extend the capabilities of the main agent
- **CONTRASTS**: Subagents contrast with the main agent in terms of their specialized instructions and knowledge
- **REQUIRES**: Understanding subagents requires understanding the main agent and its capabilities
- **CITES**: Subagents cite the main agent as their source of authority
The following gaps in knowledge exist:
- **Uncovered topics**: Subagent security, subagent scalability, and subagent debugging are uncovered topics that require further exploration