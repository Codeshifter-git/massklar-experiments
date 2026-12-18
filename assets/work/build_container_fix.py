#!/usr/bin/env python3
"""Container fix 2026-12-18: Fazit/Quellen bare sections had vertical
padding but no horizontal container (text at left edge, huge empty
gaps). Wrap them in panels, give every section the 1280 container,
align guide article sections to the 800 measure, trim section rhythm
112 -> 80. Idempotent."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKER = "Container fix 2026-12-18"

BLOCK = """
/* Container fix 2026-12-18 - every section inside the 1280 container,
   Fazit/Quellen as panels, guide article aligned to 800 measure,
   section rhythm 112 -> 80 so short sections stop looking empty.
   Sits last, wins ties. */
:root { --section-y-lg: 80px; --section-y-md: 64px; }
/* Horizontal container for ALL sections incl. bare fazit/quellen */
main > section {
  padding-left: max(32px, calc((100% - 1280px) / 2));
  padding-right: max(32px, calc((100% - 1280px) / 2));
}
.hero { padding-left: max(32px, calc((100% - 1280px) / 2));
        padding-right: max(32px, calc((100% - 1280px) / 2)); }
.tool-page .hub-hero { padding-left: max(32px, calc((100% - 1180px) / 2));
                       padding-right: max(32px, calc((100% - 1180px) / 2)); }
.guide-page .hero { padding-left: max(32px, calc((100% - 800px) / 2));
                    padding-right: max(32px, calc((100% - 800px) / 2)); }
/* Guide article sections align with hero measure, centered 800 */
.guide-page .table-section, .guide-page .fazit, .guide-page .quellen {
  padding-left: max(32px, calc((100% - 800px) / 2));
  padding-right: max(32px, calc((100% - 800px) / 2));
}
/* Short closing sections: compact rhythm, panel inside container */
.fazit, .quellen { padding-top: 48px; padding-bottom: 48px; }
.fazit-panel, .quellen-panel {
  max-width: var(--measure);
  background: var(--surface);
  border: 1px solid var(--panel-line);
  border-radius: 18px;
  box-shadow: var(--panel-shadow);
  padding: 32px 36px;
}
.fazit-panel { border-left: 5px solid var(--orange); }
.quellen-panel { border-left: 5px solid var(--green); }
.fazit-panel h2, .quellen-panel h2 { font-size: 30px; margin-bottom: 16px; }
.fazit-panel p, .quellen-panel p { margin-bottom: 14px; }
.fazit-panel p:last-child, .quellen-panel p:last-child { margin-bottom: 0; }
.quellen-panel ul { margin: 8px 0 0; }
.quellen-panel a { font-weight: 700; }
/* Author panel: no giant auto margins inside its section */
.author-card { margin: 40px auto 0; }
section.author-card { margin: 0 auto; width: min(var(--measure), calc(100% - 64px)); }
.guide-page section.author-card { margin-top: 8px; margin-bottom: 64px; }
/* Adjacent short sections should not stack two full rhythms */
.fazit + .quellen, .quellen + .more-tools { margin-top: -24px; }
@media (max-width: 900px) {
  main > section, .hero, .guide-page .hero,
  .guide-page .table-section, .guide-page .fazit, .guide-page .quellen {
    padding-left: 20px; padding-right: 20px;
  }
  .tool-page .hub-hero { padding-left: 20px; padding-right: 20px; }
  .fazit, .quellen { padding-top: 40px; padding-bottom: 40px; }
  .fazit-panel, .quellen-panel { padding: 26px 24px; }
  section.author-card { width: calc(100% - 40px); }
}
@media (max-width: 680px) {
  .tools-section, .categories-section, .why-section, .table-section,
  .quick-examples, .scale-links-section, .practice-section,
  .compare-section, .area-section, .ruler-section, .overview-section,
  .faq-section, .more-tools, .guide-section {
    padding-top: 56px; padding-bottom: 56px;
  }
  .calculator-section { padding-bottom: 56px; }
  .fazit, .quellen { padding-top: 36px; padding-bottom: 36px; }
  .fazit-panel, .quellen-panel { padding: 22px 20px; border-radius: 14px; }
  .fazit-panel h2, .quellen-panel h2 { font-size: 26px; }
  .author-card { margin: 32px auto 0; }
  .guide-page section.author-card { margin-bottom: 48px; }
}
"""


FLUID_MARKER = "Fluid layout 2026-12-18"
FLUID = """
/* Fluid layout 2026-12-18 - justified flexible positions, no absolute
   layout (decorative art, dropdowns, header/back-to-top excepted).
   Container min(1280px, 100% - 64px), clamp type and spacing. */
