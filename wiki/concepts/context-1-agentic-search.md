---
explored: false
confidence: high
wiki_role: article
---

# Context-1 Agentic Search Model

Context-1 is a 20B parameter specialized agentic search model released by Chroma that operates as a retrieval subagent for multi-hop reasoning tasks. Rather than expanding context windows indefinitely, Context-1 represents a surgical approach to retrieval-augmented generation through specialized subagent architecture.

## Architecture

Context-1 is derived from **gpt-oss-20B**, a Mixture of Experts (MoE) architecture fine-tuned using:
- Supervised Fine-Tuning (SFT)
- Reinforcement Learning via CISPO (staged curriculum optimization)

The model operates within an agent harness that provides access to specialized tools:
- `search_corpus` - hybrid BM25 + dense search
- `grep_corpus` - regex-based search
- `read_document` - document reading capability
- `prune_chunks` - context pruning functionality

## Key Innovation: Self-Editing Context

Context-1's most significant technical innovation is **self-editing context** with a pruning accuracy of 0.94. The model proactively:
- Reviews accumulated context during multi-turn searches
- Identifies and discards redundant or irrelevant passages
- Maintains a lean 32k context window through "soft limit pruning"
- Prevents "context rot" that degrades reasoning in longer chains

## Multi-Hop Reasoning Process

1. **Query Decomposition** - Breaks complex questions into targeted subqueries
2. **Parallel Tool Execution** - Averages 2.56 tool calls per turn
3. **Iterative Search** - Sequential exploration of the corpus
4. **Context Pruning** - Mid-search removal of irrelevant information
5. **Golden Context Delivery** - Curated results for downstream frontier models

## Performance Characteristics

Context-1 demonstrates competitive performance with frontier models while offering significant efficiency gains:
- **10x faster inference** than general-purpose frontier models
- **25x cheaper** operational costs for retrieval tasks
- Comparable accuracy to GPT-5.4 when run in 4x parallel configuration
- Maintains performance across increasing hop-count scenarios

## Training Data Generation

Chroma open-sourced the `context-1-data-gen` tool that creates synthetic multi-hop tasks using an "Explore → Verify → Distract → Index" pipeline across four domains:
- **Web** - Multi-step research tasks
- **SEC** - Financial document analysis (10-K, 20-F filings)
- **Patents** - USPTO prior-art search tasks
- **Email** - Complex email corpus navigation

The pipeline generates "topical distractors" - documents that appear relevant but are logically useless - preventing models from hallucinating correct answers through keyword matching.

## Architectural Significance

### Decoupled Search and Generation
Context-1 represents a shift from traditional RAG where developers manage retrieval logic to **model-managed retrieval**. The specialized subagent handles the entire search process autonomously.

### Tiered RAG Architecture
This approach champions a tiered system where:
1. High-speed subagent (Context-1) curates information
2. Downstream frontier model performs final reasoning
3. System avoids latency and cost penalties of massive context windows

## Benchmark Performance

Context-1 was evaluated against 2026-era models including gpt-oss-120b, gpt-5.2, gpt-5.4, and Sonnet/Opus 4.5-4.6 families across:
- BrowseComp-Plus
- SealQA  
- FRAMES
- HotpotQA

Results demonstrate that specialized 20B models can match or exceed the retrieval performance of much larger general-purpose models.

## Impact on AI System Design

Context-1 challenges the prevailing "bigger context window" approach by proving that:
- Specialized subagents can outperform massive general models in specific domains
- Surgical context management beats brute-force memory expansion
- Multi-agent architectures offer superior cost-performance trade-offs
- The "scout model" strategy enables more efficient AI system design