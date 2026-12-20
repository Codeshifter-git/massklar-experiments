#!/usr/bin/env python3
"""Hub fact-check + semantic/LSI pass, 2026-12-20 (admin reports #5/#6).

Fixes verified mistakes, softens overclaims, weaves missing contextual
terms (Verhaeltnis, Verkleinerung/Vergroesserung, Kartenmassstab,
Bauplan, technische Zeichnung, topographische Karte, Massstabsleiste,
Entfernung) into sentences a reader needs. Idempotent replacements.
"""
import pathlib

P = pathlib.Path(__file__).resolve().parents[2] / "massstabsrechner/index.html"
s = P.read_text(encoding="utf-8")

REPS = [
    # meta: add Modellbau (semantic), keep length sane
    ("Maßstab berechnen und umrechnen für Karten, Grundrisse und Baupläne, kostenlos.",
     "Maßstab berechnen und umrechnen für Karten, Grundrisse, Baupläne und Modellbau, kostenlos."),
    # hero intro: scale is a ratio, not always smaller (2:1 enlargement)
    ("Ein Maßstab beschreibt, <strong>wie viel kleiner etwas gezeichnet ist als in echt</strong>. Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Echte Länge = Plan-Länge × Maßstabszahl.",
     "Ein Maßstab ist das <strong>Verhältnis zwischen Zeichnung und Wirklichkeit</strong>. Meist ist das eine Verkleinerung: Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Echte Länge = Plan-Länge × Maßstabszahl."),
    # overview pill summary carries the same intro
    ("Ein Maßstab beschreibt, wie viel kleiner etwas gezeichnet ist als in echt. Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Echte Länge = Plan-Länge × Maßstabszahl.",
     "Ein Maßstab ist das Verhältnis zwischen Zeichnung und Wirklichkeit. Meist ist das eine Verkleinerung: Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Echte Länge = Plan-Länge × Maßstabszahl."),
    # guide intro: enlargement + Kartenmassstab/Bauplan/technische Zeichnung
    ("Ein Maßstab ist ein Verhältnis: Er sagt dir, wie stark die Wirklichkeit auf dem Papier verkleinert ist, bei 1:25.000 ist 1 cm auf der Karte 250 m in echt.",
     "Ein Maßstab ist ein Verhältnis: Er sagt dir, wie stark die Wirklichkeit auf dem Papier verkleinert ist. Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Bei 2:1 ist es umgekehrt, die Zeichnung ist größer als das Original. Das gilt für den Kartenmaßstab genauso wie für Bauplan und technische Zeichnung."),
    # caption: dimensionally clean math
    ("Du misst 4 cm auf der Karte. Mal 250 m. Fertig: 1 km in echt. Mehr ist es nicht.",
     "Du misst 4 cm auf der Karte. 4 × 250 m = 1.000 m. Fertig: 1 km in echt. Mehr ist es nicht."),
    # print error: Massstabsleiste check (semantic + genuinely useful)
    ("Drucker verkleinern oft heimlich. Stell auf „Tatsächliche Größe“ oder 100 %. Dann stimmt der Plan wieder.",
     "Drucker verkleinern oft heimlich. Stell auf „Tatsächliche Größe“ oder 100 %. Hat der Plan eine Maßstabsleiste, miss sie mit dem Lineal nach. Dann weißt du sicher, ob der Ausdruck stimmt."),
    # Fazit source line: DIN 1356 did not match Quellen (DIN ISO 5455)
    ("Maßstäbe geprüft gegen DIN 1356,",
     "Maßstäbe geprüft gegen DIN ISO 5455,"),
    ("und amtliche Karten TK25/TK50.",
     "und die topographischen Karten TK25/TK50."),
    # FAQ hiking: overclaim every path/stream/hut -> details, TK25 term
    ("Für Wanderungen nimmst du am besten 1:25.000 - da siehst du jeden Weg, jeden Bach und jede Hütte. Für längere Touren reicht auch 1:50.000: Da passt mehr Strecke auf ein Blatt, dafür siehst du weniger Details.",
     "Für Wanderungen nimmst du am besten 1:25.000, wie bei der topographischen Karte TK25. Da siehst du mehr Wege und Details. Für längere Touren reicht auch 1:50.000: Da passt mehr Strecke auf ein Blatt, dafür siehst du weniger Details."),
    ("Für Wanderungen nimmst du am besten 1:25.000, da siehst du jeden Weg, jeden Bach und jede Hütte. Für längere Touren reicht auch 1:50.000: Da passt mehr Strecke auf ein Blatt, dafür siehst du weniger Details.",
     "Für Wanderungen nimmst du am besten 1:25.000, wie bei der topographischen Karte TK25. Da siehst du mehr Wege und Details. Für längere Touren reicht auch 1:50.000: Da passt mehr Strecke auf ein Blatt, dafür siehst du weniger Details."),
    # FAQ area: calculator is ABOVE the FAQ, not below
    ("Der Flächen-Rechner weiter unten auf dieser Seite macht das für dich.",
     "Der Flächen-Rechner weiter oben auf dieser Seite macht das für dich."),
    # FAQ printer: 'fast immer' overclaim -> named cause
    ("Weil der Drucker das Blatt fast immer ein bisschen kleiner druckt, damit es auf die Seite passt.",
     "Oft druckt der Drucker das Blatt ein bisschen kleiner, damit es auf die Seite passt."),
    # Quellen: name all three sources actually used, link BKG + NEM
    ("<p>Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455, Kartenmaßstäbe beschreibt das Bundesamt für Kartographie und Geodäsie.</p><p><a href=\"https://www.din.de/\" rel=\"noopener\">DIN, Deutsches Institut für Normung</a></p>",
     "<p>Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455. Die Kartenmaßstäbe TK25 und TK50 beschreibt das Bundesamt für Kartographie und Geodäsie (BKG). Modellbau-Maßstäbe wie H0, TT, N und Z stehen in der NEM 010.</p><p><a href=\"https://www.din.de/\" rel=\"noopener\">DIN, Deutsches Institut für Normung</a> · <a href=\"https://gdz.bkg.bund.de/index.php/default/digitale-geodaten/digitale-topographische-karten.html\" rel=\"noopener\">BKG, Digitale Topographische Karten</a> · <a href=\"https://www.morop.org/images/NEM_register/NEM_E/nem010_en_2011.pdf\" rel=\"noopener\">MOROP, NEM 010</a></p>"),
    # 1:1 chip linked to homepage, page exists at 1-zu-1/
    ('<a class="scale-chip" href="/">Maßstab 1:1</a>',
     '<a class="scale-chip" href="1-zu-1/">Maßstab 1:1</a>'),
    # freshness
    ("18. Dezember 2026", "20. Dezember 2026"),
    ('"dateModified": "2026-12-18"', '"dateModified": "2026-12-20"'),
]

