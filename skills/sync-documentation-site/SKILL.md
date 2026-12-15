---
name: sync-documentation-site
description: "Synchronize canonical Markdown with a documentation site, including navigation, routes, links, and generated projections. Not for ordinary prose editing, translation, or deployment."
---

# Synchronize a Documentation Site

Treat canonical repository documents as the editable source and the site as a projection unless the target repository explicitly says otherwise.

## Discover the Pipeline First

1. Read repository and documentation instructions.
2. Locate the site framework, content roots, page manifest or discovery rules, navigation configuration, generated directories, and validation commands.
3. Determine whether pages are copied, transformed, generated, localized, or authored directly in the site tree.
4. Identify directories that are disposable build output and must never be edited or committed.

Read `references/projection-checklist.md` before changing a custom manifest, locale route, or link-rewriting pipeline.

## Classify the Change

- Edit an existing published page at its canonical source.
- Add a page to the owning content tier, then update only the mapping or navigation required by the current framework.
- Move or remove a page atomically with its mappings, navigation entries, aliases, redirects, and inbound links.
- Change a generated page at its generator or source data, then regenerate it.
- Change framework configuration only when the existing content model cannot express the request.

## Validate

Choose checks for the affected projection, links/fragments, or build behavior and run repository-required gates. Preview visible or navigation-sensitive route changes. Reuse passing results while their inputs remain unchanged; do not run the full site build solely for an isolated prose edit unless repository rules require it.

When discovery, navigation or visibility rules change, follow an affected route to its article, anchors and assets in the built site. Check a real excluded path against the generated files and indexes when the project has private material. A missing navigation link alone cannot prove exclusion.

Report canonical files changed, public routes affected, generated files intentionally left untouched, and exact checks run.

## Boundary

Deliver the local change after the applicable projection checks pass. Deployment, DNS, hosting, analytics, and CI permissions each require a corresponding request.
