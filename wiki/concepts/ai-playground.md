# AI Playground

AI Playground is Databricks' no-code interface for prototyping and testing generative AI applications, including LLM queries and AI agents.

## Overview

AI Playground provides an interactive environment where users can:

- Query and compare multiple large language models side-by-side
- Prototype tool-calling AI agents without writing code
- Test retrieval-augmented generation (RAG) chatbots
- Export prototypes to production-ready Python code

## Core Capabilities

### LLM Comparison

Users can query multiple LLMs simultaneously to compare responses:

- Add models using the **+** button
- Synchronize queries across models using sync checkboxes
- Evaluate different model behaviors side-by-side
- Test prompt variations to identify optimal models

### Tool-Calling Agents

AI Playground supports prototyping agents with external capabilities:

**Built-in Tools:**
- `system.ai.python_exec` - Execute arbitrary Python code
- Unity Catalog functions - Call registered UC functions
- Vector Search - Query vector search indexes with source citation
- MCP servers - Connect to Databricks or external MCP servers

**Custom Tools:**
- Function definitions - Define custom functions for agent use
- Multiple tool selection - Agents automatically select appropriate tools

### RAG Prototyping

For workspaces with vector search indexes:

- Connect to existing vector search indexes
- Build question-answering bots grounded in specific documents
- Automatic source citation in responses
- Test retrieval quality interactively

## Code Export

AI Playground generates production-ready code:

**Export Format:**
- Python notebooks with agent definition
- ResponsesAgent implementation using Mosaic AI Agent Framework
- Local testing setup
- Code-based logging configuration
- Model registration and deployment code

**Post-Export Workflow:**
1. Address TODO items in generated notebooks
2. Iterate and debug agent behavior
3. Evaluate agent quality
4. Deploy to model serving endpoints

## Prerequisites

- Workspace access to required models and services
- For RAG: Pre-configured vector search index
- For deployment: Model serving endpoint access

## Integration Points

- **Unity Catalog** - Function registry and access control
- **Vector Search** - Document retrieval for RAG
- **Model Serving** - Deployment target for agents
- **Mosaic AI Agent Framework** - Production agent runtime
- **MCP Protocol** - External tool integration

## Use Cases

- Rapid prototyping of AI applications
- Model selection and comparison
- Tool-calling agent development
- RAG system validation
- Prompt engineering and testing

## Limitations

- Exported code may behave differently from playground sessions
- Requires iteration after export for production use
- Tool availability depends on workspace configuration

## Related Concepts

- [[databricks]] - Platform providing AI Playground
- [[rag]] - Retrieval-augmented generation implementation
- [[tool-use]] - Agent tool-calling patterns
- [[mosaic-ai-agent-framework]] - Production agent framework
- [[vector-search]] - Document retrieval backend
- [[unity-catalog]] - Function and data governance
- [[model-serving]] - Agent deployment infrastructure