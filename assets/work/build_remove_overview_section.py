#!/usr/bin/env python3
"""Remove the under-hero Überblick section sitewide (2026-12-18).

User: no overview under the hero. The fixed bottom-right Übersicht
pill (page overview panel) stays on every page.

Removes, where present:
- <section class="overview-section" id="ueberblick"> ... </section>
  (69 pages: tools, scale pages, guides; incl. its shine script)
- <a class="overview-btn overview-btn-hero" href="#ueberblick"> in
  the guide hero (18 guides)
- dead CSS for .overview-section/.overview-card/.overview-btn*/
  .overview-chevron and the overview shine/glow keyframes, in
  styles.css and styles.min.css (pill/panel classes untouched)

Spacing: the section that followed keeps its own fluid section
padding, so hero -> next section rhythm matches pages that never
had the overview (hub, home, workshop guide). Cache v58 -> v59.
Idempotent: second run changes 0 files.
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]

SECTION = re.compile(
    r'[ \t]*<section class="overview-section"[^>]*>.*?</section>\n',
    re.DOTALL)
HERO_BTN = re.compile(
    r'[ \t]*<a class="overview-btn overview-btn-hero"[^>]*>.*?</a>\n',
    re.DOTALL)

# Dead class names (exact tokens; pill/panel classes not included).
DEAD = ("overview-section", "overview-card", "overview-card-head",
        "overview-card-body", "overview-btn", "overview-btn-title",
        "overview-btn-sub", "overview-btn-hero", "overview-chevron")


def _dead(sel: str) -> bool:
    return any(re.search(r"\." + re.escape(d) + r"(?![\w-])", sel)
               for d in DEAD)


def clean_css(css: str) -> str:
    """Brace-matching rule filter; works for styles.css and the
    minified-base-plus-appended-blocks styles.min.css alike."""
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j == -1:
            out.append(css[i:])
            break
        # Selector/prelude is the text since the last rule; keep any
        # leading comments/whitespace with it.
        prelude = css[i:j]
        depth, k = 1, j + 1
        while k < n and depth:
            if css[k] == "{":
                depth += 1
            elif css[k] == "}":
                depth -= 1
            k += 1
        body = css[j + 1:k - 1]
        head = prelude.strip()
        # Split leading comment/whitespace from the actual selector.
        m = re.match(r"(\s*(?:/\*.*?\*/\s*)*)(.*)", prelude, re.DOTALL)
        lead, sel = m.group(1), m.group(2).strip()
        if re.match(r"@keyframes\s+overview-(?:shine|glow)\b", sel):
            pass  # drop shine/glow keyframes
        elif sel.startswith(("@media", "@supports")):
            inner = clean_css(body)
            if inner.strip():
                out.append(lead + sel + " {" + inner + "}")
        elif sel.startswith("@"):
            out.append(css[i:k])
        elif _dead(sel):
            keep = [p.strip() for p in sel.split(",") if not _dead(p)]
            if keep:
                out.append(lead + ", ".join(keep) + " {" + body + "}")
        else:
            out.append(css[i:k])
        i = k
    return "".join(out)


def main() -> None:
    changed = []
    sections = buttons = 0
    for path in sorted(BASE.rglob("*.html")):
        if ".git" in path.parts:
            continue
        s = path.read_text(encoding="utf-8")
        orig = s
        s, n = SECTION.subn("", s)
        sections += n
        s, n = HERO_BTN.subn("", s)
        buttons += n
        # Inline print CSS may still list the removed section.
        s = s.replace(".overview-section, ", "")
        s = re.sub(r"\n{3,}", "\n\n", s)
        s = s.replace("styles.min.css?v=58", "styles.min.css?v=59")
        if s != orig:
            path.write_text(s, encoding="utf-8")
            changed.append(str(path.relative_to(BASE)))
    for name in ("styles.css", "styles.min.css"):
        p = BASE / name
        s = p.read_text(encoding="utf-8")
        new = clean_css(s)
        if new != s:
            p.write_text(new, encoding="utf-8")
            changed.append(name)
    print(f"sections removed: {sections}, hero buttons removed: {buttons}")
    print(f"files changed: {len(changed)}")
    for c in changed:
        print(" ", c)


if __name__ == "__main__":
    main()
