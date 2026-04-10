---
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-reference.md
ingested_at: 2026-04-05T11:00:51.198902+00:00
file_type: url
word_count: 851
compiled: false
---

# [no-title]

# Tool reference
Directory of Anthropic-provided tools and reference for optional tool definition properties.
---
This page is a reference for the tools Anthropic provides and the optional properties you can set on any tool definition. For a conceptual introduction to tool use, see [Tool use with Claude](/docs/en/agents-and-tools/tool-use/overview). For guidance on implementing tool use in your application, see [Define tools](/docs/en/agents-and-tools/tool-use/define-tools).
## Anthropic-provided tools
Anthropic provides two kinds of tools: \*\*server tools\*\* that execute on Anthropic's infrastructure, and \*\*client tools\*\* where Anthropic defines the schema but your application handles execution. Both kinds appear in your request's `tools` array alongside any user-defined tools.
| Tool | `type` | Execution | Status |
|---|---|---|---|
| [Web search tool](/docs/en/agents-and-tools/tool-use/web-search-tool) | `web\_search\_20260209`  
`web\_search\_20250305` | Server | GA |
| [Web fetch tool](/docs/en/agents-and-tools/tool-use/web-fetch-tool) | `web\_fetch\_20260209`  
`web\_fetch\_20250910` | Server | GA |
| [Code execution tool](/docs/en/agents-and-tools/tool-use/code-execution-tool) | `code\_execution\_20260120`  
`code\_execution\_20250825` | Server | GA |
| [Tool search tool](/docs/en/agents-and-tools/tool-use/tool-search-tool) | `tool\_search\_tool\_regex\_20251119`  
`tool\_search\_tool\_bm25\_20251119` | Server | GA |
| [MCP connector](/docs/en/agents-and-tools/mcp-connector) | `mcp\_toolset` | Server | Beta: `mcp-client-2025-11-20` |
| [Memory tool](/docs/en/agents-and-tools/tool-use/memory-tool) | `memory\_20250818` | Client | GA |
| [Bash tool](/docs/en/agents-and-tools/tool-use/bash-tool) | `bash\_20250124` | Client | GA |
| [Text editor tool](/docs/en/agents-and-tools/tool-use/text-editor-tool) | `text\_editor\_20250728`  
`text\_editor\_20250124` | Client | GA |
| [Computer use tool](/docs/en/agents-and-tools/tool-use/computer-use-tool) | `computer\_20251124`  
`computer\_20250124` | Client | Beta: `computer-use-2025-11-24`  
`computer-use-2025-01-24` |
For model compatibility, see each tool's page. Supported models vary by tool and by tool version.
The tool search `type` values also accept undated aliases: `tool\_search\_tool\_regex` and `tool\_search\_tool\_bm25`. These resolve to the latest dated version.
### Tool versioning
Most Anthropic-provided tools carry a `\_YYYYMMDD` suffix in the `type` string. A new version is released when the tool's behavior, schema, or model support changes. Older versions remain available so that existing integrations continue to work.
When a tool has multiple active versions, the relationship between them varies:
- \*\*Capability-keyed:\*\* `web\_search\_20260209` and `web\_fetch\_20260209` add dynamic content filtering over their predecessors. `code\_execution\_20260120` adds [programmatic tool calling](/docs/en/agents-and-tools/tool-use/programmatic-tool-calling) from within the sandbox. In each case, both the new and old versions are current; which one you use depends on whether you need the new capability.
- \*\*Model-keyed:\*\* `text\_editor\_20250728` is for Claude 4 models and `text\_editor\_20250124` is for earlier models. The version you use depends on the model you target.
- \*\*Variant, not version:\*\* `tool\_search\_tool\_regex\_20251119` and `tool\_search\_tool\_bm25\_20251119` are two search algorithms released together. Neither supersedes the other.
- \*\*Legacy:\*\* `code\_execution\_20250522` supports only Python. `code\_execution\_20250825` adds Bash and file operations.
The `mcp\_toolset` type is not date-versioned; versioning is carried in the `anthropic-beta` header instead.
## Tool definition properties
Every tool in the `tools` array, including user-defined tools, accepts optional properties that control how the tool is loaded, who can call it, and how its inputs are validated. These properties compose: you can set `defer\_loading` and `cache\_control` and `strict` on the same tool.
| Property | Purpose | Available on | Detailed guide |
|---|---|---|---|
| `cache\_control` | Set a prompt-cache breakpoint at this tool definition | All tools | [Prompt caching](/docs/en/build-with-claude/prompt-caching) |
| `strict` | Guarantee schema validation on tool names and inputs | All tools except `mcp\_toolset` | [Strict tool use](/docs/en/agents-and-tools/tool-use/strict-tool-use) |
| `defer\_loading` | Exclude the tool from the initial system prompt; load it on demand when tool search returns a `tool\_reference` for it | All tools (for `mcp\_toolset`, see [tool configuration](/docs/en/agents-and-tools/mcp-connector#mcp-toolset-configuration)) | [Tool search tool](/docs/en/agents-and-tools/tool-use/tool-search-tool) |
| `allowed\_callers` | Restrict which callers can call the tool | All tools except `mcp\_toolset` | [Programmatic tool calling](/docs/en/agents-and-tools/tool-use/programmatic-tool-calling#the-allowed-callers-field) |
| `input\_examples` | Provide example input objects to help Claude understand how to call the tool | User-defined and Anthropic-schema client tools. Not available on server tools. | [Define tools](/docs/en/agents-and-tools/tool-use/define-tools#providing-tool-use-examples) |
| `eager\_input\_streaming` | Enable fine-grained input streaming (`true`) or keep standard buffered streaming (`false`) for this tool | User-defined tools only | [Fine-grained tool streaming](/docs/en/agents-and-tools/tool-use/fine-grained-tool-streaming) |
### `allowed\_callers` values
`allowed\_callers` is an array that accepts any combination of:
| Value | Meaning |
|---|---|
| `"direct"` | The model can call this tool directly in a `tool\_use` block. This is the default if `allowed\_callers` is omitted. |
| `"code\_execution\_20260120"` | Code running inside a `code\_execution\_20260120` sandbox can call this tool. |
Omitting `"direct"` from the array (for example, `"allowed\_callers": ["code\_execution\_20260120"]`) means the tool is callable only from within code execution. The response's `tool\_use` block includes a `caller` field that identifies which caller called the tool. See [Programmatic tool calling](/docs/en/agents-and-tools/tool-use/programmatic-tool-calling#the-allowed-callers-field) for the full treatment, including the `caller` response shape and error behavior.
### `defer\_loading` and prompt caching
Tools with `defer\_loading: true` are stripped from the rendered tools section before the cache key is computed. They don't appear in the system-prompt prefix at all. When tool search discovers a deferred tool and returns a `tool\_reference` for it, the tool's full definition is expanded inline at that point in the conversation body, not in the prefix.
This means `defer\_loading: true` preserves your prompt cache. You can add deferred tools to a request without invalidating an existing cache entry, and the cache remains valid across the turn where the tool is discovered and the turn where it's called.
For how to combine `defer\_loading` with `cache\_control` breakpoints, see the [Tool search tool prompt caching guidance](/docs/en/agents-and-tools/tool-use/tool-search-tool#prompt-caching).