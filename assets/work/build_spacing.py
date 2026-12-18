#!/usr/bin/env python3
"""Spacing/padding system, whole site (2026-12-18).

Rule carried over from the human-pilot diagrams: fixed margins, no overlap,
label clearance, annotation in its own row, one consistent spacing scale.
Applied sitewide as tokens + a final override block in styles.css (later
rules win at equal specificity), mirrored minified into styles.min.css,
cache bump v40 -> v41 on every HTML file. Scale pages inherit the shared
CSS and read the cache version from the hub, so the generator needs no
spacing change (it carries no inline margin/padding of its own).

Scale: 4 / 8 / 12 / 16 / 24 / 32 / 48 / 64. Section side padding stays
percentage-based (content column is max-width 1050px centred); vertical
rhythm, card padding, gaps, table cells, buttons and headings snap to
the scale. Idempotent: marker check before appending.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
MARKER = "Spacing system 2026-12-18"

BLOCK = """
/* Spacing system 2026-12-18 - one scale for the whole site, same rule as
   the pilot diagrams: fixed margins, no overlap, label clearance, every
   annotation in its own row. Tokens: 4/8/12/16/24/32/48/64. This block
   sits last so it wins at equal specificity; earlier per-page values that
   were off-scale (10/14/18/20/22/26/33/37px) snap to the nearest token.
   Section side padding stays percentage (1050px centred column). */
