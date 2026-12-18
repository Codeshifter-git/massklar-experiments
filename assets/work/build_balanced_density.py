#!/usr/bin/env python3
"""Balanced density 2026-12-18: elements too big, text too small.

Shrinks section/hero/card/panel padding and heading sizes, grows
body/prose/label/button/table/card text. Fluid clamp throughout,
distinction panels kept, guide hero + calculator stay above fold.
Cache v60 -> v61. Idempotent: second run changes 0 files.
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
MARKER = "/* Balanced density 2026-12-18"

CSS = """
/* Balanced density 2026-12-18 - elements smaller, text bigger.
   Sits last, wins ties. Distinction panels/bands kept. */
:root {
  --section-y: clamp(40px, 4.5vw, 56px);
  --section-y-lg: var(--section-y);
  --section-y-md: clamp(36px, 4vw, 48px);
  --prose-size: clamp(17.5px, 1vw + 15px, 18.5px);
  --prose-leading: 1.75;
}
body { font-size: clamp(17px, 1vw + 14.5px, 18px); line-height: 1.7; }

/* Headings down, hero compact */
.hero { padding-top: clamp(36px, 4.5vw, 60px); padding-bottom: clamp(32px, 4vw, 52px); }
.tool-page .hero { padding-top: clamp(28px, 3.5vw, 40px); padding-bottom: clamp(24px, 3vw, 36px); }
.guide-page .hero { padding-top: 14px; padding-bottom: 28px; }
.hero h1 { font-size: clamp(34px, 4.2vw, 56px); line-height: 1.12; }
.guide-page .hero h1 { font-size: clamp(29px, 3.4vw, 40px); }
main section h2 { font-size: clamp(26px, 2.8vw, 36px); margin-bottom: 18px; }
.section-heading h2, .quick-title h2, .faq-heading h2 { font-size: clamp(27px, 3vw, 38px); }
main section h3 { font-size: 20px; margin: 28px 0 12px; }
.section-heading, .quick-title, .faq-heading { margin-bottom: clamp(22px, 3vw, 32px); }
.hero-description { font-size: 19px; line-height: 1.7; }
.guide-page .hero-description { font-size: 19.5px; }
.eyebrow { font-size: 13px; margin-bottom: 14px; }
.sources-line, .guide-page .sources-line { font-size: 15.5px; padding-bottom: 14px; }
.guide-breadcrumb { font-size: 15px; margin-bottom: 16px; }

/* Prose and lists up, rhythm tighter */
main section p { font-size: var(--prose-size); line-height: var(--prose-leading); }
.table-section p, .practice-section p, .compare-section p, .area-section p,
.ruler-section p, .fazit p, .quellen p, .faq-section p { margin-bottom: 16px; }
main section ul, main section ol { font-size: var(--prose-size); line-height: var(--prose-leading); margin: 16px 0 22px; }
main section li { margin-bottom: 9px; }
.guide-page .table-section ul, .guide-page .table-section ol { padding: 20px 24px 20px 48px; }
.section-heading > p, .faq-heading > p { font-size: 17.5px; line-height: 1.7; }

/* Cards and grids: less padding, bigger text */
.tool-grid, .example-strip, .cat-grid, .why-grid { gap: 18px; }
.tool-card, a.tool-card, .example-card, .cat-card, .why-item { padding: clamp(18px, 2vw, 22px); }
.tool-card, .example-card { min-height: 88px; }
.tool-title, .example-title { font-size: 17.5px; }
.tool-desc, .example-sub { font-size: 15.5px; line-height: 1.6; }
.cat-card h3 { font-size: 19px; }
.cat-card li { font-size: 16.5px; padding: 9px 0; }
.why-item h3 { font-size: 17.5px; }
.why-item p { font-size: 16px; line-height: 1.7; }
.examples-hint, .table-intro { font-size: 16.5px; }

