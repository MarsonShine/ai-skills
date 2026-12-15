---
name: bootstrap-harness
description: "Set up or synchronize a repository's agent working agreement: a managed AGENTS.md block, Claude/Copilot adapters, and status or active-task files. Use when adopting a new project, checking harness drift, or repairing a missing block."
---

# Bootstrap Harness

Install one working agreement across repositories without copying rules by hand. The managed block is generated; project facts stay local.

## Workflow

1. Resolve the bundled `scripts/harness.py` or installed engine and the target repository separately. Run `python "<engine>" status --root "<repository>"`. Verify the reported root. For a drift check or review, run `check` and stay read-only.
2. Choose the operation by the target's `AGENTS.md`. For a missing or empty file use `init`. Automatic setup uses `init --auto` only in a verified clean Git worktree. Skip vendored repositories, submodules, merges, rebases and `.harness-ignore` targets.
3. For existing project text without a block, propose `adopt` and respect any required confirmation. Preserve project content. Fill project facts only when requested.
4. Use `sync` for a known older baseline or to restore missing support documents. Stop on a newer, malformed, edited or divergent block and report the affected file. Never downgrade with an older engine.
5. Preview with `python "<engine>" <operation> --root "<repository>"`. When authorized, append `--write`. Inspect the diff and run `python "<engine>" check --root "<repository>"`. Report actual changes, skipped files and any unresolved checks.

Use the same explicit target throughout. Do not commit or push.

Read `references/harness-layout.md` when choosing adapters, explaining the layers, or recovering without the CLI.

For an explicitly requested acceptance-evidence pilot, read `references/evidence-pilot.md`. Keep it scoped to the selected task; it does not add a required workflow to every repository.

For ordinary closeout, use the project's existing state entry. For concurrent tasks, use a separate Git worktree and task ID for each. `harness.py tasks` lists local handoffs and `closeout --worktree-task` checks the selected one. See [session closeout](references/session-closeout.md) for the card format, commands and completion rules.

## Boundaries

- Do not overwrite a non-empty `AGENTS.md`; use `adopt`.
- Do not touch `README.md` or project-owned sections; the block links to them.
- Do not copy project commands into the managed block.
