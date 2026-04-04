# compile.py — Contract

Reads a raw/ source document and writes a structured wiki article.
The ONLY place new knowledge enters the wiki.

## Critical rules
- NEVER writes to raw/
- NEVER imports score.py
- NEVER maintains the index (index.py does that)
- validate_write_target() blocks writes outside wiki/

## System prompt
Reads `src/prompts/AGENT.md` as the LLM system prompt.
Reads `index.md` for routing context (where does this knowledge fit?).

## Output: CompileResult dataclass
```python
file: str           # path of wiki article written (wiki/concepts/...)
action: str         # "create" or "update"
content: str        # the article markdown
index_delta: dict   # {summary, concepts, edges, gaps}
```

## LLM output format
Returns JSON with: file, action, content, index_delta, new_directory_proposed.
If malformed JSON: raises CompileError.

## After compile returns
loop.py calls index.update(result) — NOT compile.py.
compile.py marks the raw doc frontmatter as `compiled: true`.
