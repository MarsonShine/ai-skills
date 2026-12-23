# Technical Prose Editorial Standard

## Preserve the Complete Proposition

When a rewrite could change a contract, compare the original and revised wording for the clauses that apply:

- who acts and what happens;
- conditions, timing, and order;
- must, may, should, or never;
- negative guarantees and exceptions;
- ownership and side effects;
- failure behavior and user consequence.

Remove adjectives, repetition, and narration only when those clauses remain clear. Keep non-obvious rationale locally when omitting it could cause misuse; otherwise link to its authoritative explanation.

## Place Detail at Its Owner

- A parent overview explains its own subject fully and summarizes direct children.
- A tutorial leads an identified reader through ordered work to an observable result.
- A reference supports lookup within a declared scope without requiring sequential reading.
- Generated catalogs are edited through their generator or source metadata.
- A mixed tutorial/reference document should be split when both forms are substantial.

## Coverage by Surface

- **READMEs:** user-facing purpose and behavior, deployment prerequisites, working examples, parameters, relevant extension points, and necessary limitations, including user/model-visible effects. Prefer examples and tables where useful. Keep constraints that change correct use visible; move extended algorithms, extreme-case analysis, and test detail to design documentation.
- **Technical design docs:** maintainer-facing responsibilities, dependencies, implementation principles, data flow, algorithms, errors, boundaries, and tradeoffs. Explain prerequisites needed to follow that implementation, connect terminology to code, and link to the README instead of duplicating its usage tutorial. Follow the repository's location, normally `docs/`; do not split a trivial explanation into another file.
- **Public API/XML docs:** follow project format and check [method comments](#method-comments) from the caller's perspective. Preserve timing, cancellation and durability guarantees where applicable. Keep implementation walkthroughs in design docs.
- **Internal comments:** non-obvious invariants, reasons, race ordering, ownership, security, and surprising failure behavior. Do not restate code or turn comments into an implementation article.
- **Technical articles:** establish the intended reader, explain needed concepts before relying on them, and connect mechanisms to concrete examples and their limits. A general subject tutorial is unnecessary when a short definition and example suffice.
- **Tests and configuration:** explain a surprising fixture, observation method, platform constraint or consequence of load order. Skip inventories.
- **Postmortems:** retain sequence, evidence, cause, impact and prevention. Distinguish confirmed causes from hypotheses.
- **Decision records:** unique rationale, alternatives, consequences, verification evidence, and known gaps.
- **Prompts and visible strings:** exact wording is behavior; check the rendered or model-visible output. When a catalog extracts a fragment, read it alone. Keep the trigger and decisive exclusions in the extracted text.
- **Diagnostics:** failing subject, violated rule, and corrective action.

## Method Comments

Read the signature and documentation before the body. Can callers decide when to use the method, what inputs are valid, what the result means, what state changes and how to handle failures? A simple method may need only a one-sentence, verb-led summary.

Check the answers against the API contract, implementation and relevant tests. Flag missing constraints that could cause misuse, ambiguous Boolean or sentinel results, and exceptions without their triggering conditions. Verify boundary examples and any claims about purity, safe retries, thread safety or performance. Distinguish documented guarantees from incidental behavior. Flag uncertain claims instead of inventing a guarantee.

Remove repeated facts and descriptions of obvious code when no decision or maintenance rationale is lost. Respect required project tags. Otherwise, report the specific misunderstanding a missing detail could cause. An absent tag or example alone is not a defect.

## Performance And Refactoring Walkthroughs

Compare excerpts at the same input state and output boundary. If the old snippet starts after materialization but the new snippet includes reading the input, restore that missing step before judging the cost. Check that the reader can identify the changed operation, its owner, the work it saves or the responsibility it moves, and the real lifetime, budget or failure rule it must preserve.

Flag benchmark narration that interrupts the code explanation. Prefer a link to the runnable case or acceptance evidence. Remove repeated numbers, exercise prompts and speculative scenarios unless the reader asked for an experiment or tutorial. Preserve a concrete condition when omitting it would make the proposed technique incorrect. Keep measurements scoped to the path and metric actually tested.

## Duplication and Length

Search distinctive phrases and keep one home for extended explanation. Replace duplicates with links when the local reader can still use the interface safely. Treat word budgets as discovery and design constraints, never as permission to delete obligations.

Check prerequisite knowledge as well as completeness. An explanation that starts with specialized terms the intended reader cannot interpret is missing context even when its facts are correct. Add only the definitions, component relationships, or input/output example needed to understand the mechanism; retain precise technical names rather than replacing them with vague language.

## Calibration Examples

**Too short:** “The worker cleans up during shutdown.”

**Enough:** “Shutdown requests worker cancellation and waits for the worker to release its child processes before disposal resolves.”

**Too much:** A callback walkthrough after that sentence adds no caller-visible guarantee.

**Keep:** “Only administrators may export logs.” Rewriting it as “Administrators can export logs” loses the exclusion.

**Control-flow narration:** “First normalize the label, then truncate it, then wrap it.” Delete this when the code already shows it.

**Useful test rationale:** “Two round trips must produce four durable entries; the projection deduplicates the shared prefix.”

**Local contract plus linked rationale:** State the caller-visible behavior and failure locally, then link the algorithm or history instead of repeating it.
