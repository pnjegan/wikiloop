# Migration Guide to Claude Agent SDK

A guide for migrating from the Claude Code TypeScript and Python SDKs to the Claude Agent SDK.
## Overview
The Claude Code SDK has been renamed to the Claude Agent SDK, reflecting its broader capabilities for building AI agents beyond coding tasks.
## What's Changed
* Package name changes: `@anthropic-ai/claude-code` to `@anthropic-ai/claude-agent-sdk` (TypeScript/JavaScript) and `claude-code-sdk` to `claude-agent-sdk` (Python).
* Documentation location changes: From Claude Code docs to API Guide under the Agent SDK section.
## Migration Steps
### For TypeScript/JavaScript Projects
1. Uninstall the old package: `npm uninstall @anthropic-ai/claude-code`.
2. Install the new package: `npm install @anthropic-ai/claude-agent-sdk`.
3. Update imports: Change `@anthropic-ai/claude-code` to `@anthropic-ai/claude-agent-sdk`.
4. Update `package.json` dependencies.
### For Python Projects
1. Uninstall the old package: `pip uninstall claude-code-sdk`.
2. Install the new package: `pip install claude-agent-sdk`.
3. Update imports: Change `claude_code_sdk` to `claude_agent_sdk`.
4. Update type names: Change `ClaudeCodeOptions` to `ClaudeAgentOptions`.
## Breaking Changes
* `ClaudeCodeOptions` renamed to `ClaudeAgentOptions` (Python).
* System prompt no longer used by default.
* Settings sources no longer loaded by default.
## Why the Rename?
The Claude Code SDK has evolved into a powerful framework for building all types of AI agents, and the new name better reflects its capabilities.
## Getting Help
For issues during migration, check updated imports, package.json (TypeScript/JavaScript), or requirements.txt/pyproject.toml (Python), and ensure dependencies are updated.