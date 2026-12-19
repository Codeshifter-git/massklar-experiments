#!/usr/bin/env python3
"""Add En | De language toggle to every page (experiments).

Inserts the toggle before the header CTA, loads assets/lang.js, appends
toggle CSS to styles.css + styles.min.css and bumps the stylesheet
cache version. Skips the two pages with uncommitted updates
(buergergeld-rechner, ratgeber/brutto-netto-2027) so their pending
changes stay untouched; rerun after they are committed.
Idempotent: pages already carrying the toggle are left alone.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
SKIP = {"buergergeld-rechner/index.html", "ratgeber/brutto-netto-2027/index.html"}

TOGGLE = (
    '<div class="lang-toggle" role="group" aria-label="Sprache / Language">'
    '<button type="button" data-lang="en" aria-pressed="false">En</button>'
    '<span class="lang-sep" aria-hidden="true">|</span>'
    '<button type="button" data-lang="de" class="is-active" aria-pressed="true">De</button>'
    "</div>\n      "
)

CSS = """
/* Language toggle En | De (2026-12-19) */
.lang-toggle { display: inline-flex; align-items: center; gap: 2px; margin-left: auto; margin-right: 14px; font-size: 14px; white-space: nowrap; }
.lang-toggle button { background: none; border: 0; padding: 6px 4px; font: inherit; color: #64716c; cursor: pointer; border-radius: 4px; }
.lang-toggle button:hover { color: var(--green-dark); }
.lang-toggle button.is-active { color: var(--green-dark); font-weight: 700; text-decoration: underline; text-underline-offset: 3px; }
.lang-toggle .lang-sep { color: #b9c0ba; }
@media (max-width: 640px) { .lang-toggle { margin-right: 8px; font-size: 13px; } }
"""
CSS_MIN = (
    ".lang-toggle{display:inline-flex;align-items:center;gap:2px;margin-left:auto;margin-right:14px;font-size:14px;white-space:nowrap}"
    ".lang-toggle button{background:none;border:0;padding:6px 4px;font:inherit;color:#64716c;cursor:pointer;border-radius:4px}"
    ".lang-toggle button:hover{color:var(--green-dark)}"
    ".lang-toggle button.is-active{color:var(--green-dark);font-weight:700;text-decoration:underline;text-underline-offset:3px}"
    ".lang-toggle .lang-sep{color:#b9c0ba}"
    "@media (max-width:640px){.lang-toggle{margin-right:8px;font-size:13px}}"
)


def main():
    changed = []
    for page in sorted(ROOT.rglob("*.html")):
        rel = page.relative_to(ROOT).as_posix()
        if rel.startswith("admin/") or rel in SKIP:
            continue
        s = page.read_text(encoding="utf-8")
        orig = s
        if "lang-toggle" not in s:
            m = re.search(r'<a class="header-cta"', s)
            assert m, rel
            s = s[: m.start()] + TOGGLE + s[m.start():]
        if "assets/lang.js" not in s:
            m = re.search(r'src="((?:\.\./)*)assets/nav-overflow', s)
            assert m, rel
            prefix = m.group(1)
            s = s.replace(
                "</body>",
                f'    <script src="{prefix}assets/lang.js?v=1" defer></script>\n  </body>',
                1,
            )
        s = re.sub(r"styles\.min\.css(\?v=\d+)?", "styles.min.css?v=63", s)
        if s != orig:
            page.write_text(s, encoding="utf-8")
            changed.append(rel)
    for name, block in (("styles.css", CSS), ("styles.min.css", CSS_MIN)):
        p = ROOT / name
        s = p.read_text(encoding="utf-8")
        if ".lang-toggle" not in s:
            p.write_text(s.rstrip() + "\n" + block + "\n", encoding="utf-8")
            changed.append(name)
    print(f"changed {len(changed)} files")
    for c in changed:
        print(" ", c)


if __name__ == "__main__":
    main()
