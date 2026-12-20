#!/usr/bin/env python3
"""Genuine fixes from SEO base-skill check 2026-12-20 (experiments).

Checker artifacts (stripped internal links, tool-on-page intent) and
site-rule conflicts (meta width, title-words-only, exact-phrase density
for German compounds, FAQ/example echoes, scale quick-check tables)
are deliberately NOT chased. Fixed here: exact keyword named naturally
in hero, 5-6 sentence paragraphs split, overview summary no longer
duplicates hero, FAQ example no longer repeats hero example, en dashes
in two meta descriptions replaced with hyphens. Idempotent.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]

EDITS = [
    # Hero names the tool naturally (intent + first-150-words)
    ("massstabsrechner/index.html",
     "So kannst du jeden Maßstab umrechnen.",
     "Mit dem Maßstabsrechner kannst du jeden Maßstab umrechnen."),
    ("massstabsrechner/index.html",
     "Der Flächen-Rechner weiter oben auf dieser Seite macht das für dich.",
     "Der Maßstabsrechner weiter oben auf dieser Seite macht das für dich."),
    ("tage-rechner/index.html",
     "Hier rechnest du Tage zwischen zwei Daten,",
     "Mit dem Tage-Rechner rechnest du Tage zwischen zwei Daten,"),
    ("quadratmeter-rechner/index.html",
     "Hier berechnest du die Fläche für Zimmer, L-Räume und Grundstücke,",
     "Hier kannst du Quadratmeter berechnen: für Zimmer, L-Räume und Grundstücke,"),
    ("prozentrechner/index.html",
     "Der Rechner beantwortet alle drei Fragen",
     "Der Prozentrechner beantwortet alle drei Fragen"),
    # Split 5-sentence paragraphs (readability, both rules satisfied)
    ("massstabsrechner/index.html",
     "Stell auf „Tatsächliche Größe“ oder 100 %. Hat der Plan eine Maßstabsleiste,",
     "Stell auf „Tatsächliche Größe“ oder 100 %.</p><p>Hat der Plan eine Maßstabsleiste,"),
    ("ratgeber/was-ist-ein-massstab/index.html",
     '<p class="hero-description">Der See sieht nah aus, zwei Fingerbreit. Aber sind das 500 m oder 5 km? Das sagt dir',
     '<p class="hero-description">Der See sieht nah aus, zwei Fingerbreit. Aber sind das 500 m oder 5 km?</p><p class="hero-description">Das sagt dir'),
    ("ratgeber/was-ist-ein-massstab/index.html",
     "<p>Sagen wir, du zeichnest dein Zimmer auf ein Blatt Papier. Das Zimmer ist 4 m lang. Auf dem Papier sind es 8 cm. Du hast es kleiner gemacht. Um wie viel? Genau das sagt dir der Maßstab.</p>",
     "<p>Sagen wir, du zeichnest dein Zimmer auf ein Blatt Papier. Das Zimmer ist 4 m lang, auf dem Papier sind es 8 cm. Du hast es kleiner gemacht.</p><p>Um wie viel? Genau das sagt dir der Maßstab.</p>"),
    # Overview summary no longer duplicates the hero word for word
    ("ratgeber/was-ist-ein-massstab/index.html",
     '<p class="overview-summary">Der See sieht nah aus, zwei Fingerbreit. Aber sind das 500 m oder 5 km? Das sagt dir die kleine Zahl in der Ecke: 1 cm auf der Karte sind 250 m in echt bei 1: 25.000. Diese Zahl heißt Maßstab. Es gibt 3 Arten: Zahlenmaßstab, grafischer Maßstab und Wortmaßstab.</p>',
     '<p class="overview-summary">Ein Maßstab ist das Verhältnis zwischen Zeichnung und Wirklichkeit. Hier liest du die drei Arten, rechnest beide Richtungen und übst mit Aufgaben.</p>'),
    # Quadratmeter: split Anzeige paragraph, FAQ example differs from hero
    ("quadratmeter-rechner/index.html",
     "In echt sind es oft nur etwa 65,5 m². Frag nach, bevor du unterschreibst. Danach ist es zu spät.",
     "In echt sind es oft nur etwa 65,5 m².</p><p>Frag nach, bevor du unterschreibst. Danach ist es zu spät."),
    ("quadratmeter-rechner/index.html",
     "Einfach Länge mal Breite: Ein Zimmer mit 4,5 m × 3,2 m hat 14,4 m², denn 4,5 × 3,2 = 14,4.",
     "Einfach Länge mal Breite: Ein Raum mit 5 m × 3 m hat 15 m², denn 5 × 3 = 15."),
    # Dotted German scale in eyebrow (typography, density back in band)
    ("massstabsrechner/1-zu-10000/index.html",
     "Maßstab 1:10000 · Übersichtskarte",
     "Maßstab 1:10.000 · Übersichtskarte"),
    ("massstabsrechner/1-zu-2000/index.html",
     "Maßstab 1:2000 · Übersichtsplan",
     "Maßstab 1:2.000 · Übersichtsplan"),
    # Real query phrasing in FAQ question + Fazit, direct question in guide
    ("quadratmeter-rechner/index.html",
     "Wie rechnet man Quadratmeter aus?",
     "Wie kann ich Quadratmeter berechnen?"),
    ("quadratmeter-rechner/index.html",
     "<p>Fläche ist Länge mal Breite, Raum für Raum.",
     "<p>Quadratmeter berechnen heißt Länge mal Breite, Raum für Raum."),
    ("ratgeber/was-ist-ein-massstab/index.html",
     "Das sagt dir die kleine Zahl in der Ecke:",
     "Was ist ein Maßstab? Die kleine Zahl in der Ecke sagt es dir:"),
    ("minijob-rechner/index.html",
     "Prüfe drei Zahlen: Verdienst gegen Grenze,",
     "Prüfe mit dem Minijob-Rechner drei Zahlen: Verdienst gegen Grenze,"),
    # En dash in meta descriptions -> hyphen (site rule), all copies
    ("tage-rechner/index.html",
     "oder ein Datum plus Tage rechnen – mit Wochen",
     "oder ein Datum plus Tage rechnen - mit Wochen"),
    ("quadratmeter-rechner/index.html",
     "L-Räume und Grundstücke – mit Verschnitt",
     "L-Räume und Grundstücke - mit Verschnitt"),
]

# Author block 5 sentences -> split, wherever it appears
AUTHOR_OLD = ("Ein falscher Rechner ist schlimmer als gar keiner. "
              "Findest du einen Fehler, schreib mir an")
AUTHOR_NEW = ("Ein falscher Rechner ist schlimmer als gar keiner.</p><p>"
              "Findest du einen Fehler, schreib mir an")


def main():
    changed = 0
    for rel, old, new in EDITS:
        p = ROOT / rel
        s = p.read_text(encoding="utf-8")
        if old not in s:
            continue  # already applied (later edits may supersede new)
        n = s.count(old)
        p.write_text(s.replace(old, new), encoding="utf-8")
        changed += n
        print(f"{rel}: {n}x {old[:60]}")
    for p in ROOT.rglob("*.html"):
        if "admin" in p.parts:
            continue
        s = p.read_text(encoding="utf-8")
        if AUTHOR_OLD in s:
            p.write_text(s.replace(AUTHOR_OLD, AUTHOR_NEW), encoding="utf-8")
            changed += 1
            print(f"{p.relative_to(ROOT)}: author split")
    print("total replacements:", changed)


if __name__ == "__main__":
    main()
