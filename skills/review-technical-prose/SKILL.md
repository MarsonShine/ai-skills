---
name: review-technical-prose
description: "Review or edit technical prose for complete contracts, placement, duplication, and concision. Not for translation, code review, document synchronization, or authoring-session residue alone."
---

# Review Technical Prose

Keep facts the reader relies on. Shorter text is not automatically better.

## Workflow

Read for the intended audience and artifact. Keep what works. Trim repetition or drafting residue, restructure misplaced detail, and add or restore missing facts only when supported by the owning source. Flag unresolved claims.

Keep what readers need to act safely at the point of use. Preserve who does what, when, under which conditions and exceptions, and who handles failures or side effects. Link extended rationale.

For edits, follow the repository's documentation rules. Change the source of generated material and regenerate affected outputs. Run required gates and checks relevant to the change, such as a link check after moving a section or a rendering check for a user-visible message.

Consult [the editorial standard](references/editorial-standard.md) for method comments, placement, coverage or performance explanations. For a request confined to authoring-session residue, use [Trim Reasoning Leakage](../trim-reasoning-leakage/SKILL.md).

When a figure carries part of the contract, check it against the same evidence as the prose. Use [Design Document Diagrams](../design-document-diagrams/SKILL.md) when a scoped edit calls for redrawing it. In a review, report the specific missing relationship or misleading edge.

## Boundaries

- Review or audit requests report findings without editing unless the user also asks for changes.
- Do not rewrite frozen archives, vendored documentation, generated output, or recorded fixtures at the derivative layer.
- Do not replace precise technical nouns with vague words such as “thing,” “shape,” or “flow” merely to sound simpler.
- Ask when two placements are equally valid and the choice changes long-term ownership.

## Output

Report findings or edits within the inspected scope. Mention a retained passage, open question, regenerated file or check when it affects the reader's decision or confidence in the result.
