# Slicing Rules

Use these rules to turn a large software request into reviewable, buildable delivery units. The aim is not the smallest possible diff; it is the smallest coherent change a human can understand, validate, and redirect independently.

## Confirm Activation

Use these rules only after the user explicitly chooses staged delivery or repository instructions require human review checkpoints. Size, complexity, multiple files, or multiple responsibilities do not activate this workflow on their own.

Valid signals include requests for one slice or commit per review turn, a slice ledger, commit-by-commit delivery, or an explicit `$reviewable-change-slices` invocation. A technical migration sequence alone does not establish a human checkpoint.

## Find Responsibility Boundaries

Prefer a new slice when work changes a different:

- observable behavior or acceptance criterion;
- security or failure policy;
- subsystem, module, or deployment boundary;
- data migration or compatibility phase;
- public contract;
- operational concern such as telemetry, health, packaging, or CI;
- reversible decision.

A useful slice has one sentence explaining why it exists without joining unrelated clauses with "and."

## Keep Coupled Evidence Together

Do not split:

- an implementation or bug fix from the necessary validation evidence, including any test changes that prove the same behavior;
- a compile-time contract change from the minimum caller updates needed to build;
- a schema change from the minimum mapping or migration needed to apply it safely;
- required documentation from the behavior it documents when users would otherwise receive an incomplete change.

Avoid artificial commits that only create a broken intermediate state.

## Split Cross-Cutting Work Safely

For broad migrations and refactors, prefer compatibility phases:

1. introduce a compatible seam or new contract;
2. migrate one consumer group;
3. migrate remaining groups in independently reviewable slices;
4. remove the compatibility path;
5. perform optional cleanup separately.

Each phase should build and should preserve or intentionally change observable behavior with evidence.

For security remediation, separate configuration, authentication, authorization, data migration, endpoint hardening, and operational rollout unless they are inseparable for a safe intermediate state.

For infrastructure work, separate registration/composition, provider alignment, migrations, health checks, container packaging, and observability.

## Order The Ledger

Order slices by:

1. safety prerequisites and failing regression evidence;
2. contracts or seams required by later work;
3. behavior changes;
4. migration and rollout;
5. deletion and cleanup;
6. optional polish.

Make dependencies explicit. A later slice may depend on an earlier one, but the active slice must not quietly implement its dependents.

## Apply The Review Budget

The defaults are at most 8 production files and roughly 400 changed lines of non-generated production code. Tests, docs, lockfiles, migrations, and generated files still count toward human review even when excluded from that numeric production-code signal.

When either default is likely to be crossed, look for a coherent split using the responsibility rules above. If no safe split exists, explain the coupling and finish the authorized slice. Pause for approval only when exceeding an explicit user or repository limit, not these default review signals.

Do not game the budget by compressing code, moving changes into generated output, or hiding unrelated edits in a mechanical rewrite.

## Respect Existing Work

Inspect the working tree before editing. Treat pre-existing changes as user-owned:

- do not revert them;
- do not stage them with the active slice;
- do not reformat or rename around them without need;
- report overlap before proceeding when isolation is unsafe.

## Interpret User Overrides

Honor explicit delivery and review instructions. Examples include the following requests.

- "Do all slices in one pass."
- "Continue through the whole plan without waiting for review."
- "Do not use the atomic-slice workflow for this task."

These phrases alone neither create nor cancel a human checkpoint.

- "Implement the plan."
- "Finish the feature."
- "Keep going" when no slice has yet been delivered.

At a required per-slice review, "continue" releases the next slice only. Without such a checkpoint, continue through the requested implementation scope. A request to finish the remaining slices in one pass and commit each separately authorizes that bounded multi-slice pass.

## Commit Authorization

Explicit authorization includes requests such as:

- "Commit this change."
- "Use one commit per slice."
- "Implement the next item and commit it."

It does not follow from a generic implementation request. Without authorization, leave the slice as an unstaged working-tree diff and propose a commit title.

Follow the repository's commit convention. If none exists, prefer a concise Conventional Commit title whose scope matches the single responsibility.
