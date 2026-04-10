---
explored: false
confidence: high
wiki_role: article
---

# Constitutional AI

Constitutional AI (CAI) is a training technique developed by Anthropic to improve ethical and legal compliance in large language models, particularly Claude. This approach aims to achieve AI alignment by teaching models to be harmless and helpful without relying on extensive or expensive human feedback.

## Overview

Constitutional AI addresses the challenge of training AI systems to behave ethically by using a structured approach based on a written "constitution" - a set of principles and guidelines that define desired behavior. The method was detailed in the 2022 paper "Constitutional AI: Harmlessness from AI Feedback" by Anthropic researchers.

## Training Process

Constitutional AI involves two distinct phases:

### Supervised Learning Phase
1. The model generates responses to prompts
2. It self-critiques these responses based on constitutional principles
3. The model revises its responses to better align with the constitution
4. The model is then fine-tuned on these revised, improved responses

### Reinforcement Learning from AI Feedback (RLAIF)
1. Multiple responses are generated for prompts
2. An AI system compares responses for constitutional compliance
3. This creates a dataset of AI-generated feedback
4. A preference model is trained to evaluate constitutional alignment
5. The main model is fine-tuned using this preference model

This process is similar to Reinforcement Learning from Human Feedback (RLHF), except that the comparisons used to train the preference model are AI-generated rather than human-generated.

## Claude's Constitution

The constitution used to train Claude has evolved significantly over time:

### Early Versions (2022-2023)
- First published in 2022
- 2023 update included 75 specific guidelines
- Drew from the 1948 UN Universal Declaration of Human Rights
- Totaled approximately 2,700 words

### 2026 Constitution
- Expanded to 23,000 words
- Provides more detailed context and rationale
- Explains reasoning behind guidelines like avoiding assistance with undermining democracy
- Released under Creative Commons CC0 license
- Lead author: Amanda Askell, with contributions from Joe Carlsmith, Chris Olah, Jared Kaplan, and Holden Karnofsky

*Time* magazine described the 2026 constitution as "somewhere between a moral philosophy thesis and a company culture blog post."

## Key Advantages

1. **Scalability**: Reduces dependence on human feedback for ethical training
2. **Consistency**: Provides systematic approach to ethical decision-making
3. **Transparency**: Makes ethical principles explicit and auditable
4. **Efficiency**: Can be more cost-effective than extensive human annotation

## Relationship to AI Safety

Constitutional AI represents Anthropic's approach to AI alignment - ensuring AI systems behave in ways that are beneficial and aligned with human values. The method attempts to encode ethical principles directly into the model's training process, making it a proactive rather than reactive approach to AI safety.

## Industry Impact

Anthropic has positioned Claude's constitution as a model for the industry to follow, promoting the idea that AI companies should develop explicit ethical frameworks for their systems. The open-source release of the constitution under Creative Commons licensing supports this goal of industry-wide adoption.

## Limitations and Challenges

- The effectiveness depends heavily on the quality and completeness of the constitutional principles
- Self-critique capabilities may be limited by the model's own understanding
- Cultural and contextual biases may still influence implementation
- The approach requires careful balance between helpfulness and harmlessness

## See Also

- AI Alignment
- Reinforcement Learning from Human Feedback (RLHF)
- AI Safety
- Claude (language model)