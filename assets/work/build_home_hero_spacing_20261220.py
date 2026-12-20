#!/usr/bin/env python3
"""Homepage hero spacing 2026-12-20 (experiments).

Hasnan: remove the Kontakt button from the homepage hero and add
spacing above the orange Rechner entdecken button, which sat stuck
against the Beliebt pill row. Header and footer Kontakt stay.

One scoped layer appended last (established pattern), min twin
generated from the same text. Idempotent. Bumps styles v72 -> v73.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKER = "Homepage hero spacing 2026-12-20"

LAYER = """
/* Homepage hero spacing 2026-12-20 - breathing room between the
   Beliebt pill row and the orange Rechner entdecken button.
   Adjacent selector scopes it to the homepage hero only. */
.hero .popular-row + .hero-actions { margin-top: 24px; }
"""

HERO_KONTAKT = '            <a class="btn-kontakt" href="https://massklar-rechner.de/kontakt.html">Kontakt</a>\n'


def minify(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>+])\s*", r"\1", css)
    css = css.replace(";}", "}")
    return css.strip()


def main() -> None:
    index = ROOT / "index.html"
    html = index.read_text(encoding="utf-8")
    if HERO_KONTAKT in html:
        assert html.count(HERO_KONTAKT) == 1, "hero Kontakt anchor not unique"
        index.write_text(html.replace(HERO_KONTAKT, ""), encoding="utf-8")
        print("hero Kontakt button removed")
    else:
        print("hero Kontakt button already gone")
    # Header + footer Kontakt must survive.
    assert 'class="header-cta"' in index.read_text(encoding="utf-8")

    css_path = ROOT / "styles.css"
    css = css_path.read_text(encoding="utf-8")
    if MARKER in css:
        css = css[: css.index("/* " + MARKER)]
    css_path.write_text(css.rstrip("\n") + "\n" + LAYER, encoding="utf-8")
    print("styles.css layer written")

    min_path = ROOT / "styles.min.css"
    min_css = min_path.read_text(encoding="utf-8")
    needle = ".hero .popular-row+.hero-actions"
    if needle in min_css:
        min_css = min_css[: min_css.index(needle)]
    min_path.write_text(min_css + minify(LAYER), encoding="utf-8")
    print("styles.min.css twin written")

    bumped = 0
    for page in ROOT.rglob("*.html"):
        if "admin" in page.parts:
            continue
        text = page.read_text(encoding="utf-8")
        if "styles.min.css?v=72" in text:
            page.write_text(
                text.replace("styles.min.css?v=72", "styles.min.css?v=73"),
                encoding="utf-8",
            )
            bumped += 1
    print(f"version bumped v72 -> v73 on {bumped} pages")


if __name__ == "__main__":
    main()
