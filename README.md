[English](#english) | [日本語](#日本語)

---

## English

### skills-graph-figure

> Knowledge-graph figures for reports, in three tiers — pick your trade-off between time and quality

A [Claude Code](https://claude.ai/code) skill that produces embeddable inline-SVG node-link figures (dependency maps, concept maps, community clusters). Instead of one fixed pipeline, it offers **three explicit tiers**:

| Tier | Route | Time | Requires |
|------|-------|------|----------|
| **a: full** | real corpus analysis via the third-party [graphify](https://github.com/safishamsi/graphify) CLI, pruned to a subgraph | minutes | `uv tool install graphifyy` |
| **b: render** | your curated `nodes/edges` JSON → bundled deterministic renderer | seconds | Python 3 (stdlib only) |
| **c: hand** | hand-authored SVG following the bundled guidance | minutes | nothing |

The bundled tier-b renderer is built for reports, not dashboards: deterministic layout, CJK-aware label measurement, **label-collision fail-fast** (exit 1 with the offending label instead of shipping an unreadable figure), and a ≤30-node cap that pushes you to prune — a report figure should show one community or the top-N, never the whole graph.

#### Install

```bash
git clone https://github.com/torifo/skills-graph-figure /tmp/skills-graph-figure
cp -r /tmp/skills-graph-figure/graph-figure ~/.claude/skills/
```

#### Usage

```bash
python3 ~/.claude/skills/graph-figure/scripts/render_graph.py examples/sample.json -o graph.svg
```

Or ask Claude Code for "a dependency map of X" — the skill picks (or asks for) a tier.

#### Related

- [`skills-visual-report`](https://github.com/torifo/skills-visual-report) — report house style whose diagram triage feeds this skill

---

## 日本語

### skills-graph-figure

> レポートに埋める知識グラフ図を3ティアで — 時間と質のトレードオフを選べる

依存関係マップ・概念マップ・コミュニティクラスタなど、**つながりの構造が主役**の図を inline SVG で生成する [Claude Code](https://claude.ai/code) スキルです。固定パイプラインではなく、**明示的な3ティア**から選びます：

| ティア | 経路 | 時間 | 必要環境 |
|------|------|------|---------|
| **a: full** | サードパーティ製 [graphify](https://github.com/safishamsi/graphify) CLI で実コーパスを解析→サブグラフに刈り込み | 分単位 | `uv tool install graphifyy` |
| **b: render** | 自分で用意した `nodes/edges` JSON → 同梱の決定的レンダラー | 秒 | Python 3（標準ライブラリのみ） |
| **c: hand** | 同梱ガイドに沿った手書き SVG | 数分 | なし |

同梱のティアb レンダラーはダッシュボード用ではなく**レポート用**に設計：決定的レイアウト、CJK 対応のラベル幅計測、**ラベル衝突の fail-fast**（読めない図を出す代わりに該当ラベル名つきで exit 1）、刈り込みを促す30ノード上限。レポートの図は「1コミュニティ or top-N」であるべきで、全グラフを埋めた時点で失敗です。

#### インストール

```bash
git clone https://github.com/torifo/skills-graph-figure /tmp/skills-graph-figure
cp -r /tmp/skills-graph-figure/graph-figure ~/.claude/skills/
```

#### 使い方

```bash
python3 ~/.claude/skills/graph-figure/scripts/render_graph.py examples/sample.json -o graph.svg
```

Claude Code に「X の依存マップを図にして」と頼めば、スキルがティアを選択（または確認）します。

#### 関連

- [`skills-visual-report`](https://github.com/torifo/skills-visual-report) — 図トリアージから本スキルを呼ぶレポートハウススタイル

---

## License / ライセンス

[MIT](LICENSE) © 2026 torifo
