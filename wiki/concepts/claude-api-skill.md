---
explored: false
confidence: high
wiki_role: article
---

# Claude API Skill

The Claude API skill is an open-source Agent Skill that provides Claude with up-to-date API reference material, SDK documentation, and best practices for building applications with the Claude API.

## Overview

The skill covers 8 programming languages (Python, TypeScript, Java, Go, Ruby, C#, PHP, and cURL) and comes bundled with Claude Code. It uses progressive disclosure to keep context efficient by loading only documentation relevant to your project's specific language and task.

## Features

### Language-Specific Documentation
- **SDK documentation**: Installation, quick start, common patterns, and error handling
- **Tool use guidance**: Language-specific examples and conceptual foundations for function calling
- **Streaming patterns**: Implementation details for building chat UIs and handling incremental display
- **Batch processing**: Offline batch processing at 50% cost
- **Agent SDK reference**: Installation, built-in tools, permissions, MCP integration (Python and TypeScript)
- **Current model information**: Model IDs, context window sizes, and pricing
- **Common pitfalls**: Guidance on avoiding frequent mistakes

## Activation

The skill activates in two ways:

1. **Automatic activation**: When Claude detects code importing an Anthropic SDK:
   - `anthropic` (Python)
   - `@anthropic-ai/sdk` (TypeScript/JavaScript)
   - `claude_agent_sdk` (Agent SDK)

2. **Manual invocation**: By typing `/claude-api` in any environment where the skill is installed

The skill does not activate for general programming tasks, ML/data-science work, or code that imports other AI SDKs.

## Language Support

The skill automatically detects project language by examining project files (`requirements.txt` for Python, `tsconfig.json` for TypeScript, `go.mod` for Go).

| Language   | SDK Documentation | Tool Runner | Agent SDK |
|------------|------------------|-------------|-----------|
| Python     | Yes              | Yes (beta)  | Yes       |
| TypeScript | Yes              | Yes (beta)  | Yes       |
| Java       | Yes              | No          | No        |
| Go         | Yes              | No          | No        |
| Ruby       | Yes              | Yes (beta)  | No        |
| C#         | Yes              | No          | No        |
| PHP        | Yes              | No          | No        |
| cURL       | Yes              | N/A         | N/A       |

For unsupported languages (Rust, Swift, C++), the skill provides cURL/raw HTTP examples.

## Installation and Usage

### Claude Code (Bundled)
Ships with Claude Code and requires no installation. Activates automatically when working with the Claude API.

### Skills Repository
Available from the Anthropic skills repository:
```bash
npx skills add https://github.com/anthropics/skills --skill claude-api
```

Or as a Claude Code plugin:
```bash
/plugin marketplace add anthropics/skills
/plugin install claude-api@anthropic-agent-skills
```

## Progressive Disclosure

The skill implements progressive disclosure to maintain context efficiency by loading only relevant documentation based on:
- Detected programming language
- Specific task requirements (streaming, batches, tool use)
- Project context

## Example Use Cases

- Building streaming chat UIs with the Claude API
- Creating agents with file and terminal tools using the Agent SDK
- Implementing batch processing workflows
- Integrating Claude API into existing applications
- Learning current API patterns and best practices