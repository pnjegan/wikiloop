---
explored: false
confidence: high
wiki_role: article
---

# Context Window Management

Context window management is the practice of optimizing how AI models handle their working memory during extended conversations or coding sessions. This becomes critical for maintaining consistent performance as conversations grow longer.

## What Is the Context Window

The context window represents everything an AI model can see at any given moment - all previous messages, responses, file contents, and tool outputs. It functions as working memory rather than long-term storage.

### Token-Based Measurement

Context windows are measured in tokens (roughly 4 characters in English). Claude 3.5 Sonnet, 3.7 Sonnet, and Opus 4 support 200,000-token windows (approximately 150,000 words or 500 pages of text).

## Context Degradation Patterns

Performance degrades gradually before hitting hard limits:

### Early Warning Signs
- Model contradicts previous decisions
- Re-asks for information provided earlier
- Responses become longer but less precise
- Wrong names or paths referenced
- Slower response times

### Auto-Compaction

When approaching limits, systems may automatically summarize conversation history. This preserves continuity but loses specific details like variable names, design decisions, and edge cases.

## Context Management Techniques

### Strategic Clearing

Use `/clear` commands when switching tasks rather than maintaining long continuous sessions. Key principle: if the next task doesn't depend on the last 20 messages, clear the context.

### Targeted Compaction

Use `/compact` with custom instructions to preserve important information while trimming noise:
```
/compact "Keep API design decisions and database schema, summarize debugging session"
```

### Session Segmentation

Break long projects into focused sessions:
1. **Session 1:** Database schema design
2. **Session 2:** API endpoints (fresh start, reference schema)
3. **Session 3:** Frontend integration (fresh start, summarize API)

### Selective File Reading

Only load files directly relevant to current tasks. Each file read consumes tokens throughout the session.

### Front-Loading Critical Information

Place essential constraints, decisions, and context at conversation start for maximum retention throughout the session.

## Claude Code Specific Considerations

### CLAUDE.md Management

The `CLAUDE.md` file consumes tokens at every session start. Keep it:
- Under 500 lines
- Bullet-pointed rather than prose
- Focused on always-applicable rules
- Regularly pruned of outdated content

### Token Sources in Coding Sessions

1. **User messages** - Prompts and requests
2. **Model responses** - All replies and explanations  
3. **File contents** - Source code, configs, documentation
4. **Tool outputs** - Test results, shell commands, error traces
5. **System prompts** - Including CLAUDE.md content

### Proactive Monitoring

Monitor token usage actively. Take action at 60-70% capacity rather than waiting for auto-compaction.

## Production Workflow Patterns

For production AI workflows, consider structured approaches where each step receives minimal, targeted context rather than accumulating everything in one long conversation. This prevents context management from becoming a bottleneck in automated systems.

## Best Practices Summary

- Clear context when switching tasks
- Compact strategically to preserve key decisions
- Keep persistent context (CLAUDE.md) lean
- Segment long projects into focused sessions
- Load only necessary files
- Front-load critical information
- Monitor token usage proactively
- Use structured workflows for production systems