#!/usr/bin/env python3
"""Hub pill buttons 2026-12-20 (experiments).

Hasnan: hub calculator buttons do not look professional, go sleek,
pills instead of cards. Scoped to the hub only via a new hub-page
body class, so distinction panels/cards elsewhere stay untouched.

Converted on the hub:
- mode selector (Echte Laenge / Laenge auf dem Plan / Massstab):
  pill track, sliding dark-green pill indicator, white active label
- calculate button, reset, result actions: pills
- example presets (Wanderkarte / Grundriss / Modellbau H0):
  card grid -> wrapping pill row, icon in a tinted circle
- scale chips + carousel arrows: refined pills, round arrows;
  also removes a stray ">" baked into 34 chip labels on the hub
- related tools (more-tools): card grid -> wrapping pill row

One scoped layer appended last (established pattern), min twin
generated from the same text. Idempotent. Bumps styles v70 -> v71.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKER = "Hub pill buttons 2026-12-20"

LAYER = """
/* Hub pill buttons 2026-12-20 - sleek pills instead of cards on
   the Massstabsrechner hub only (.hub-page). Modes, presets, scale
   chips and related tools share one pill system; distinction
   panels and cards on every other page stay as approved. */
/* Mode selector: pill track, sliding dark-green pill */
.hub-page .target-segmented {
  padding: 5px; border: 1px solid var(--panel-line);
  border-radius: 999px; background: #e9eee0;
  box-shadow: inset 0 1px 3px rgba(41,62,48,.10);
}
.hub-page .target-segmented button {
  min-height: 46px; padding: 9px 10px; border-radius: 999px;
  color: #4f5f56; font-size: 14px; font-weight: 650;
  letter-spacing: .1px; transition: color .22s ease;
}
.hub-page .target-segmented button:hover { color: var(--green-dark); }
.hub-page .target-segmented button[aria-pressed="true"] { color: #fffefa; }
.hub-page .target-segmented button:focus-visible {
  outline: 2px solid var(--orange-dark); outline-offset: 2px;
}
.hub-page .seg-indicator {
  top: 5px; bottom: 5px; left: 5px;
  width: calc((100% - 10px) / 3); border-radius: 999px;
  background: var(--green-dark);
  box-shadow: 0 4px 14px rgba(25,63,52,.35);
  transition: transform .28s cubic-bezier(.4,0,.2,1);
}
/* Calculate + reset + result actions: pills */
.hub-page .calculate-button {
  height: 56px; justify-content: center; gap: 10px;
  padding: 0 28px; border-radius: 999px;
  box-shadow: 0 10px 24px rgba(217,130,74,.38);
}
.hub-page .calculate-button:hover {
  transform: translateY(-1px);
  box-shadow: 0 14px 30px rgba(217,130,74,.42);
}
.hub-page .calculate-button:focus-visible {
  outline: 2px solid var(--green-dark); outline-offset: 3px;
}
.hub-page .reset-link {
  min-height: 44px; padding: 8px 18px; border: 1px solid var(--panel-line);
  border-radius: 999px; background: var(--surface); color: #4f5f56;
  font-size: 13.5px; font-weight: 600; cursor: pointer;
  transition: border-color .18s, color .18s, background .18s;
}
.hub-page .reset-link:hover {
  border-color: var(--green); color: var(--green-dark); background: var(--band);
}
.hub-page .result-actions { gap: 8px; }
.hub-page .result-actions button {
  min-height: 44px; padding: 8px 16px; border: 1px solid var(--panel-line);
  border-radius: 999px; background: var(--surface); color: var(--green-dark);
  font-size: 13.5px; font-weight: 600; cursor: pointer;
  transition: border-color .18s, background .18s, transform .15s;
}
.hub-page .result-actions button:hover {
  border-color: var(--green); background: var(--band);
  transform: translateY(-1px);
}
/* Example presets: wrapping pill row, not cards */
.hub-page .example-strip {
  display: flex; flex-wrap: wrap; gap: 12px;
  max-width: 1050px; margin: 0;
}
.hub-page .example-card {
  display: inline-flex; flex-wrap: nowrap; align-items: center; gap: 11px;
  min-height: 54px; max-width: 100%; padding: 9px 20px 9px 10px;
  border: 1px solid var(--panel-line); border-radius: 999px;
  background: var(--surface); box-shadow: 0 2px 10px rgba(41,62,48,.07);
  text-align: left; cursor: pointer;
  transition: transform .18s, box-shadow .18s, border-color .18s;
}
.hub-page .example-card:hover {
  transform: translateY(-2px); border-color: var(--green);
  box-shadow: 0 10px 24px rgba(41,62,48,.14);
}
.hub-page .example-card:active { transform: scale(.98); }
.hub-page .example-card:focus-visible {
  outline: 2px solid var(--orange-dark); outline-offset: 3px;
}
.hub-page .example-symbol {
  width: 36px; height: 36px; flex-shrink: 0; display: grid;
  place-items: center; border-radius: 50%;
  background: #edf2e4; color: var(--green);
}
.hub-page .example-text {
  display: flex; flex-direction: row; align-items: baseline;
  flex-wrap: wrap; gap: 2px 9px; min-width: 0;
}
.hub-page .example-title { font-size: 15px; font-weight: 650; }
.hub-page .example-sub { font-size: 13px; white-space: nowrap; }
.hub-page .example-arrow { margin-left: 2px; color: #8a938c; }
.hub-page .example-card:hover .example-arrow { color: var(--green); }
/* Scale chips + carousel: refined pills, round arrows */
.hub-page .scale-chip {
  padding: 9px 17px; border-radius: 999px; font-size: 13.5px;
  box-shadow: 0 1px 4px rgba(41,62,48,.06);
  transition: background .18s, border-color .18s, color .18s, transform .15s;
}
.hub-page .scale-chip:hover {
  background: var(--band); transform: translateY(-1px);
}
.hub-page .scale-carousel-btn {
  width: 44px; height: 44px; flex-shrink: 0; display: grid;
  place-items: center; border-radius: 50%;
  transition: border-color .18s, background .18s;
}
.hub-page .scale-carousel-btn:hover {
  border-color: var(--green); background: var(--band);
}
/* Related tools: wrapping pill row, not cards */
.hub-page .more-tools .tool-grid {
  display: flex; flex-wrap: wrap; gap: 12px;
  max-width: 1050px; margin: 0;
}
.hub-page .more-tools a.tool-card {
  display: inline-flex; flex-wrap: nowrap; align-items: center; gap: 11px;
  min-height: 54px; max-width: 100%; padding: 9px 20px 9px 10px;
  border: 1px solid var(--panel-line); border-radius: 999px;
  background: var(--surface); box-shadow: 0 2px 10px rgba(41,62,48,.07);
  transition: transform .18s, box-shadow .18s, border-color .18s;
}
.hub-page .more-tools a.tool-card:hover {
  transform: translateY(-2px); border-color: var(--green);
  box-shadow: 0 10px 24px rgba(41,62,48,.14);
}
.hub-page .more-tools a.tool-card:active { transform: scale(.98); }
.hub-page .more-tools a.tool-card:focus-visible {
  outline: 2px solid var(--orange-dark); outline-offset: 3px;
}
.hub-page .more-tools .tool-icon {
  width: 36px; height: 36px; flex-shrink: 0; display: grid;
  place-items: center; border-radius: 50%;
  background: #edf2e4; color: var(--green);
}
.hub-page .more-tools .tool-text { flex-direction: row; align-items: baseline; }
.hub-page .more-tools .tool-title { font-size: 15px; font-weight: 650; }
.hub-page .more-tools .tool-desc:empty { display: none; }
.hub-page .more-tools .tool-arrow { margin-left: 2px; color: #8a938c; }
.hub-page .more-tools a.tool-card:hover .tool-arrow { color: var(--green); }
@media (max-width: 680px) {
  .hub-page .target-segmented button {
    min-height: 48px; padding: 8px 4px; font-size: 12.5px;
    line-height: 1.3; white-space: normal;
  }
  .hub-page .example-card, .hub-page .more-tools a.tool-card {
    min-height: 52px; padding: 8px 16px 8px 9px;
  }
  .hub-page .example-sub { white-space: normal; }
}
@media (prefers-reduced-motion: reduce) {
  .hub-page .seg-indicator, .hub-page .example-card,
  .hub-page .more-tools a.tool-card, .hub-page .scale-chip,
  .hub-page .calculate-button { transition: none; }
  .hub-page .example-card:hover, .hub-page .more-tools a.tool-card:hover,
  .hub-page .scale-chip:hover, .hub-page .calculate-button:hover {
    transform: none;
  }
}
"""


def minify(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    css = css.replace(";}", "}")
    return css.strip()


def main() -> None:
    hub = ROOT / "massstabsrechner" / "index.html"
    html = hub.read_text(encoding="utf-8")
    if 'class="tool-page hub-page"' not in html:
        assert '<body class="tool-page">' in html
        html = html.replace(
            '<body class="tool-page">', '<body class="tool-page hub-page">', 1
        )
    stray = html.count('">>Maßstab')
    html = html.replace('">>Maßstab', '">Maßstab')
    hub.write_text(html, encoding="utf-8")
    print(f"hub body class ok, stray chip labels fixed: {stray}")

    # Layer sits last in both files; replace it wholesale so edits
    # to LAYER above always land. Idempotent.
    css_path = ROOT / "styles.css"
    css = css_path.read_text(encoding="utf-8")
    if MARKER in css:
        css = css[: css.index("/* " + MARKER)]
    css_path.write_text(css.rstrip("\n") + "\n" + LAYER, encoding="utf-8")
    print("styles.css layer written")

    min_path = ROOT / "styles.min.css"
    min_css = min_path.read_text(encoding="utf-8")
    if ".hub-page .target-segmented" in min_css:
        min_css = min_css[: min_css.index(".hub-page .target-segmented")]
    min_path.write_text(min_css + minify(LAYER), encoding="utf-8")
    print("styles.min.css twin written")

    bumped = 0
    for page in ROOT.rglob("*.html"):
        if "admin" in page.parts:
            continue
        text = page.read_text(encoding="utf-8")
        if "styles.min.css?v=70" in text:
            page.write_text(
                text.replace("styles.min.css?v=70", "styles.min.css?v=71"),
                encoding="utf-8",
            )
            bumped += 1
    print(f"version bumped v70 -> v71 on {bumped} pages")


if __name__ == "__main__":
    main()
