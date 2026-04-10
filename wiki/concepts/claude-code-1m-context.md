---
explored: false
confidence: high
wiki_role: article
---

# Claude Code 1M Context Window

Claude Code's 1M token context window represents a 5x expansion over the previous 200K standard window, fundamentally changing how developers can work with large codebases. Available on Opus 4.6 and Sonnet 4.6, this capability enables full repository ingestion and cross-file reasoning without manual context management.

## Technical Specifications

### Context Window Details
- **Total capacity**: 1M tokens
- **Usable tokens**: ~830K after auto-compaction buffer (~33K reserved) and 83.5% usage threshold
- **Models**: Opus 4.6, Sonnet 4.6
- **Output limits**: 64K tokens (Opus 4.6), 32K tokens (Sonnet 4.6)

### Plan Availability
- **Max (5x and 20x)**: Included automatically
- **Team (Standard and Premium)**: Included automatically 
- **Enterprise**: Included automatically (some configs have 500K cap)
- **Pro**: Opt-in only via `/extra-usage` command
- **Free**: Not available

## Practical Impact

### Codebase Scale
The 1M window can accommodate:
- 50K tokens: Single large service with documentation
- 200K tokens: Full-stack application with tests
- 500K tokens: Medium monorepo (core services)
- 830K tokens: Operating limit

### Cross-File Reasoning
Enables holistic analysis across entire codebases:
- Type change propagation through TypeScript projects
- Framework migrations across hundreds of components
- API contract changes and client updates
- Security audits across full repositories

### RAG Replacement Scenarios
The expanded context window replaces RAG pipelines for:
- Static codebases under 830K tokens requiring holistic reasoning
- Single-session deep analysis
- Debugging sessions where context preservation is critical

RAG remains superior for:
- Codebases exceeding 830K tokens
- Multi-session workflows requiring persistence
- Frequently updated codebases
- High-frequency query patterns

## Performance Constraints

### Context Degradation
- **Needle-in-haystack accuracy**: 78.3% at 1M tokens (Opus 4.6)
- **Degradation onset**: ~400K tokens
- **Reliability threshold**: ~600K tokens
- **Effectiveness loss**: ~2% per 100K tokens added

### Latency Impact
- **Cold start**: 30+ seconds at 500K+ tokens
- **Prompt caching**: 5-minute TTL, efficient for subsequent requests
- **Agent loops**: Latency affects initial load, not individual tool calls

### Cost Structure
- **Pricing**: Standard per-token rates (no long-context premium as of March 2026)
- **Usage impact**: Burns through subscription allocation faster due to token volume
- **Per-request cost**: Same rate regardless of context length

## Best Practices

### Context Optimization
1. **Stable prefix design**: Static content first for prompt cache hits
2. **Relevance ordering**: Load critical files first, not alphabetically
3. **Aggressive exclusion**: Remove build artifacts, lock files, generated code

### File Exclusions
- `node_modules/`, `dist/`, `build/`, `.next/`
- `package-lock.json`, `yarn.lock`, `bun.lockb`
- Generated protobuf/GraphQL files
- Test fixtures with large datasets
- Binary assets and certificates

### Architecture Alternatives
When 1M context isn't sufficient:
- **Multi-agent splitting**: Specialized subagents with focused contexts
- **Session scoping**: Break work into achievable session goals
- **Summary artifacts**: Maintain MEMORY.md patterns for session continuity

## Limitations

### When Context Isn't Enough
- Large monorepos with multiple services
- Multi-session workflows
- Codebase plus significant runtime data
- Long-running agent sessions with accumulated tool outputs

### Model Comparison
- **Opus 4.6 vs Gemini 3.1 Pro**: 78.3% vs 26.3% on MRCR v2 benchmark
- **SWE-bench Verified**: Statistically identical performance (80.8% vs 80.6%)
- **Practical advantage**: Cross-file reasoning at high context length

## Verification and Usage

### Checking Active Window
Use `/context` command to verify:
- `Xk/1000k tokens` indicates 1M window active
- `Xk/200k` indicates standard window

### Interface Support
Available across all Claude Code surfaces:
- Terminal CLI
- VS Code extension
- JetBrains plugin

The 1M context window represents a fundamental shift from context management as a primary engineering constraint to content curation as the key optimization lever. While not eliminating all limits, it enables new workflows for large-scale codebase analysis and refactoring that were previously impractical.