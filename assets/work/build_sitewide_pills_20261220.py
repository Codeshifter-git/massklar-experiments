#!/usr/bin/env python3
"""Sitewide sleek pills 2026-12-20 (experiments).

Hasnan, after hub + homepage pills: "apply pills sitewide" (guide
cards in the screenshot). One scoped layer appended last, same
established pattern as hub/home pills; min twin from same text.
Idempotent. Bumps styles v73 -> v74.

Converted sitewide:
- every a.tool-card (homepage Rechner + Ratgeber, Ratgeber index
  with category/reading-time meta, more-tools related tools on
  77 pages): sleek pill rows, icon circle, name, one-line desc
- category cards: panel stays (distinction), links become pills
- calculator mode selectors (.mode-grid/.mode-btn and
  .target-segmented on all 37 scale pages): pill track, dark
  active pill, same as hub
- example presets (.example-card all variants): pill rows
- buttons: calculate, copy, reset, result actions, header CTA,
  primary/kontakt, cookie, today, print, table toggle, preset/
  filter/popular/scale chips, more-tools link, scale-links list

Preserved on purpose: distinction panels/bands/stripes, prose,
tables, FAQ, formula/practice/author/why panels, hero layout.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKER = "Sitewide sleek pills 2026-12-20"

LAYER = """
/* Sitewide sleek pills 2026-12-20 - one pill system everywhere:
   tool/guide/related cards, categories, modes, presets, buttons.
   Distinction panels, bands, prose and tables stay as approved. */
