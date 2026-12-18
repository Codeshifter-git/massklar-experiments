#!/usr/bin/env python3
"""Replace unicode/emoji icons with inline SVG icons on maßklar pilot pages.

Pilot scope: homepage, Maßstab hub, Quadratmeter. Social/tool/why icons were
already inline SVG; this covers the leftovers: card arrows, nav chevron,
hero/link arrows, back-to-top, result checks, copy/print/share, example
symbols (pin/home/train/room/puzzle/flower). Idempotent: re-running is a
no-op once the unicode glyphs are gone. Logo/favicon untouched.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAGES = ["index.html", "massstabsrechner/index.html", "quadratmeter-rechner/index.html"]

PATHS = {
    "arrow-up-right": '<path d="M7 17L17 7"/><path d="M8 7h9v9"/>',
    "arrow-right": '<path d="M4 12h16"/><path d="M14 6l6 6-6 6"/>',
    "arrow-down": '<path d="M12 4v16"/><path d="M6 14l6 6 6-6"/>',
    "arrow-up": '<path d="M12 20V4"/><path d="M6 10l6-6 6 6"/>',
    "chevron-down": '<path d="M6 9l6 6 6-6"/>',
    "chevron-left": '<path d="M15 5l-7 7 7 7"/>',
    "chevron-right": '<path d="M9 5l7 7-7 7"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>',
    "print": '<path d="M7 8V3h10v5"/><rect x="4" y="8" width="16" height="8" rx="2"/><path d="M7 13h10v8H7z"/>',
    "pin": '<path d="M12 21s7-5.5 7-11a7 7 0 1 0-14 0c0 5.5 7 11 7 11z"/><circle cx="12" cy="10" r="2.6"/>',
    "home": '<path d="M4 11l8-7 8 7"/><path d="M6 10v10h12V10"/><path d="M10 20v-5h4v5"/>',
    "train": '<rect x="5" y="3" width="14" height="13" rx="3"/><path d="M5 11h14"/><circle cx="9" cy="13.5" r=".6" fill="currentColor"/><circle cx="15" cy="13.5" r=".6" fill="currentColor"/><path d="M8 20l2-4M16 20l-2-4"/>',
    "shapes": '<rect x="4" y="4" width="10" height="10" rx="1"/><path d="M14 10h6v10H10v-6"/>',
    "flower": '<circle cx="12" cy="9" r="2.4"/><path d="M12 3.5a2.6 2.6 0 0 1 0 5.2 2.6 2.6 0 0 1 0-5.2zM6.8 6.2a2.6 2.6 0 0 1 4.4 2.8 2.6 2.6 0 0 1-4.4-2.8zM17.2 6.2a2.6 2.6 0 0 1-4.4 2.8 2.6 2.6 0 0 1 4.4-2.8z"/><path d="M12 14v7"/><path d="M12 17c-2.5 0-4-1.2-4.5-3.5C10 13.5 11.5 14.8 12 17z"/>',
}

def icon(name, size=16):
    return (f'<svg class="icon" viewBox="0 0 24 24" width="{size}" height="{size}" '
            f'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" focusable="false">{PATHS[name]}</svg>')

GLYPH = {"↗": "arrow-up-right", "→": "arrow-right", "↓": "arrow-down",
         "↑": "arrow-up", "✓": "check", "⧉": "copy", "🖨": "print"}
EXAMPLE = {"⌖": "pin", "⌂": "home", "▧": "train",
           "🏠": "home", "🧩": "shapes", "🌻": "flower"}

CSS = """
/* Inline SVG icons (pilot: home, hub, quadratmeter) - one stroke system */
.icon { display: inline-block; flex: none; vertical-align: -3px; }
.tool-arrow, .example-arrow { display: inline-flex; align-items: center; }
.tool-arrow .icon, .example-arrow .icon { width: 16px; height: 16px; }
.nav-dropdown-chevron { display: inline-flex; align-items: center; }
.nav-dropdown-chevron .icon { width: 13px; height: 13px; vertical-align: 0; }
.result-check .icon { width: 12px; height: 12px; vertical-align: 0; }
.example-symbol .icon { width: 19px; height: 19px; vertical-align: 0; }
.back-to-top .icon { width: 22px; height: 22px; vertical-align: 0; }
.scale-carousel-btn { display: inline-grid; place-items: center; }
.scale-carousel-btn .icon { width: 18px; height: 18px; vertical-align: 0; }
.result-meta button .icon, .hero-actions .icon, .more-tools-link .icon,
.button-primary .icon, .text-link .icon { margin-left: 6px; }
"""
CSS_MIN = (".icon{display:inline-block;flex:none;vertical-align:-3px}"
           ".tool-arrow,.example-arrow{display:inline-flex;align-items:center}"
           ".tool-arrow .icon,.example-arrow .icon{width:16px;height:16px}"
           ".nav-dropdown-chevron{display:inline-flex;align-items:center}"
           ".nav-dropdown-chevron .icon{width:13px;height:13px;vertical-align:0}"
           ".result-check .icon{width:12px;height:12px;vertical-align:0}"
           ".example-symbol .icon{width:19px;height:19px;vertical-align:0}"
           ".back-to-top .icon{width:22px;height:22px;vertical-align:0}"
           ".scale-carousel-btn{display:inline-grid;place-items:center}"
           ".scale-carousel-btn .icon{width:18px;height:18px;vertical-align:0}"
           ".result-meta button .icon,.hero-actions .icon,.more-tools-link .icon,"
           ".button-primary .icon,.text-link .icon{margin-left:6px}")

def convert(html):
    n = 0
    def sub(pattern, repl, s):
        nonlocal n
        s, k = re.subn(pattern, repl, s)
        n += k
        return s
    # card arrows + nav chevron + result check + example symbols (classed spans)
    html = sub(r'(<span class="(?:tool-arrow|example-arrow)" aria-hidden="true">)↗(</span>)',
               lambda m: m.group(1) + icon("arrow-up-right") + m.group(2), html)
    html = sub(r'(<span class="nav-dropdown-chevron" aria-hidden="true">)↓(</span>)',
               lambda m: m.group(1) + icon("chevron-down", 13) + m.group(2), html)
    html = sub(r'(<span class="result-check" aria-hidden="true">)✓(</span>)',
               lambda m: m.group(1) + icon("check", 12) + m.group(2), html)
    for glyph, name in EXAMPLE.items():
        html = sub(r'(<span class="example-symbol"(?: aria-hidden="true")?>)' + re.escape(glyph) + r'(</span>)',
                   lambda m, name=name: m.group(1) + icon(name, 19) + m.group(2), html)
    # generic aria-hidden glyph spans (hero/link arrows, copy, print, share, back-to-top)
    for glyph, name in GLYPH.items():
        html = sub(r'(<span aria-hidden="true">)' + re.escape(glyph) + r'(</span>)',
                   lambda m, name=name: m.group(1) + icon(name) + m.group(2), html)
    # bare glyphs in pilot markup: quadratmeter hero links, result topline, back-to-top, prose link arrow
    html = sub(r'(Fläche berechnen) ↓', r'\1 ' + icon("arrow-down"), html)
    html = sub(r'(Tabelle ansehen) ↓', r'\1 ' + icon("arrow-down"), html)
    html = sub(r'(DEIN ERGEBNIS) ✓', r'\1 <span class="result-check" aria-hidden="true">' + icon("check", 12) + '</span>', html)
    html = sub(r'(aria-label="Nach oben scrollen">)↑(</button>)',
               lambda m: m.group(1) + icon("arrow-up", 22) + m.group(2), html)
    html = sub(r'(Plan berechnen) →(</a>)', r'\1 ' + icon("arrow-right") + r'\2', html)
    html = sub(r'(Fläche berechnen) ↗(</button>)', r'\1 ' + icon("arrow-up-right", 18) + r'\2', html)
    html = sub(r'(scale-carousel-prev" type="button" aria-label="Vorherige Maßstäbe">)‹(</button>)',
               lambda m: m.group(1) + icon("chevron-left", 18) + m.group(2), html)
    html = sub(r'(scale-carousel-next" type="button" aria-label="Weitere Maßstäbe">)›(</button>)',
               lambda m: m.group(1) + icon("chevron-right", 18) + m.group(2), html)
    return html, n

def main():
    total = 0
    for page in PAGES:
        p = ROOT / page
        html, n = convert(p.read_text())
        if n:
            p.write_text(html)
        print(f"{page}: {n} icons replaced")
        total += n
    css = ROOT / "styles.css"
    if ".tool-arrow .icon" not in css.read_text():
        css.write_text(css.read_text().rstrip() + "\n" + CSS)
        print("styles.css: icon rules appended")
    mincss = ROOT / "styles.min.css"
    if ".tool-arrow .icon" not in mincss.read_text():
        mincss.write_text(mincss.read_text().rstrip() + CSS_MIN)
        print("styles.min.css: icon rules appended")
    # cache bump everywhere the stylesheet is referenced
    bumped = 0
    for f in ROOT.rglob("*.html"):
        s = f.read_text()
        if "styles.min.css?v=39" in s:
            f.write_text(s.replace("styles.min.css?v=39", "styles.min.css?v=40"))
            bumped += 1
    print(f"cache bump v39->v40 on {bumped} pages")
    print(f"total pilot icons replaced: {total}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
