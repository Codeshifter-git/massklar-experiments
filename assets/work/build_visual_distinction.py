#!/usr/bin/env python3
"""Restore visual distinction, middle ground (2026-12-18).

User: cards and distinction were removed completely. This layer sits
after the no-cards and ConcreteCalc blocks and brings back clear
separation without carding prose: alternating section bands, light
surface panels for tool/example/category rows, tinted table headers
with striped rows, formula/result panels, FAQ panels, tinted guide
callouts, figure caption panels, strong calculator panel, distinct
header/nav, dark footer. Prose and plain lists stay plain.
Cache v51 -> v52. Idempotent.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
MARKER = "Visual distinction restored 2026-12-18"

BLOCK = """
/* Visual distinction restored 2026-12-18 - middle ground after the
   no-cards pass went too flat. Bands + light panels where the eye
   needs separation; prose stays plain text. Sits last, wins ties. */
:root {
  --surface: #fffefa;
  --surface-soft: #f7f8f1;
  --band: #eef1e6;
  --band-deep: #e3ead6;
  --panel-line: #d8dfca;
  --panel-shadow: 0 2px 10px rgba(41,62,48,.07);
  --panel-shadow-hover: 0 10px 26px rgba(41,62,48,.13);
}
/* Section bands: paper / tint / dark, readable at a glance */
.hero { background: linear-gradient(180deg, #fbfaf3 0%, var(--paper) 100%); }
.tools-section, .quick-examples, .table-section, .scale-links-section,
.practice-section, .area-section, .ruler-section { background: var(--band); }
.categories-section, .faq-section, .overview-section,
.compare-section { background: var(--paper); }
.calculator-section { background: var(--band-deep); }
.more-tools { background: var(--band); border-top: 3px solid var(--orange); }
.why-section, .guide-section { background: var(--green-dark); }
main > section:nth-of-type(even):not(.why-section):not(.guide-section):not(.hero):not(.faq-section):not(.calculator-section):not(.more-tools) {
  background: var(--band);
}
/* Header / nav distinction */
.topbar { background: var(--green-dark); border-bottom: 2px solid var(--orange); }
.site-header {
  background: var(--surface); border-bottom: 1px solid var(--panel-line);
  box-shadow: 0 4px 18px rgba(41,62,48,.09);
}
.top-nav a, .site-nav a {
  padding: 8px 12px; border-radius: 999px; transition: background .18s, color .18s;
}
.top-nav a:hover, .site-nav a:hover { background: var(--band); color: var(--green-dark); }
.header-cta { box-shadow: 0 4px 14px rgba(217,130,74,.35); }
/* Eyebrow as a small tinted label so section heads read instantly */
.section-heading .eyebrow, .quick-title .eyebrow, .faq-heading .eyebrow,
.guide-intro .eyebrow {
  display: inline-block; padding: 5px 12px; border-radius: 999px;
  background: var(--band-deep); color: var(--green-dark);
}
.why-section .eyebrow, .guide-section .eyebrow { background: #21483c; color: var(--orange-light); }
/* Tool / example / category rows: light panels, not bare text rows */
.tool-grid, .example-strip, .cat-grid, .why-grid { gap: 16px; }
.tool-card, a.tool-card, .example-card, .cat-card {
  min-height: 104px; padding: 20px; border: 1px solid var(--panel-line);
  border-radius: 14px; background: var(--surface);
  box-shadow: var(--panel-shadow);
  transition: transform .18s, box-shadow .18s, border-color .18s;
}
a.tool-card { border-top: 3px solid var(--orange); }
a.tool-card:hover, .example-card:hover {
  transform: translateY(-3px); border-color: var(--green);
  box-shadow: var(--panel-shadow-hover);
}
a.tool-card:hover .tool-title, .example-card:hover .example-title {
  color: var(--green); text-decoration: none;
}
.tool-card--soon {
  padding: 20px; border: 1px dashed var(--panel-line); border-radius: 14px;
  background: var(--surface-soft); box-shadow: none;
}
.cat-card li { border-bottom: 1px solid #eef0e9; }
.why-item {
  padding: 22px; border: 1px solid #2c574a; border-radius: 14px;
  background: #21483c; box-shadow: 0 6px 18px rgba(0,0,0,.18);
}
.tool-icon, a.tool-card .tool-icon, .example-symbol {
  width: 42px; height: 42px; flex-shrink: 0; display: grid; place-items: center;
  border-radius: 11px; background: #edf2e4; color: var(--green);
}
.tool-card--soon .tool-icon { background: #e9eae0; color: #8a938c; }
.why-icon {
  width: 42px; height: 42px; display: grid; place-items: center;
  border-radius: 11px; background: #2c574a; color: var(--orange-light);
}
.tool-badge {
  padding: 3px 9px; border-radius: 999px; background: #fbeedd;
  color: var(--orange-text); font-weight: 700;
}
/* Hero mini values + tool hero cards: small panels again */
.hub-visual { gap: 12px; }
.hub-mini, .hub-mini:nth-child(1), .hub-mini:nth-child(2),
.hub-mini:nth-child(3) {
  padding: 16px 18px; border: 1px solid var(--panel-line); border-radius: 14px;
  background: var(--surface); box-shadow: var(--panel-shadow);
}
.percent-card, .bmi-card, .tage-card, .stunden-card, .indexmiete-card,
.quadratmeter-card, .schlafzyklus-card, .bg-card, .gs-card,
.kredit-card, .sk-card {
  padding: 18px; border: 1px solid var(--panel-line); border-radius: 14px;
  background: var(--surface); box-shadow: var(--panel-shadow);
}
.map-card {
  border: 1px solid var(--panel-line); border-radius: 14px;
  background: #fffdf6; box-shadow: 0 20px 50px rgba(53,88,73,.14);
}
.floating-note {
  border: 1px solid var(--panel-line); border-radius: 12px;
  background: var(--surface); box-shadow: 0 12px 28px rgba(38,53,47,.14);
}
/* Calculator: the strong panel on the page */
.calculator {
  border: 1px solid #c3d2b2; border-radius: 18px; background: var(--surface);
  box-shadow: 0 26px 60px rgba(41,62,48,.18);
  overflow: hidden;
}
.calc-aside { background: #f1f5e9; border-left: 1px solid var(--panel-line); }
.aside-art { border-radius: 12px; background: var(--band-deep); }
.target-segmented, .mode-grid {
  padding: 4px; border: 1px solid var(--panel-line); border-radius: 12px;
  background: #e7ecdd;
}
.seg-indicator { border-radius: 9px; background: var(--surface); box-shadow: 0 2px 8px rgba(41,62,48,.16); }
.mode-btn { border-radius: 9px; }
.mode-btn[aria-pressed="true"] { background: var(--surface); box-shadow: 0 2px 8px rgba(41,62,48,.16); }
.preset-chip, .scale-chip {
  padding: 8px 14px; border: 1px solid var(--panel-line); border-radius: 999px;
  background: var(--surface); text-decoration: none;
  transition: background .18s, border-color .18s, color .18s;
}
.preset-chip:hover, .scale-chip:hover {
  background: var(--band); border-color: var(--green); color: var(--green-dark);
}
.scale-chip[aria-current="page"] {
  background: var(--green); border-color: var(--green); color: #fffefa;
  text-decoration: none; font-weight: 700;
}
.scale-carousel-btn {
  border: 1px solid var(--panel-line); border-radius: 999px; background: var(--surface);
}
/* Result + formula + overview: tinted panels with accent edge */
.result-panel {
  padding: 20px; border: 1px solid #cfe0bd; border-left: 5px solid var(--green);
  border-radius: 14px; background: #eef5e2;
}
.result-panel.flash { animation: result-flash .35s ease; }
.result-check { border-radius: 50%; background: #dce9c7; }
.result-panel .copy-button { border-radius: 9px; background: var(--surface); }
.overview-card {
  padding: 22px 24px; border: 1px solid var(--panel-line);
  border-left: 5px solid var(--orange); border-radius: 14px;
  background: var(--surface); box-shadow: var(--panel-shadow);
}
.overview-btn {
  padding: 14px 16px; border: 1px solid var(--panel-line); border-radius: 12px;
  background: var(--surface-soft);
}
.overview-btn:hover { border-color: var(--green); background: var(--band); }
.formula-card {
  padding: 20px 22px; border: 1px solid var(--panel-line);
  border-left: 5px solid var(--green); border-radius: 14px;
  background: var(--surface-soft);
}
.guide-section .formula-card, .why-section .formula-card {
  border: 1px solid #49675c; border-left: 5px solid var(--orange);
  background: #21483c;
}
.step-equation {
  padding: 12px 16px; border-radius: 10px; background: var(--band);
}
.guide-section .step-equation { background: #21483c; }
.worked-example, .example-block {
  padding: 20px 22px; border: 1px solid var(--panel-line); border-radius: 14px;
  background: var(--surface); box-shadow: var(--panel-shadow);
}
.guide-step {
  padding: 20px; margin-bottom: 12px; border: 1px solid #2c574a;
  border-radius: 14px; background: #21483c;
}
.guide-step:first-child { padding-top: 20px; }
.guide-step:last-child { padding-bottom: 20px; border-bottom: 1px solid #2c574a; margin-bottom: 0; }
/* Tables: panel wrap, dark header, striped rows, hover */
.table-wrap {
  border: 1px solid var(--panel-line); border-radius: 14px;
  background: var(--surface); box-shadow: var(--panel-shadow);
  overflow-x: auto;
}
.scale-table thead th, .length-table thead th, table thead th {
  background: var(--green-dark); color: #fffefa;
}
.scale-table tbody tr:nth-child(even),
.length-table tbody tr:nth-child(even) { background: #f3f5ec; }
.scale-table tbody tr:hover, .length-table tbody tr:hover { background: #eaf0dd; }
.scale-table td, .scale-table th, .length-table td, .length-table th {
  border-bottom: 1px solid #e6ead9;
}
.diagram-box {
  border: 1px solid var(--panel-line); border-radius: 14px;
  background: var(--surface); box-shadow: var(--panel-shadow);
}
.ruler-box {
  padding: 20px 22px; border: 1px solid var(--panel-line); border-radius: 14px;
  background: var(--surface); box-shadow: var(--panel-shadow);
}
/* FAQ + practice: one panel per question */
.faq-list { display: flex; flex-direction: column; gap: 12px; }
.faq-list details, .practice-task {
  border: 1px solid var(--panel-line); border-radius: 14px;
  background: var(--surface); padding: 0 22px;
  box-shadow: var(--panel-shadow);
}
.faq-list details:first-child { border-top: 1px solid var(--panel-line); }
.faq-list details[open], .practice-task[open] {
  border-color: var(--green); box-shadow: var(--panel-shadow-hover);
}
.faq-list summary, .practice-task summary { padding: 20px 0; }
.faq-list details p, .practice-task > p { margin: 0 0 20px; }
/* Callouts / notes: warm tint, accent edge, prose inside stays plain */
.bmi-note, .tage-note, .stunden-note, .indexmiete-note,
.quadratmeter-note, .schlafzyklus-note, .buergergeld-note,
.grundsteuer-note, .kredit-note, .bruttonetto-note, .bn-jobnote,
.human-callout {
  padding: 20px 24px; border: 1px solid #f0dcbf;
  border-left: 5px solid var(--orange); border-radius: 0 14px 14px 0;
  background: #fdf3e7; box-shadow: var(--panel-shadow);
}
.more-fields, .holiday-box, .check-row, .room-row {
  padding: 16px 18px; border: 1px solid var(--panel-line); border-radius: 12px;
  background: var(--surface-soft);
}
.ad-slot { border: 1px dashed var(--panel-line); border-radius: 14px; background: var(--surface-soft); }
/* Figures: image + caption in one panel */
.erklaer-figure, .human-figure, .home-hero-figure, .hub-hero-figure {
  padding: 12px; border: 1px solid var(--panel-line); border-radius: 16px;
  background: var(--surface); box-shadow: var(--panel-shadow);
}
.erklaer-figure img, .human-figure img, .home-hero-figure img,
.hub-hero-figure img { border-radius: 10px; }
.erklaer-figure figcaption, .human-figure figcaption,
.home-hero-figure figcaption, .hub-hero-figure figcaption {
  margin-top: 10px; padding: 10px 8px 4px; border-top: 1px solid #eef0e9;
  color: var(--muted); font-size: 14px; line-height: 1.6;
}
.guide-hero-figure {
  padding: 10px; border: 1px solid var(--panel-line); border-radius: 16px;
  background: var(--surface); box-shadow: var(--panel-shadow);
}
.guide-hero-figure img { border-radius: 10px; }
.guide-hero-figure figcaption {
  margin-top: 8px; padding: 8px 6px 2px; border-top: 1px solid #eef0e9;
}
/* Author note: panel, Hastle identity unchanged */
.author-card {
  padding: 24px; border: 1px solid var(--panel-line); border-radius: 16px;
  background: var(--surface); box-shadow: var(--panel-shadow);
}
/* Footer: dark band, orange top edge */
.site-footer {
  background: linear-gradient(180deg, #1d4a3b 0%, #122b22 100%);
  border-top: 4px solid var(--orange); color: #d8e4dc;
}
@media (max-width: 900px) {
  .calc-aside { border-left: 0; border-top: 1px solid var(--panel-line); }
}
@media (max-width: 680px) {
  .tool-grid, .example-strip, .cat-grid, .why-grid { gap: 12px; }
  .tool-card, a.tool-card, .example-card, .cat-card, .why-item { padding: 16px; }
  .faq-list details, .practice-task { padding: 0 16px; }
  .erklaer-figure, .human-figure, .home-hero-figure,
  .hub-hero-figure, .guide-hero-figure { padding: 8px; border-radius: 14px; }
  .author-card { padding: 20px 16px; }
  .result-panel, .overview-card, .formula-card { padding: 16px; }
}
@media (prefers-reduced-motion: reduce) {
  a.tool-card:hover, .example-card:hover { transform: none; }
}
"""

def minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()

def main():
    css_path = ROOT / "styles.css"
    css = css_path.read_text()
    if MARKER in css:
        print("styles.css: block already present")
    else:
        css_path.write_text(css.rstrip() + "\n" + BLOCK)
        print("styles.css: block appended")
    min_path = ROOT / "styles.min.css"
    mincss = min_path.read_text()
    if "--panel-shadow:" in mincss:
        print("styles.min.css: block already present")
    else:
        min_path.write_text(mincss.rstrip() + minify(BLOCK))
        print("styles.min.css: block appended")
    bumped = 0
    for html in ROOT.rglob("*.html"):
        s = html.read_text()
        if "styles.min.css?v=51" in s:
            html.write_text(s.replace("styles.min.css?v=51", "styles.min.css?v=52"))
            bumped += 1
    print(f"cache bump v51 -> v52: {bumped} files")

if __name__ == "__main__":
    main()