:root { --pill-radius: 999px; }
/* Tool / guide / related cards: sleek pill rows (all contexts) */
.tool-grid {
  grid-template-columns: 1fr 1fr; gap: 12px;
  max-width: 1050px; margin: auto;
}
a.tool-card {
  display: flex; align-items: center; gap: 13px;
  min-height: 64px; min-width: 0; padding: 10px 22px 10px 12px;
  border: 1px solid var(--panel-line); border-radius: var(--pill-radius);
  background: var(--surface); box-shadow: 0 2px 10px rgba(41,62,48,.07);
  transition: transform .18s, box-shadow .18s, border-color .18s;
}
a.tool-card:hover {
  transform: translateY(-2px); border-color: var(--green);
  box-shadow: 0 10px 24px rgba(41,62,48,.14);
}
a.tool-card:active { transform: scale(.98); }
a.tool-card:focus-visible {
  outline: 2px solid var(--orange-dark); outline-offset: 3px;
}
a.tool-card .tool-icon {
  width: 40px; height: 40px; flex-shrink: 0; display: grid;
  place-items: center; border-radius: 50%;
  background: #edf2e4; color: var(--green);
}
a.tool-card .tool-text { flex: 1; min-width: 0; gap: 1px; }
a.tool-card .tool-title {
  font-size: 15.5px; font-weight: 650; line-height: 1.25;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
a.tool-card:hover .tool-title { color: var(--green-dark); }
a.tool-card .tool-desc {
  font-size: 12.5px; line-height: 1.35; color: #5a6a62;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
a.tool-card .tool-meta {
  margin-top: 2px; font-size: 10.5px; line-height: 1.3;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
a.tool-card .tool-arrow {
  margin-left: 2px; flex-shrink: 0; color: #8a938c;
  transition: transform .18s, color .18s;
}
a.tool-card:hover .tool-arrow {
  color: var(--green); transform: translate(2px, -2px);
}
/* Categories: panel stays, links are pills */
.cat-card { border-radius: 28px; }
.cat-card ul { display: flex; flex-wrap: wrap; gap: 8px; }
.cat-card li { padding: 0; border-bottom: 0; }
.cat-card li a {
  display: inline-flex; align-items: center; min-height: 44px;
  padding: 8px 16px; border: 1px solid var(--panel-line);
  border-radius: var(--pill-radius); background: var(--surface);
  font-size: 14px; font-weight: 650; color: var(--green-dark);
  text-decoration: none;
  transition: border-color .18s, background .18s, transform .15s;
}
.cat-card li a:hover {
  border-color: var(--green); background: var(--band);
  transform: translateY(-1px);
}
.cat-card li a:focus-visible {
  outline: 2px solid var(--orange-dark); outline-offset: 2px;
}
/* Calculator modes: pill track, dark active pill (all tools) */
.mode-grid, .target-segmented {
  padding: 5px; border: 1px solid var(--panel-line);
  border-radius: var(--pill-radius); background: #e9eee0;
  box-shadow: inset 0 1px 3px rgba(41,62,48,.10);
}
.mode-btn, .target-segmented button {
  min-height: 46px; padding: 9px 10px; border-radius: var(--pill-radius);
  color: #4f5f56; font-size: 14px; font-weight: 650;
  letter-spacing: .1px; transition: color .22s ease, background .22s ease;
}
.mode-btn:hover, .target-segmented button:hover { color: var(--green-dark); }
.mode-btn[aria-pressed="true"] {
  background: var(--green-dark); color: #fffefa;
  box-shadow: 0 4px 14px rgba(25,63,52,.35);
}
.mode-btn[aria-pressed="true"]:hover {
  background: var(--green-dark); color: #fffefa;
}
.target-segmented button[aria-pressed="true"] { color: #fffefa; }
.mode-btn:focus-visible, .target-segmented button:focus-visible {
  outline: 2px solid var(--orange-dark); outline-offset: 2px;
}
.seg-indicator {
  top: 5px; bottom: 5px; left: 5px;
  width: calc((100% - 10px) / 3); border-radius: var(--pill-radius);
  background: var(--green-dark);
  box-shadow: 0 4px 14px rgba(25,63,52,.35);
  transition: transform .28s cubic-bezier(.4,0,.2,1);
}
/* Example presets: pill rows, all markup variants */
.example-strip, .example-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 12px;
  max-width: 1050px; margin: auto;
}
.example-card {
  display: flex; flex-wrap: nowrap; align-items: center; gap: 12px;
  min-height: 64px; min-width: 0; padding: 10px 20px 10px 12px;
  border: 1px solid var(--panel-line); border-radius: var(--pill-radius);
  background: var(--surface); box-shadow: 0 2px 10px rgba(41,62,48,.07);
  text-align: left; cursor: pointer;
  transition: transform .18s, box-shadow .18s, border-color .18s;
}
.example-card:hover {
  transform: translateY(-2px); border-color: var(--green);
  box-shadow: 0 10px 24px rgba(41,62,48,.14);
}
.example-card:active { transform: scale(.98); }
.example-card:focus-visible {
  outline: 2px solid var(--orange-dark); outline-offset: 3px;
}
.example-symbol, .example-icon {
  width: 40px; height: 40px; flex-shrink: 0; display: grid;
  place-items: center; border-radius: 50%;
  background: #edf2e4; color: var(--green); font-size: 17px;
}
.example-text, .example-body { flex: 1; min-width: 0; }
.example-title, .example-card h3 {
  font-size: 15px; font-weight: 650; line-height: 1.25; margin: 0;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.example-sub, .example-body p, .example-card > p {
  font-size: 12.5px; line-height: 1.35; color: #5a6a62; margin: 0;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.example-card .example-result {
  flex-shrink: 0; margin-left: auto; padding: 5px 12px;
  border-radius: var(--pill-radius); background: var(--band);
  color: var(--green-dark); font-size: 13px; font-weight: 700;
  white-space: nowrap;
}
.example-arrow { margin-left: 2px; flex-shrink: 0; color: #8a938c; }
.example-card:hover .example-arrow { color: var(--green); }
/* Buttons: pills everywhere */
.header-cta, .button-primary, .btn-kontakt, .cookie-btn {
  min-height: 44px; padding: 10px 20px;
  border-radius: var(--pill-radius);
}
.calculate-button {
  height: 56px; justify-content: center; gap: 10px;
  padding: 0 28px; border-radius: var(--pill-radius);
  box-shadow: 0 10px 24px rgba(217,130,74,.38);
}
.calculate-button:hover {
  transform: translateY(-1px);
  box-shadow: 0 14px 30px rgba(217,130,74,.42);
}
.calculate-button:focus-visible {
  outline: 2px solid var(--green-dark); outline-offset: 3px;
}
.result-panel .copy-button, .copy-button {
  min-height: 48px; padding: 10px 20px;
  border-radius: var(--pill-radius);
}
.reset-link {
  min-height: 44px; padding: 8px 18px; border: 1px solid var(--panel-line);
  border-radius: var(--pill-radius); background: var(--surface);
  color: #4f5f56; font-size: 13.5px; font-weight: 600; cursor: pointer;
  transition: border-color .18s, color .18s, background .18s;
}
.reset-link:hover {
  border-color: var(--green); color: var(--green-dark);
  background: var(--band); text-decoration: none;
}
.result-actions { gap: 8px; }
.result-actions button {
  min-height: 44px; padding: 8px 16px; border: 1px solid var(--panel-line);
  border-radius: var(--pill-radius); background: var(--surface);
  color: var(--green-dark); font-size: 13.5px; font-weight: 600;
  cursor: pointer;
  transition: border-color .18s, background .18s, transform .15s;
}
.result-actions button:hover {
  border-color: var(--green); background: var(--band);
  transform: translateY(-1px);
}
.today-btn, .print-btn, .table-toggle, .preset-button, #add-room {
  min-height: 44px; padding: 8px 18px;
  border-radius: var(--pill-radius);
}
.time-clear { border-radius: 50%; }
body .preset-chip, body .filter-chip, body .popular-chip, body .scale-chip {
  min-height: 44px; padding: 9px 17px;
  border-radius: var(--pill-radius); font-size: 13.5px;
  box-shadow: 0 1px 4px rgba(41,62,48,.06);
  transition: background .18s, border-color .18s, color .18s, transform .15s;
}
.preset-chip:hover, .filter-chip:hover, .popular-chip:hover,
.scale-chip:hover { transform: translateY(-1px); }
.scale-carousel-btn {
  width: 44px; height: 44px; flex-shrink: 0; display: grid;
  place-items: center; border-radius: 50%;
  transition: border-color .18s, background .18s;
}
.scale-carousel-btn:hover { border-color: var(--green); background: var(--band); }
.more-tools-link a {
  display: inline-flex; align-items: center; min-height: 44px;
  padding: 8px 18px; border: 1px solid var(--panel-line);
  border-radius: var(--pill-radius); background: var(--surface);
  text-decoration: none;
  transition: border-color .18s, background .18s, transform .15s;
}
.more-tools-link a:hover {
  border-color: var(--green); background: var(--band);
  transform: translateY(-1px); text-decoration: none;
}
.scale-links { line-height: 1.5; }
.scale-links a, .scale-links [aria-current="page"] {
  display: inline-flex; align-items: center; min-height: 40px;
  margin: 0 4px 8px 0; padding: 6px 14px;
  border: 1px solid var(--panel-line); border-radius: var(--pill-radius);
  background: var(--surface); font-size: 13.5px; font-weight: 650;
  text-decoration: none;
  white-space: nowrap;
  transition: border-color .18s, background .18s, transform .15s;
}
.scale-links a:hover {
  border-color: var(--green); background: var(--band);
  transform: translateY(-1px); text-decoration: none;
}
.scale-links [aria-current="page"] {
  background: var(--green-dark); border-color: var(--green-dark);
  color: #fffefa;
}
/* Featured guide minis + search hits: elongated pills */
.hub-mini {
  padding: 16px 30px; border: 1px solid var(--panel-line);
  border-radius: var(--pill-radius);
  box-shadow: 0 2px 10px rgba(41,62,48,.07);
}
.discovery-hit { padding: 11px 20px; border-radius: var(--pill-radius); }
@media (max-width: 680px) {
  .tool-grid, .example-strip, .example-grid { grid-template-columns: 1fr; }
  a.tool-card, .example-card { min-height: 60px; padding: 9px 18px 9px 10px; }
  a.tool-card .tool-icon, .example-symbol, .example-icon {
    width: 38px; height: 38px;
  }
  .mode-btn, .target-segmented button {
    min-height: 48px; padding: 8px 4px; font-size: 12.5px;
    line-height: 1.3; white-space: normal;
  }
  .example-card .example-result { padding: 4px 10px; font-size: 12px; }
}
@media (prefers-reduced-motion: reduce) {
  a.tool-card, .example-card, .seg-indicator, .scale-chip,
  .preset-chip, .filter-chip, .popular-chip, .calculate-button,
  .cat-card li a, .more-tools-link a, .scale-links a { transition: none; }
  a.tool-card:hover, a.tool-card:active, .example-card:hover,
  .example-card:active, .scale-chip:hover, .preset-chip:hover,
  .filter-chip:hover, .popular-chip:hover, .calculate-button:hover,
  .cat-card li a:hover, .more-tools-link a:hover,
  .scale-links a:hover { transform: none; }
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
    if ":root{--pill-radius" in min_css:
        min_css = min_css[: min_css.index(":root{--pill-radius")]
    min_path.write_text(min_css + minify(LAYER), encoding="utf-8")
    print("styles.min.css twin written")

    bumped = 0
    for page in ROOT.rglob("*.html"):
        if "admin" in page.parts:
            continue
        text = page.read_text(encoding="utf-8")
        if "styles.min.css?v=73" in text:
            page.write_text(
                text.replace("styles.min.css?v=73", "styles.min.css?v=74"),
                encoding="utf-8",
            )
            bumped += 1
    print(f"version bumped v73 -> v74 on {bumped} pages")


if __name__ == "__main__":
    main()
