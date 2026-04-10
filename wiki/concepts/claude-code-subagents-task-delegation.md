---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Subagents and Task Delegation

Subagents in Claude Code are specialized AI assistants that operate in separate contexts with focused expertise to handle complex development tasks autonomously. They enable delegation of systematic analysis work while preserving the main conversation's context and allowing developers to focus on high-level decisions.

## Core Concepts

### What Are Subagents

Subagents are isolated AI assistants within Claude Code that:
- Operate in separate contexts from the main conversation
- Have specialized system prompts for specific tasks
- Access controlled tool sets based on their purpose
- Work autonomously without consuming main conversation tokens
- Display a ⏺ indicator when actively working

### Creation and Usage

```bash
# Create subagents
/agents

# Delegate a task
"Use an agent to analyze the authentication system"
```

## Built-in Agent Types

### Code Reviewer
- Proactively reviews code quality and security
- Identifies potential issues and improvements
- Focuses on best practices and maintainability

### Debugger
- Specializes in root cause analysis
- Investigates performance issues
- Traces complex problem chains

### Data Scientist
- Focuses on SQL queries and data analysis
- Optimizes database performance
- Analyzes data patterns and structures

## Optimal Use Cases

### Complex Analysis Tasks
- Large legacy system refactoring
- Multi-step feature planning
- Performance investigation across codebases
- Framework migration planning
- Systematic code reviews

### Multi-File Operations
- Understanding interdependencies
- Architecture analysis
- Cross-cutting concern evaluation
- Documentation generation

## Best Practices

### Agent Design
- **Single responsibility**: One focused purpose per agent
- **Clear system prompts**: Detailed instructions for behavior
- **Limited tool access**: Only necessary permissions
- **Version control**: Track project-level agents in git

### Task Definition
```bash
# Avoid vague requests
❌ "Use an agent to look at the code"

# Be specific about scope and goals
✅ "Use an agent to analyze authentication security and create modernization plan"
```

### Effective Delegation
- Define scope and constraints clearly
- Set specific success criteria
- Request actionable output formats
- Break down complex tasks appropriately

## Performance Benefits

### Context Efficiency
- **Token preservation**: Subagent work doesn't consume main conversation tokens
- **Parallel processing**: Multiple agents can work simultaneously
- **Context isolation**: Prevents main conversation contamination

### Specialized Analysis
- **Custom expertise**: Tailored prompts for specific domains
- **Tool optimization**: Access to relevant tools only
- **Autonomous operation**: Minimal supervision required

### Workflow Enhancement
- **Chain workflows**: Connect multiple agents for complex tasks
- **Result refinement**: Iterative improvement of analysis
- **Actionable output**: Direct conversion to implementation steps

## Working with Results

### Output Processing
1. **Review completeness**: Ensure all requirements addressed
2. **Validate recommendations**: Check against project constraints
3. **Break down plans**: Convert analysis into actionable steps
4. **Chain follow-ups**: Use results for subsequent analysis

### Integration Patterns
- Use subagent analysis for planning phases
- Convert recommendations to implementation tasks
- Feed results into other specialized agents
- Document findings in project knowledge base

## Limitations and Considerations

### When NOT to Use
- Simple questions with direct answers
- Interactive debugging requiring real-time feedback
- Small, isolated changes
- Tasks requiring frequent human input
- Rapid iteration cycles

### Security Considerations
- Limited tool access prevents unauthorized operations
- Separate contexts isolate sensitive information
- Permission-based security model
- Audit trail for subagent actions

## Advanced Patterns

### Agent Chaining
```bash
# Sequential analysis
"Use a Code Reviewer to analyze security, then use a Debugger to investigate performance"
```

### Custom Agent Creation
- Define specialized system prompts
- Configure tool access permissions
- Set domain-specific knowledge bases
- Establish output format requirements

## Integration with Development Workflow

### Planning Phase
- Use subagents for comprehensive analysis
- Generate implementation roadmaps
- Identify potential blockers early

### Implementation Phase
- Delegate code review to specialized agents
- Use for debugging complex issues
- Generate documentation automatically

### Maintenance Phase
- Regular security audits
- Performance monitoring analysis
- Technical debt assessment

## Related Concepts

- **Claude Code Hooks**: Automation triggers that can invoke subagents
- **MCP Integration**: Tools and data sources available to subagents
- **Context Management**: Isolation and token efficiency strategies
- **Tool Design**: Creating agent-compatible tools and interfaces