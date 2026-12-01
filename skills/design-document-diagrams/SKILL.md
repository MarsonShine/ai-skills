---
name: design-document-diagrams
description: "Create or redraw explanatory figures for technical documentation, READMEs and design notes. Select a diagram type for the reader’s question and deliver Markdown-native Mermaid, SVG or a measured chart. Excludes prose-only edits, decorative illustrations and standalone websites."
---

# Design document diagrams

Start at the paragraph the figure will explain. Identify what the reader should be able to trace, distinguish or compare. Verify the labels and relationships against the relevant code, protocol, measurements or author-provided example. Often a lookup table, short list or existing diagram already answers the question.

## Choose the figure before the format

| Reader’s question | Figure | What must be visible |
| --- | --- | --- |
| Who calls whom, and what happens before the reply? | Sequence | Participants, message direction, ordering, and the relevant failure or retry |
| Where does an item go, or which decision changes its path? | Data flow or decision flowchart | Name the item or branch condition on the arrow. Distinguish calls from the data they carry |
| When can the same item change state? | State machine | Initial state, transition trigger, terminal outcome and any supported re-entry |
| Who owns each step or resource? | Swimlane for handoffs, nested boundaries for containment | Put each action in its owner's lane, each resource inside its actual boundary |
| What changed between two implementations? | Aligned before/after views | Same starting input and result, same orientation, highlight the moved or removed work |
| Which bytes, spans or objects share storage? | Annotated layout | Offsets, lengths, units, ownership and aliases; state when the picture is schematic |
| How much, how often, or how does it change over time? | Paired bars or dots for comparisons, a line for ordered time, histogram for a distribution | Verified values, comparable conditions, units and denominators. Use a table for exact lookup |

For competing producers, capacity limits, cross-role handoffs, nested scopes or side-by-side traces, use the [layout patterns](references/layout-patterns.md). For a subject outside the common cases above, consult the bundled [52-type index](references/upstream-type-index.md) and use the matching layout guide when its geometry is material. It includes ER models, deployment maps, timelines, dependency graphs and heatmaps. A subject can support several figures. The Outbox lifecycle calls for a state diagram when explaining replay and a sequence diagram when explaining the gap between broker confirmation and the database update.

## Render for the destination

- Use a fenced Mermaid block for relationships the target renders legibly, such as a sequence, state machine, flowchart or class diagram. Use source identifiers where readers will search for them. Put long qualifications in the caption.
- Use a standalone SVG when position, scale or alignment carries the explanation, or when the Markdown host cannot render the chosen syntax. Give it a `viewBox`, readable text, and distinguish paths using labels, shape or line style as well as color. Embed it with descriptive alt text and a relative path. The SVG itself is editable source when hand-authored.
- Plot measured data with the project's chart tooling. Where the renderer lacks Vega-Lite or Plotly support, keep the editable specification or plotting source with a static export. Use the same scale for comparable series and label measurement conditions.
- Use a standalone HTML figure when that is the requested destination. If the complete upstream Diagram Design skill is available, its type-specific examples can help with editorial SVG or HTML work. Follow the document's actual embedding and offline requirements.

Place the figure next to the paragraph it explains. Use a sentence to point out the branch, boundary or difference the reader should notice. Render the final Markdown on its target: inspect arrowheads, crossings, clipped text, narrow-column scaling and links to assets. Compare the rendered labels, values and outcomes with the source. Report which preview was checked if the target is unavailable.
