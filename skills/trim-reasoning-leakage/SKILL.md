---
name: trim-reasoning-leakage
description: "Remove authoring-session, plan, or PR/review residue from durable prose so it stands alone. Not for general copyediting, correctness review, or code simplification."
---

# Trim Reasoning Leakage

Durable prose should be verifiable from the repository and its intentional external references, without access to a private chat, draft plan, or review conversation.

## Test Every Suspect Passage

Ask whether a reader at the current repository state can resolve every reference and verify every claim without the authoring session. If not, preserve each factual clause in repository terms and remove the transcript around it. Delete a passage outright only when it contains no useful proposition.

The workflow below preserves complete propositions without loading another skill. Read `references/leakage-patterns.md` when taxonomy or search probes help, and `references/rewrite-examples.md` for borderline edits. Use `../review-technical-prose/SKILL.md` only when the request also needs broader contract or information-placement review.

## Workflow

1. Confirm scope and read repository exclusions. Do not edit vendored code, frozen archives, generated output, or recorded fixtures at the derivative layer.
2. When auditing a collection, use search probes to find candidates and read surrounding prose for cases the probes miss. For a supplied passage, work directly on that passage.
3. For an audit alone, stop after reporting each location, the reader impact and a suggested correction. Preserve factual clauses and flag any unresolved source. Leave files, generated output and work trackers untouched.
4. For an authorized edit, trace generated text to its owner and update the source before regenerating.
5. Preserve the facts the passage carries. Check conditions, exceptions and failure behavior against their owner when an edit could change an obligation.
6. Rewrite surviving facts in present repository terms. Move future work to its tracker only within the authorized scope. Otherwise identify the follow-up in the report.
7. Check that the edited passage makes sense on its own and its references resolve. Repeat a search when coverage of a collection matters. Run applicable repository checks for the affected output.

## Boundaries

- Keep resolvable issue and standard references, required suppression reasons, measured provenance, runtime old/new states, and sanctioned history inside decision records or postmortems.
- Do not turn a future or hypothetical design into a claim that it already exists.
- Do not replace an obligation with an endorsement or delete provenance from a measured limit.
- Treat model-visible and user-visible wording as behavior; require its normal validation instead of silently changing it.
