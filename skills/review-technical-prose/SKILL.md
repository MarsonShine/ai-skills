---
name: review-technical-prose
description: "Review or edit technical prose for complete contracts, placement, duplication, and concision. Not for translation, code review, document synchronization, or authoring-session residue alone."
---

# Review Technical Prose

Preserve every load-bearing fact, then remove repetition, authoring residue, and decoration. Shorter text is not automatically better.

## Workflow

Use the requested scope, intended reader and artifact type to decide what matters. Check disputed claims against the owning code, configuration or source document. Flag a missing definition or example when the reader needs it to understand the behavior.

Keep the local contract complete enough for safe use. A cut that removes the actor, a condition, timing, order, obligation, exception, ownership, side effect or failure can change what callers expect. Keep extended rationale in its authoritative home and link to it where useful.

For edits, follow the repository's documentation rules. Change the source of generated material and regenerate affected outputs. Run required gates and checks relevant to the change, such as a link check after moving a section or a rendering check for a user-visible message.

Consult [the editorial standard](references/editorial-standard.md) when deciding where a contract belongs, what a particular document must cover, or how to explain a performance change. For a request confined to authoring-session residue, use [Trim Reasoning Leakage](../trim-reasoning-leakage/SKILL.md).

When a figure carries part of the contract, check it against the same evidence as the prose. Use [Design Document Diagrams](../design-document-diagrams/SKILL.md) when a scoped edit calls for redrawing it. In a review, report the specific missing relationship or misleading edge.

## Boundaries

- Review or audit requests report findings without editing unless the user also asks for changes.
- Do not rewrite frozen archives, vendored documentation, generated output, or recorded fixtures at the derivative layer.
- Do not replace precise technical nouns with vague words such as “thing,” “shape,” or “flow” merely to sound simpler.
- Ask when two placements are equally valid and the choice changes long-term ownership.

## Output

Report findings or edits within the inspected scope. Mention a retained passage, open question, regenerated file or check when it affects the reader's decision or confidence in the result.
