---
name: review-code-change
description: "Review an existing PR, commit, patch, diff, or changed files for concrete defects and regressions. Not for implementation, whole-repository audits, or style-only cleanup."
---

# Review Code Changes

Review the actual change against its repository, not against a generic style guide. A short review with one substantiated defect is better than a long list of preferences.

## Workflow

1. Identify the revision or artifact under review. Review a supplied patch or snippet as given. For a live PR, confirm its base and head, especially after retargeting or rebasing. Include working-tree changes when the user requested them.
2. Read applicable repository instructions and the contracts or testing rules relevant to the changed path. Load architecture records only when they bear on a suspected defect or constraint.
3. Inspect the changed lines plus enough callers, callees, schemas, configuration, and tests to understand the behavior.
4. Follow the changed behavior to the caller-visible result. Include failure paths, resource lifetime, concurrent callers, or stored data where they can change that result.
5. Verify claims with focused tests, static checks, logs, or reproducible reasoning from the code. Do not assume a green test suite proves semantic correctness.
6. Trace each defect to a trigger, violated contract and consequence introduced or exposed by this change. Separate substantiated findings from risks. For a material unresolved assumption, say what evidence would settle it. Report zero findings when warranted.

Read `references/review-dimensions.md` when the change touches concurrency, durable state, permissions, public APIs, generated output, or runtime integration.

## Specialist Routing

- Use `../csharp-dotnet-code-checklist/SKILL.md` when .NET behavior such as EF tracking, dependency injection lifetimes, or async disposal affects the verdict. A change in a .NET repository may only need the supplied diff.
- Consult another available specialist when its guidance can resolve a concrete review question.
- Keep this skill responsible for cross-cutting review quality and reporting.

## Reporting

Lead with findings ordered by impact. For each finding, state the location, defect, consequence, evidence, and smallest credible correction. If no findings survive verification, say so and list residual risks or checks you could not perform.

Do not report style nits already enforced by a passing formatter or linter unless they conceal a behavioral problem.

Report a verification gap only when a concrete behavior risk or required gate lacks credible evidence; the absence of new tests alone is not a defect.