:root {
  --space-1: 4px; --space-2: 8px; --space-3: 12px; --space-4: 16px;
  --space-5: 24px; --space-6: 32px; --space-7: 48px; --space-8: 64px;
  --section-y: var(--space-8);
  --card-pad: var(--space-5);
  --grid-gap: var(--space-4);
}
/* Header / topbar / footer */
.topbar { padding: var(--space-2) 7.1%; gap: var(--space-4); }
.topbar-socials { gap: var(--space-4); }
.site-header { padding: var(--space-3) 7.1%; }
.brand { gap: var(--space-3); }
.top-nav, .site-nav { gap: var(--space-6); margin-left: var(--space-8); }
.header-cta, .button-primary, .btn-kontakt { padding: var(--space-3) var(--space-4); }
.footer-main { gap: var(--space-6); padding: var(--space-7) 7.1% var(--space-6); }
.footer-brand-col > p { margin: var(--space-4) 0; }
.footer-social { margin-top: var(--space-4); gap: var(--space-2) var(--space-4); }
.footer-col h3 { margin-bottom: var(--space-4); }
.footer-col li { margin-bottom: var(--space-2); }
.footer-bottom { padding: var(--space-4) 7.1%; gap: var(--space-4); }
.footer-bottom-links { gap: var(--space-5); }
.footer-note { padding: 0 7.1% var(--space-5); }
/* Hero + section rhythm: one vertical step everywhere */
.hero { padding: var(--space-7) 12.2% var(--space-8) 14%; }
.hero-description { margin: var(--space-5) 0 var(--space-6); }
.eyebrow { margin-bottom: var(--space-4); }
.calculator-section { padding: var(--space-6) 11.2% var(--space-8); }
.quick-examples, .table-section, .categories-section, .why-section,
.more-tools { padding: var(--section-y) 11.2%; }
.tools-section { padding: var(--space-7) 11.2% var(--space-8); }
.scale-links-section { padding: var(--space-7) 11.2%; }
.practice-section { padding: var(--space-7) 11.2% var(--space-5); }
.compare-section, .area-section { padding: var(--space-5) 11.2% var(--space-8); }
.ruler-section { padding: var(--space-7) 11.2% var(--space-8); }
.guide-section { padding: var(--section-y) 15%; }
.faq-section { padding: var(--section-y) 15%; }
.overview-section { padding: var(--space-6) 11.2% var(--space-2); }
.section-heading { margin-bottom: var(--space-5); }
.examples-hint, .table-intro { margin-bottom: var(--space-5); }
.quick-title { margin-bottom: var(--space-2); }
.guide-intro h2 { margin-bottom: var(--space-4); }
.formula-card { margin-top: var(--space-6); padding: var(--space-5); gap: var(--space-3); }
.guide-step { gap: var(--space-4); padding: var(--space-5) 0; }
.guide-step h3 { margin-bottom: var(--space-2); }
.guide-step p { margin-bottom: var(--space-3); }
.step-equation { padding: var(--space-2) var(--space-3); }
/* Calculator */
.calc-main { padding: var(--space-5) var(--space-6); }
.calc-toolbar { padding-bottom: var(--space-3); }
#scale-form { padding-top: var(--space-4); }
.target-label, .field label { margin-bottom: var(--space-2); }
.target-segmented, .mode-grid { margin-bottom: var(--space-5); padding: var(--space-1); }
.input-grid { gap: var(--space-4); }
.input-with-unit input, .ratio-input input { padding: 0 var(--space-3); }
.calculate-button { margin-top: var(--space-5); padding: 0 var(--space-5); }
.calc-actions { margin-top: var(--space-5); gap: var(--space-3); }
.calc-actions .btn-kontakt { padding: 0 var(--space-5); }
.copy-actions { margin-top: var(--space-3); gap: var(--space-3); }
.result-panel { margin-top: var(--space-4); padding: var(--space-4); }
.result-value { margin: var(--space-2) 0 var(--space-1); }
.result-context { margin-bottom: var(--space-2); }
.result-also, .result-extra { margin-bottom: var(--space-3); }
.result-meta { gap: var(--space-3); padding-top: var(--space-3); }
.result-panel .copy-button { padding: var(--space-3) var(--space-4); }
.calc-aside { padding: var(--space-6) var(--space-5); }
.aside-art { margin: var(--space-4) 0; }
.calc-aside .aside-title { margin-bottom: var(--space-2); }
.calc-aside p { margin-bottom: var(--space-4); }
.preset-chips { gap: var(--space-2); margin-bottom: var(--space-4); }
.preset-chip { padding: var(--space-2) var(--space-4); }
.field-hint { margin-top: var(--space-2); }
.form-error, .live-hint { margin-top: var(--space-3); }
/* Cards and grids: one padding, one gap */
.example-strip, .tool-grid, .cat-grid, .why-grid,
.compare-grid, .area-grid { gap: var(--grid-gap); }
.example-card, .tool-card, .why-item { padding: var(--card-pad); gap: var(--space-4); }
.cat-card { padding: var(--card-pad); }
.cat-card h3 { margin-bottom: var(--space-2); }
.cat-card li { gap: var(--space-3); padding: var(--space-3) 0; }
.why-grid { margin-top: var(--space-5); }
.why-icon { margin-bottom: var(--space-3); }
.why-item h3 { margin-bottom: var(--space-2); }
.why-intro { margin-top: var(--space-4); }
.hub-visual { gap: var(--space-4); }
.hub-mini { padding: var(--space-4); }
.more-tools-link { margin-top: var(--space-5); }
.floating-note { gap: var(--space-3); padding: var(--space-3) var(--space-4); }
.map-card { padding: var(--space-4) var(--space-5) var(--space-3); }
.percent-card, .bmi-card, .tage-card, .stunden-card, .indexmiete-card,
.quadratmeter-card, .schlafzyklus-card, .bg-card, .gs-card,
.kredit-card { padding: var(--space-5); }
.percent-prices { gap: var(--space-3); margin: var(--space-4) 0 var(--space-2); }
.percent-card-value, .bmi-card-value, .tage-card-value, .stunden-card-value,
.indexmiete-card-value, .quadratmeter-card-value, .schlafzyklus-card-value,
.bg-card-value, .gs-card-value, .kredit-card-value { margin: var(--space-4) 0 var(--space-1); }
.bmi-card-note, .tage-card-note, .stunden-card-note, .indexmiete-card-note,
.quadratmeter-card-note, .schlafzyklus-card-note, .bg-card-note,
.gs-card-note, .kredit-card-note { margin-top: var(--space-2); }
/* Tables, figures, captions */
.scale-table th, .scale-table td,
.length-table th, .length-table td { padding: var(--space-3) var(--space-4); }
.length-tables { gap: 0 var(--space-6); }
.table-wrap.table-wrap--reader { margin-bottom: var(--space-6); padding: 0 var(--space-5) var(--space-5); }
.table-wrap--reader .scale-table caption { padding: var(--space-3) 0 var(--space-2); }
.table-wrap--reader .table-note { margin: var(--space-4) 0 var(--space-1); }
.content-img { margin: var(--space-6) auto 0; }
figure { margin: var(--space-6) auto; }
figcaption { margin-top: var(--space-2); }
.diagram-size { margin-bottom: var(--space-3); }
.diagram-box span { padding: var(--space-3); }
.diagram-real { margin-top: var(--space-3); }
.sources-line { margin-top: var(--space-3); }
/* FAQ / practice: answer in its own row, no negative pull-up */
.faq-list summary, .practice-task summary { gap: var(--space-4); padding: var(--space-4) 0; }
.faq-list details p, .practice-task > p { margin: 0 var(--space-6) var(--space-5) 0; }
/* Overview, notes, misc boxes */
.overview-card { padding: var(--space-5); }
.overview-card-head { margin-bottom: var(--space-3); }
.overview-card-body p { margin-bottom: var(--space-2); }
.overview-card-body li { margin-bottom: var(--space-2); }
.overview-btn { gap: var(--space-4); padding: var(--space-4) var(--space-5); }
.bmi-note, .tage-note, .stunden-note, .indexmiete-note,
.quadratmeter-note, .schlafzyklus-note, .buergergeld-note,
.grundsteuer-note, .kredit-note, .bruttonetto-note { margin-top: var(--space-5); padding: var(--space-5); }
.bmi-note h3, .tage-note h3, .stunden-note h3, .indexmiete-note h3,
.quadratmeter-note h3, .schlafzyklus-note h2, .buergergeld-note h3,
.grundsteuer-note h3, .kredit-note h3, .bruttonetto-note h3 { margin-bottom: var(--space-2); }
.ruler-box { padding: var(--space-5); }
.more-fields { margin: var(--space-1) 0 var(--space-4); padding: var(--space-4); }
.more-fields .field + .field { margin-top: var(--space-4); }
.more-fields .field:first-of-type { margin-top: var(--space-3); }
.check-row { gap: var(--space-3); margin-top: var(--space-4); padding: var(--space-3) var(--space-4); }
.room-list { gap: var(--space-3); margin-top: var(--space-4); }
.room-row { padding: var(--space-4); }
.room-measure { margin-top: var(--space-3); }
.room-measure-grid { gap: var(--space-4); }
.room-foot { gap: var(--space-3); margin-top: var(--space-3); }
#add-room { margin-top: var(--space-3); padding: var(--space-2) var(--space-4); }
.holiday-box { margin: var(--space-1) 0 var(--space-4); padding: var(--space-4); }
.holiday-box label { margin-bottom: var(--space-2); }
.holiday-actions { gap: var(--space-2); margin-top: var(--space-3); }
.bg-kinder { margin-bottom: var(--space-5); }
.bg-kinder-row { gap: var(--space-3); padding: var(--space-3) 0; }
.ad-slot { margin-top: var(--space-6); padding: var(--space-5) var(--space-5) var(--space-4); }
.cookie-banner { gap: var(--space-4); padding: var(--space-3) 5%; }
.cookie-banner-actions { gap: var(--space-2); }
.cookie-btn { padding: var(--space-3) var(--space-4); }
.scale-carousel { gap: var(--space-3); margin-bottom: var(--space-4); }
.scale-carousel-track { gap: var(--space-2); padding: var(--space-1); }
.scale-chip { padding: var(--space-2) var(--space-4); }
.nav-dropdown-menu a, .nav-more-menu a { padding: var(--space-2) var(--space-3); }
/* Human pilot blocks snap to the same scale; author card gets the same
   side gutter as the figures so it never touches the screen edge. */
