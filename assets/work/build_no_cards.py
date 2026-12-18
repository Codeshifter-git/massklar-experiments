#!/usr/bin/env python3
"""No cards everywhere, text-led layout (2026-12-18).

User direction: do not use cards everywhere, use text with proper padding
and spacing. Applied as a final override block in styles.css (later rules
win at equal specificity), mirrored minified into styles.min.css, cache
bump v46 -> v47 on every HTML file. Scale pages inherit the shared CSS,
so they need no template change.

What changes: tool/example/category/why grids become text rows separated
by divider lines, hero mini values become plain text lines, formula and
overview become ruled text blocks, tables sit on the paper with row
dividers only, result is highlighted text under a rule, notes and the
author note are plain text with a divider, figures lose their frame.
What stays boxed on purpose: the calculator input panel (one minimal
border, no shadow), form controls, buttons, and the diagram outline
(it is content, not decoration). Dark guide/why sections stay dark for
contrast; their inner boxes go.

Spacing stays on the 4/8/12/16/24/32/48/64 token scale. Idempotent:
marker check before appending, cache bump only from v46.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
MARKER = "No cards, text-led 2026-12-18"

BLOCK = """
/* No cards, text-led 2026-12-18 - sections read as text with dividers
   and spacing, not boxed cards. Only the calculator input panel keeps a
   minimal border. This block sits last so it wins at equal specificity. */
