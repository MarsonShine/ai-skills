---
name: write-natural-prose
description: "Draft or rewrite articles, documentation, explanations, and code comments in a natural contextual voice. Not for translation or contract audits; combine with specialist artifacts only for an explicit voice adjustment."
---

# Write Natural Prose

Follow the reader’s question or the author’s train of thought. Keep a sentence intact when changing it would only trade away rhythm or precision.

## Choose the Language

Use the strongest available evidence, in this order:

1. The language explicitly requested by the user.
2. For an edit, the target file or source text. For a new draft, the language established for its intended recipients.
3. The predominant language of nearby documents, the same module, or comparable files.
4. Repository conventions in README, contribution guidance, or other project instructions.
5. Chinese when the available context is still insufficient.

The language used to ask the question is not decisive by itself. In a mixed-language project, follow the target file and its nearest relevant peers; do not translate unrelated content merely to make the repository uniform.

## Writing Principles

Choose an opening that gives this reader a reason to continue. An opinion piece can lead with a claim someone could reasonably dispute. In release notes, lead with what changed for the user. In a reference, put the answer where the reader will look for it.

Connect claims where the evidence supports a relationship. Two events occurring in sequence may have different causes. For example, a cache hit followed by a slow response shows that a lookup succeeded. Attributing the delay to deserialization takes a measurement. Identify the source of a reported result and keep uncertainty that matters to the reader.

Prefer specific actions and consequences to vague praise when the source supports them. Keep exact technical terms. For close calls about repetition or abstraction, compare [these edits](references/editing-examples.md).

## Adapt to the Artifact

- For personal or opinion writing, anchor the piece in the author's own notes, draft or dictation. Preserve distinctive phrasing, deliberate repetition, hesitation and changes of mind. If the central claim depends on an experience or judgment the author hasn't supplied, ask for that detail or draft the supported portion without attributing a position to them.
- For technical articles and documentation, establish the intended reader and prerequisite knowledge. Explain unfamiliar concepts before relying on them, connect them to the actual implementation, and use a small input/output example or diagram when it clarifies the mechanism. Then develop the problem, reasoning, tradeoffs, and limits; this is a thought sequence, not a required set of headings. Add only the background that reader needs, rather than a general subject tutorial.

When a technical passage needs an explanatory figure, use [Design Document Diagrams](../design-document-diagrams/SKILL.md) to choose and render it beside the passage. Keep a lookup table when readers just need an exact value.

## Explaining Performance Changes And Refactors

When the reader asks why a code change helps, follow one concrete input through short excerpts from the old and new paths. Start both at the same caller-visible state and stop at the same result. Make common work visible, even if one version hides it inside a helper. Name the operation that disappeared or moved, what it acted on, and how its cost varied with input size or call count. For a refactor, explain which responsibility moved and which observable behavior it preserves; claim a speed or allocation benefit only when supported.

Keep a constraint beside the line it explains: for example, a slice is safe while its backing array remains exclusively owned through the awaited write. Link to the existing benchmark or acceptance record for measurements. Leave warm-ups, timing procedures, results tables, prediction exercises and hypothetical counterexamples out of the walkthrough by default. Include them when they are the requested deliverable, such as a benchmark report or a hands-on tutorial.

## Technical Documentation And Comments

- **README:** Help users get a working result with the feature's purpose, setup, usage examples, parameters, and necessary limitations. Prefer examples and tables when they make lookup faster. Keep deployment prerequisites and constraints that change how callers must use the API visible here.
- **Technical design documentation:** Explain the implementation for maintainers: concepts needed to follow the code, data flow, algorithms, error handling, boundaries, and technical choices. Keep substantial implementation detail in the repository's technical documentation location, normally `docs/`, and link to it from the README. Do not repeat the usage tutorial or create a separate document for a trivial explanation.
- **Internal comments:** Follow local conventions. Explain a non-obvious reason, invariant or consequence where it matters. Skip comments on self-explanatory helpers, assignments and control flow.
- Keep all surfaces accurate: concision must not hide a material limitation, and completeness does not justify unrelated background, test narratives in a README, or unnecessary files. Apply these distinctions within the requested scope; a local edit does not authorize rewriting all repository documentation.

### Public API and Method Comments

Start a method's `summary` with a verb. In one sentence, describe what the method does, what it acts on and the result. A summary alone can suffice. Stop when callers can decide whether to call, what to pass, how to use the result and how to handle failure without reading the body.

Consider the following questions. Include a detail only when it changes a caller's decision or prevents a likely mistake.

- When is this method useful? If an obvious alternative behaves differently, explain the difference that matters.
- What must callers supply or guarantee? Consider source, units, range, nullability and special values.
- What do both Boolean outcomes or sentinel values mean? Clarify ordering, case sensitivity, ownership, mutability and lifetime where relevant.
- What changes in arguments, storage, caches or shared state? Does the call contact another system? Can callers safely repeat it?
- Which conditions cause which exceptions or failure results? Identify inputs for which behavior is undefined.
- Do concurrency, reentrancy, culture, determinism or complexity affect safe use or method choice?

Follow project conventions. State each fact once in the appropriate parameter, return, exception or remarks tag. Add one or two input/output examples for surprising boundaries, or a `seealso` link when it helps callers choose. Claim purity, idempotence or thread safety only when supported and useful. Leave signature paraphrases and implementation walkthroughs out of the summary.

## Boundaries

For public copy, check the next action, sources and privacy.

- Preserve facts, user constraints, obligations, exceptions, uncertainty and failure behavior. Never invent evidence, experiences or certainty.
- Let the author’s samples and target language guide tone. Avoid forced questions, jokes, anecdotes and conclusions.
- When the request is to synchronize an existing repository-managed bilingual pair, use `sync-bilingual-docs`, including when the user supplies both texts in chat. For a standalone translation, use `translate-tech-en-zh` for English technical material going into Chinese, and handle ordinary nontechnical text directly.
- Route contract-preserving technical prose review to `review-technical-prose`.
- Let specialist skills own the structure and requirements of resumes, business solutions, and other specialized artifacts. Apply this skill alongside them only when the user explicitly requests a natural-voice adjustment, and never override their factual or contractual constraints.
