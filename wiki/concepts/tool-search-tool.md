# Tool Search Tool

The tool search tool enables Claude to work with hundreds or thousands of tools by dynamically discovering and loading them on-demand. This approach solves two problems that compound quickly as tool libraries scale: context bloat and tool selection accuracy.
## How Tool Search Works
There are two tool search variants: Regex (`tool_search_tool_regex_20251119`) and BM25 (`tool_search_tool_bm25_20251119`). When you enable the tool search tool, Claude searches your tool catalog and loads only the tools it needs.
## Deferred Tool Loading
Mark tools for on-demand loading by adding `defer_loading: true` to their definitions. Tools without `defer_loading` are loaded into context immediately.
## Response Format
When Claude uses the tool search tool, the response includes new block types: `server_tool_use`, `tool_search_tool_result`, and `tool_reference` blocks.
## Custom Tool Search Implementation
You can implement your own tool search logic by returning `tool_reference` blocks from a custom tool.
## Limits and Best Practices
Maximum tools: 10,000 tools in your catalog. Search results: Returns 3-5 most relevant tools per search. Pattern length: Maximum 200 characters for regex patterns. Model support: Sonnet 4.0+, Opus 4.0+ only.
## Index Delta
This article relates to the following concepts: tool search, deferred loading, and context management. The edges are: `_tool_search` EXTENDS `context_management`, `deferred_loading` REQUIRES `tool_search`, and `context_management` CONTRASTS `tool_selection_accuracy`.