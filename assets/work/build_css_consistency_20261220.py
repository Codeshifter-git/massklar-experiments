#!/usr/bin/env python3
"""CSS consistency repair 2026-12-20 (experiments).

Audit (computed styles, all 79 pages, Chromium 1280/390 + spot
1920/768/320) found no redesign need, but four alignment breaks:
1. .site-header/.topbar used padding 7.1% and never aligned with the
   1280 container (brand at 91px vs content 32px at 1280; 136 vs 320
   at 1920; 16 vs 20 at 320).
2. Section classes with shorthand padding (48px 5% in old media rules)
   beat `main > section`, so tablet pages had two gutters (31px hero
   vs 20px sections at 768) and immersive sections 32/16px.
3. Guide practice sections sat on the full container (left 32px)
   while the article measure is 800px (left 240px at 1280).
4. .human-grid/.human-callout/author-card width 92% gave a 16px edge
   on phones vs the 20px gutter; .practice-grid items could not
   shrink below min-content (quadratmeter +45px overflow at 320).

Fix is one scoped layer appended last (established pattern): same
container formula everywhere, no global selectors, no !important,
no redesign. Idempotent. Bumps styles.min.css?v=69 -> v=70.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKER = "CSS consistency repair 2026-12-20"

LAYER = """
/* CSS consistency repair 2026-12-20 - one container formula for
   header, topbar and every section class. Scoped overrides only:
   no global selectors, no !important, no redesign. New pages must
   follow assets/work/PAGE-TEMPLATE.md and reuse these classes. */
.site-header, .topbar {
  padding-left: max(var(--gutter), calc((100% - 1280px) / 2));
  padding-right: max(var(--gutter), calc((100% - 1280px) / 2));
}
.hero, .tools-section, .categories-section, .why-section,
.table-section, .quick-examples, .scale-links-section,
.practice-section, .compare-section, .area-section, .ruler-section,
.faq-section, .more-tools, .guide-section, .calculator-section,
.fazit, .quellen, .immersive-section, .related-note {
  padding-left: max(var(--gutter), calc((100% - 1280px) / 2));
  padding-right: max(var(--gutter), calc((100% - 1280px) / 2));
}
/* Guide article measure (800px): hero, article, practice, closing
   panels share one left edge. guide-section/faq/more-tools stay
   full-container bands on purpose (distinction, see template doc). */
.guide-page .hero, .guide-page .table-section,
.guide-page .practice-section, .guide-page .fazit,
.guide-page .quellen {
  padding-left: max(var(--gutter), calc((100% - 800px) / 2));
  padding-right: max(var(--gutter), calc((100% - 800px) / 2));
}
/* Centered panels: gutter edge on phones, not 92% (16px vs 20px). */
.human-grid, .human-callout {
  width: min(1050px, calc(100% - 2 * var(--gutter)));
}
section.author-card {
  width: min(var(--measure), calc(100% - 2 * var(--gutter)));
}
/* Grid/flex items must shrink below min-content (320px overflow
   on 42 pages: practice grid, guide band, scale carousel, example
   cards). Long German compounds hyphenate instead of pushing out. */
.practice-grid > *, .guide-section > *, .faq-section > *,
.scale-carousel > * { min-width: 0; }
.scale-carousel-track { flex: 1 1 auto; }
.practice-task summary { overflow-wrap: break-word; }
.guide-intro h2 { overflow-wrap: break-word; hyphens: auto; }
.example-card { flex-wrap: wrap; }
.example-result { min-width: 0; }
.scale-links a { white-space: normal; }
.practice-task summary { flex-wrap: wrap; }
.quellen-list li, .quellen-list a { overflow-wrap: anywhere; }
.guide-steps > * { min-width: 0; }
.guide-step { overflow-wrap: break-word; hyphens: auto; }
.guide-step > * { min-width: 0; }
"""

MIN = (
    ".site-header,.topbar{padding-left:max(var(--gutter),calc((100% - 1280px)/2));"
    "padding-right:max(var(--gutter),calc((100% - 1280px)/2))}"
    ".hero,.tools-section,.categories-section,.why-section,.table-section,"
    ".quick-examples,.scale-links-section,.practice-section,.compare-section,"
    ".area-section,.ruler-section,.faq-section,.more-tools,.guide-section,"
    ".calculator-section,.fazit,.quellen,.immersive-section,.related-note{"
    "padding-left:max(var(--gutter),calc((100% - 1280px)/2));"
    "padding-right:max(var(--gutter),calc((100% - 1280px)/2))}"
    ".guide-page .hero,.guide-page .table-section,.guide-page .practice-section,"
    ".guide-page .fazit,.guide-page .quellen{"
    "padding-left:max(var(--gutter),calc((100% - 800px)/2));"
    "padding-right:max(var(--gutter),calc((100% - 800px)/2))}"
    ".human-grid,.human-callout{width:min(1050px,calc(100% - 2*var(--gutter)))}"
    "section.author-card{width:min(var(--measure),calc(100% - 2*var(--gutter)))}"
    ".practice-grid>*,.guide-section>*,.faq-section>*,.scale-carousel>*{min-width:0}"
    ".scale-carousel-track{flex:1 1 auto}"
    ".practice-task summary{overflow-wrap:break-word}"
    ".guide-intro h2{overflow-wrap:break-word;hyphens:auto}"
    ".example-card{flex-wrap:wrap}.example-result{min-width:0}"
    ".scale-links a{white-space:normal}"
    ".practice-task summary{flex-wrap:wrap}"
    ".quellen-list li,.quellen-list a{overflow-wrap:anywhere}"
    ".guide-steps>*{min-width:0}"
    ".guide-step{overflow-wrap:break-word;hyphens:auto}"
    ".guide-step>*{min-width:0}"
)


def main():
    css = ROOT / "styles.css"
    t = css.read_text(encoding="utf-8")
    if MARKER in t:
        print("styles.css: layer already present")
    else:
        css.write_text(t.rstrip() + "\n" + LAYER, encoding="utf-8")
        print("styles.css: layer appended")
    minp = ROOT / "styles.min.css"
    m = minp.read_text(encoding="utf-8")
    if ".practice-grid>*" in m:
        print("styles.min.css: layer already present")
    else:
        minp.write_text(m.rstrip() + MIN, encoding="utf-8")
        print("styles.min.css: layer appended")
    bumped = 0
    for f in ROOT.rglob("*.html"):
        if "admin" in f.parts:
            continue
        s = f.read_text(encoding="utf-8")
        if "styles.min.css?v=69" in s:
            f.write_text(s.replace("styles.min.css?v=69", "styles.min.css?v=70"),
                         encoding="utf-8")
            bumped += 1
    print("version bumped pages:", bumped)


if __name__ == "__main__":
    main()
