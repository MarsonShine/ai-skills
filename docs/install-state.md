# Install State

Source and cache compared: 2026-12-24
Last verified Codex installation: 2026-12-24, plugin version `0.2.0+codex.20261224205043`

## December 24 personal technology radar

The local marketplace installed the version above. All five [technology radar](../skills/technology-radar/SKILL.md) files matched the source. A fresh Codex app server found 31 enabled plugin skills including the radar in both ai-skills and Books with zero discovery errors. The installed script resolved the initialized Books workspace from the user registry.

Temporary workspace tests covered discovery, switching, preference persistence and rejected writes. Catalog, package and skill checks passed. The separate plugin validator was unavailable. Routing was reviewed manually. Live research quality and scheduled delivery were not tested.

## December 23 method comments

The [writing skill](../skills/write-natural-prose/SKILL.md#public-api-and-method-comments), [review guidance](../skills/review-technical-prose/references/editorial-standard.md#method-comments) and personal Codex instructions now allow a single summary when it answers the caller's questions. Only the code comment section changed in the personal instructions.

Codex installed and enabled a local snapshot. The marketplace still points to this checkout. All 181 package files matched byte for byte. A fresh app server discovered all 30 enabled skills from this version in ai-skills with zero errors. Both skill validators, the catalog checks and package check passed. The separate plugin validator was unavailable.

Manual review covered a simple Boolean query and a checked conversion. A C# probe confirmed the conversion examples across seven inputs, including the upper bound that an inclusive comparison accepts incorrectly. These checks did not measure model output quality.

## December 18 translation update

The [combined translation skill](../workspaces/translation-quality/fusion/README.md) and its two references were installed via a local release snapshot. The marketplace still points to the checkout. The CLI reported the version above installed and enabled. All 181 package files matched byte for byte. A fresh app server listed all 30 enabled skills from that version, including the translation entrypoint, with zero discovery errors in ai-skills, Books and MS.Microservice.

Copilot, dsh and WorkBuddy each resolve all 30 personal skill directories to this checkout. All 178 files matched. These are disk checks. The separate Books project skill for Copilot remains unchanged. Start a fresh session to load updated instructions.

## December 18 installation

The [translation update](../workspaces/translation-quality/README.md) was installed with a temporary local marketplace override. The registered source still points to this checkout. The CLI reported the plugin installed and enabled. All 180 cached files matched the working tree byte for byte (177 skill files, two manifests and the third-party notice). A fresh Codex app server listed all 30 enabled plugin skills, including the new translation path, without discovery errors in ai-skills, Books and MS.Microservice.

All 30 personal skill directories for Copilot, WorkBuddy and dsh resolve to the checkout and all 177 files matched. The WorkBuddy skill cache lists the personal translation path. WorkBuddy and dsh were checked on disk only. Copilot's offline catalog selected the personal translation skill in ai-skills and MS.Microservice, and the separate project skill in Books. Copilot also warned about an unrelated personal claude-api description exceeding its length limit. Start a fresh session to pick up the new instructions.

## December 17 installation

The six [writing skill files](../workspaces/prose-editing/README.md) matched their recorded fingerprints before installation. All 179 installed Codex package files matched the local release by SHA-256. The marketplace still points to this checkout. Copilot, dsh and WorkBuddy resolve all 30 skill directories here and matched all 176 skill files byte for byte. These checks cover disk contents. Start a fresh session to load the changes.

## December 16 installation

The local release snapshot contained 175 skill files, the two manifests and the third-party notice. All 178 installed files matched the snapshot byte for byte. The local marketplace still points to this checkout. The 175 files also matched the Copilot, dsh and WorkBuddy skill paths. A fresh Codex app server reported all 30 enabled skills from this release and zero discovery errors in ai-skills, Books and MS.Microservice.

The installed Harness v4 engine and the three project and Copilot blocks use the [shared template](../skills/bootstrap-harness/templates/AGENTS.managed.md). The [personal instruction projection](harness.md) was applied to Codex, Claude, dsh, Copilot and the CodeBuddy user rules directory for WorkBuddy development. Codex prompt inspection showed both copies in each project. Copilot listed the enabled personal and project sources. Claude, dsh and WorkBuddy were checked on disk only. Existing sessions may need a restart. Other project checkouts were outside this update.

## December 15 installation

The [workflow review](../workspaces/five-repo-review/README.md) changed 24 skill directories, including one evaluation-only change to the C# checklist. The updated Codex package was installed from a local release snapshot of the working tree on main at `7e1e389` plus the pending changes. The installation used a temporary marketplace source override to exclude Git history and scratch files. The registered source still points to this checkout.

The CLI reported the installed version enabled. All 175 files under `skills/` and the plugin manifest matched the local source by SHA-256. A new app server with `skills/list` and `forceReload` returned all 30 enabled skill names and their current package paths in each of five checkouts, with zero discovery errors. Start a new chat to pick up the latest instructions. The Qwen workflow checks for Python and Pillow before making a request.

The user Harness installation now matches the eight v3 engine and template files. Four project-root `AGENTS.md` files use the generated v3 block. Project-owned bytes and line endings were preserved. The existing Copilot adapters remain at v2, so `check` warns about those adapters. The v3 `status`, `check` and `tasks` commands were verified on all four projects.

The 30 project skill paths in each of Copilot, dsh and WorkBuddy still resolve to this checkout. Resolution on disk does not demonstrate an active session reload.

## December 14 sync

All four local installations match the 30 skills at `9458734`, including the [chart and translation changes](../workspaces/astra-63/README.md#三次提交复查). All 173 files matched by relative path and SHA-256 in each installation.

| Host | Installation and discovery checks |
| --- | --- |
| Codex | Reinstalled from the local marketplace. The CLI reported the new version installed and enabled. The manifest matched byte for byte. A fresh app server with `skills/list` and `forceReload` found all 30 from this version with zero errors in ai-skills, Books and MS.Microservice. |
| Copilot | All 30 personal skills in `~/.copilot/skills` link to this checkout. Offline `copilot skill list --json` found all 30 names enabled in each of the three repositories. Books selects its project translation skill and MS.Microservice selects its project C# checklist. |
| dsh | `~/.dsh/skills` is a junction to `~/.copilot/skills`. All 30 paths resolve to this checkout. The CLI was unavailable, so discovery in a fresh session remains unverified. |
| WorkBuddy | All 30 junctions in `~/.workbuddy/skills` resolve to this checkout. The local skill index lists all 30 as enabled user entries. Live session reload was not tested. |

### Earlier installation check

Local marketplace registrations were absent despite cached files. Restored the AI Skills repository and the existing local Diagram Design marketplace checkout. Codex CLI reported both enabled (Diagram Design 2.6.192). All 173 skill files and the local plugin manifest matched the installed release. A fresh app-server `skills/list` with forced reload returned 41 enabled entries and zero errors for each of MS.Microservice and Books. Both exposed the seven [reviewed skills](../workspaces/astra-63/README.md) and the upstream diagram provider. Neither exposed the optional external csharp-dotnet-development. Existing chats may still hold the earlier catalog. Copilot host discovery was not measured.

## Codex history

On December 11 the marketplace reported the new version installed and enabled. All 173 skill files and the plugin manifest matched the repository byte for byte. The following audit notes describe the state before this update.

The [December prompt and skill audit](../workspaces/agent-prompt-audit/README.md) is in the source working tree. On December 11 all three WeChat entrypoints differed from the installed December 7 cache. The audit's routing and behavior checks used the repository copies. The installation evidence below describes the December 7 snapshot.

The [six-skill benchmark and business permission correction](../workspaces/six-skill-comparison/README.md) also used the repository sources. Both the business architect entrypoint and its `common-defaults.md` differ from that installed Codex cache after the correction.

- `codex plugin list --marketplace ai-skills --json` reported `ai-skills@ai-skills` installed and enabled from the local marketplace at version `0.2.0+codex.20261207063807`.
- All 173 skill files across 30 skills matched the local source by relative path and SHA-256. The installed Codex manifest also matched byte for byte. The new [product prototype skill](../skills/product-design-prototype/SKILL.md) is available in a fresh chat; its [behavioral evaluations](../workspaces/product-design-prototype/README.md) use the repository source.
- The precision-layout provider `diagram-design@diagram-design` 2.6.185 was installed and enabled from its [official Git marketplace](https://github.com/cathrynlavery/diagram-design). Verified upstream revision: `c2ca51da4add9bb0ab0e4f3acecb96567cfb93b2`.
- A fresh Codex CLI session given only the AI Skills router and the MS.Microservice ArrayBufferWriter short-read example selected the upstream skill. Successful command events read the installed router (item 3), read the installed upstream SKILL.md (item 9), consulted the containment guide (item 19), copied its HTML template (item 23) and ran its `scripts/export_svg.py short-read.html short-read.svg --system-fonts` (item 26). The exported figure identifies offsets 0–3 of an eight-byte destination as the four bytes submitted by `Advance(read)`. Re-exporting the same source reproduced the SVG byte-for-byte.
- With both plugins enabled, an independent Outbox test kept all seven Mermaid transitions and produced only Markdown. The upstream layout skill was not loaded for this figure. Discovery descriptions were unchanged; the preceding catalog run passed 55 of 56, including all four diagram cases.
- The WeChat assistant passed local preview and draft recovery checks. Account and phone acceptance remain pending. See the [draft assistant acceptance record](../workspaces/wechat-mp-publisher/README.md) and [earlier session-closeout evidence](../workspaces/session-closeout/README.md).
- Open a new Codex chat to load the updated skill catalog.
- This source repository has not adopted the managed block; no adoption was performed.

## DeepSeek Harness Installed Target

### Anthropic audit tools for Codex and dsh

The two audit commands ship together in the upstream `claude-api` skill. On December 11, the official skill was installed once under `%USERPROFILE%\.codex\skills\claude-api` at [Anthropic revision c82f95b](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api). The `claude-api` junction in `%USERPROFILE%\.dsh\skills` points to that installation. The skill entrypoint and both audit guides resolve to the same files from either host. Codex `skills/list` reported `claude-api` at user scope with `enabled=true`. The dsh CLI was unavailable on PATH, so verification there covers the install path and file contents. In a fresh chat, explicitly ask for the `prompt-audit` or `harness-audit` subcommand of `claude-api`. See the [audit pilots](../workspaces/audit-pilots/README.md) for provider limits and results.

### Repository skills

The [five-skill prompt audit](../workspaces/five-skill-prompt-audit/README.md) revised four project instruction files. Codex reports build `0.2.0+codex.20261211064540` installed and enabled. All 30 dsh project skill directories resolve to this checkout. The 173 skill files match the source by relative path and SHA-256 on both hosts, and the installed Codex plugin manifest matches byte for byte.

After the audit pilots, all 30 dsh project skill directories resolved to this checkout. All 173 project skill files matched the source by path and SHA-256 in both dsh and the enabled Codex build `0.2.0+codex.20261211061505`. The Codex plugin manifest also matched byte for byte.

On December 11 the missing product-design-prototype junction was added. All 30 DeepSeek skill paths resolve to this checkout. Discovery in a new DeepSeek session was not tested.

Verified 2026-12-02: all 29 repository skills resolve through directory junctions to the maintained source. Previous standalone directories were backed up outside the discovery path. The Codex installation was rechecked against the same source (170 files and manifest).

DeepSeek Harness loads user skills from `%USERPROFILE%\.dsh\skills`. Other hosts may use the plugin entry, junctions, or their own skill directory.

## Harness Kit history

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

## Maintaining linked installations

Edits to existing skills reach dsh, Copilot and WorkBuddy through their junctions. For a new skill, check the resolved directories first. Add a missing junction once in the shared Copilot and dsh directory and once in WorkBuddy. Check any existing path before changing it to preserve unrelated skills and project overrides. Codex uses the [local plugin installation workflow](skill-development-guide.md#local-marketplace-workflow).