.human-grid { gap: var(--space-5); margin: var(--space-6) auto; }
.human-figure { padding: var(--space-4); }
.human-figure figcaption { margin-top: var(--space-2); }
.human-callout { margin: var(--space-5) auto; padding: var(--space-4) var(--space-5); }
.author-card { width: min(1050px, 92%); gap: var(--space-5); margin: var(--space-6) auto; padding: var(--space-5); }
.author-card h3 { margin-bottom: var(--space-2); }
.author-card p { margin-bottom: var(--space-2); }
/* Tool pages stay compact, on-scale */
.tool-page .hero { padding: var(--space-6) 11.2% var(--space-6); }
.tool-page .hero-description { margin-top: var(--space-3); }
.tool-page .calculator-section { padding-top: var(--space-4); }
.tool-page .section-heading { margin-bottom: var(--space-4); }
.tool-page .calc-main { padding-top: var(--space-3); }
.tool-page .calc-toolbar { padding-bottom: var(--space-2); }
@media (max-width: 900px) {
  .hero { padding: var(--space-7) 7% var(--space-8); }
  .calculator-section, .quick-examples, .table-section { padding-right: 7%; padding-left: 7%; }
  .guide-section, .faq-section { padding-right: 9%; padding-left: 9%; }
  .calc-aside { gap: var(--space-1) var(--space-4); padding: var(--space-5); }
  .aside-art { margin-top: var(--space-2); }
  .calc-aside .aside-title { margin-top: var(--space-2); }
  .input-grid { gap: var(--space-3); }
  .footer-main { gap: var(--space-6); padding: var(--space-7) 5% var(--space-6); }
  .overview-section { padding: var(--space-5) 7% var(--space-2); }
  .table-wrap.table-wrap--reader { padding: 0 var(--space-3) var(--space-4); }
}
@media (max-width: 680px) {
  :root { --section-y: var(--space-7); --card-pad: var(--space-4); }
  .site-header { padding: 0 5%; }
  .header-cta { padding: var(--space-2) var(--space-3); }
  .hero { padding: var(--space-6) 7% var(--space-6); }
  .hero-visual { margin-top: var(--space-5); }
  .calculator-section { padding: var(--space-7) 5% var(--space-7); }
  .section-heading { gap: var(--space-4); }
  .calc-main { padding: var(--space-5) var(--space-4); }
  .calc-aside { gap: var(--space-1) var(--space-4); padding: var(--space-5) var(--space-4); }
  .input-grid { gap: var(--space-3); }
  .target-segmented { margin-bottom: var(--space-4); }
  .quick-examples, .table-section, .practice-section,
  .tools-section, .categories-section, .why-section, .more-tools,
  .ruler-section { padding: var(--section-y) 5%; }
  .scale-links-section { padding: var(--space-6) 5% var(--space-7); }
  .compare-section, .area-section { padding: var(--space-7) 5%; }
  .example-card, .tool-card, .why-item { padding: var(--card-pad); }
  .scale-table th, .scale-table td,
  .length-table th, .length-table td { padding: var(--space-3) var(--space-2); }
  .guide-section, .faq-section { gap: var(--space-6); padding: var(--space-7) 8%; }
  .faq-section { gap: var(--space-5); }
  .formula-card { margin-top: var(--space-4); }
  .footer-main { gap: var(--space-6); padding: var(--space-7) 6% var(--space-6); }
  .footer-bottom { gap: var(--space-2); padding: var(--space-4) 6%; }
  .footer-note { padding: 0 6% var(--space-5); }
  .overview-section { padding: var(--space-5) 5% var(--space-2); }
  .overview-btn-hero { padding: var(--space-3) var(--space-4); }
  .cookie-banner { gap: var(--space-2); padding: var(--space-3) var(--space-4); }
  .cookie-btn { padding: var(--space-3) var(--space-2); }
  .tool-page .calculator-section { padding-top: var(--space-5); }
  .tool-page .section-heading { margin-bottom: var(--space-3); }
  .tool-page .target-segmented { margin-bottom: var(--space-3); }
  .hub-visual { gap: var(--space-3); }
  .author-card { padding: var(--space-5) var(--space-4); }
  /* Segmented labels must clear each other at 390: smaller type, tighter
     side padding, wrap allowed instead of running into the next segment. */
  .target-segmented button { padding: var(--space-2) var(--space-1); font-size: 11px; white-space: normal; line-height: 1.3; }
  /* One-line label reserve on phones: the two-line desktop reserve left a
     big empty gap above the inputs when both labels fit on one line. */
  .field label { min-height: 1.65em; }
}
/* Hero mini cards: long values (20 % von 250 €) wrap the currency onto its
   own line at card width - slightly smaller value type keeps one line. */
.hub-mini strong { font-size: 18px; }
@media (max-width: 900px) {
  /* Reader tables: tighter cell sides at tablet so money amounts stay on
     one line instead of wrapping digit by digit. */
  .table-wrap--reader .scale-table th,
  .table-wrap--reader .scale-table td { padding: var(--space-3) var(--space-2); }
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
        print("styles.css: spacing block already present")
    else:
        css_path.write_text(css.rstrip() + "\n" + BLOCK)
        print("styles.css: spacing block appended")

    min_path = ROOT / "styles.min.css"
    mincss = min_path.read_text()
    if "--space-1" in mincss:
        print("styles.min.css: spacing block already present")
    else:
        min_path.write_text(mincss.rstrip() + minify(BLOCK))
        print("styles.min.css: spacing block appended")

    bumped = 0
    for html in ROOT.rglob("*.html"):
        s = html.read_text()
        if "styles.min.css?v=40" in s:
            html.write_text(s.replace("styles.min.css?v=40", "styles.min.css?v=41"))
            bumped += 1
    print(f"cache bump v40 -> v41: {bumped} files")


if __name__ == "__main__":
    main()
