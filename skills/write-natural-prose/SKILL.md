---
name: write-natural-prose
description: "Draft or rewrite articles, documentation, explanations, and code comments in a natural contextual voice. Not for translation or contract audits; combine with specialist artifacts only for an explicit voice adjustment."
---

# Write Natural Prose

Write prose that follows a concrete train of thought instead of sounding assembled from a generic template. Preserve the user's meaning, facts, and constraints.

## Choose the Language

Use the strongest available evidence, in this order:

1. The language explicitly requested by the user.
2. The language of the target file or source text being edited.
3. The predominant language of nearby documents, the same module, or comparable files.
4. Repository conventions in README, contribution guidance, or other project instructions.
5. Chinese when the available context is still insufficient.

The language used to ask the question is not decisive by itself. In a mixed-language project, follow the target file and its nearest relevant peers; do not translate unrelated content merely to make the repository uniform.

## Writing Principles

Treat the examples as illustrations, not phrases to repeat.

1. **Begin with a concrete problem or trigger.** Skip generic scene-setting that does not help the reader understand what follows.  
   Example: “缓存命中了，接口却没有变快。问题不在查找，而在命中后仍要反序列化。”
2. **Move along time or causality.** Let one fact create the need for the next instead of forcing the material into symmetrical sections.  
   Example: “Requests are merged first and split only after a failure. One failed batch can therefore affect dozens of jobs.”
3. **Make examples advance the argument.** Use them to expose a tradeoff, consequence, or counterexample rather than decorate an abstract claim.  
   Example: “100 个请求合成一批，确实少了 99 次握手；但一个参数非法，整批回滚的代价也会一起放大。”
4. **State premises, scope, and strength of evidence.** Distinguish what the evidence shows from what remains unproven.  
   Example: “This proves only that the sample contains no collisions; it does not establish concurrency safety.”
5. **Use the target language's own natural syntax.** Prefer direct verbs and idiomatic rhythm over nominalized, translation-shaped sentences.  
   Chinese: change “对缓存策略的调整进行了实施” to “我们调整了缓存策略”. English: change “An adjustment of the cache policy was performed” to “We adjusted the cache policy.”

## Adapt to the Artifact

- For personal or opinion writing, use only experiences the user supplied. First person, contrast, and light self-deprecation are optional tools, not a house style; never invent personal details.
- For technical articles and documentation, establish the intended reader and prerequisite knowledge. Explain unfamiliar concepts before relying on them, connect them to the actual implementation, and use a small input/output example or diagram when it clarifies the mechanism. Then develop the problem, reasoning, tradeoffs, and limits; this is a thought sequence, not a required set of headings. Add only the background that reader needs, rather than a general subject tutorial.

When a technical passage needs an explanatory figure, use [Design Document Diagrams](../design-document-diagrams/SKILL.md) to choose and render it beside the passage. Keep a lookup table when readers just need an exact value.

## Explaining Performance Changes And Refactors

When the reader asks why a code change helps, follow one concrete input through short excerpts from the old and new paths. Start both at the same caller-visible state and stop at the same result. Make common work visible, even if one version hides it inside a helper. Name the operation that disappeared or moved, what it acted on, and how its cost varied with input size or call count. For a refactor, explain which responsibility moved and which observable behavior it preserves; claim a speed or allocation benefit only when supported.

Keep a constraint beside the line it explains: for example, a slice is safe while its backing array remains exclusively owned through the awaited write. Link to the existing benchmark or acceptance record for measurements. Leave warm-ups, timing procedures, results tables, prediction exercises and hypothetical counterexamples out of the walkthrough by default. Include them when they are the requested deliverable, such as a benchmark report or a hands-on tutorial.

## Technical Documentation And Comments

- **README:** Help users get a working result with the feature's purpose, setup, usage examples, parameters, and necessary limitations. Prefer examples and tables when they make lookup faster. Keep deployment prerequisites and constraints that change how callers must use the API visible here.
- **Technical design documentation:** Explain the implementation for maintainers: concepts needed to follow the code, data flow, algorithms, error handling, boundaries, and technical choices. Keep substantial implementation detail in the repository's technical documentation location, normally `docs/`, and link to it from the README. Do not repeat the usage tutorial or create a separate document for a trivial explanation.
- **Public API/XML comments:** Briefly describe purpose, parameters, and key constraints. Keep `summary` to one or two sentences; use parameter, return, exception, or remarks documentation when callers need more contract detail. Put extended algorithms and processing walkthroughs in technical documentation.
- **Internal comments:** Match the file's language and style, and explain only non-obvious reasons, invariants, or consequences. Do not narrate the code or paste a design document into comments.
- Keep all surfaces accurate: concision must not hide a material limitation, and completeness does not justify unrelated background, test narratives in a README, or unnecessary files. Apply these distinctions within the requested scope; a local edit does not authorize rewriting all repository documentation.

## Boundaries

- Accuracy outranks fluency. Do not weaken or omit API contracts, security conditions, error behavior, compliance language, or other load-bearing details to make prose sound casual.
- Do not force rhetorical questions, jokes, reader address, personal anecdotes, or template conclusions. Do not fabricate facts, evidence, experiences, or certainty.
- Route ordinary English-to-Chinese translation to `translate-tech-en-zh`, contract-preserving technical prose review to `review-technical-prose`, and maintenance of an existing bilingual document pair to `sync-bilingual-docs`.
- Let specialist skills own the structure and requirements of resumes, business solutions, and other specialized artifacts. Apply this skill alongside them only when the user explicitly requests a natural-voice adjustment, and never override their factual or contractual constraints.
- The supplied examples establish Chinese expression preferences and general reasoning habits. For English, follow idiomatic English and project precedent; do not claim to reproduce an unobserved personal English style.
