# Workspaces

Tracked evaluation evidence and reusable case sets. Skills live in `skills/`; nothing in this directory is installable.

## Index

| Workspace | Recorded baseline | Contents | Status |
| --- | --- | --- | --- |
| [translation-quality](translation-quality/README.md) | 2026-12-18, `42a4f7c` | Paired translation runs followed by a [three-way comparison](translation-quality/fusion/README.md) of quality and token usage | Complete |
| [prose-editing](prose-editing/README.md) | 2026-12-17, `ef63120` | Ten paired writing samples and blind review | Complete |
| [untrusted-input](untrusted-input/README.md) | 2026-12-16, `37d9ffe` plus local changes | Harness v4 distribution, model request boundaries and agent cases | Offline checks complete |
| [five-skill-prompt-audit](five-skill-prompt-audit/README.md) | `a473bb8` | Five individual prompt audits and paired model answers for four revised skills | See per-skill results |
| [audit-pilots](audit-pilots/README.md) | `fa10a42` | Code-answer capture and WorkBuddy pipeline audit, paired evidence and tool applicability | See pilot reports |
| [six-skill-comparison](six-skill-comparison/README.md) | `a09b8ec` vs. the December 11 working tree | Paired quality, elapsed time and token measurements for the six requested skills | See per-skill results |
| [agent-prompt-audit](agent-prompt-audit/README.md) | `a09b8ec` plus working-tree changes, 2026-12-11 | Source analysis, changes across the catalog, and scoped validation | Repository-source audit |
| [product-design-prototype](product-design-prototype/README.md) | `3eee88a` plus the prototype skill, 2026-12-07 | Frozen inputs and expectations, clickable examples and review evidence | See workspace for run results |
| [wechat-mp-publisher](wechat-mp-publisher/README.md) | `afb1f6c` plus the draft assistant, 2026-11-11 | offline preview, draft recovery and account acceptance | Local checks complete; WeChat account and phone acceptance pending |
| [session-closeout](session-closeout/README.md) | ai-skills `26d1c79`, MS `b6d581a`, 2026-10-22 | state, lifecycle, packaging and resumption work | Completed; scoped measurements and checks |
| [harness-evidence-pilot](harness-evidence-pilot/README.md) | baseline `af63286`, fix `837c3dd`, 2026-10-22 | support-document regression evidence and MS integration pilot `b6d581a` | Completed; scoped execution evidence, not a model evaluation |
| [gpt6-astra-audit](gpt6-astra-audit/README.md) | `16f105b`, 2026-09-07 | structure, command, and behavior JSON | Historical; later skill edits invalidate it |
| [skill-routing-evals](skill-routing-evals/README.md) | cases maintained in the workspace | catalog-routing cases | Reusable case set |
| [implement-minimal-code-evals](implement-minimal-code-evals/README.md) | 2026-09-03 run | 7 cases, baseline and candidate outputs, `RESULTS.md` | Historical |
| [verification-strategy-evals](verification-strategy-evals/README.md) | 2026-10-13 run | 10 cases, `results.json`, `RESULTS.md` | Historical |
| [csharp-dotnet-code-checklist-workspace](csharp-dotnet-code-checklist-workspace/iteration-1/benchmark.md) | iteration-1 | benchmark plus three reviews with and without the skill | Historical |

## Rules

- A result is citable only if it names the baseline commit or date, the scope, and its limitations.
- Mark evidence stale when the evaluated skill, description, or reference changes. Do not reuse a pass across versions.
- `x-tmp/` and `.codex-tmp/` are scratch. Do not cite, commit, or treat them as evidence.
- Structural checks and manual contract reviews are not model pass rates. Keep the distinction visible.
- Put a short `README.md` in each new workspace: purpose, baseline, how to rerun, and what the result does not establish.
