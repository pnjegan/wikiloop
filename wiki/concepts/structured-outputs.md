# Structured Outputs

Structured outputs constrain Claude's responses to follow a specific schema, ensuring valid, parseable output for downstream processing. Two complementary features are available: - **JSON outputs** (`output_config.format`): Get Claude's response in a specific JSON format - **Strict tool use** (`strict: true`): Guarantee schema validation on tool names and inputs

## Why Use Structured Outputs
Without structured outputs, Claude can generate malformed JSON responses or invalid tool inputs that break your applications. Even with careful prompting, you may encounter: - Parsing errors from invalid JSON syntax - Missing required fields - Inconsistent data types - Schema violations requiring error handling and retries

## JSON Outputs
JSON outputs control Claude's response format, ensuring Claude returns valid JSON matching your schema. Use JSON outputs when you need to: - Control Claude's response format - Extract data from images or text - Generate structured reports - Format API responses

### Quick Start
```bash
Shell
 curl https://api.anthropic.com/v1/messages \
  -H "content-type: application/json" \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -d '{ "model": "claude-opus-4-6", "max_tokens": 1024, "messages": [ { "role": "user", "content": "Extract the key information from this email: John Smith (john@example.com) is interested in our Enterprise plan and wants to schedule a demo for next Tuesday at 2pm." } ], "output_config": { "format": { "type": "json_schema", "schema": { "type": "object", "properties": { "name": {"type": "string"}, "email": {"type": "string"}, "plan_interest": {"type": "string"}, "demo_requested": {"type": "boolean"} }, "required": ["name", "email", "plan_interest", "demo_requested"], "additionalProperties": false } } } }'
```

### How it Works
Create a JSON schema that describes the structure you want Claude to follow. The schema uses standard JSON Schema format with some limitations. Include the `output_config.format` parameter in your API request with `type: "json_schema"` and your schema definition. Claude's response is valid JSON matching your schema, returned in `response.content[0].text`.

## Index Delta
- **Summary**: Structured outputs ensure Claude's responses are valid JSON, preventing parsing errors and schema violations.
- **Concepts**: ['structured-outputs', 'json-outputs', 'strict-tool-use']
- **Edges**: [['structured-outputs', 'json-outputs', 'EXTENDS'], ['structured-outputs', 'strict-tool-use', 'CONTRASTS']]
- **Gaps**: ['error-handling', 'schema-validation']
