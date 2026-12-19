#!/usr/bin/env python3
"""Finish the two held pages (2026-12-19, Hasnan: commit both).

Buergergeld + Brutto-Netto-2027 updates were held uncommitted, so they
missed the En | De toggle and the immersive-photo pass. This adds:
- En | De toggle + assets/lang.js?v=3 + styles v63 to both pages
- Buergergeld: generic erklaer diagrams out, one immersive photo
  (storyboarded: woman at kitchen table, rent letter, calculator,
  shopping list, school bag by the door) before the FAQ section
- Brutto-Netto-2027 guide already has a photo hero and no erklaer
  diagrams, so only the toggle is added there
- English dictionary entries for the new alt text and caption
Idempotent.
"""
import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = Path.home() / "workspace/imagine_media/media-generation-documentary-photo-wide-16-10-s-0-71e7897d-4ef6-4ab9-ac43-4b334adde20b.webp"

ALT = "Frau prüft am Küchentisch Mietbrief und Rechnungen, Taschenrechner daneben"
CAP = "Miete, Essen, Strom: Erst der ganze Haushalt zeigt, ob das Geld reicht."

TOGGLE = (
    '<div class="lang-toggle" role="group" aria-label="Sprache / Language">'
    '<button type="button" data-lang="en" aria-pressed="false">En</button>'
    '<span class="lang-sep" aria-hidden="true">|</span>'
    '<button type="button" data-lang="de" class="is-active" aria-pressed="true">De</button>'
    "</div>\n      "
)

# photo assets
im = Image.open(SRC).convert("RGB")
im.resize((1200, 750)).save(ROOT / "assets/photo-buergergeld.webp", quality=82, method=6)
im.resize((800, 500)).save(ROOT / "assets/photo-buergergeld-800.webp", quality=82, method=6)

for rel in ("buergergeld-rechner/index.html", "ratgeber/brutto-netto-2027/index.html"):
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    if "lang-toggle" not in s:
        m = re.search(r'<a class="header-cta"', s)
        assert m, rel
        s = s[: m.start()] + TOGGLE + s[m.start():]
    if "assets/lang.js" not in s:
        m = re.search(r'src="((?:\.\./)*)assets/nav-overflow', s)
        assert m, rel
        s = s.replace(
            "</body>",
            f'    <script src="{m.group(1)}assets/lang.js?v=3" defer></script>\n  </body>',
            1,
        )
    s = re.sub(r"styles\.min\.css(\?v=\d+)?", "styles.min.css?v=64", s)
    p.write_text(s, encoding="utf-8")
    print("toggle", rel)

# Buergergeld immersive photo, generic diagrams out, FAQ stays inline
p = ROOT / "buergergeld-rechner/index.html"
s = p.read_text(encoding="utf-8")
s, n = re.subn(r'\s*<figure class="erklaer-figure">.*?</figure>', "", s, flags=re.S)
print("erklaer removed", n)
if "photo-buergergeld.webp" not in s:
    fig = (
        '\n<section class="immersive-section"><figure class="immersive-figure">'
        '<img src="../assets/photo-buergergeld.webp" '
        'srcset="../assets/photo-buergergeld-800.webp 800w, ../assets/photo-buergergeld.webp 1200w" '
        f'sizes="(max-width: 860px) 92vw, 1000px" width="1200" height="750" alt="{ALT}" loading="lazy">'
        f"<figcaption>{CAP}</figcaption></figure></section>\n"
    )
    assert '<section class="faq-section"' in s
    s = s.replace('<section class="faq-section"', fig + '<section class="faq-section"', 1)
p.write_text(s, encoding="utf-8")

# dictionary entries for the new strings
dp = ROOT / "assets/lang-en.json"
d = json.loads(dp.read_text(encoding="utf-8"))
d[ALT] = "Woman checks a rent letter and bills at the kitchen table, calculator beside her"
d[CAP] = "Rent, food, electricity: only the whole household shows whether the money is enough."
dp.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("dict entries", len(d))