/* Panels, callouts, FAQ, figures: compact shell, readable inside */
.human-callout, .bmi-note, .tage-note, .stunden-note, .indexmiete-note,
.quadratmeter-note, .schlafzyklus-note, .buergergeld-note,
.grundsteuer-note, .kredit-note, .bruttonetto-note, .bn-jobnote {
  margin-top: 28px; margin-bottom: 28px; padding: 22px 26px;
  font-size: var(--prose-size); line-height: var(--prose-leading);
}
.formula-card, .worked-example, .example-block { padding: 22px 26px; margin: 26px 0; }
.formula-card strong { font-size: 16px; }
.formula-card small, .formula-card .formula-small { font-size: 14.5px; }
.result-panel { padding: 20px 22px; }
.result-context { font-size: 16.5px; }
.result-also { font-size: 14.5px; }
.guide-step { padding: 20px 22px; }
.guide-step p { font-size: 17px; line-height: 1.75; }
.guide-step h3 { font-size: 18px; }
.faq-list { gap: 12px; }
.faq-list details, .practice-task { padding: 0 22px; }
.faq-list summary, .practice-task summary { padding: 18px 0; font-size: 18px; }
.faq-list details p, .practice-task > p { margin-bottom: 20px; font-size: 17.5px; line-height: 1.75; }
.faq-item { padding: 20px 22px; margin-bottom: 12px; }
.faq-item h3 { font-size: 19px; }
.faq-item p { font-size: 17.5px; line-height: 1.75; }
.fazit, .quellen { padding-top: clamp(30px, 3.5vw, 40px); padding-bottom: clamp(30px, 3.5vw, 40px); }
.fazit-panel, .quellen-panel { padding: clamp(20px, 2.5vw, 26px) clamp(20px, 3vw, 30px); }
.fazit-panel h2, .quellen-panel h2 { font-size: 26px; margin-bottom: 12px; }
figure { margin: 32px auto; }
.guide-figure, .erklaer-figure, .human-figure { margin: clamp(24px, 3vw, 36px) auto; padding: 12px; }
.guide-figure figcaption, .erklaer-figure figcaption, .human-figure figcaption {
  font-size: 15.5px; line-height: 1.65; margin-top: 10px; padding: 10px 8px 4px;
}
.guide-page .guide-hero-figure { margin-top: 18px; padding: 10px; }
.guide-page .guide-hero-figure img { height: min(330px, 50vw); max-height: 330px; }
.author-card, main > section.author-card:nth-of-type(n) { padding: 26px 28px; gap: 22px; }
.author-card h3 { font-size: 21px; }
.author-card p { font-size: 17.5px; line-height: 1.75; }
.author-avatar { width: 60px; height: 60px; font-size: 24px; }

/* Tables: bigger text, tighter cells */
.table-wrap { margin: 24px 0 30px; }
main table th, main table td, .scale-table th, .scale-table td,
.length-table th, .length-table td { padding: 12px 14px; font-size: 16.5px; line-height: 1.55; }
.scale-links { font-size: 16.5px; }

/* Calculator: compact shell, bigger controls */
.calculator-section { padding-top: clamp(20px, 2.5vw, 32px); }
.calc-main { padding: 24px 28px 28px; }
.calc-aside { padding: 24px; }
.calc-aside p { font-size: 15.5px; line-height: 1.7; }
.calc-aside .aside-title { font-size: 20px; }
.target-label, .field label { font-size: 15.5px; margin-bottom: 8px; }
.input-with-unit, .ratio-input { height: 52px; }
.input-with-unit input, .ratio-input input { font-size: 17px; }
.input-with-unit select { font-size: 15px; }
.target-segmented button { font-size: 15px; min-height: 46px; }
.preset-chip, .scale-chip { font-size: 15px; }
.calculate-button { height: 54px; font-size: 18px; margin-top: 18px; }
.calc-actions { margin-top: 18px; }
.calc-actions .btn-kontakt { height: 54px; font-size: 16px; }
.live-hint, .form-error { font-size: 15px; }
.reset-button { font-size: 14.5px; }