for old, new in REPS:
    n = s.count(old)
    if n == 0 and new in s:
        print("already:", new[:60]); continue
    assert n >= 1, f"NOT FOUND: {old[:80]}"
    s = s.replace(old, new)
    print(f"ok x{n}:", new[:60])

P.write_text(s, encoding="utf-8")
print("done")

# --- English dictionary entries for the new German strings (compact append) ---
import json
EN = {
"Maßstabsrechner: Aus 4 cm auf dem Plan werden 1 km in echt. Maßstab berechnen und umrechnen für Karten, Grundrisse, Baupläne und Modellbau, kostenlos.": "Scale calculator: 4 cm on the plan become 1 km in real life. Calculate and convert scales for maps, floor plans, building plans and model making, free.",
"Für Wanderungen nimmst du am besten 1:25.000, wie bei der topographischen Karte TK25. Da siehst du mehr Wege und Details. Für längere Touren reicht auch 1:50.000: Da passt mehr Strecke auf ein Blatt, dafür siehst du weniger Details.": "For hiking, 1:25,000 is best, like the TK25 topographic map. You see more paths and details. For longer tours 1:50,000 is enough: more distance fits on one sheet, but you see fewer details.",
"Eine Fläche wächst mit dem Quadrat der Maßstabszahl. Ein Zimmer ist auf dem Plan 12 cm² groß - bei 1:100 sind das in echt 12 m². Die Rechnung: 12 cm² × 100² = 120.000 cm² = 12 m². Der Flächen-Rechner weiter oben auf dieser Seite macht das für dich.": "An area grows with the square of the scale number. A room is 12 cm² on the plan - at 1:100 that is 12 m² in real life. The maths: 12 cm² × 100² = 120,000 cm² = 12 m². The area calculator further up this page does it for you.",
"Eine Fläche wächst mit dem Quadrat der Maßstabszahl. Ein Zimmer ist auf dem Plan 12 cm² groß, bei 1:100 sind das in echt 12 m². Die Rechnung: 12 cm² × 100² = 120.000 cm² = 12 m². Der Flächen-Rechner weiter oben auf dieser Seite macht das für dich.": "An area grows with the square of the scale number. A room is 12 cm² on the plan, at 1:100 that is 12 m² in real life. The maths: 12 cm² × 100² = 120,000 cm² = 12 m². The area calculator further up this page does it for you.",
"Oft druckt der Drucker das Blatt ein bisschen kleiner, damit es auf die Seite passt. Stell im Druckfenster statt „An Seite anpassen“ lieber „Tatsächliche Größe“ oder 100 % ein - dann stimmt der Maßstab wieder.": "Often the printer prints the sheet a bit smaller so it fits on the page. In the print window, choose “Actual size” or 100% instead of “Fit to page” - then the scale is right again.",
"Oft druckt der Drucker das Blatt ein bisschen kleiner, damit es auf die Seite passt. Stell im Druckfenster statt „An Seite anpassen“ lieber „Tatsächliche Größe“ oder 100 % ein, dann stimmt der Maßstab wieder.": "Often the printer prints the sheet a bit smaller so it fits on the page. In the print window, choose “Actual size” or 100% instead of “Fit to page”, then the scale is right again.",
"Ein Maßstab ist das": "A scale is the",
"Verhältnis zwischen Zeichnung und Wirklichkeit": "ratio between drawing and reality",
". Meist ist das eine Verkleinerung: Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Echte Länge = Plan-Länge × Maßstabszahl.": ". Usually that is a reduction: at 1:25,000, 1 cm on the map is 250 m in real life. Real length = plan length × scale number.",
"Ein Maßstab ist das Verhältnis zwischen Zeichnung und Wirklichkeit. Meist ist das eine Verkleinerung: Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Echte Länge = Plan-Länge × Maßstabszahl.": "A scale is the ratio between drawing and reality. Usually that is a reduction: at 1:25,000, 1 cm on the map is 250 m in real life. Real length = plan length × scale number.",
"Ein Maßstab ist ein Verhältnis: Er sagt dir, wie stark die Wirklichkeit auf dem Papier verkleinert ist. Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Bei 2:1 ist es umgekehrt, die Zeichnung ist größer als das Original. Das gilt für den Kartenmaßstab genauso wie für Bauplan und technische Zeichnung.": "A scale is a ratio: it tells you how much reality is reduced on paper. At 1:25,000, 1 cm on the map is 250 m in real life. At 2:1 it is the other way round, the drawing is bigger than the original. That holds for map scales just as for building plans and technical drawings.",
"Du misst 4 cm auf der Karte. 4 × 250 m = 1.000 m. Fertig: 1 km in echt. Mehr ist es nicht.": "You measure 4 cm on the map. 4 × 250 m = 1,000 m. Done: 1 km in real life. That is all it is.",
"Drucker verkleinern oft heimlich. Stell auf „Tatsächliche Größe“ oder 100 %. Hat der Plan eine Maßstabsleiste, miss sie mit dem Lineal nach. Dann weißt du sicher, ob der Ausdruck stimmt.": "Printers often shrink things quietly. Set it to “Actual size” or 100%. If the plan has a scale bar, measure it with a ruler. Then you know for sure whether the printout is right.",
"Maßstäbe geprüft gegen DIN ISO 5455,": "Scales checked against DIN ISO 5455,",
"und die topographischen Karten TK25/TK50. Von": "and the TK25/TK50 topographic maps. By",
"Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455. Die Kartenmaßstäbe TK25 und TK50 beschreibt das Bundesamt für Kartographie und Geodäsie (BKG). Modellbau-Maßstäbe wie H0, TT, N und Z stehen in der NEM 010.": "Scales in technical drawings are covered by the DIN ISO 5455 standard. The TK25 and TK50 map scales are described by the Federal Agency for Cartography and Geodesy (BKG). Model railway scales such as H0, TT, N and Z are in NEM 010.",
"Von Hastle · Aktualisiert: 20. Dezember 2026": "By Hastle · Updated: 20 December 2026",
"BKG, Digitale Topographische Karten": "BKG, Digital Topographic Maps",
}
dp = pathlib.Path(__file__).resolve().parents[1] / "lang-en.json"
raw = dp.read_text(encoding="utf-8").rstrip()
d = json.loads(raw)
add = {k: v for k, v in EN.items() if d.get(k) != v}
if add:
    assert raw.endswith("}")
    dp.write_text(raw[:-1] + "," + json.dumps(add, ensure_ascii=False, separators=(",", ":"))[1:-1] + "}\n", encoding="utf-8")
print("dict added", len(add))
