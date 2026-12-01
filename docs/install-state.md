# Install State

Checked: 2026-12-01
Source: `main`, identified by plugin version `0.2.0+codex.20261201031619`

This file records the installed targets and the evidence for each check.

## Codex

- `codex plugin list --marketplace ai-skills --json` reported `ai-skills@ai-skills` installed and enabled from the local marketplace at version `0.2.0+codex.20261201031619`.
- All 171 skill files across 29 skills matched the local source by relative path and SHA-256. The installed Codex manifest also matched.
- The [diagram skill](../skills/design-document-diagrams/SKILL.md) includes the 52-type selection index. The four new [routing cases](../workspaces/skill-routing-evals/cases.json) passed. The full catalog passed 55 of 56. The CI repair case also missed `implement-minimal-code` on the previous `5bcfac1` catalog.
- The WeChat assistant passed local preview and draft recovery checks. Account and phone acceptance remain pending. See the [draft assistant acceptance record](../workspaces/wechat-mp-publisher/README.md) and [earlier session-closeout evidence](../workspaces/session-closeout/README.md).
- Open a new Codex chat to load the updated skill catalog.
- This source repository has not adopted the managed block; no adoption was performed.

## DeepSeek Harness Installed Target

DeepSeek Harness loads user skills from `%USERPROFILE%\.dsh\skills`. Other hosts may use the plugin entry, junctions, or their own skill directory.

## Harness Kit

Installed 2026-10-21 from the `bootstrap-harness` templates and script at `main` `01e10ac`:

- Engine: `%USERPROFILE%\.agents\harness\` (`harness.py` plus `templates/`).
- Skill: a junction at `%USERPROFILE%\.dsh\skills\bootstrap-harness` pointing to this repository.
- Global triggers: `~/.dsh/AGENTS.md`, `~/.codex/AGENTS.md`, and `~/.claude/CLAUDE.md`. They only detect a missing block and propose `init` or `adopt`; they do not contain the rule body.
- First adopter: `MS.Microservice`, baseline v1.

Update the engine by copying the current skill files again; the templates are the source of truth.

The standalone engine and templates match the harness v2 files in this checkout. MS.Microservice's integration checkout passed the v2 block check. Use `tasks` to discover cards in registered local worktrees and `closeout --worktree-task` to verify one task.

## DeepSeek Harness Drift (Historical Check)

Last checked 2026-10-21, before the current closeout and packaging changes. At that check, 18 of 25 `SKILL.md` files matched the repository byte for byte and the remaining 7 were older copies. This table is not a fresh comparison against the current source:

| Skill | Repository (chars) | Installed (chars) |
| --- | ---: | ---: |
| `business-solution-architect` | 1061 | 983 |
| `implement-minimal-code` | 5005 | 3556 |
| `review-code-change` | 2344 | 2190 |
| `review-technical-prose` | 2526 | 1978 |
| `reviewable-change-slices` | 4483 | 4411 |
| `run-pre-push-checks` | 1994 | 1781 |
| `write-natural-prose` | 5800 | 4165 |

The installed copies match the state recorded after the 2026-09-03 reinstall. The 2026-10-13 skill changes were committed but never installed, so the runtime executes older instructions.

## DeepSeek Harness Update

From an unrestricted shell, with a fresh agent session afterward:

```powershell
# Run from the repository root.
$repo = (Get-Location).Path
$dest = Join-Path $env:USERPROFILE ".dsh\skills"

Get-ChildItem (Join-Path $repo "skills") -Directory |
  Where-Object { Test-Path (Join-Path $_.FullName "SKILL.md") } |
  ForEach-Object {
    $link = Join-Path $dest $_.Name
    if (Test-Path $link) { Remove-Item -Recurse -Force $link }
    New-Item -ItemType Junction -Path $link -Target $_.FullName | Out-Null
  }
```

Do not edit installed copies directly. Re-run this check after changing skills, and update the table above when the drift changes.
