#!/usr/bin/env python3
"""Workshop-guide article system, sitewide (2026-12-18).

User: messfehler-werkstatt guide writing style is good, needs more
CSS, apply this type on all site + generous spacings.

Audit of the workshop guide: breadcrumb, eyebrow, H1 with green second
line, Von Hastle date line, hero photo + caption, story intro, then
numbered H2 sections in an 800px column, short paragraphs, a bold
"So vermeidest du ihn:" list per section, descriptive figures with
captions, Fazit, FAQ items, author panel, more-tools. Writing is
Hastleize story-first; tools stay direct-answer first (checked:
guide openings are story/concrete, tool heroes direct).

This layer polishes that into one article/prose system and applies it
to guides, tools, scale pages, legal and home sections: readable
measure, heading scale, paragraph rhythm, list markers, table /
figure / FAQ / callout / author styles. Distinction panels from
build_visual_distinction.py are kept and given more air. Generous
spacing: 112px section rhythm desktop, 72px mobile, 24px grid gaps,
28px card padding. Calculator and guide hero stay above the fold by
keeping hero/calculator top padding tight.
Cache v52 -> v53. Idempotent.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
MARKER = "Article system 2026-12-18"

BLOCK = """
/* Article system 2026-12-18 - workshop guide pattern sitewide.
   Generous spacing, readable measure, distinction panels kept.
   Sits last, wins ties. */
:root {
  --measure: 800px;
  --measure-wide: 1050px;
  --section-y-lg: 112px;
  --section-y-md: 80px;
  --prose-size: 17.5px;
  --prose-leading: 1.85;
}
/* Generous section rhythm (hero + calculator tops stay tight so
   tool and guide hero remain above the fold) */
.tools-section, .categories-section, .why-section, .table-section,
.quick-examples, .scale-links-section, .practice-section,
.compare-section, .area-section, .ruler-section, .overview-section,
.faq-section, .more-tools, .guide-section, .fazit, .quellen {
  padding-top: var(--section-y-lg);
  padding-bottom: var(--section-y-lg);
}
.calculator-section { padding-top: 40px; padding-bottom: var(--section-y-lg); }
.hero { padding-top: 72px; padding-bottom: 80px; }
.tool-page .hero { padding-top: 56px; padding-bottom: 48px; }
.guide-page .hero { padding-top: var(--space-4); padding-bottom: var(--space-7); }
.section-heading, .quick-title, .faq-heading { margin-bottom: 44px; }
.tool-grid, .example-strip, .cat-grid, .why-grid { gap: 24px; }
.tool-card, a.tool-card, .example-card, .cat-card, .why-item { padding: 28px; }
.site-footer .footer-main { padding-top: 88px; padding-bottom: 56px; }

/* Article measure + prose rhythm: guides, tools, scale, legal */
.guide-page .table-section > div,
.guide-page .faq-section > div,
main .table-section > div[style],
.fazit > div, .quellen > div { max-width: var(--measure); }
main section p {
  font-size: var(--prose-size);
  line-height: var(--prose-leading);
}
.table-section p, .overview-section p, .practice-section p,
.compare-section p, .area-section p, .ruler-section p,
.fazit p, .quellen p, .faq-section p, .guide-page .hero p {
  max-width: 760px;
  margin-bottom: 20px;
}
.table-section p:last-child, .fazit p:last-child,
.quellen p:last-child { margin-bottom: 0; }
main section h2 {
  font-size: clamp(32px, 3.4vw, 42px);
  line-height: 1.18;
  letter-spacing: -0.6px;
  margin-bottom: 24px;
}
.section-heading h2, .quick-title h2, .faq-heading h2 {
  font-size: clamp(34px, 3.6vw, 46px);
}
main section h3 {
  font-size: 22px;
  line-height: 1.35;
  letter-spacing: -0.2px;
  margin: 36px 0 14px;
}
main section h3:first-child { margin-top: 0; }
.hero-description {
  font-size: 19px;
  line-height: 1.8;
  max-width: 640px;
}
.guide-page .hero-description { max-width: var(--measure); font-size: 20px; }
.guide-page .hero > .hero-copy > p:not(.eyebrow):not(.sources-line):not(.hero-description) {
  max-width: var(--measure);
  font-size: var(--prose-size);
  line-height: var(--prose-leading);
  margin-bottom: 20px;
}
strong { color: var(--green-dark); }
.guide-section strong, .why-section strong { color: #fffefa; }

/* Lists: clear markers, breathing room, workshop list as panel */
main section ul, main section ol {
  max-width: 760px;
  margin: 20px 0 28px;
  padding-left: 28px;
  font-size: var(--prose-size);
  line-height: var(--prose-leading);
}
main section li { margin-bottom: 12px; padding-left: 6px; }
main section li:last-child { margin-bottom: 0; }
main section li::marker { color: var(--orange-dark); font-weight: 700; }
.guide-section li::marker, .why-section li::marker { color: var(--orange-light); }
.guide-page .table-section ul, .guide-page .table-section ol {
  max-width: var(--measure);
  padding: 26px 30px 26px 56px;
  border: 1px solid var(--panel-line);
  border-left: 5px solid var(--green);
  border-radius: 0 16px 16px 0;
  background: var(--surface);
  box-shadow: var(--panel-shadow);
}
.footer-col ul, .cat-card ul, .top-nav ul { padding-left: 0; }
.footer-col li, .cat-card li { margin-bottom: 8px; padding-left: 0; }

/* Breadcrumb + author/date line */
.guide-breadcrumb {
  gap: 10px;
  margin-bottom: 20px;
  font-size: 14px;
}
.guide-breadcrumb a {
  padding: 6px 14px;
  border: 1px solid var(--panel-line);
  border-radius: 999px;
  background: var(--surface);
  font-weight: 600;
}
.guide-breadcrumb a:hover { background: var(--band); color: var(--green-dark); }
.sources-line, .guide-page .sources-line {
  margin: 20px 0 0;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--panel-line);
  color: var(--muted);
  font-size: 15px;
  line-height: 1.7;
}

