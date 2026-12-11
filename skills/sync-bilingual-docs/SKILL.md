---
name: sync-bilingual-docs
description: "Synchronize repository-managed bilingual document pairs when both sides must stay aligned. Not for standalone translation of pasted text, articles, URLs, or files."
---

# Synchronize Bilingual Repository Documents

## Strict Invocation Boundary

Use this skill only for an existing repository pairing workflow and only after an explicit request to synchronize both sides. Do not infer it from a translation request, a bilingual file, or the presence of localization folders.

Route ordinary English-to-Chinese text, article, file, or URL translation to `../translate-tech-en-zh/SKILL.md`. If the user wants a new standalone translation rather than a maintained pair, this skill must not run.

## Workflow

1. Identify the requested pair, its local synchronization rules, and the last synchronized version when available. Consult terminology, generators, or metadata that govern the affected units.
2. Compare authored changes on both sides. Preserve independent edits to different units when their intended meanings are clear. If edits compete over the same meaning, leave that unit and its synchronization marker pending, explain the competing meanings, and continue the unambiguous work.
3. Classify the task as minimal counterpart update, creation of a repository-defined pair, rename, or deletion.
4. For an update, translate only the changed semantic units and preserve reviewed wording elsewhere.
5. Keep headings, lists, tables, code fences, inline code, links, anchors, and terminology aligned according to repository rules.
6. Update hashes, manifests, switchers, or sidecars only after semantic equivalence is confirmed.
7. Run scoped pair validation, then the repository-wide localization or documentation check when required.

Read `references/pairing-workflow.md` for update and new-pair procedures.

## Non-Negotiable Rules

- Never silently choose one side as authoritative when both changed.
- Never retranslate a complete document to apply a small update unless alignment is impossible and the user approves the broader rewrite.
- Do not invent terminology when the repository has a glossary or established precedent.
- Keep code blocks byte-identical when repository policy requires it.
- Do not bulk re-record pair metadata for files not semantically reviewed.

## Output

Report pairs updated, authored side for each change, whether the edit was minimal or whole-document, terminology decisions needing review, metadata regenerated, and checks run.