/* Header, footer, cookie, overview: readable text, less bulk */
.top-nav, .site-nav { font-size: 15.5px; gap: 28px; }
.header-cta, .button-primary, .btn-kontakt { font-size: 15.5px; padding: 10px 18px; }
.text-link { font-size: 15.5px; }
.topbar-tagline { font-size: 14px; }
.site-footer .footer-main { padding-top: 52px; padding-bottom: 36px; gap: 36px; }
.footer-brand-col > p, .footer-mail, .footer-social-label,
.footer-social-link, .footer-col a { font-size: 15.5px; }
.footer-col h3 { font-size: 16.5px; }
.footer-bottom, .footer-note { font-size: 13.5px; }
.cookie-banner-text { font-size: 15px; }
.cookie-btn { font-size: 15px; }
.overview-panel p, .overview-summary, .overview-how { font-size: 16.5px; }
.overview-links a, .overview-toc a { font-size: 16px; }
.hub-mini-label, .formula-card span, .formula-card .formula-eyebrow,
.map-card-top, .aside-number, .art-label, .percent-card-top, .bmi-card-top,
.tage-card-top, .stunden-card-top, .indexmiete-card-top,
.quadratmeter-card-top, .schlafzyklus-card-top, .bg-card-top,
.gs-card-top, .kredit-card-top { font-size: 12.5px; }

@media (max-width: 1400px) {
  .top-nav, .site-nav { font-size: 15px; gap: 20px; }
}
@media (max-width: 680px) {
  :root { --prose-size: 17.5px; }
  body { font-size: 17px; }
  .hero { padding-top: 32px; padding-bottom: 36px; }
  .tool-page .hero { padding-top: 26px; padding-bottom: 28px; }
  main section h2 { font-size: 27px; margin-bottom: 16px; }
  .section-heading h2, .quick-title h2, .faq-heading h2 { font-size: 28px; }
  .tool-card, a.tool-card, .example-card, .cat-card, .why-item { padding: 18px; }
  .guide-page .table-section ul, .guide-page .table-section ol { padding: 18px 18px 18px 42px; }
  figure, .guide-figure, .erklaer-figure, .human-figure { margin: 28px auto; }
  .guide-page .guide-hero-figure img { height: min(210px, 51.75vw); max-height: 210px; }
  .faq-list details, .practice-task { padding: 0 18px; }
  .faq-item { padding: 18px; }
  .human-callout, .formula-card, .worked-example, .example-block { padding: 20px; }
  .author-card { padding: 22px 20px; }
  .calc-main { padding: 20px 18px 24px; }
  .calc-aside { padding: 20px 18px; }
  main table th, main table td { padding: 11px 12px; font-size: 15.5px; }
  .scale-table, .length-table { font-size: 14.5px; }
  .scale-table th, .scale-table td,
  .length-table th, .length-table td { padding: 10px 8px; font-size: 14.5px; }
  .target-segmented button { font-size: 13.5px; }
  .site-footer .footer-main { padding-top: 40px; padding-bottom: 28px; }
}
"""


def main() -> None:
    changed = []
    for path in sorted(BASE.rglob("*.html")):
        if ".git" in path.parts:
            continue
        s = path.read_text(encoding="utf-8")
        new = s.replace("styles.min.css?v=60", "styles.min.css?v=61")
        if new != s:
            path.write_text(new, encoding="utf-8")
            changed.append(str(path.relative_to(BASE)))
    for name in ("styles.css", "styles.min.css"):
        p = BASE / name
        s = p.read_text(encoding="utf-8")
        if MARKER not in s:
            p.write_text(s.rstrip("\n") + "\n" + CSS, encoding="utf-8")
            changed.append(name)
    print(f"changed {len(changed)} files")
    for c in changed:
        print(" ", c)


if __name__ == "__main__":
    main()