/* Figures: panel, caption, generous margins */
figure { margin: 48px auto; }
.guide-figure, .erklaer-figure, .human-figure {
  width: min(var(--measure), 92%);
  max-width: var(--measure);
  margin: 48px auto;
  padding: 16px;
  border: 1px solid var(--panel-line);
  border-radius: 16px;
  background: var(--surface);
  box-shadow: var(--panel-shadow);
}
.guide-figure img, .erklaer-figure img, .human-figure img {
  width: 100%;
  height: auto;
  display: block;
  border-radius: 10px;
}
.guide-figure figcaption, .erklaer-figure figcaption,
.human-figure figcaption {
  margin-top: 14px;
  padding: 14px 10px 6px;
  border-top: 1px solid #eef0e9;
  color: var(--muted);
  font-size: 15px;
  line-height: 1.7;
  text-align: left;
}
.guide-page .guide-hero-figure { margin-top: 24px; padding: 12px; }
.guide-page .guide-hero-figure img { height: min(380px, 52vw); max-height: 380px; }
.guide-page .guide-hero-figure figcaption { text-align: left; font-size: 15px; }

/* Tables: roomy cells */
.table-wrap { margin: 32px 0 40px; }
main table th, main table td,
.scale-table th, .scale-table td, .length-table th, .length-table td {
  padding: 16px 18px;
  font-size: 16px;
  line-height: 1.6;
}
.table-intro { margin-bottom: 28px; }

/* FAQ: panels with air, both details and static faq-item */
.faq-list { gap: 16px; }
.faq-list details, .practice-task { padding: 0 28px; }
.faq-list summary, .practice-task summary {
  padding: 24px 0;
  font-size: 19px;
  line-height: 1.5;
}
.faq-list details p, .practice-task > p {
  margin: 0 0 26px;
  font-size: 17px;
  line-height: 1.8;
}
.faq-item {
  max-width: var(--measure);
  margin-bottom: 16px;
  padding: 26px 28px;
  border: 1px solid var(--panel-line);
  border-radius: 14px;
  background: var(--surface);
  box-shadow: var(--panel-shadow);
}
.faq-item h3 { margin: 0 0 12px; font-size: 20px; }
.faq-item p { margin: 0; font-size: 17px; line-height: 1.8; }
.faq-item:last-child { margin-bottom: 0; }

/* Callouts, formula, result, examples: more padding */
.human-callout, .bmi-note, .tage-note, .stunden-note,
.indexmiete-note, .quadratmeter-note, .schlafzyklus-note,
.buergergeld-note, .grundsteuer-note, .kredit-note,
.bruttonetto-note, .bn-jobnote {
  margin-top: 36px;
  margin-bottom: 36px;
  padding: 28px 32px;
  font-size: var(--prose-size);
  line-height: var(--prose-leading);
}
.formula-card, .overview-card, .worked-example, .example-block {
  padding: 28px 32px;
  margin: 32px 0;
}
.result-panel { padding: 26px 28px; }
.guide-step { padding: 26px; margin-bottom: 16px; }
.guide-step p { font-size: 16px; line-height: 1.85; }

