#!/usr/bin/env python3
"""Guide title + hero above the fold. Experiments. Idempotent.

Order in hero-copy becomes: breadcrumb, eyebrow (CSS-hidden on guides),
H1, author/date line, hero figure, description, text link.
Decorative hero-visual is CSS-hidden on guide pages only.
No content removed; H1 count and image alt untouched.
"""
import pathlib, re

R = pathlib.Path(__file__).resolve().parents[2]
MARKER = "/* Guide above fold: title + hero first */"
CSS = MARKER + """
.guide-page .hero{min-height:0;display:block;padding:var(--space-3) max(4%,calc((100% - 800px)/2)) var(--space-5)}
.guide-page .hero-copy{padding-bottom:0}
.guide-page .hero-visual,.guide-page .hero .eyebrow{display:none}
.guide-page .guide-breadcrumb{font-size:13px;margin-bottom:var(--space-2)}
.guide-page .hero h1{font-size:clamp(34px,4vw,44px);line-height:1.12}
.guide-page .hero .sources-line{margin:var(--space-3) 0 0;max-width:800px}
.guide-page .guide-hero-figure{width:100%;margin:var(--space-3) 0 0}
.guide-page .guide-hero-figure img{width:100%;height:min(420px,56.25vw);max-height:420px;object-fit:cover}
.guide-page .guide-hero-figure figcaption{margin-top:var(--space-2)}
.guide-page .hero-description{max-width:800px;margin:var(--space-5) 0 var(--space-4)}
@media (max-width:900px){
.guide-page .guide-hero-figure img{height:min(360px,56.25vw);max-height:360px}
}
@media (max-width:680px){
.guide-page .hero{padding:var(--space-3) 4% var(--space-5)}
.guide-page .hero h1{font-size:clamp(30px,8.5vw,36px)}
.guide-page .guide-hero-figure{margin-top:var(--space-3)}
.guide-page .guide-hero-figure img{height:min(240px,51.75vw);max-height:240px}
.guide-page .hero-description{margin-top:var(--space-4)}
}
"""


def minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()


changed = []
for p in sorted((R / "ratgeber").glob("*/index.html")):
    h = p.read_text(); orig = h
    if "guide-hero-figure" not in h:
        continue
    h = h.replace("<body>", '<body class="guide-page">', 1)
    # Move figure after author/date, intro paragraphs after figure.
    # Some guides have 3 hero-description paragraphs; keep their order.
    # Idempotent: skip when no intro paragraph sits before sources-line.
    fig_m = re.search(r'\s*<figure class="guide-hero-figure">.*?</figure>', h, re.S)
    src_m = re.search(r'<p class="sources-line">.*?</p>', h, re.S)
    if fig_m and src_m:
        descs = [m for m in re.finditer(
            r'\s*<p class="hero-description">.*?</p>', h, re.S)
            if m.start() < src_m.start()]
        if descs:
            fig = fig_m.group(0).strip()
            texts = [m.group(0).strip() for m in descs]
            h = h.replace(fig_m.group(0), "\n", 1)
            for m in descs:
                h = h.replace(m.group(0), "\n", 1)
            src = re.search(r'<p class="sources-line">.*?</p>', h, re.S)
            insert = "\n          " + fig + "\n          " + "\n          ".join(texts)
            h = h[:src.end()] + insert + h[src.end():]
    if h != orig:
        p.write_text(h); changed.append(p.parent.name)

css_p = R / "styles.css"; css = css_p.read_text()
if MARKER not in css:
    css_p.write_text(css.rstrip() + "\n" + CSS); changed.append("styles.css")
min_p = R / "styles.min.css"; mincss = min_p.read_text()
if ".guide-page .hero{min-height:0" not in mincss:
    min_p.write_text(mincss.rstrip() + minify(CSS)); changed.append("styles.min.css")

bumped = 0
for html in R.rglob("*.html"):
    s = html.read_text()
    if "styles.min.css?v=43" in s:
        html.write_text(s.replace("styles.min.css?v=43", "styles.min.css?v=44"))
        bumped += 1
print("changed:", changed, "cache bumped:", bumped)
