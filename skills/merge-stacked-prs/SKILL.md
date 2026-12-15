---
name: merge-stacked-prs
description: "Verify or land dependent GitHub pull requests in one repository, where a PR uses another open PR branch as its base. Not for independent PRs or ordinary branch merges."
---

# Merge Stacked Pull Requests

Let GitHub's stack object own ordering, checks, retargeting, and merge state. Do not imitate stack semantics by merging and manually retargeting individual pull requests.

Identify the requested scope first. Verification is read-only. Linking, synchronization, landing and branch cleanup each require authority covering that action. A verification request ends with the preflight report.

## Preflight

1. Check official `gh stack` support. If unavailable, use accessible read-only metadata to report the dependency chain and checks. Mark official stack state unverified and stop before any mutation.
2. Fetch live metadata for every candidate: repository, author, state, draft status, base, exact head, review decision, mergeability, and checks.
3. Confirm every head branch is in the same repository and establish the bottom-to-top dependency chain from live bases.
4. Query GitHub's stack object and verify one stack number, trunk, membership, order, and positions. Paginate entries when necessary.
5. Report gaps or conflicts. For an authorized change, resolve ambiguous membership, conflicting order or multiple stacks with the user before proceeding. Refresh heads and relevant gates before each mutation. Reassess if they changed.

## Link and Synchronize

- Link an unstacked same-author chain only when its bases establish an unambiguous order. Ask before linking mixed-author chains.
- Never dissolve, reorder, or rebuild an existing stack without explicit direction.
- Refresh branches only when current merge state or repository rules require it.
- After a cascading rebase or stack synchronization, re-fetch heads and rerun relevant checks for every rewritten layer. Treat earlier approvals, inline anchors, and commit-based evidence as stale until rechecked.
- Never use an unleased force push.

## Merge

Immediately before merging, re-query the stack and require every selected PR to be open, non-draft, correctly ordered, and compliant with repository review and check requirements.

- “Land the stack” means the complete stack.
- A partial landing requires an explicit boundary and includes every layer from the bottom through that boundary.
- Use the official stack merge command for the stack or boundary. Do not issue per-PR merge commands as a fallback or bypass required checks.

## Verify

Monitor within the agreed time or available execution budget. Count only PRs confirmed merged. If still queued at the limit, report the pending PRs and the next read-only check without resubmitting. For a partial landing, verify remaining layers still form the expected stack and recheck their heads and CI. Delete branches only with separate cleanup authorization after confirming no open PR still uses each branch as a base.

Report the verified order, exact heads before mutation, synchronization performed, checks rerun, merged PRs, remaining stack, and any branches intentionally retained.
