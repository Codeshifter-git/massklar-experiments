#!/usr/bin/env python3
"""Floating language button above the Uebersicht pill 2026-12-20.

A sleek En | De segmented pill fixed bottom-right, right above the
Uebersicht pill on all 79 public pages. It reuses the .lang-toggle
class and data-lang buttons, so assets/lang.js syncs active state,
aria-pressed, click handling, localStorage and the translation
walker exclusion automatically - no new JS, no new German copy.
Back-to-top moves up one slot so the stack never overlaps, and the
overview panel opens above the language pill on desktop.
Ease-in-out entrance/hover/active transitions; reduced motion off.
Idempotent: re-running replaces its own CSS layer and HTML block.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKER = "Floating language button 2026-12-20"

LAYER = """
/* Floating language button 2026-12-20 - En | De pill fixed
   bottom-right, right above the Uebersicht pill (16 + 52 + 12 gap
   = bottom 80 desktop, 12 + 50 + 10 = bottom 72 phone). Reuses
   .lang-toggle so lang.js syncs it with the header toggle.
   Back-to-top shifts up one slot, overview panel opens above it.
   Same outer size as the Uebersicht pill: 154x52 desktop,
   146x50 phone, so the stack reads as one matched pair. */
.overview-pill {
  width: 154px; height: 52px; justify-content: center;
}
.lang-fab {
  position: fixed; right: 16px; bottom: 80px; z-index: 55;
  display: inline-flex; align-items: center; justify-content: center;
  gap: 2px; box-sizing: border-box;
  margin: 0; padding: 4px; width: 154px; height: 52px; min-height: 52px;
  background: var(--surface); border: 1px solid var(--panel-line);
  border-radius: 999px; box-shadow: 0 12px 28px #293e3038;
  font-size: 15px; white-space: nowrap;
  animation: lang-fab-in .32s ease-in-out;
  transition: transform .25s ease-in-out, box-shadow .25s ease-in-out;
}
.lang-fab:hover {
  transform: translateY(-2px);
  box-shadow: 0 16px 32px #293e3040;
}
@keyframes lang-fab-in {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
.lang-fab .lang-fab-globe {
  display: grid; place-items: center; flex: none;
  width: 32px; height: 32px; color: var(--green-dark);
}
.lang-fab button {
  min-width: 44px; min-height: 40px; padding: 8px 14px;
  border: 0; border-radius: 999px; background: none;
  font: 600 15px var(--sans); color: #64716c; cursor: pointer;
  transition: background .25s ease-in-out, color .25s ease-in-out;
}
.lang-fab button:hover { color: var(--green-dark); }
.lang-fab button.is-active {
  background: var(--green-dark); color: #fffefa; font-weight: 700;
  text-decoration: none;
}
.lang-fab button:focus-visible {
  outline: 3px solid var(--orange); outline-offset: 2px;
}
.lang-fab .lang-sep { color: #b9c0ba; }
/* Stack clearance: back-to-top above the language pill, overview
   panel opens above both on desktop (phone stays a bottom sheet). */
.back-to-top.is-visible { transform: translateY(-128px); }
.overview-panel {
  bottom: 144px; max-height: min(640px, calc(100dvh - 176px));
}
body.has-cookie-banner .lang-fab { display: none; }
@media (max-width: 680px) {
  .overview-pill { width: 146px; height: 50px; }
  .lang-fab { right: 12px; bottom: 72px; width: 146px; height: 50px; min-height: 50px; }
  .back-to-top.is-visible { transform: translateY(-124px); }
  .overview-panel { bottom: 0; max-height: 86dvh; }
}
@media print { .lang-fab { display: none !important; } }
@media (prefers-reduced-motion: reduce) {
  .lang-fab { animation: none; transition: none; }
  .lang-fab:hover { transform: none; }
  .lang-fab button { transition: none; }
}
"""

FAB_HTML = """<div class="lang-toggle lang-fab" role="group" aria-label="Sprache / Language"><span class="lang-fab-globe" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a13.5 13.5 0 0 1 0 18"/><path d="M12 3a13.5 13.5 0 0 0 0 18"/></svg></span><button type="button" data-lang="en" aria-pressed="false">En</button><span class="lang-sep" aria-hidden="true">|</span><button type="button" data-lang="de" class="is-active" aria-pressed="true">De</button></div>
"""

ANCHOR = '<button class="overview-pill" id="overview-pill"'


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
    anchor = ".lang-fab{position:fixed"
    if anchor in min_css:
        min_css = min_css[: min_css.index(anchor)]
    min_path.write_text(min_css + minify(LAYER), encoding="utf-8")
    print("styles.min.css twin written")

    inserted = bumped = 0
    for page in ROOT.rglob("*.html"):
        if "admin" in page.parts:
            continue
        text = page.read_text(encoding="utf-8")
        changed = False
        if 'class="lang-toggle lang-fab"' in text:
            text = re.sub(
                r'<div class="lang-toggle lang-fab".*?</div>\n',
                FAB_HTML, text, count=1, flags=re.S)
            changed = True
        elif ANCHOR in text:
            text = text.replace(ANCHOR, FAB_HTML + ANCHOR, 1)
            inserted += 1
            changed = True
        else:
            print(f"WARNING: overview pill not found in {page}")
        if "styles.min.css?v=76" in text:
            text = text.replace("styles.min.css?v=76", "styles.min.css?v=77")
            bumped += 1
            changed = True
        if changed:
            page.write_text(text, encoding="utf-8")
    print(f"language pill inserted on {inserted} pages")
    print(f"version bumped v76 -> v77 on {bumped} pages")


if __name__ == "__main__":
    main()
