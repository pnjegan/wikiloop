---
explored: false
confidence: low
wiki_role: article
---

# Multi-Agent Bug Hunting

A systematic approach to software bug discovery using multiple AI agents with distinct roles and perspectives. This method, originally developed by @systematicls and demonstrated by @danpeguine, leverages the principle of adversarial collaboration to improve bug detection rates.

## Core Method

The approach employs three specialized agents:

### Hunter Agent
- Primary role: Actively search for potential bugs and vulnerabilities
- Focuses on edge cases, unusual inputs, and system boundaries
- Takes an aggressive stance toward finding problems

### Skeptic Agent
- Primary role: Challenge and validate findings from the Hunter Agent
- Questions assumptions and tests the reproducibility of reported bugs
- Provides counter-arguments and alternative explanations

### Referee Agent
- Primary role: Arbitrate between Hunter and Skeptic findings
- Makes final determinations on bug validity
- Synthesizes insights from both perspectives

## Implementation

The method requires:
1. Context reset between agent sessions (e.g., `/reset` command)
2. Distinct prompts for each agent role
3. Systematic handoffs between agents
4. Documentation of each agent's findings

## Benefits

- **Reduced False Positives**: Skeptic agent filters out spurious findings
- **Comprehensive Coverage**: Hunter agent explores edge cases systematically
- **Objective Evaluation**: Referee agent provides neutral assessment
- **Adversarial Validation**: Multiple perspectives reduce confirmation bias

## Practical Application

This approach can be applied to:
- Code review processes
- Security audits
- System testing
- Quality assurance workflows

## Related Methods

- Red team / Blue team security testing
- Adversarial machine learning
- Multi-agent debugging systems
- Collaborative AI workflows