/* Calculator: generous inside, strong panel kept */
.calc-main { padding: 32px 40px 36px; }
.calc-aside { padding: 32px; }
.calculator { margin-top: 8px; }
.preset-chips, .scale-chips { gap: 12px; margin-top: 24px; }

/* Author panel */
main > section.author-card:nth-of-type(n) {
  background: var(--surface) !important;
  max-width: var(--measure);
  margin: 72px auto;
  padding: 36px;
  gap: 28px;
}
.guide-page .author-card { width: min(var(--measure), 92%); }
.author-card h3 { font-size: 24px; margin-bottom: 12px; }
.author-card p {
  font-size: 17px;
  line-height: 1.8;
  margin-bottom: 14px;
}
.author-avatar { width: 72px; height: 72px; font-size: 28px; }

/* Legal / about prose on dark guide-section */
.guide-section p, .why-section p {
  font-size: var(--prose-size);
  line-height: var(--prose-leading);
  margin-bottom: 20px;
}

@media (max-width: 900px) {
  .tools-section, .categories-section, .why-section, .table-section,
  .quick-examples, .scale-links-section, .practice-section,
  .compare-section, .area-section, .ruler-section, .overview-section,
  .faq-section, .more-tools, .guide-section, .fazit, .quellen {
    padding-top: var(--section-y-md);
    padding-bottom: var(--section-y-md);
  }
  .calculator-section { padding-top: 32px; padding-bottom: var(--section-y-md); }
  .hero { padding-top: 56px; padding-bottom: 64px; }
  .tool-page .hero { padding-top: 44px; padding-bottom: 40px; }
  .guide-page .hero { padding-top: var(--space-3); padding-bottom: var(--space-6); }
  .calc-main { padding: 28px 24px 32px; }
  .calc-aside { padding: 28px 24px; }
}
@media (max-width: 680px) {
  :root { --prose-size: 17px; }
  .tools-section, .categories-section, .why-section, .table-section,
  .quick-examples, .scale-links-section, .practice-section,
  .compare-section, .area-section, .ruler-section, .overview-section,
  .faq-section, .more-tools, .guide-section, .fazit, .quellen {
    padding-top: 72px;
    padding-bottom: 72px;
  }
  .calculator-section { padding-top: 28px; padding-bottom: 72px; }
  .hero { padding-top: 48px; padding-bottom: 56px; }
  .tool-page .hero { padding-top: 40px; padding-bottom: 36px; }
  .guide-page .hero { padding-top: var(--space-3); padding-bottom: var(--space-5); }
  .guide-page .guide-hero-figure img { height: min(220px, 51.75vw); max-height: 220px; }
  main section h2 { font-size: 30px; margin-bottom: 20px; }
  .section-heading, .quick-title, .faq-heading { margin-bottom: 36px; }
  .tool-grid, .example-strip, .cat-grid, .why-grid { gap: 16px; }
  .tool-card, a.tool-card, .example-card, .cat-card, .why-item { padding: 22px; }
  .guide-page .table-section ul, .guide-page .table-section ol {
    padding: 22px 22px 22px 48px;
  }
  figure, .guide-figure, .erklaer-figure, .human-figure { margin: 40px auto; }
  .faq-list details, .practice-task { padding: 0 20px; }
  .faq-item { padding: 22px; }
  .human-callout, .formula-card, .overview-card,
  .worked-example, .example-block { padding: 24px; }
  .author-card { margin: 56px auto; padding: 28px 22px; gap: 20px; }
  .calc-main { padding: 24px 20px 28px; }
  main table th, main table td { padding: 14px; }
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
    if "--measure:" in mincss:
        print("styles.min.css: block already present")
    else:
        min_path.write_text(mincss.rstrip() + minify(BLOCK))
        print("styles.min.css: block appended")
    bumped = 0
    for html in ROOT.rglob("*.html"):
        s = html.read_text()
        if "styles.min.css?v=52" in s:
            html.write_text(s.replace("styles.min.css?v=52", "styles.min.css?v=53"))
            bumped += 1
    print(f"cache bump v52 -> v53: {bumped} files")

if __name__ == "__main__":
    main()
