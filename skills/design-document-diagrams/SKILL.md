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

For less common subjects, the [type index](references/upstream-type-index.md) maps reader questions to layouts. For example, an Outbox replay question calls for a state diagram, while the interval between broker confirmation and a database commit calls for a sequence diagram.

## Route the drawing

- **Native Mermaid.** When automatic layout preserves the meaning and the target supports Mermaid, write the fenced diagram directly. Name the participants, states or messages from the source.
- **Precision layout.** When geometry carries meaning (byte offsets, aligned before/after traces, ownership brackets, nested boundaries or deliberately aligned lanes), default to Cathryn Lavery’s installed `diagram-design` skill to design and draw the figure. In Codex the provider is `diagram-design@diagram-design`; select the `diagram-design` skill from that plugin. On hosts that load skills as files, open its installed `skills/diagram-design/SKILL.md` via the host catalog and follow its workflow in this task. Pass the reader question, source facts and units, selected type, existing document style and required output. Use its matching layout reference and example to produce the actual deliverable. A link to the upstream repo or index alone does not execute the skill.
- **Measured charts.** Use the project's chart tooling for comparisons, trends and distributions. If the project specifies none, consider Vega-Lite or Plotly. Show units and measurement conditions. When the target cannot render the chart directly, provide a static export. Keep the input data and editable chart specification with any static export and regenerate it when the source changes.
- If a native Mermaid diagram only needs a static copy for a renderer, export the Mermaid source. For an upstream figure destined for Markdown, use the upstream SVG export workflow and a relative image link with descriptive alt text. Check that styles, labels and arrows survive export at article width. Deliver the self-contained HTML when that is the requested format.
- Honor a required upstream workflow. If it is unavailable, report the missing dependency, provide the [official install instructions](https://github.com/cathrynlavery/diagram-design#install) and continue independent work.
- When the user or project explicitly permits an equivalent tool and the upstream workflow is optional, keep editable source and the requested export. Verify coordinates, labels, boundaries and scale against the source and inspect the render. Identify the tool actually used and retain applicable attribution and licenses.

Place the figure next to the paragraph it explains. Use a sentence to point out the branch, boundary or difference the reader should notice. Render the final Markdown on its target: inspect arrowheads, crossings, clipped text, narrow-column scaling and links to assets. Compare the rendered labels, values and outcomes with the source. If the target is unavailable, name the preview actually checked or state that rendering remains unverified.
