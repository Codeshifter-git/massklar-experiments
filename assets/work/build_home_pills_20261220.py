#!/usr/bin/env python3
"""Homepage Alle Rechner pills 2026-12-20 (experiments).

Hasnan approved the hub pill direction for the homepage too: the
Alle Rechner cards were too tall/blocky. Scoped to #rechner only,
so the Ratgeber card grid and distinction panels elsewhere stay
as approved. Pill rows: icon in a tinted circle, name, small
one-line description (full text stays in the DOM), arrow.

One scoped layer appended last (established pattern), min twin
generated from the same text. Idempotent. Bumps styles v71 -> v72.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKER = "Homepage Alle Rechner pills 2026-12-20"

LAYER = """
/* Homepage Alle Rechner pills 2026-12-20 - sleek pill rows instead
   of tall cards in #rechner only, same pill system as the hub.
   Ratgeber cards and distinction panels elsewhere stay untouched. */
#rechner .tool-grid {
  grid-template-columns: 1fr 1fr; gap: 12px;
  max-width: 1050px; margin: auto;
}
#rechner a.tool-card {
  display: flex; align-items: center; gap: 13px;
  min-height: 64px; min-width: 0; padding: 10px 22px 10px 12px;
  border: 1px solid var(--panel-line); border-radius: 999px;
  background: var(--surface); box-shadow: 0 2px 10px rgba(41,62,48,.07);
  transition: transform .18s, box-shadow .18s, border-color .18s;
}
#rechner a.tool-card:hover {
  transform: translateY(-2px); border-color: var(--green);
  box-shadow: 0 10px 24px rgba(41,62,48,.14);
}
#rechner a.tool-card:active { transform: scale(.98); }
#rechner a.tool-card:focus-visible {
  outline: 2px solid var(--orange-dark); outline-offset: 3px;
}
#rechner .tool-icon {
  width: 40px; height: 40px; flex-shrink: 0; display: grid;
  place-items: center; border-radius: 50%;
  background: #edf2e4; color: var(--green);
}
#rechner .tool-text { flex: 1; min-width: 0; gap: 1px; }
#rechner .tool-title {
  font-size: 15.5px; font-weight: 650; line-height: 1.25;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
#rechner a.tool-card:hover .tool-title { color: var(--green-dark); }
#rechner .tool-desc {
  font-size: 12.5px; line-height: 1.35; color: #5a6a62;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
#rechner .tool-arrow {
  margin-left: 2px; flex-shrink: 0; color: #8a938c;
  transition: transform .18s, color .18s;
}
#rechner a.tool-card:hover .tool-arrow {
  color: var(--green); transform: translate(2px, -2px);
}
@media (max-width: 680px) {
  #rechner .tool-grid { grid-template-columns: 1fr; }
  #rechner a.tool-card { min-height: 60px; padding: 9px 18px 9px 10px; }
  #rechner .tool-icon { width: 38px; height: 38px; }
}
@media (prefers-reduced-motion: reduce) {
  #rechner a.tool-card, #rechner .tool-arrow { transition: none; }
  #rechner a.tool-card:hover, #rechner a.tool-card:active,
  #rechner a.tool-card:hover .tool-arrow { transform: none; }
}
"""


def minify(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    css = css.replace(";}", "}")
    return css.strip()


def main() -> None:
    css_path = ROOT / "styles.css"
    css = css_path.read_text(encoding="utf-8")
    if MARKER in css:
        css = css[: css.index("/* " + MARKER)]
    css_path.write_text(css.rstrip("\n") + "\n" + LAYER, encoding="utf-8")
    print("styles.css layer written")

    min_path = ROOT / "styles.min.css"
    min_css = min_path.read_text(encoding="utf-8")
    if "#rechner .tool-grid" in min_css:
        min_css = min_css[: min_css.index("#rechner .tool-grid")]
    min_path.write_text(min_css + minify(LAYER), encoding="utf-8")
    print("styles.min.css twin written")

    bumped = 0
    for page in ROOT.rglob("*.html"):
        if "admin" in page.parts:
            continue
        text = page.read_text(encoding="utf-8")
        if "styles.min.css?v=71" in text:
            page.write_text(
                text.replace("styles.min.css?v=71", "styles.min.css?v=72"),
                encoding="utf-8",
            )
            bumped += 1
    print(f"version bumped v71 -> v72 on {bumped} pages")


if __name__ == "__main__":
    main()
