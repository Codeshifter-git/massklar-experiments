#!/usr/bin/env python3
"""Hub hero photo for /massstabsrechner/ (2026-12-18).

Storyboarded documentary photo: hands, brass ruler, topographic map,
compass. Placed beside the hero copy on desktop and as a short strip
under it on phone, so the calculator stays above the fold on both.
No card frame (no-cards rule): plain figure, caption under the image.
Author identity stays Hastle; caption in Hastle voice, simple German.
Cache v48 -> v49. Idempotent.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = pathlib.Path(
    "/home/hatch/workspace/imagine_media/"
    "media-generation-documentary-editorial-photo-35-0-"
    "8e12c9ba-36aa-40e7-9146-f4191a3f3b39.webp"
)
MARKER = "Hub hero photo 2026-12-18"

FIGURE = (
    '<figure class="hub-hero-figure">'
    '<img src="../assets/hub-hero-massstabsrechner.webp" '
    'srcset="../assets/hub-hero-massstabsrechner-800.webp 800w, '
    '../assets/hub-hero-massstabsrechner.webp 1200w" '
    'sizes="(max-width: 900px) calc(100vw - 40px), 560px" '
    'width="1200" height="675" '
    'alt="Hände messen mit einem Messing-Lineal eine Strecke auf einer '
    'Wanderkarte, daneben liegt ein Kompass auf dem Holztisch" '
    'loading="eager" fetchpriority="high">'
    "<figcaption>Vier Zentimeter auf der Karte. Bei 1:25.000 ist das "
    "ein Kilometer in echt. Genau dafür ist der Rechner da.</figcaption>"
    "</figure>"
)

BLOCK = """
/* Hub hero photo 2026-12-18 - photo beside hero copy, calculator
   stays above the fold. No card frame, caption under image. */
.tool-page .hub-hero { grid-template-columns: minmax(0, 1.05fr) minmax(320px, 0.95fr); gap: var(--space-7); align-items: center; padding: var(--space-6) max(32px, calc((100% - 1180px) / 2)) var(--space-5); }
.hub-hero-figure { margin: 0; }
.hub-hero-figure img { display: block; width: 100%; height: 248px; object-fit: cover; object-position: center; border-radius: 8px; }
.hub-hero-figure figcaption { margin-top: var(--space-2); color: var(--muted); font-size: 14px; line-height: 1.5; }
@media (max-width: 900px) {
  .tool-page .hub-hero { grid-template-columns: 1fr; gap: var(--space-5); padding: var(--space-5) 20px var(--space-4); }
  .hub-hero-figure img { height: 200px; }
}
@media (max-width: 680px) {
  .hub-hero-figure { margin-top: var(--space-4); }
  .hub-hero-figure img { height: 144px; }
  .hub-hero-figure figcaption { font-size: 13px; }
}
"""


def minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()


def build_images():
    out1200 = ROOT / "assets/hub-hero-massstabsrechner.webp"
    out800 = ROOT / "assets/hub-hero-massstabsrechner-800.webp"
    if out1200.exists() and out800.exists():
        print("images: already present")
        return
    if not SOURCE.exists():
        raise SystemExit(f"source image missing: {SOURCE}")
    from PIL import Image

    im = Image.open(SOURCE).convert("RGB")
    for out, size in ((out1200, (1200, 675)), (out800, (800, 450))):
        im.resize(size, Image.LANCZOS).save(out, "WEBP", quality=82, method=6)
        print(f"images: wrote {out.name} {size[0]}x{size[1]} {out.stat().st_size} bytes")


def patch_hub():
    path = ROOT / "massstabsrechner/index.html"
    s = path.read_text()
    orig = s
    s = s.replace('<section class="hero">', '<section class="hero hub-hero">', 1)
    if "hub-hero-figure" not in s:
        anchor = "        </div>\n      </section>\n\n      <section class=\"calculator-section\""
        assert s.count(anchor) == 1, "hero anchor not found exactly once"
        s = s.replace(
            anchor,
            "        </div>\n        " + FIGURE + "\n      </section>\n\n"
            "      <section class=\"calculator-section\"",
            1,
        )
    s = s.replace(
        "https://massklar-rechner.de/assets/og-image.png",
        "https://massklar-rechner.de/assets/hub-hero-massstabsrechner.webp",
    )
    if s != orig:
        path.write_text(s)
        print("hub html: patched")
    else:
        print("hub html: already patched")


def patch_css():
    css_path = ROOT / "styles.css"
    css = css_path.read_text()
    if MARKER in css:
        print("styles.css: block already present")
    else:
        css_path.write_text(css.rstrip() + "\n" + BLOCK)
        print("styles.css: block appended")
    min_path = ROOT / "styles.min.css"
    mincss = min_path.read_text()
    if ".hub-hero-figure{margin:0}" in mincss:
        print("styles.min.css: block already present")
    else:
        min_path.write_text(mincss.rstrip() + minify(BLOCK))
        print("styles.min.css: block appended")


def bump_cache():
    bumped = 0
    for html in ROOT.rglob("*.html"):
        s = html.read_text()
        if "styles.min.css?v=48" in s:
            html.write_text(s.replace("styles.min.css?v=48", "styles.min.css?v=49"))
            bumped += 1
    print(f"cache bump v48 -> v49: {bumped} files")


if __name__ == "__main__":
    build_images()
    patch_hub()
    patch_css()
    bump_cache()
