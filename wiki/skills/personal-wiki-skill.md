---
explored: false
confidence: high
wiki_role: article
---

# Personal Wiki Skill

A Claude skill for compiling personal data into a structured knowledge wiki. This skill transforms raw personal data (journals, notes, messages) into a coherent map of understanding organized around patterns, relationships, and meaning.

## Overview

The Personal Wiki skill creates a Wikipedia-like knowledge base covering one person's entire inner and outer world: projects, people, ideas, taste, influences, emotions, principles, and patterns of thinking. Unlike traditional filing systems, it emphasizes synthesis over storage, understanding over categorization.

## Core Commands

- `ingest` — Convert source data into standardized markdown entries
- `absorb [date-range]` — Compile entries into wiki articles
- `query <question>` — Ask questions about the compiled knowledge
- `cleanup` — Audit and enrich existing articles
- `breakdown` — Find and create missing articles
- `status` — Show compilation statistics

## Architecture

The skill maintains three distinct layers:

- **data/** — Original source files (immutable after ingest)
- **raw/entries/** — Standardized markdown entries with YAML frontmatter
- **wiki/** — Compiled knowledge base with articles, index, and backlinks

## Data Processing Philosophy

### Writer-Centric Approach

The skill functions as a writer compiling understanding, not a filing clerk organizing facts. Every entry must be absorbed somewhere, but "absorbed" means understood and woven into the wiki's fabric of meaning.

### Question-Driven Synthesis

The core question is never "where do I put this fact?" but "what does this mean, and how does it connect to what I already know?" This drives the creation of concept articles that capture patterns, themes, and recurring ideas.

### Gravitational Pull Resistance

The skill actively resists the tendency to append new information to existing large articles. Instead, it encourages the creation of focused articles organized around specific concepts, relationships, or patterns.

## Article Structure

### Directory Organization

Articles are organized into directories that emerge from the data:

- **people/** — Named individuals and their roles
- **projects/** — Things built with serious commitment
- **philosophies/** — Articulated intellectual positions
- **patterns/** — Recurring behavioral cycles
- **eras/** — Major biographical phases
- **transitions/** — Liminal periods between commitments
- **decisions/** — Inflection points with documented reasoning

### Writing Style

Articles follow Wikipedia conventions: flat, factual, encyclopedic tone. The article remains neutral while direct quotes from source entries carry emotional weight. This creates a clear separation between documented facts and subjective experience.

## Key Features

### Intelligent Absorption

The absorption process reads entries chronologically, matches them against existing articles, and either enriches existing content or creates new articles based on thematic significance. Every 15 entries, the system performs quality audits to ensure coherent narrative structure.

### Pattern Recognition

The skill identifies recurring themes across multiple entries and promotes them to concept articles. These pattern articles often become the most valuable parts of the wiki, revealing the underlying structure of thought and behavior.

### Checkpoint System

Regular checkpoints rebuild the master index and backlinks, audit article quality, and ensure the directory structure remains appropriate for the emerging content.

### Query Engine

The query system navigates the wiki using the master index and backlink analysis to answer questions about relationships, patterns, decisions, and biographical themes.

## Quality Metrics

### The Concrete Noun Test

Entities deserve articles if they pass the test: "X is a ___" where the blank can be filled with person, place, company, event, philosophy, or pattern. Generic technologies or passing mentions don't qualify.

### The Three-Sentence Rule

New articles require at least three meaningful sentences. If insufficient material exists, the entity is noted within related articles until more content accumulates.

### The Steve Jobs Test

Articles should be organized thematically rather than chronologically. Good structure uses sections like "Origins" and "Career" rather than "The March Meeting" and "April Pivot."

## Technical Implementation

### Ingest Processing

The ingest phase converts various data formats (Day One JSON, Apple Notes, Obsidian vaults, CSV files) into standardized markdown with YAML frontmatter containing metadata and source attribution.

### Parallel Processing

Cleanup and breakdown operations use parallel subagents to process multiple articles simultaneously, improving efficiency while maintaining quality through structured auditing.

### Source Attribution

Every article maintains frontmatter citing source entry IDs, ensuring all claims trace back to original data while supporting the neutral encyclopedic tone.

## Related Concepts

- [[Knowledge Management]] — Broader context for personal information organization
- [[WikiLoop]] — Related wiki compilation approach for different domains
- [[Agentic Workflows]] — AI-driven content processing patterns
- [[Context Management]] — Handling large amounts of personal data
- [[Tool Design]] — Principles for effective AI-human collaboration tools