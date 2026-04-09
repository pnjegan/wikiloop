---
explored: false
confidence: high
wiki_role: article
---

# Cost Optimization in Claude Code

Claude Code consumes tokens for each interaction, with costs varying based on codebase size, query complexity, and conversation length. The average cost is $6 per developer per day, with daily costs remaining below $12 for 90% of users. For team usage, Claude Code typically costs ~$100-200/developer per month with Sonnet 4.6, though there is large variance depending on usage patterns and automation.

## Cost Tracking

### The `/cost` Command
The `/cost` command shows API token usage and provides detailed statistics for the current session, including total cost, duration, and code changes. For Claude Max and Pro subscribers, usage is included in subscriptions, so `/cost` data isn't relevant for billing purposes—these users should use `/stats` instead.

### Team Cost Management
For API users, workspace spend limits can be set on total Claude Code workspace spend. Administrators can view cost and usage reporting in the Console. When first authenticating Claude Code, a "Claude Code" workspace is automatically created for centralized cost tracking.

For cloud deployments (Bedrock, Vertex, Foundry), Claude Code doesn't send metrics directly. Large enterprises have reported using LiteLLM for spend tracking by key.

## Rate Limit Recommendations

Recommended Token Per Minute (TPM) and Request Per Minute (RPM) allocations by team size:

- **1-5 users**: 200k-300k TPM, 5-7 RPM per user
- **5-20 users**: 100k-150k TPM, 2.5-3.5 RPM per user  
- **20-50 users**: 50k-75k TPM, 1.25-1.75 RPM per user
- **50-100 users**: 25k-35k TPM, 0.62-0.87 RPM per user
- **100-500 users**: 15k-20k TPM, 0.37-0.47 RPM per user
- **500+ users**: 10k-15k TPM, 0.25-0.35 RPM per user

TPM per user decreases as team size grows because fewer users tend to use Claude Code concurrently in larger organizations. Rate limits apply at the organization level, allowing individual users to temporarily consume more than their calculated share when others aren't active.

## Agent Team Token Costs

Agent teams spawn multiple Claude Code instances, each with its own context window. Token usage scales with the number of active teammates and their runtime. To manage costs:

- Use Sonnet for teammates (balances capability and cost)
- Keep teams small (token usage scales with team size)
- Keep spawn prompts focused
- Clean up teams when work is complete
- Agent teams consume approximately 7x more tokens than standard sessions

## Cost Reduction Strategies

### Context Management
Token costs scale with context size. Key strategies:

- **Clear between tasks**: Use `/clear` when switching to unrelated work
- **Custom compaction**: Use `/compact` with specific instructions
- **Monitor usage**: Use `/cost` or configure status line display

### Model Selection
- Use Sonnet for most coding tasks (lower cost than Opus)
- Reserve Opus for complex architectural decisions
- Use Haiku for simple subagent tasks
- Switch models mid-session with `/model`

### MCP Server Optimization
MCP tool definitions are deferred by default—only tool names enter context until specific tools are used:

- Prefer CLI tools when available (more context-efficient)
- Disable unused MCP servers
- Use `/mcp` to see and manage configured servers

### Code Intelligence Plugins
Install language-specific plugins for precise symbol navigation, replacing text-based search and reducing unnecessary file reads.

### Hooks and Skills
- **Custom hooks**: Preprocess data before Claude sees it (e.g., filter logs)
- **Skills**: Provide domain knowledge on-demand rather than in base context
- **Move instructions**: Transfer specialized workflows from CLAUDE.md to skills

### Extended Thinking Management
Extended thinking is enabled by default but can consume significant tokens:

- Reduce effort level with `/effort` for simpler tasks
- Disable thinking in `/config` when not needed
- Lower budget with `MAX_THINKING_TOKENS` setting

### Efficient Work Patterns
- **Write specific prompts**: Avoid vague requests that trigger broad scanning
- **Use plan mode**: Press Shift+Tab for complex tasks to explore before implementation
- **Course-correct early**: Use Escape to stop, `/rewind` to restore checkpoints
- **Include verification targets**: Provide test cases and expected outputs
- **Test incrementally**: Write and test one file at a time

### Subagent Delegation
Delegate verbose operations (tests, documentation fetching, log processing) to subagents to keep verbose output isolated from the main conversation context.

## Background Token Usage

Claude Code consumes small amounts of tokens for background functionality:
- Conversation summarization for `claude --resume`
- Command processing (e.g., `/cost` status checks)

Typically under $0.04 per session for background processes.

## Implementation Notes

Claude Code automatically optimizes costs through:
- **Prompt caching**: Reduces costs for repeated content like system prompts
- **Auto-compaction**: Summarizes conversation history when approaching context limits

Regular updates may change cost behavior. Check version with `claude --version` and start with small pilot groups before wider team deployment to establish usage patterns.