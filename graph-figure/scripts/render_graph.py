#!/usr/bin/env python3
"""render_graph.py — nodes/edges JSON → self-contained inline-SVG knowledge-graph figure.

Pure Python (standard library only). Built for report embedding: deterministic
layout, label-collision avoidance, and fail-fast validation (like a linter,
not a best-effort plotter). Exit 1 when overlaps cannot be resolved, with an
actionable message per problem.

Input JSON:
{
  "nodes": [{"id": "auth", "label": "AuthModule", "group": "core", "size": 2}],
  "edges": [{"from": "auth", "to": "db", "label": "reads"}]
}

- group: optional cluster key; nodes of one group are placed together and share a color class.
- size:  optional 1..3 emphasis (node radius).

Usage:
  python3 render_graph.py graph.json -o graph.svg
  python3 render_graph.py graph.json --max-nodes 25     # refuse oversized graphs (default 30)

Output: an <svg viewBox="..."> element styled with CSS classes (.gf-node-N,
.gf-edge, .gf-label) and a small default palette that is easy to recolor —
each hex appears once in the <style> block at the top of the SVG.
"""

import argparse
import json
import math
import sys

PALETTE = ["#294066", "#276749", "#8a5a12", "#574a86", "#9b342a", "#5c6672"]
INK, LINE, BG = "#1b2733", "#e4e2db", "#ffffff"
FONT = 13
NODE_R = {1: 16, 2: 22, 3: 28}


def text_w(s: str, font: int = FONT) -> float:
    """Width estimate: CJK chars are square, Latin ~0.58em."""
    w = 0.0
    for ch in s:
        w += font if ord(ch) > 0x2E80 else font * 0.58
    return w


def rects_overlap(a, b, pad=2):
    return not (a[2] + pad < b[0] or b[2] + pad < a[0] or a[3] + pad < b[1] or b[3] + pad < a[1])


def layout(nodes, groups):
    """Deterministic layout: groups on a ring of cluster centers, members on a
    circle around their center. Single group → one circle."""
    pos = {}
    gkeys = sorted(groups)
    n_g = len(gkeys)
    if n_g == 1:
        centers = {gkeys[0]: (0.0, 0.0)}
        cluster_r = 0.0
    else:
        ring = 150 * math.sqrt(max(1, n_g))
        centers = {}
        for i, g in enumerate(gkeys):
            a = 2 * math.pi * i / n_g - math.pi / 2
            centers[g] = (ring * math.cos(a), ring * math.sin(a))
        cluster_r = ring
    for g in gkeys:
        members = [n for n in nodes if n["_g"] == g]
        cx, cy = centers[g]
        m = len(members)
        r = max(70.0, 34.0 * m / math.pi)  # circumference ≈ m * 68px spacing
        for i, n in enumerate(sorted(members, key=lambda n: n["id"])):
            if m == 1:
                pos[n["id"]] = (cx, cy)
            else:
                a = 2 * math.pi * i / m - math.pi / 2
                pos[n["id"]] = (cx + r * math.cos(a), cy + r * math.sin(a))
    return pos