.site-header { box-shadow: none; }
.tools-section, .calculator-section { background: transparent; }
.tools-section, .categories-section, .more-tools, .quick-examples,
.table-section, .faq-section, .practice-section, .compare-section,
.area-section, .scale-links-section, .ruler-section {
  border-top: 1px solid var(--line);
}
/* Tool / example / category / why grids: text rows with dividers */
.tool-grid, .example-strip { gap: 0 var(--space-6); }
.cat-grid { gap: 0 var(--space-6); }
.why-grid { gap: 0 var(--space-6); }
.tool-card, a.tool-card, .tool-card--soon, .example-card, .cat-card,
.why-item {
  min-height: 0; padding: var(--space-4) 0; border: 0;
  border-top: 1px solid var(--line); border-radius: 0;
  background: transparent; box-shadow: none; transform: none;
  animation: none;
}
.why-item { border-top-color: #426055; }
a.tool-card:hover, .example-card:hover {
  transform: none; box-shadow: none;
}
a.tool-card:hover .tool-title, .example-card:hover .example-title {
  color: var(--green); text-decoration: underline;
  text-underline-offset: 3px;
}
a.tool-card:active, .example-card:active { transform: none; }
.tool-icon, a.tool-card .tool-icon, .tool-card--soon .tool-icon,
.example-symbol, .why-icon {
  width: auto; height: auto; border-radius: 0; background: transparent;
  color: var(--green);
}
.why-icon { color: var(--orange-light); margin-bottom: var(--space-2); place-items: center start; }
.tool-badge { padding: 0; border-radius: 0; background: transparent; }
/* Hero visuals: plain text lines, no floating boxes */
.hub-visual { align-items: stretch; gap: 0; }
.hub-mini, .hub-mini:nth-child(1), .hub-mini:nth-child(2),
.hub-mini:nth-child(3) {
  width: 100%; padding: var(--space-4) 0; border-top: 1px solid var(--line);
  border-radius: 0; background: transparent; box-shadow: none;
  transform: none;
}
.map-card {
  border: 0; border-radius: 0; background: transparent;
  box-shadow: none; transform: none;
}
.floating-note {
  border: 0; border-radius: 0; background: transparent;
  box-shadow: none; transform: none;
}
.percent-card, .bmi-card, .tage-card, .stunden-card, .indexmiete-card,
.quadratmeter-card, .schlafzyklus-card, .bg-card, .gs-card,
.kredit-card {
  padding: var(--space-4) 0; border-top: 1px solid var(--line);
  border-radius: 0; background: transparent; box-shadow: none;
}
/* Calculator: one minimal input panel, aside as plain text */
.calculator {
  border: 1px solid var(--line); border-radius: 0; background: transparent;
  box-shadow: none;
}
.calc-aside { background: transparent; border-left: 1px solid var(--line); }
.aside-art { border-radius: 0; background: transparent; }
.target-segmented, .mode-grid { border-radius: 0; background: transparent; }
.seg-indicator { border-radius: 0; box-shadow: none; background: #eef1e6; }
.mode-btn { border-radius: 0; }
.mode-btn[aria-pressed="true"] { box-shadow: none; }
.preset-chip {
  border: 0; border-radius: 0; background: transparent;
  text-decoration: underline; text-underline-offset: 3px;
}
.preset-chip:hover { background: transparent; color: var(--green-dark); }
/* Result: highlighted text under a rule, not a panel */
.result-panel {
  padding: var(--space-4) 0 0; border-top: 2px solid var(--green);
  border-radius: 0; background: transparent;
}
.result-panel.flash { animation: none; }
.result-check { border-radius: 0; background: transparent; }
.result-panel .copy-button { border-radius: 0; background: transparent; }
/* Overview, formula, equations: ruled text */
.overview-card {
  padding: var(--space-4) 0 var(--space-4) var(--space-5);
  border: 0; border-left: 3px solid var(--orange); border-radius: 0;
  background: transparent;
}
.overview-card::after { display: none; }
.overview-btn {
  padding: var(--space-3) 0; border: 0;
  border-bottom: 1px solid var(--line); border-radius: 0;
  background: transparent;
}
.overview-btn-hero { box-shadow: none; }
.formula-card {
  padding: var(--space-4) 0; border: 0;
  border-top: 1px solid #426055; border-bottom: 1px solid #426055;
  border-radius: 0; background: transparent;
}
.step-equation { padding: 0; border-radius: 0; background: transparent; }
/* Tables: paper background, row dividers only */
.table-wrap {
  border-radius: 0; background: transparent; box-shadow: none;
}
.scale-table tbody tr:nth-child(even),
.length-table tbody tr:nth-child(even) { background: transparent; }
.diagram-box { border-radius: 0; background: transparent; box-shadow: none; }
.ruler-box {
  padding: var(--space-4) 0; border-radius: 0; background: transparent;
  box-shadow: none;
}
/* Scale links: text links, not chips */
.scale-chip {
  padding: var(--space-2) var(--space-2); border: 0; border-radius: 0;
  background: transparent; text-decoration: underline;
  text-underline-offset: 3px;
}
.scale-chip:hover { border: 0; color: var(--green-dark); }
.scale-chip[aria-current="page"] {
  background: transparent; border: 0; color: var(--ink);
  text-decoration: none;
}
.scale-carousel-btn {
  border: 0; border-radius: 0; background: transparent;
}
/* Notes and callouts: plain text with an accent rule */
.bmi-note, .tage-note, .stunden-note, .indexmiete-note,
.quadratmeter-note, .schlafzyklus-note, .buergergeld-note,
.grundsteuer-note, .kredit-note, .bruttonetto-note, .bn-jobnote {
  padding: var(--space-4) 0 var(--space-4) var(--space-5);
  border-left: 3px solid var(--orange); border-radius: 0;
  background: transparent; box-shadow: none;
}
.human-callout {
  border-radius: 0; background: transparent;
  padding: var(--space-4) 0 var(--space-4) var(--space-5);
}
.human-figure {
  padding: 0; border: 0; border-radius: 0; background: transparent;
}
.human-figure img, .guide-hero-figure img { border-radius: 8px; }
.more-fields, .holiday-box, .check-row, .room-row {
  padding: var(--space-4) 0; border: 0;
  border-top: 1px solid var(--line); border-radius: 0;
  background: transparent;
}
.ad-slot { border-radius: 0; background: transparent; }
/* Author note: minimal text block under a divider, Hastle stays */
.author-card {
  padding: var(--space-5) 0 0; border-top: 1px solid var(--line);
  border-radius: 0; background: transparent; color: var(--ink);
}
.author-card p { color: #4f5f56; }
.author-card a { color: var(--orange-text); }
.author-sign { color: var(--green); }
.author-avatar { width: 56px; height: 56px; font-size: 22px; }
@media (max-width: 900px) {
  .calc-aside { border-left: 0; border-top: 1px solid var(--line); }
}
@media (max-width: 680px) {
  .tool-card, .example-card, .why-item { padding: var(--space-4) 0; }
  .author-card { padding: var(--space-5) 0 0; }
}
"""


def minify(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    css = css.replace(";}", "}")
    return css.strip()


def main() -> None:
    css_path = ROOT / "styles.css"
    css = css_path.read_text()
    if MARKER in css:
        print("styles.css: no-cards block already present")
    else:
        css_path.write_text(css.rstrip() + "\n" + BLOCK)
        print("styles.css: no-cards block appended")

    min_path = ROOT / "styles.min.css"
    mincss = min_path.read_text()
    if "text-led" in mincss or ".tool-card,a.tool-card" in mincss:
        print("styles.min.css: no-cards block already present")
    else:
        min_path.write_text(mincss.rstrip() + minify(BLOCK))
        print("styles.min.css: no-cards block appended")

    bumped = 0
    for html in ROOT.rglob("*.html"):
        s = html.read_text()
        if "styles.min.css?v=46" in s:
            html.write_text(s.replace("styles.min.css?v=46", "styles.min.css?v=47"))
            bumped += 1
    print(f"cache bump v46 -> v47: {bumped} files")


if __name__ == "__main__":
    main()
