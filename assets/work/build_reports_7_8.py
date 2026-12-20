#!/usr/bin/env python3
"""Admin reports #7/#8 (2026-12-20): selector invisible when selected
(white text on light surface), unstyled caption/note on plain table
wraps, practice cards touching with clipped heading and oversized
Loesung row. CSS only, no text change."""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
MARK = "Admin reports 7+8 2026-12-20"
BLOCK = """
/* Admin reports 7+8 2026-12-20 - selected selector was white text on a
   light surface (invisible), plain table wraps had no caption/note
   styling, practice cards touched with a clipped heading. */
.mode-btn[aria-pressed="true"] { color: var(--green-dark); font-weight: 700; }
.mode-btn[aria-pressed="true"]:hover { background: var(--surface); color: var(--green-dark); }
.table-wrap:not(.table-wrap--reader) .scale-table caption {
  caption-side: top; padding: 16px 18px 10px; text-align: left;
  color: var(--green-dark); font: 700 15px var(--sans); line-height: 1.45;
}
.table-wrap:not(.table-wrap--reader) .table-note {
  margin: 0; padding: 14px 18px 18px; max-width: 72ch;
  color: #4f5f56; font-size: 15px; line-height: 1.65;
}
.table-wrap--reader .scale-table caption {
  font: 700 15px var(--sans); text-transform: none; letter-spacing: 0;
  color: var(--green-dark); padding: 18px 0 10px;
}
.practice-grid { display: grid; gap: 16px; }
article.practice-task { padding: 22px 28px; }
.practice-task > h3 { margin: 0 0 10px; line-height: 1.4; }
.practice-task > p { margin: 0 0 6px; }
.practice-task .answer-details { margin: 10px 0 0; border-top: 1px solid #e6ead9; }
.practice-task .answer-details summary {
  display: flex; align-items: center; gap: 12px; min-height: 44px;
  padding: 12px 2px 4px; font-size: 16px; line-height: 1.4;
}
.practice-task .answer-details .practice-answer { margin: 6px 0 4px; }
@media (max-width: 680px) {
  article.practice-task { padding: 18px 20px; }
  .table-wrap:not(.table-wrap--reader) .scale-table caption { padding: 14px 12px 8px; }
  .table-wrap:not(.table-wrap--reader) .table-note { padding: 12px 12px 16px; font-size: 14.5px; }
}
"""

def minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    return css.strip()

css_p = ROOT / "styles.css"
css = css_p.read_text(encoding="utf-8")
if MARK in css:
    print("styles.css: block already present")
else:
    css_p.write_text(css.rstrip() + "\n" + BLOCK, encoding="utf-8")
    print("styles.css: block appended")

min_p = ROOT / "styles.min.css"
mincss = min_p.read_text(encoding="utf-8")
if ".practice-grid{display:grid" in mincss:
    print("styles.min.css: block already present")
else:
    min_p.write_text(mincss.rstrip() + minify(BLOCK), encoding="utf-8")
    print("styles.min.css: block appended")

bumped = 0
for html in ROOT.rglob("*.html"):
    if "admin" in html.parts:
        continue
    s = html.read_text(encoding="utf-8")
    if "styles.min.css?v=64" in s:
        html.write_text(s.replace("styles.min.css?v=64", "styles.min.css?v=65"), encoding="utf-8")
        bumped += 1
print(f"cache bump v64->v65 on {bumped} pages")
