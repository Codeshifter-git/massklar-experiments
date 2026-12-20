#!/usr/bin/env python3
"""Übersicht overview window open/close animation 2026-12-20.

Ease-in-out fade + rise/scale on open, reverse on close, sitewide.
Panel stays rendered but visibility:hidden when closed (removed from
the accessibility tree, no pointer events), so the transition can run
both ways. Inline JS toggles .is-open instead of flipping [hidden]
instantly. Reduced motion: no transition, instant show/hide.
Idempotent: re-running replaces its own CSS layer and JS block.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKER = "Overview window animation 2026-12-20"

LAYER = """
/* Overview window animation 2026-12-20 - ease-in-out open/close.
   Closed panel is visibility:hidden (out of tab order and the
   accessibility tree) instead of display:none, so opacity/transform
   can transition in both directions. [hidden] is overridden to
   display:block for the same reason; visibility does the hiding.
   Cookie-banner and print rules still win (higher specificity /
   !important). */
.overview-panel[hidden] { display: block; }
.overview-panel {
  opacity: 0; visibility: hidden; pointer-events: none;
  transform: translateY(16px) scale(.98);
  transform-origin: bottom right;
  transition: opacity .32s ease-in-out, transform .32s ease-in-out,
    visibility 0s linear .32s;
}
.overview-panel.is-open {
  opacity: 1; visibility: visible; pointer-events: auto;
  transform: translateY(0) scale(1);
  transition: opacity .32s ease-in-out, transform .32s ease-in-out,
    visibility 0s;
}
.overview-pill[aria-expanded="true"] { background: var(--green); }
.overview-pill .overview-dot {
  transition: transform .32s ease-in-out; }
.overview-pill[aria-expanded="true"] .overview-dot {
  transform: scale(1.35); }
@media (max-width: 680px) {
  .overview-panel {
    transform: translateY(36px);
    transform-origin: bottom center;
  }
  .overview-panel.is-open { transform: translateY(0); }
}
@media (prefers-reduced-motion: reduce) {
  .overview-panel, .overview-panel.is-open,
  .overview-pill .overview-dot { transition: none; }
  .overview-panel { transform: none; }
  .overview-pill[aria-expanded="true"] .overview-dot {
    transform: none; }
}
"""

OLD_JS = """<script>
/* Page overview pill 2026-12-18: open/close, Esc, focus back to
   pill, in-page links close the panel so the section is visible. */
(function () {
  var pill = document.getElementById('overview-pill');
  var panel = document.getElementById('overview-panel');
  if (!pill || !panel) return;
  var closeBtn = panel.querySelector('.overview-close');
  function setOpen(open) {
    panel.hidden = !open;
    pill.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open && closeBtn) closeBtn.focus();
  }
  pill.addEventListener('click', function () { setOpen(panel.hidden); });
  if (closeBtn) closeBtn.addEventListener('click', function () {
    setOpen(false); pill.focus();
  });
  panel.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (a) setOpen(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !panel.hidden) { setOpen(false); pill.focus(); }
  });
  document.addEventListener('click', function (e) {
    if (!panel.hidden && !panel.contains(e.target) &&
        !pill.contains(e.target)) setOpen(false);
  });
})();
</script>"""

NEW_JS = """<script>
/* Page overview pill: ease-in-out open/close animation
   (2026-12-20), Esc, focus back to pill, in-page links close the
   panel so the section is visible. The panel stays rendered with
   visibility:hidden when closed so the CSS transition runs both
   ways; [hidden] is dropped on first open and visibility plus
   aria-expanded carry the state after that. */
(function () {
  var pill = document.getElementById('overview-pill');
  var panel = document.getElementById('overview-panel');
  if (!pill || !panel) return;
  var closeBtn = panel.querySelector('.overview-close');
  var isOpen = false;
  function setOpen(open) {
    isOpen = open;
    if (open) panel.hidden = false;
    panel.classList.toggle('is-open', open);
    pill.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open && closeBtn) closeBtn.focus();
    if (!open && panel.contains(document.activeElement)) {
      document.activeElement.blur();
    }
  }
  pill.addEventListener('click', function () { setOpen(!isOpen); });
  if (closeBtn) closeBtn.addEventListener('click', function () {
    setOpen(false); pill.focus();
  });
  panel.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (a) setOpen(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && isOpen) { setOpen(false); pill.focus(); }
  });
  document.addEventListener('click', function (e) {
    if (isOpen && !panel.contains(e.target) &&
        !pill.contains(e.target)) setOpen(false);
  });
})();
</script>"""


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
    anchor = ".overview-panel[hidden]{display:block}"
    if anchor in min_css:
        min_css = min_css[: min_css.index(anchor)]
    min_path.write_text(min_css + minify(LAYER), encoding="utf-8")
    print("styles.min.css twin written")

    js_done = bumped = 0
    for page in ROOT.rglob("*.html"):
        if "admin" in page.parts:
            continue
        text = page.read_text(encoding="utf-8")
        changed = False
        if OLD_JS in text:
            text = text.replace(OLD_JS, NEW_JS)
            js_done += 1
            changed = True
        elif "ease-in-out open/close animation" not in text:
            print(f"WARNING: overview JS not found in {page}")
        if "styles.min.css?v=74" in text:
            text = text.replace("styles.min.css?v=74", "styles.min.css?v=75")
            bumped += 1
            changed = True
        if changed:
            page.write_text(text, encoding="utf-8")
    print(f"overview JS updated on {js_done} pages")
    print(f"version bumped v74 -> v75 on {bumped} pages")


if __name__ == "__main__":
    main()