:root {
  --container: min(1280px, calc(100% - 64px));
  --gutter: clamp(20px, 4vw, 32px);
  --section-y: clamp(48px, 6.5vw, 80px);
  --section-y-lg: var(--section-y);
  --section-y-md: clamp(44px, 6vw, 64px);
  --prose-size: clamp(16.5px, 1vw + 14px, 17.5px);
}
body { font-size: clamp(16px, 1vw + 13.5px, 17px); }
main > section, .hero, .tool-page .hero {
  padding-left: max(var(--gutter), calc((100% - 1280px) / 2));
  padding-right: max(var(--gutter), calc((100% - 1280px) / 2));
}
.guide-page .hero, .guide-page .table-section,
.guide-page .fazit, .guide-page .quellen {
  padding-left: max(var(--gutter), calc((100% - 800px) / 2));
  padding-right: max(var(--gutter), calc((100% - 800px) / 2));
}
.tools-section, .categories-section, .why-section, .table-section,
.quick-examples, .scale-links-section, .practice-section,
.compare-section, .area-section, .ruler-section, .overview-section,
.faq-section, .more-tools, .guide-section {
  padding-top: var(--section-y); padding-bottom: var(--section-y);
}
.fazit, .quellen { padding-top: clamp(36px, 4vw, 48px); padding-bottom: clamp(36px, 4vw, 48px); }
.hero { padding-top: clamp(48px, 7vw, 96px); padding-bottom: clamp(44px, 6vw, 80px); }
.tool-page .hero { padding-top: clamp(36px, 5vw, 56px); padding-bottom: clamp(32px, 4vw, 48px); }
.guide-page .hero { padding-top: var(--space-4); padding-bottom: var(--space-6); }
.calculator-section { padding-top: clamp(24px, 3vw, 40px); padding-bottom: var(--section-y); }
/* Headings and grids justified to container left edge, full fluid width */
.section-heading, .quick-title, .faq-heading {
  max-width: min(820px, 100%); margin-left: 0; margin-right: 0;
  margin-bottom: clamp(28px, 4vw, 44px);
}
.scale-links-section .section-heading { margin-left: auto; margin-right: auto; }
.tool-grid, .cat-grid, .why-grid, .example-strip, .length-tables,
.compare-grid, .area-grid {
  max-width: none; width: 100%; margin-left: 0; margin-right: 0;
}
.tool-grid, .cat-grid { grid-template-columns: repeat(auto-fit, minmax(min(300px, 100%), 1fr)); }
.why-grid { grid-template-columns: repeat(auto-fit, minmax(min(240px, 100%), 1fr)); }
.example-strip { grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr)); }
.length-tables { grid-template-columns: repeat(auto-fit, minmax(min(300px, 100%), 1fr)); }
.compare-grid, .area-grid { grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr)); }
.calculator { width: min(1050px, 100%); margin-inline: auto; }
.faq-section { grid-template-columns: minmax(min(280px, 100%), .75fr) minmax(0, 1.25fr); gap: clamp(28px, 5vw, 72px); }
.guide-section { grid-template-columns: minmax(min(280px, 100%), .85fr) minmax(0, 1.15fr); gap: clamp(28px, 6vw, 96px); }
.hero { grid-template-columns: repeat(auto-fit, minmax(min(340px, 100%), 1fr)); gap: clamp(28px, 5vw, 64px); }
.tool-page .hero { grid-template-columns: 1fr; }
.tool-page .hub-hero { grid-template-columns: repeat(auto-fit, minmax(min(340px, 100%), 1fr)); }
.footer-main, .footer-bottom, .footer-note {
  padding-left: max(var(--gutter), calc((100% - 1280px) / 2));
  padding-right: max(var(--gutter), calc((100% - 1280px) / 2));
}
.footer-main { grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr)); }
main section h2 { font-size: clamp(28px, 3.4vw, 42px); }
.section-heading h2, .quick-title h2, .faq-heading h2 { font-size: clamp(30px, 3.6vw, 46px); }
.hero h1 { font-size: clamp(38px, 5.6vw, 72px); }
.guide-page .hero h1 { font-size: clamp(30px, 4vw, 44px); }
.tool-card, a.tool-card, .example-card, .cat-card, .why-item { padding: clamp(20px, 2.5vw, 28px); }
.fazit-panel, .quellen-panel { width: min(800px, 100%); padding: clamp(22px, 3vw, 32px) clamp(20px, 3.5vw, 36px); }
img, svg, table { max-width: 100%; }
@media (max-width: 900px) {
  .faq-section, .guide-section { grid-template-columns: 1fr; }
}
"""

def minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()

def wrap_panels(html):
    n = 0
    for cls in ("fazit", "quellen"):
        pat = re.compile(
            r'(<section class="' + cls + r'">)(?!<div class="' + cls + r'-panel">)(.*?)(</section>)',
            re.S)
        def repl(m):
            return (m.group(1) + f'<div class="{cls}-panel">'
                    + m.group(2).strip() + "</div>" + m.group(3))
        html, c = pat.subn(repl, html)
        n += c
    return html, n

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
    if "fazit-panel" in mincss:
        print("styles.min.css: block already present")
    else:
        min_path.write_text(mincss.rstrip() + minify(BLOCK))
        print("styles.min.css: block appended")
    if FLUID_MARKER not in css_path.read_text():
        css_path.write_text(css_path.read_text().rstrip() + "\n" + FLUID)
        print("styles.css: fluid block appended")
    if "auto-fit" not in min_path.read_text():
        min_path.write_text(min_path.read_text().rstrip() + minify(FLUID))
        print("styles.min.css: fluid block appended")
    wrapped = bumped = moved = 0
    for html in ROOT.rglob("*.html"):
        s = html.read_text()
        s2, c = wrap_panels(s)
        wrapped += c
        # Relocate Fazit nested inside FAQ heading to before FAQ section
        m = re.search(r'<section class="fazit">.*?</section>', s2, re.S)
        if m:
            before = s2[:m.start()]
            if before.count("<section") > before.count("</section>"):
                fazit = m.group(0)
                s2 = s2[:m.start()] + s2[m.end():]
                faq = s2.find('<section class="faq-section"')
                if faq != -1:
                    s2 = s2[:faq] + fazit + "\n" + s2[faq:]
                    moved += 1
        if "styles.min.css?v=54" in s2:
            s2 = s2.replace("styles.min.css?v=54", "styles.min.css?v=55")
            bumped += 1
        if s2 != s:
            html.write_text(s2)
    print(f"panels wrapped: {wrapped}; fazit relocated: {moved}; cache bump v54 -> v55: {bumped} files")

if __name__ == "__main__":
    main()
