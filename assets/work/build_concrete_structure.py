#!/usr/bin/env python3
"""ConcreteCalc structure pattern applied to massklar (2026-12-18).

User direction: use structure like ConcreteCalc. Pattern adapted, not
copied: wide 1280 container, big hero H1 with accent line and direct
answer, calculator as the one panel, alternating tinted sections with
large section heads, two-column FAQ, CTA-band ending (more-tools),
roomy footer. Kept massklar rules: German, Hastle author, system
fonts, no cards (text rows/dividers), guide title+hero above fold,
tool first on calculators. Cache v47 -> v48. Idempotent.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
MARKER = "ConcreteCalc structure 2026-12-18"

BLOCK = """
/* ConcreteCalc structure 2026-12-18 - wide container, big section
   heads, alternating tint, CTA band. Guide above-fold exempt. */
body { font-size: 17px; }
.hero { padding: 96px max(32px, calc((100% - 1280px)/2)) 80px; }
.hero h1 { font-size: clamp(48px, 5.6vw, 72px); line-height: 1.04; letter-spacing: -0.03em; }
.hero-description { max-width: 560px; font-size: 20px; line-height: 1.6; }
.tools-section, .categories-section, .why-section, .table-section,
.quick-examples, .practice-section, .compare-section, .area-section,
.scale-links-section, .ruler-section, .guide-section,
.overview-section, .calculator-section {
  padding-top: 96px; padding-bottom: 96px;
  padding-left: max(32px, calc((100% - 1280px)/2));
  padding-right: max(32px, calc((100% - 1280px)/2));
}
.calculator-section { padding-top: 48px; background: #eef1e6; }
main > section:nth-of-type(even):not(.why-section):not(.guide-section):not(.hero):not(.faq-section) {
  background: #eef1e6;
}
.section-heading, .quick-title { max-width: 820px; margin-bottom: 48px; }
.section-heading h2, .quick-title h2, .faq-heading h2 {
  font-size: clamp(34px, 3.6vw, 46px); line-height: 1.12; letter-spacing: -0.02em;
}
.section-heading > p { font-size: 19px; line-height: 1.6; max-width: 720px; }
.calculator { background: var(--white); border-radius: 12px; }
.faq-section { padding: 96px max(32px, calc((100% - 1280px)/2)); gap: 0 72px; }
.faq-list summary { font-size: 19px; padding: 24px 4px; }
.faq-list details p { font-size: 16px; max-width: 760px; }
.more-tools { background: #eef1e6; padding: 96px max(32px, calc((100% - 1280px)/2)); }
.footer-main { padding: 80px max(32px, calc((100% - 1280px)/2)) 48px; gap: 48px; }
.footer-bottom, .footer-note { padding-left: max(32px, calc((100% - 1280px)/2)); padding-right: max(32px, calc((100% - 1280px)/2)); }
.guide-page .hero { padding: var(--space-3) max(4%,calc((100% - 800px)/2)) var(--space-5); }
.guide-page .hero h1 { font-size: clamp(34px,4vw,44px); line-height: 1.12; }
@media (max-width: 900px) {
  .hero { padding: 64px 20px 48px; }
  .tools-section, .categories-section, .why-section, .table-section,
  .quick-examples, .practice-section, .compare-section, .area-section,
  .scale-links-section, .ruler-section, .guide-section,
  .overview-section, .calculator-section, .faq-section, .more-tools {
    padding-top: 64px; padding-bottom: 64px; padding-left: 20px; padding-right: 20px;
  }
  .calculator-section { padding-top: 32px; }
  .faq-section { gap: 32px 0; }
  .footer-main { padding: 56px 20px 40px; }
  .guide-page .hero { padding: var(--space-3) 4% var(--space-5); }
  .guide-page .hero h1 { font-size: clamp(30px,8.5vw,36px); }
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
    if ".more-tools{background:#eef1e6;padding:96px" in mincss:
        print("styles.min.css: block already present")
    else:
        min_path.write_text(mincss.rstrip() + minify(BLOCK))
        print("styles.min.css: block appended")
    bumped = 0
    for html in ROOT.rglob("*.html"):
        s = html.read_text()
        if "styles.min.css?v=47" in s:
            html.write_text(s.replace("styles.min.css?v=47", "styles.min.css?v=48"))
            bumped += 1
    print(f"cache bump v47 -> v48: {bumped} files")

if __name__ == "__main__":
    main()
