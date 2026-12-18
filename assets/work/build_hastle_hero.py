#!/usr/bin/env python3
"""Hastle footer ownership only. Experiments. Idempotent.

No hero badge/pill (removed 2026-12-18, author identity is Hastle in
author line/card instead). Strips any pill, keeps footer ownership mark.
"""
import pathlib, re

R = pathlib.Path(__file__).resolve().parents[2]
PILL = ('<span class="hastle-pill" aria-label="Ein Produkt von Hastle">'
        '<span class="hastle-mark" aria-hidden="true">H</span>Hastle</span>')
MARKER = "/* Hastle footer ownership */"
CSS = MARKER + """
.guide-page .hero-copy{position:relative}
.guide-page .footer-hastle{display:inline-flex;align-items:center;gap:var(--space-2);font-weight:700;color:var(--green)}
@media (max-width:680px){
.eyebrow }
"""


def minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()


changed = []
for p in sorted(R.rglob("*.html")):
    h = p.read_text(); orig = h
    h = h.replace(PILL, "")
    if "footer-hastle" not in h and "footer-bottom" in h:
        h = re.sub(r'(<div class="footer-bottom">\s*<span>.*?</span>)',
                   r'\1<span class="footer-hastle">Ein Hastle-Produkt</span>',
                   h, count=1, flags=re.S)
    if h != orig:
        p.write_text(h); changed.append(str(p.relative_to(R)))

css_p = R / "styles.css"; css = css_p.read_text()
if MARKER not in css:
    css_p.write_text(css.rstrip() + "\n" + CSS); changed.append("styles.css")
min_p = R / "styles.min.css"; mincss = min_p.read_text()
if ".footer-hastle{" not in mincss:
    min_p.write_text(mincss.rstrip() + minify(CSS)); changed.append("styles.min.css")

bumped = 0
if changed:
    for html in R.rglob("*.html"):
        s = html.read_text()
        if "styles.min.css?v=45" in s:
            html.write_text(s.replace("styles.min.css?v=45", "styles.min.css?v=46"))
            bumped += 1
print("changed:", len(changed), changed[:8], "cache bumped:", bumped)
