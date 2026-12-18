#!/usr/bin/env python3
"""Author identity = Hastle only. Experiments. Idempotent.

Removes Hastle pill badge from hero sections, removes visible name
Muhammad Hasnan Ali from author lines/cards/schema/meta, replaces with
Hastle. Guide author line: Von Hastle + date. Card heading Hastle,
signature Hastle, avatar H. Schema Person name Hastle, alternateName
Hastle retained. Footer ownership mark stays.
"""
import pathlib, re

R = pathlib.Path(__file__).resolve().parents[2]
PILL = re.compile(r'<span class="hastle-pill"[^>]*><span class="hastle-mark"[^>]*>H</span>Hastle</span>')

changed = []
for p in sorted(R.rglob("*.html")):
    h = p.read_text(); orig = h
    h = PILL.sub("", h)
    h = h.replace("Von Muhammad Hasnan Ali, auch bekannt als Hastle · Veröffentlicht",
                  "Von Hastle · Veröffentlicht")
    h = h.replace("<h3>Muhammad Hasnan Ali, auch bekannt als Hastle, BSCS-Student</h3>",
                  "<h3>Hastle</h3>")
    h = h.replace('<div class="author-avatar" aria-hidden="true">MH</div>',
                  '<div class="author-avatar" aria-hidden="true">H</div>')
    h = h.replace('<span class="author-sign">- Hasnan</span>',
                  '<span class="author-sign">- Hastle</span>')
    h = h.replace('<meta name="author" content="Muhammad Hasnan Ali">',
                  '<meta name="author" content="Hastle">')
    h = h.replace('"name": "Muhammad Hasnan Ali", "alternateName": "Hastle", '
                  '"description": "Muhammad Hasnan Ali, auch bekannt als Hastle, BSCS-Student"',
                  '"name": "Hastle", "alternateName": "Hastle", '
                  '"description": "BSCS-Student"')
    h = h.replace("als BSCS-Student unter Hastle", "als BSCS-Student")
    if h != orig:
        p.write_text(h); changed.append(str(p.relative_to(R)))

# CSS: drop pill rules, keep footer ownership
css_p = R / "styles.css"; css = css_p.read_text(); orig = css
css = re.sub(r"\.hastle-pill\{[^}]*\}\n", "", css)
css = re.sub(r"\.hastle-mark\{[^}]*\}\n", "", css)
css = re.sub(r"\.guide-page \.hastle-pill\{[^}]*\}\n", "", css)
css = re.sub(r"\.eyebrow \.hastle-pill\{[^}]*\}\n", "", css)
css = css.replace("/* Hastle hero branding */", "/* Hastle footer ownership */")
if css != orig:
    css_p.write_text(css); changed.append("styles.css")

min_p = R / "styles.min.css"; m = min_p.read_text(); orig = m
m = re.sub(r"\.hastle-pill\{[^}]*\}", "", m)
m = re.sub(r"\.hastle-mark\{[^}]*\}", "", m)
m = re.sub(r"\.guide-page \.hastle-pill\{[^}]*\}", "", m)
m = re.sub(r"\.eyebrow \.hastle-pill\{[^}]*\}", "", m)
if m != orig:
    min_p.write_text(m); changed.append("styles.min.css")

bumped = 0
if changed:
    for html in R.rglob("*.html"):
        s = html.read_text()
        if "styles.min.css?v=45" in s:
            html.write_text(s.replace("styles.min.css?v=45", "styles.min.css?v=46"))
            bumped += 1
print("changed:", len(changed), "cache bumped:", bumped)
