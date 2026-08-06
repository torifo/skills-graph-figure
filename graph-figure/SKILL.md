---
name: graph-figure
description: Use when a report, document, or artifact needs a knowledge-graph figure — a picture of entities/concepts/modules and their relationships where the STRUCTURE of connections is the message (dependency maps, concept maps, community clusters). Offers three tiers trading time for quality - full corpus analysis, rendering your own nodes/edges JSON, or a hand-authored SVG. Not for sequences, flows, or quantitative charts.
---

# Graph Figure — knowledge-graph figures in three tiers

Produce an embeddable **inline SVG** of a node-link graph for a report. The three tiers trade **time and automation for evidence quality** — pick one explicitly (or ask the user which they want) before doing any work:

| Tier | What happens | Time | Quality | Requires |
|------|--------------|------|---------|----------|
| **a: full** | Analyze a real corpus/codebase with the [graphify](https://github.com/safishamsi/graphify) CLI (AST parsing, community detection), then prune to the relevant subgraph and render | minutes + LLM tokens | highest — extracted from real data | `uv tool install graphifyy` (or `pipx install graphifyy`) |
| **b: render** | You (or the agent) curate a `nodes/edges` JSON by hand or from any source, and the bundled renderer lays it out | seconds | depends on your curation | nothing (Python 3, stdlib only) |
| **c: hand** | Hand-author a small SVG following the guidance below | minutes of authoring | depends on your drawing | nothing |

All three tiers converge on the same deliverable: **one pruned, readable SVG** (top-N nodes or one community — never a full graph; a report figure that needs a magnifying glass has failed).

## Tier selection

- Corpus/codebase exists and fidelity matters, and the CLI is installed (or installable) → **a**
- You already know the entities and relationships (from reading, from a review, from the user) → **b** (the default workhorse)
- Fewer than ~8 nodes, or no Python available → **c** is fine

## Tier a — full analysis

1. `uv tool install graphifyy` (once). Run `graphify <path>` on the corpus, then `graphify export svg` — or query the generated `graphify-out/graph.json` directly.
2. **Never embed the full graph.** Extract the relevant community / top-N nodes from `graphify-out/graph.json` into the tier-b JSON shape, and render with tier b for a report-styled figure.

## Tier b — render your JSON (bundled)

Author `graph.json`:

```json
{
  "nodes": [
    {"id": "auth", "label": "認証モジュール", "group": "core", "size": 3},
    {"id": "db",   "label": "Database",      "group": "core"}
  ],
  "edges": [
    {"from": "auth", "to": "db", "label": "reads"}
  ]
}
```

- `group` clusters nodes spatially and by color; `size` (1–3) is emphasis.
- Keep it ≤ 30 nodes (`--max-nodes` enforces this — prune instead of raising it).

```bash
python3 ~/.claude/skills/graph-figure/scripts/render_graph.py graph.json -o graph.svg
```

The renderer is **fail-fast**: deterministic layout, CJK-aware label measurement, and label-collision checks. If a label cannot be placed without overlap it exits 1 with the label name — shorten the label or prune the node; do not ship an unreadable figure. Output is a self-contained `<svg viewBox="…">` with all colors defined once in its `<style>` block, so recoloring to a host document's palette is a small find-and-replace.

## Tier c — hand-authored SVG

For tiny graphs (< 8 nodes), write the SVG directly:

- One `<circle>` per node (r 16–28 by importance), label as `<text>` **outside** the disc (below or beside — never on top of an edge).
- Straight `<line>` edges behind the nodes; edge labels at midpoints, ≤ 2 words.
- Cluster related nodes spatially; use ≤ 4 colors and state what each color means in the caption.
- Same acceptance bar as tier b: no overlapping labels, no crossing-line spaghetti — if you cannot avoid crossings, the graph is too big for a figure; prune it.

## Embedding

Wrap the SVG in the host document's figure component with a numbered caption that explains the color/grouping semantics in one line. If the host uses a token palette (e.g. [visual-report](https://github.com/torifo/skills-visual-report)), remap the hex values in the SVG `<style>` block to the host tokens.

## Related skills

- **[`visual-report`](https://github.com/torifo/skills-visual-report)** — the report house style this skill was built to feed; its diagram triage calls graph-figure for relationship-structured content.