def place_labels(nodes, pos):
    """Greedy label placement: try 8 offsets around each node, avoiding node
    discs and already-placed labels. Returns (placements, problems)."""
    placed = []   # bboxes of labels
    discs = []    # bboxes of node discs
    out = {}
    problems = []
    for n in nodes:
        x, y = pos[n["id"]]
        r = NODE_R[n["_size"]]
        discs.append((x - r, y - r, x + r, y + r))
    for n in sorted(nodes, key=lambda n: -n["_size"]):
        x, y = pos[n["id"]]
        r = NODE_R[n["_size"]]
        w, h = text_w(n["label"]), FONT + 4
        cands = [
            (x - w / 2, y + r + 6),          # below
            (x - w / 2, y - r - 6 - h),      # above
            (x + r + 6, y - h / 2),          # right
            (x - r - 6 - w, y - h / 2),      # left
            (x + r + 4, y + r + 2), (x - r - 4 - w, y + r + 2),
            (x + r + 4, y - r - 2 - h), (x - r - 4 - w, y - r - 2 - h),
        ]
        ok = False
        for (lx, ly) in cands:
            bb = (lx, ly, lx + w, ly + h)
            if any(rects_overlap(bb, p) for p in placed):
                continue
            if any(rects_overlap(bb, d, pad=0) for d in discs):
                continue
            out[n["id"]] = (lx, ly + h - 5)  # baseline
            placed.append(bb)
            ok = True
            break
        if not ok:
            problems.append(
                f'Label "{n["label"]}" cannot be placed without overlap — '
                f"shorten the label, drop the node, or reduce the graph."
            )
    return out, problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--max-nodes", type=int, default=30)
    args = ap.parse_args()

    data = json.load(open(args.input, encoding="utf-8"))
    nodes, edges = data.get("nodes", []), data.get("edges", [])
    if not nodes:
        sys.exit("No nodes in input.")
    if len(nodes) > args.max_nodes:
        sys.exit(
            f"{len(nodes)} nodes > --max-nodes {args.max_nodes}. A report figure "
            f"should show a pruned subgraph (top-N / one community), not the full graph."
        )
    ids = set()
    for n in nodes:
        if n["id"] in ids:
            sys.exit(f'Duplicate node id "{n["id"]}".')
        ids.add(n["id"])
        n["_g"] = n.get("group", "_default")
        n["_size"] = min(3, max(1, int(n.get("size", 1))))
        n.setdefault("label", n["id"])
    for e in edges:
        if e["from"] not in ids or e["to"] not in ids:
            sys.exit(f'Edge {e["from"]}→{e["to"]} references an unknown node id.')

    groups = sorted({n["_g"] for n in nodes})
    gclass = {g: i % len(PALETTE) for i, g in enumerate(groups)}
    pos = layout(nodes, groups)
    labels, problems = place_labels(nodes, pos)
    if problems:
        print("VALIDATION FAILED:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        sys.exit(1)

    # bounds
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    pad = 90
    x0, y0 = min(xs) - pad, min(ys) - pad
    W, H = (max(xs) - min(xs)) + 2 * pad, (max(ys) - min(ys)) + 2 * pad

    s = []
    s.append(f'<svg viewBox="{x0:.0f} {y0:.0f} {W:.0f} {H:.0f}" xmlns="http://www.w3.org/2000/svg" role="img">')
    css = "".join(
        f".gf-node-{i}{{fill:{c};fill-opacity:.14;stroke:{c};stroke-width:1.6}}" for i, c in enumerate(PALETTE)
    )
    s.append(
        f"<style>{css}.gf-edge{{stroke:{LINE};stroke-width:1.4;fill:none}}"
        f".gf-elab{{font:11px sans-serif;fill:{INK};fill-opacity:.75}}"
        f".gf-label{{font:{FONT}px sans-serif;fill:{INK}}}"
        f".gf-bg{{fill:{BG}}}</style>"
    )
    s.append(f'<rect class="gf-bg" x="{x0:.0f}" y="{y0:.0f}" width="{W:.0f}" height="{H:.0f}"/>')
    for e in edges:
        (x1, y1), (x2, y2) = pos[e["from"]], pos[e["to"]]
        s.append(f'<line class="gf-edge" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
        if e.get("label"):
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            s.append(f'<text class="gf-elab" x="{mx:.1f}" y="{my - 4:.1f}" text-anchor="middle">{e["label"]}</text>')
    for n in nodes:
        x, y = pos[n["id"]]
        s.append(f'<circle class="gf-node-{gclass[n["_g"]]}" cx="{x:.1f}" cy="{y:.1f}" r="{NODE_R[n["_size"]]}"/>')
    for n in nodes:
        lx, ly = labels[n["id"]]
        s.append(f'<text class="gf-label" x="{lx:.1f}" y="{ly:.1f}">{n["label"]}</text>')
    s.append("</svg>")
    svg = "\n".join(s)

    out = args.out or (args.input.rsplit(".", 1)[0] + ".svg")
    open(out, "w", encoding="utf-8").write(svg)
    print(json.dumps({"output": out, "nodes": len(nodes), "edges": len(edges), "groups": len(groups)}))


if __name__ == "__main__":
    main()
