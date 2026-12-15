---
name: run-pre-push-checks
description: "Select and run local validation for an outgoing Git change before push or PR readiness, including post-rebase checks. Not for code review, CI repair, or pushing itself."
---

# Run Pre-Push Checks

Match evidence to the outgoing change. Avoid reflexively running the full repository suite when focused checks cover the affected behavior.

## Workflow

1. Confirm repository root, branch, worktree state, and the live upstream or pull-request base.
2. Record the outgoing commit range and tested revision. Compare staged, unstaged and untracked inputs with that target. If local differences could affect results, test an isolated copy of the outgoing revision or label the result as worktree-only and identify the unverified range. Preserve existing changes.
3. Identify the required gates in repository instructions and the checks that cover the outgoing change. Consult CI, manifests, scripts, or tests where they define a check or its coverage.
4. Map each affected behavior or artifact to the narrowest test, build, static gate, snapshot, documentation check, or real-entry smoke that would fail for its regression.
5. Match evidence to the outgoing diff and tested artifacts, including builds reused by no-build commands. Reuse results only while inputs, runtime and acceptance conditions remain valid; run each remaining selected check once. Add broader checks only when shared or cross-cutting impact makes narrower evidence unreliable.
6. Diagnose failures and distinguish failed assertions from blocked checks and missing coverage. Repair only within scope. Rerun checks invalidated by a repair and redact credentials or private data from diagnostic output.
7. Stop when affected behavior has sufficient evidence and required local gates pass. Report commands run, reused results, untested risks, and what CI still owns.

Use `references/evidence-selection.md` when coverage is unclear or rewritten history affects existing evidence.

## Boundaries

- Do not duplicate a passing check solely because a commit or push follows.
- Do not lower thresholds, skip tests, or narrow coverage merely to make the change pass.
- Do not claim an environment-specific failure without recording the command, mismatch, and non-platform evidence.
- Separate local results, required CI, release readiness and actual publication. Each claim needs its own evidence. A narrower check covers only the behavior it observes.
- This skill authorizes checks, not commits, pushes, force-pushes, or remote review changes.
