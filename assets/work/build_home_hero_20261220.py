#!/usr/bin/env python3
"""Homepage hero paragraph from Hasnan's English draft (2026-12-20).

His text: "Maßklar provides a variety of calculators and guides to help
with calculations in school, work, and everyday life. From calculating
scale to gross-to-net, it's all available here."

Sense check: understandable, but "calculating scale" is awkward and
"it's all available here" overclaims. German version keeps his meaning,
softens "all" to "alles Wichtige", and weaves the semantic set:
Online-Rechner, kostenlos, Ratgeber, Schule, Arbeit, Alltag,
Maßstab umrechnen, Prozent berechnen, Brutto-Netto, Gehalt, Ergebnis,
Beispiele, einfach erklärt, ohne Anmeldung, an einem Ort.
51 words, inside the 44-55 hero range. Idempotent.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

OLD = ('<p class="hero-description">Bei maßklar findest du '
       '<strong>kostenlose Rechner</strong> für Schule, Arbeit und Alltag, '
       'vom Maßstab bis zum Brutto-Netto. Du tippst einfach zwei Zahlen '
       'ein und siehst das Ergebnis sofort.</p>')
NEW = ('<p class="hero-description">Bei maßklar findest du '
       '<strong>kostenlose Online-Rechner</strong> und verständliche '
       'Ratgeber für Schule, Arbeit und Alltag. Ob Maßstab umrechnen, '
       'Prozent berechnen oder Brutto-Netto für dein Gehalt: Alles '
       'Wichtige findest du hier an einem Ort, einfach erklärt und ohne '
       'Anmeldung. Du gibst deine Zahlen ein und siehst das Ergebnis '
       'sofort, mit Beispielen zum Mitrechnen.</p>')

EN = {
    "kostenlose Online-Rechner": "free online calculators",
    ("und verständliche Ratgeber für Schule, Arbeit und Alltag. "
     "Ob Maßstab umrechnen, Prozent berechnen oder Brutto-Netto für "
     "dein Gehalt: Alles Wichtige findest du hier an einem Ort, "
     "einfach erklärt und ohne Anmeldung. Du gibst deine Zahlen ein "
     "und siehst das Ergebnis sofort, mit Beispielen zum Mitrechnen."):
    ("and clear guides for school, work and everyday life. Whether "
     "you are converting a scale, calculating percentages or working "
     "out gross-to-net pay from your salary: you will find everything "
     "important here in one place, explained simply and with no "
     "sign-up. Enter your numbers and see the result straight away, "
     "with examples you can follow step by step."),
}


def main():
    index = ROOT / "index.html"
    html = index.read_text(encoding="utf-8")
    if NEW in html:
        print("hero already applied")
    else:
        assert html.count(OLD) == 1, "old hero paragraph not found once"
        html = html.replace(OLD, NEW)
        # Homepage-only cache bust so the En toggle fetches the new dict.
        assert html.count("assets/lang.js?v=3") == 1
        html = html.replace("assets/lang.js?v=3", "assets/lang.js?v=4")
        index.write_text(html, encoding="utf-8")
        print("hero applied")

    lang_js = ROOT / "assets" / "lang.js"
    js = lang_js.read_text(encoding="utf-8")
    if "lang-en.json?v=2" not in js:
        assert js.count("lang-en.json?v=1") == 1
        lang_js.write_text(js.replace("lang-en.json?v=1",
                                       "lang-en.json?v=2"),
                           encoding="utf-8")
        print("dict cache version bumped")

    dict_path = ROOT / "assets" / "lang-en.json"
    d = json.loads(dict_path.read_text(encoding="utf-8"))
    added = [k for k in EN if d.get(k) != EN[k]]
    d.update(EN)
    dict_path.write_text(
        json.dumps(d, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8")
    print(f"dict entries {len(d)}, updated {len(added)}")


if __name__ == "__main__":
    main()
