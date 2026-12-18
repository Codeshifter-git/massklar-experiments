#!/usr/bin/env python3
"""Differentiate scale pages from hub (audit 2026-12-18).
Removes shared boilerplate sections duplicated on hub, adds per-scale
Praxis-Check with own numbers, Fazit and Quellen. Idempotent.
Run after build_scale_pages.py. Never hand-edit scale output."""
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from build_audit_fixes import fix_glyphs  # noqa: E402

REMOVE_IDS = ["beispiele", "tabelle", "ueben", "lineal"]

def fmt_real(cm):
    if cm >= 100000:
        v = cm / 100000
        return (f"{v:g}".replace(".", ",") + " km")
    if cm >= 100:
        v = cm / 100
        return (f"{v:g}".replace(".", ",") + " m")
    return (f"{cm:g}".replace(".", ",") + " cm")

def main():
    changed = 0
    for page in sorted((BASE / "massstabsrechner").glob("*-zu-*/index.html")):
        slug = page.parent.name
        num, den = (int(x) for x in slug.split("-zu-"))
        factor = den / num
        label = f"{num}:{den}"
        t = page.read_text(encoding="utf-8")
        orig = t
        for sid in REMOVE_IDS:
            t = re.sub(rf'\s*<section[^>]*id="{sid}"[^>]*>.*?</section>', "", t, count=1, flags=re.S)
        if "Praxis-Check" not in t:
            rows = "".join(
                f"<li>{cm} cm auf dem Plan sind {fmt_real(cm * factor)} in echt.</li>"
                for cm in (2, 5, 10))
            block = (
                f'<section class="table-section" id="praxis-check">'
                f'<div class="quick-title"><span class="eyebrow">Praxis-Check</span>'
                f'<h2>{label} schnell prüfen.</h2></div>'
                f'<p>Miss eine Strecke auf deinem Plan und vergleiche sie mit diesen Werten. '
                f'Stimmt einer davon, hast du den Maßstab {label} richtig gelesen.</p>'
                f'<ul>{rows}</ul>'
                f'<p>Stimmt keiner, ist der Ausdruck vielleicht verkleinert. '
                f'Dann hilft der <a href="../">Maßstabsrechner</a> mit dem echten Verhältnis weiter.</p>'
                f'</section>\n')
            faq = re.search(r'<section class="faq-section">', t)
            if faq:
                t = t[:faq.start()] + block + t[faq.start():]
        if "<h2>Fazit</h2>" not in t:
            block = (f'<section class="fazit"><h2>Fazit</h2>'
                     f'<p>Bei {label} wird aus 1 cm auf dem Plan {fmt_real(factor)} in echt. '
                     f'Miss die Strecke, mal die Maßstabszahl, fertig. '
                     f'Prüfe den Ausdruck, sonst stimmt keine Zahl.</p></section>\n')
            faq = re.search(r'<section class="faq-section">', t)
            if faq:
                t = t[:faq.start()] + block + t[faq.start():]
        if "<h2>Quellen</h2>" not in t:
            block = ('<section class="quellen"><h2>Quellen</h2>'
                     '<p>Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455.</p>'
                     '<p><a href="https://www.din.de/" rel="noopener">DIN, Deutsches Institut für Normung</a></p>'
                     '</section>\n')
            m = re.search(r'<section class="more-tools">', t)
            if m:
                t = t[:m.start()] + block + t[m.start():]
        t = t.replace("Das Wichtigste in Kürze.", "Fazit").replace("Woher die Zahlen kommen.", "Quellen")
        t = fix_glyphs(t)
        js = page.parent / "app.js"
        if js.exists():
            j = js.read_text(encoding="utf-8")
            j = j.replace("rulerSlider.addEventListener", "rulerSlider?.addEventListener")
            j = j.replace("rulerReset.addEventListener", "rulerReset?.addEventListener")
            j = j.replace("\nloadRuler();", "\nif (rulerSlider) loadRuler();")
            j = j.replace('document.querySelector("#compare-form").addEventListener',
                          'document.querySelector("#compare-form")?.addEventListener')
            js.write_text(j, encoding="utf-8")
        if t != orig:
            page.write_text(t, encoding="utf-8")
            changed += 1
    print("scale pages changed:", changed)

if __name__ == "__main__":
    main()
