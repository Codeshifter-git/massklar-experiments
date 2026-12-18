#!/usr/bin/env python3
"""Figure rows fix 2026-12-18: descriptive figures squeezed FAQ /
more-tools headings on brutto (and 11 sibling tool pages).

Cause: erklaer figures were inserted inside .section-heading /
.faq-heading (flex) or as a direct child of the two-column
.faq-section grid, so figure and heading shared a narrow column.

Fix:
- HTML: move any erklaer-figure out of a heading div (or from
  before it inside .faq-section) to directly after the heading,
  so order is heading (full width) -> figure (own row) -> list.
- CSS block appended to styles.css + styles.min.css: figures are
  block, max 800px, centered, own row, no float; section headings
  full width block; FAQ section stacks, faq-list is a grid below
  the heading.
Cache v59 -> v60. Idempotent: second run changes 0 files.
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]

CSS = """
/* Figure rows 2026-12-18 - descriptive figures own row, never in a
   narrow grid/flex column beside a section heading. */
.erklaer-figure, .content-img, .guide-figure {
  display: block; float: none; clear: both;
  width: min(800px, 100%); max-width: 800px;
  margin: clamp(28px, 4vw, 44px) auto;
}
main > .erklaer-figure { width: min(800px, 92%); }
.section-heading, .faq-heading {
  display: block; width: 100%; max-width: none;
}
.section-heading > p, .faq-heading > p { margin-top: 12px; }
.faq-section { display: block; }
.faq-list {
  display: grid; align-items: start;
  grid-template-columns: repeat(auto-fit, minmax(min(380px, 100%), 1fr));
  gap: 16px; width: 100%; max-width: none;
}
.faq-list .faq-item { max-width: none; margin: 0; }
.guide-page .faq-section > .section-heading,
.guide-page .faq-section > .faq-heading,
.guide-page .faq-section > .faq-list { max-width: none; }
"""

FIG = re.compile(r'[ \t]*<figure class="erklaer-figure">.*?</figure>\n?',
                 re.DOTALL)
HEADING = re.compile(r'<div class="(?:section-heading|faq-heading)">')


def div_end(s: str, start: int) -> int:
    """Index just past the </div> matching the div opening at start."""
    depth = 0
    for m in re.finditer(r'<div\b|</div>', s[start:]):
        depth += 1 if m.group() == '<div' else -1
        if depth == 0:
            return start + m.end()
    return -1


def move_figures(s: str) -> tuple[str, int]:
    moved = 0
    # 1) Figure inside a heading div -> after the heading div.
    while True:
        done = True
        for hm in HEADING.finditer(s):
            end = div_end(s, hm.start())
            if end == -1:
                continue
            inner = s[hm.start():end]
            fm = FIG.search(inner)
            if not fm:
                continue
            fig = fm.group().strip()
            s = s[:hm.start()] + inner.replace(fm.group(), "", 1) \
                + "\n        " + fig + "\n" + s[end:]
            moved += 1
            done = False
            break
        if done:
            break
    # 2) Figure directly before a faq-heading inside .faq-section
    #    -> after the heading, so heading leads the section.
    pat = re.compile(
        r'(<section class="faq-section"[^>]*>\s*)'
        r'(<figure class="erklaer-figure">.*?</figure>)\s*'
        r'(<div class="faq-heading">)', re.DOTALL)
    while True:
        m = pat.search(s)
        if not m:
            break
        end = div_end(s, m.start(3))
        if end == -1:
            break
        fig = m.group(2)
        s = s[:m.start()] + m.group(1) + s[m.start(3):end] \
            + "\n        " + fig + "\n" + s[end:]
        moved += 1
    return s, moved


def main() -> None:
    changed, total = [], 0
    for path in sorted(BASE.rglob("*.html")):
        if ".git" in path.parts:
            continue
        s = path.read_text(encoding="utf-8")
        orig = s
        s, n = move_figures(s)
        total += n
        s = re.sub(r"\n{3,}", "\n\n", s)
        s = s.replace("styles.min.css?v=59", "styles.min.css?v=60")
        if s != orig:
            path.write_text(s, encoding="utf-8")
            changed.append(str(path.relative_to(BASE)))
    for name in ("styles.css", "styles.min.css"):
        p = BASE / name
        c = p.read_text(encoding="utf-8")
        if "Figure rows 2026-12-18" not in c:
            p.write_text(c.rstrip() + "\n" + CSS, encoding="utf-8")
            changed.append(name)
    print(f"figures moved: {total}, files changed: {len(changed)}")
    for c in changed:
        print(" ", c)


if __name__ == "__main__":
    main()
