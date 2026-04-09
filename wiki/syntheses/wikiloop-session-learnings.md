---
explored: false
confidence: medium
wiki_role: article
---

# WikiLoop Session Learnings

Key insights from WikiLoop development and operation, distilled from production session notes.

## Search Architecture Insights

**BM25 superiority over TF-IDF**: BM25 consistently outperforms raw term frequency for document search in WikiLoop's knowledge base. The `rank-bm25` library provides reliable implementation.

**Filename-content alignment**: WikiLoop's search relies heavily on filename structure. When content doesn't match filename (e.g., `claude-code-skills.md` vs `slash-commands-claude-code.md`), structural search boosts fail. Filename naming is first-class in the system's information architecture.

## Loop Safety Mechanisms

**Collision detection**: The `compiled_this_session` flag prevents overwriting high-quality articles during the same compilation run. Without this protection, multiple passes can degrade article quality through repeated rewrites.

**Gap saturation prevention**: Skip curation for knowledge gaps already scoring >= 0.7. Prevents infinite loops attempting to improve already-adequate coverage.

## Source Quality Correlation

**Quality propagation principle**: Article quality directly correlates with source document quality:
- 14,480-word official documentation → 10/10 article (hooks)
- Summary articles → 6/10 article (subagents)

**Primary source rule**: Always ingest from `docs.anthropic.com` directly rather than derivative sources for maximum fidelity.

## SAG vs RAG Architecture

WikiLoop implements **Synthesis-Augmented Generation (SAG)**, not Retrieval-Augmented Generation (RAG):
- **RAG**: Retrieves existing chunks unchanged
- **SAG**: Synthesizes new structured knowledge from sources

This architectural difference enables WikiLoop to create novel cross-connections and generate insights beyond simple information retrieval.

## Production Reality vs Metrics

**CLI correctness over scores**: Correct CLI query results matter more than WikiScore metrics. A system with 0.9+ WikiScore but wrong CLI results represents metric gaming rather than functional knowledge management.

**Validation hierarchy**: 
1. CLI returns correct articles for queries
2. Articles contain accurate, synthesized information
3. WikiScore reflects actual utility

WikiScore 0.93 with correct CLI results indicates a working product. WikiScore 0.9+ with incorrect CLI results indicates measurement dysfunction.