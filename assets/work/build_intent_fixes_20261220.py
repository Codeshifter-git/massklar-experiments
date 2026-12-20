#!/usr/bin/env python3
"""Content-intent fixes 2026-12-20, from GSC export + SERP audit.

Clear gaps only: scale default unit/object, Spur Z fact, Fazit tuple
leaks, snippet wording (Lageplan/Grundriss/umrechnen), brutto-netto
overclaim + Kinderfreibetrag hint, Minijob Jobcenter block.
Idempotent: every replacement is a no-op once applied.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TODAY = "2026-12-20"
TODAY_DE = "20. Dezember 2026"


def fmt_de(n):
    if n == 0:
        return "0"
    s = format(float(n), ".8g")
    if "e" in s or "E" in s:
        from decimal import Decimal
        s = format(Decimal(s), "f")
    ip, _, dp = s.partition(".")
    ip = f"{int(ip):,}".replace(",", ".")
    return ip + ("," + dp if dp else "")


def edit(rel, pairs):
    p = ROOT / rel
    t = p.read_text(encoding="utf-8")
    orig = t
    for old, new in pairs:
        t = t.replace(old, new)
    if t != orig:
        p.write_text(t, encoding="utf-8")
        print("edited", rel)
    return t != orig


def bump_dates(rel, old_dates):
    pairs = []
    for d in old_dates:
        pairs.append((f'"dateModified": "{d}"', f'"dateModified": "{TODAY}"'))
    # visible freshness lines
    t = (ROOT / rel).read_text(encoding="utf-8")
    for m in set(re.findall(r"Aktualisiert: \d+\. \w+ 2026", t)):
        if TODAY_DE not in m:
            pairs.append((m, f"Aktualisiert: {TODAY_DE}"))
    for m in set(re.findall(r"Stand: \d+\. \w+ 2026", t)):
        if TODAY_DE not in m:
            pairs.append((m, f"Stand: {TODAY_DE}"))
    for m in set(re.findall(r"Zuletzt geprüft am \d+\. \w+ 2026", t)):
        if TODAY_DE not in m:
            pairs.append((m, f"Zuletzt geprüft am {TODAY_DE}"))
    edit(rel, pairs)


# --- 1. Scale calculator JS: human default unit + plan wording ---
# Threshold: km only from 1:25.000 (4 cm = 1 km), m from 1:100, else cm.
for js in [ROOT / "massstabsrechner/app.js"] + sorted(
        (ROOT / "massstabsrechner").glob("*/app.js")):
    rel = js.relative_to(ROOT).as_posix()
    edit(rel, [
        ("if (Number.isFinite(scale) && scale >= 1000) return \"km\";",
         "if (Number.isFinite(scale) && scale >= 25000) return \"km\";"),
        ("auf der Karte sind bei ${formatScaleLabel(scaleDenominator)} in echt",
         "auf dem Plan sind bei ${formatScaleLabel(scaleDenominator)} in echt"),
        ("realUnit.value = s.realUnit ?? \"km\";",
         "realUnit.value = s.realUnit ?? defaultRealUnitForScale(parseGermanNumber(s.scale ?? \"25000\"));"),
        ("  realUnit.value = \"km\";\n  scaleInput.value = \"25000\";",
         "  scaleInput.value = \"25000\";\n  realUnit.value = defaultRealUnitForScale(25000);"),
    ])

# --- 2. Scale static defaults: match JS on load (4 cm drawing) ---
ON = {  # object wording per scale family, mirrors generator meta_on
    5000: "auf der Karte", 10000: "auf der Karte", 25000: "auf der Karte",
    50000: "auf der Karte", 100000: "auf der Karte", 200000: "auf der Karte",
}
for page in sorted((ROOT / "massstabsrechner").glob("*-zu-*/index.html")):
    slug = page.parent.name
    num, den = (int(x) for x in slug.split("-zu-"))
    factor = den / num
    if num > 1:  # enlargement, mm default already correct
        continue
    real_cm = 4 * factor
    if factor >= 25000:
        unit, val = "km", real_cm / 100000
    elif factor >= 100:
        unit, val = "m", real_cm / 100
    else:
        unit, val = "cm", real_cm
    value = f"{fmt_de(val)} {unit}"
    label_de = f"{fmt_de(num)}:{fmt_de(den)}"
    on = ON.get(den, "auf dem Plan")
    context = f"4 cm {on} sind bei {label_de} in echt {value} lang."
    units = {"mm": real_cm * 10, "cm": real_cm, "m": real_cm / 100,
             "km": real_cm / 100000}
    also = "Das sind auch: " + " · ".join(
        f"{fmt_de(v)} {u}" for u, v in units.items() if u != unit)
    t = page.read_text(encoding="utf-8")
    orig = t
    t = re.sub(r'(<div class="result-value" id="result-value">)[^<]*(</div>)',
               rf"\g<1>{value}\g<2>", t, count=1)
    t = re.sub(r'(<p class="result-context" id="result-context">)[^<]*(</p>)',
               rf"\g<1>{context}\g<2>", t, count=1)
    t = re.sub(r'(<p class="result-also" id="result-also">)[^<]*(</p>)',
               rf"\g<1>{also}\g<2>", t, count=1)
    # selected real unit, scoped to the real-unit select only
    head, sep, tail = t.partition('id="real-unit"')
    if sep:
        seg, sep2, rest = tail.partition('</select>')
        for u in ("mm", "cm", "m", "km"):
            seg = seg.replace(f'<option value="{u}" selected>{u}</option>',
                              f'<option value="{u}">{u}</option>')
        seg = seg.replace(f'<option value="{unit}">{unit}</option>',
                          f'<option value="{unit}" selected>{unit}</option>', 1)
        t = head + sep + seg + sep2 + rest
    # restore compare/drawing cm defaults stripped by an earlier run
    for sel in ('id="drawing-unit"', 'id="compare-unit"',
                'id="compare-real-unit"'):
        head, sep, tail = t.partition(sel)
        if sep:
            seg, sep2, rest = tail.partition('</select>')
            if 'selected' not in seg:
                seg = seg.replace('<option value="cm">cm</option>',
                                  '<option value="cm" selected>cm</option>', 1)
                t = head + sep + seg + sep2 + rest
    if t != orig:
        page.write_text(t, encoding="utf-8")
        print("scale defaults", slug, value)

# generator carries the same logic for future rebuilds
edit("massstabsrechner/work/build_scale_pages.py", [
    ("""    if enlargement:
        value = f"{fmt_de(40 * factor)} mm"
    else:
        value = f"{fmt_de(0.04 * factor / 1000)} km"
    if enlargement:
        context = f"4 cm {on} sind bei {label_de} in echt {value} lang."
    else:
        context = f"4 cm auf der Karte sind bei {label_de} in echt {value} lang."
    # The "also" line lists the metric units EXCEPT the selected one
    # (app.js alsoInOtherUnits): mm·cm·m for km pages, cm·m·km for mm pages.
    if enlargement:
        also = (f"Das sind auch: {fmt_de(4 * factor)} cm · {fmt_de(0.04 * factor)} m · "
                f"{fmt_de(0.00004 * factor)} km")
    else:
        also = (f"Das sind auch: {fmt_de(40 * factor)} mm · {fmt_de(4 * factor)} cm · "
                f"{fmt_de(0.04 * factor)} m")""",
     """    # Human default unit, same threshold as app.js
    # defaultRealUnitForScale: km from 1:25.000, m from 1:100, else cm.
    if enlargement:
        value = f"{fmt_de(40 * factor)} mm"
        real_unit = "mm"
    elif factor >= 25000:
        value = f"{fmt_de(0.04 * factor / 1000)} km"
        real_unit = "km"
    elif factor >= 100:
        value = f"{fmt_de(0.04 * factor)} m"
        real_unit = "m"
    else:
        value = f"{fmt_de(4 * factor)} cm"
        real_unit = "cm"
    context = f"4 cm {on} sind bei {label_de} in echt {value} lang."
    # The "also" line lists the metric units EXCEPT the selected one
    # (app.js alsoInOtherUnits).
    _units = {"mm": 40 * factor, "cm": 4 * factor,
              "m": 0.04 * factor, "km": 0.00004 * factor}
    also = "Das sind auch: " + " · ".join(
        f"{fmt_de(v)} {u}" for u, v in _units.items() if u != real_unit)"""),
    ("""    # Static result defaults - must equal what app.js computes on load
    # (drawing 4 cm, scale factor, target "real"). Real unit is km, except
    # on enlargement pages: there km would render as a clipped
    # "0,000004 km" in the input, so the default is mm ("20 mm" for 2:1).""",
     """    # Static result defaults - must equal what app.js computes on load
    # (drawing 4 cm, scale factor, target "real"). Human default unit:
    # km from 1:25.000, m from 1:100, cm below, mm on enlargements."""),
])

# --- 3. Snippet wording: Lageplan / Grundriss / umrechnen ---
edit("massstabsrechner/work/scale_world.py", [
    ('suffix="Bauplan",\n        hook="Baupläne und Grundrisse:',
     'suffix="Grundriss & Bauplan",\n        hook="Grundrisse und Baupläne:'),
    ('suffix="Bebauungsplan",\n        hook="Bebauungspläne lesen:',
     'suffix="Lageplan & Bebauungsplan",\n        hook="Lageplan und Bebauungsplan lesen:'),
])
for rel, pairs in {
    "massstabsrechner/1-zu-100/index.html": [
        ("Maßstab 1:100 Bauplan berechnen",
         "Maßstab 1:100 Grundriss & Bauplan berechnen"),
        ("Baupläne und Grundrisse: 1 cm auf dem Plan ist genau 1 m auf der Baustelle.",
         "Grundrisse und Baupläne: 1 cm auf dem Plan ist genau 1 m auf der Baustelle."),
    ],
    "massstabsrechner/1-zu-500/index.html": [
        ("Maßstab 1:500 Bebauungsplan berechnen",
         "Maßstab 1:500 Lageplan & Bebauungsplan berechnen"),
        ("Bebauungspläne lesen: Straßen, Plätze und Baufelder in deiner Gemeinde.",
         "Lageplan und Bebauungsplan lesen: Grundstück, Straßen, Plätze und Baufelder."),
        ("Maßstab 1:500.<br><span>Für Bebauungspläne.</span>",
         "Maßstab 1:500.<br><span>Für Lageplan und Bebauungsplan.</span>"),
    ],
    "massstabsrechner/1-zu-10000/index.html": [
        ("Maßstab 1:10000. Für topografische Übersichtskarten (DTK10).",
         "Maßstab 1:10.000. Für topografische Übersichtskarten (DTK10)."),
        ("Mit Rechner, Tabelle und Beispielen zur DTK10.",
         "Maßstab umrechnen mit Rechner, Tabelle und Beispielen zur DTK10."),
    ],
    "massstabsrechner/index.html": [
        ("Maßstabsrechner kostenlos: Berechne die echte Größe eines Objekts nach Plan und Maßstab. Für Karten, Grundrisse und Gebäude.",
         "Maßstabsrechner kostenlos: Maßstab umrechnen und die echte Größe nach Plan berechnen. Für Karten, Grundrisse, Gebäude und Modelle."),
    ],
    "ratgeber/was-ist-ein-massstab/index.html": [
        ("Bei 1:100 sind 1 cm auf der Karte 1 m in echt.",
         "Bei 1:100 sind 1 cm auf dem Plan 1 m in echt."),
    ],
}.items():
    edit(rel, pairs)

# --- 4. Modellbau fact + direction wording ---
edit("massstabsrechner/modellbau/index.html", [
    ("<td>1:220</td><td>4,5 mm</td>", "<td>1:220</td><td>6,5 mm</td>"),
    ("Fläche ×87² · Gewicht ×87³",
     "Fläche ÷ 87² · Gewicht ÷ 87³"),
    ("Flächen ×87², Volumen und Gewicht ×87³",
     "Flächen ÷ 87², Volumen und Gewicht ÷ 87³"),
    ("Fläche ×87² · Gewicht ×87³", "Fläche ÷ 87² · Gewicht ÷ 87³"),
])

# --- 5. Fazit tuple leaks ---
edit("tage-rechner/index.html", [
    ("<p>('Kalender- und Datumsrechnung nach dem gregorianischen Kalender, Feiertage je Bundesland.', 'https://www.destatis.de/', 'Destatis')</p>",
     "<p>Der Tagerechner zählt Tage zwischen zwei Daten, rechnet ein Datum plus Tage und zeigt Arbeitstage und Wochentag. Ob der letzte Tag mitzählt, entscheidest du selbst, genau da entstehen die meisten Fehler.</p>"),
])
edit("schlafzyklus-rechner/index.html", [
    ("<p>('Schlafzyklen und Schlafbedarf sind in der Schlafforschung beschrieben, Studien findest du bei PubMed.', 'https://pubmed.ncbi.nlm.nih.gov/', 'PubMed, Studien zur Schlafforschung')</p>",
     "<p>Ein Schlafzyklus dauert im Schnitt 90 Minuten. Wachst du am Ende eines Zyklus auf, fühlst du dich frischer als mitten darin. Der Rechner zeigt dir die passenden Zeiten zum Einschlafen und Aufwachen.</p>"),
])

# --- 6. Brutto-netto wording ---
edit("brutto-netto-rechner/index.html", [
    ("Bei 3.500 € brutto im Monat sind es 2.333,25 € netto, der Rest geht für Lohnsteuer und Sozialabgaben weg. Gerechnet nach dem amtlichen Programmablaufplan 2026, also genau so wie bei deinem Arbeitgeber.",
     "Bei 3.500 € brutto im Monat sind es 2.333,25 € netto (Steuerklasse I, kinderlos, ohne Kirche), der Rest geht für Lohnsteuer und Sozialabgaben weg. Gerechnet nach dem amtlichen Programmablaufplan 2026, im Standardfall wie auf deiner Lohnabrechnung."),
    ("Der Kinderfreibetrag senkt die Steuer, nicht das Kindergeld.",
     "Der Kinderfreibetrag senkt nur Solidaritätszuschlag und Kirchensteuer, nicht die Lohnsteuer."),
])

# --- 7. Minijob Jobcenter block (FAQ already at max 10) ---
rel = "minijob-rechner/index.html"
t = (ROOT / rel).read_text(encoding="utf-8")
if "Minijob und Jobcenter" not in t:
    block = """      <section class="table-section">
        <div class="quick-title"><span class="eyebrow">Grundsicherungsgeld</span><h2>Minijob und Jobcenter: was wird angerechnet?</h2></div>
        <p class="table-intro">Bekommst du Grundsicherungsgeld (früher Bürgergeld), zählt der Minijob als Einkommen. Die ersten 100 € im Monat bleiben frei und werden nicht angerechnet. Darüber steigt dein Freibetrag mit dem Verdienst, du behältst also immer einen Teil. Wie viel insgesamt herauskommt, schätzt der <a href="../buergergeld-rechner/">Grundsicherungsgeld-Rechner</a>, den Bescheid macht das Jobcenter.</p>
      </section>
"""
    anchor = '<section class="faq-section" id="faq">'
    assert anchor in t
    t = t.replace(anchor, block + anchor, 1)
    (ROOT / rel).write_text(t, encoding="utf-8")
    print("minijob jobcenter block")

# --- 8. Dates + sitemap for changed pages ---
changed = [
    "massstabsrechner/index.html", "massstabsrechner/1-zu-100/index.html",
    "massstabsrechner/1-zu-500/index.html",
    "massstabsrechner/1-zu-10000/index.html",
    "massstabsrechner/modellbau/index.html", "tage-rechner/index.html",
    "schlafzyklus-rechner/index.html", "brutto-netto-rechner/index.html",
    "minijob-rechner/index.html", "ratgeber/was-ist-ein-massstab/index.html",
]
for rel in changed:
    bump_dates(rel, ["2026-11-16", "2026-11-30", "2026-12-02", "2026-12-10",
                     "2026-12-14"])
# all scale pages changed default result: date + sitemap
for page in sorted((ROOT / "massstabsrechner").glob("*-zu-*/index.html")):
    bump_dates(page.relative_to(ROOT).as_posix(), ["2026-12-10"])

sm = ROOT / "sitemap.xml"
t = sm.read_text(encoding="utf-8")
urls = ["massstabsrechner/", "massstabsrechner/modellbau/", "tage-rechner/",
        "schlafzyklus-rechner/", "brutto-netto-rechner/",
        "minijob-rechner/", "ratgeber/was-ist-ein-massstab/"]
urls += [f"massstabsrechner/{p.parent.name}/"
         for p in sorted((ROOT / "massstabsrechner").glob("*-zu-*/index.html"))]
for u in urls:
    t = re.sub(r"(<loc>https://massklar-rechner\.de/" + re.escape(u) +
               r"</loc><lastmod>)[^<]*(</lastmod>)",
               rf"\g<1>{TODAY}\g<2>", t)
sm.write_text(t, encoding="utf-8")
print("sitemap lastmod", TODAY)

# --- 9. EN dictionary entries for new/changed strings ---
dict_path = ROOT / "assets/lang-en.json"
d = json.loads(dict_path.read_text(encoding="utf-8"))
new_entries = {
    "Maßstab 1:100 Grundriss & Bauplan berechnen | maßklar":
        "Scale 1:100 floor plan & building plan calculator | maßklar",
    "Grundrisse und Baupläne: 1 cm auf dem Plan ist genau 1 m auf der Baustelle.":
        "Floor plans and building plans: 1 cm on the plan is exactly 1 m on site.",
    "Maßstab 1:500 Lageplan & Bebauungsplan berechnen | maßklar":
        "Scale 1:500 site plan & development plan calculator | maßklar",
    "Lageplan und Bebauungsplan lesen: Grundstück, Straßen, Plätze und Baufelder.":
        "Read site plans and development plans: plot, streets, squares and building plots.",
    "Für Lageplan und Bebauungsplan.":
        "For site plans and development plans.",
    "Maßstab 1:10.000. Für topografische Übersichtskarten (DTK10).":
        "Scale 1:10,000. For topographic overview maps (DTK10).",
    "Maßstab umrechnen mit Rechner, Tabelle und Beispielen zur DTK10.":
        "Convert the scale with calculator, table and examples for the DTK10.",
    "Maßstabsrechner kostenlos: Maßstab umrechnen und die echte Größe nach Plan berechnen. Für Karten, Grundrisse, Gebäude und Modelle.":
        "Free scale calculator: convert scales and calculate the real size from a plan. For maps, floor plans, buildings and models.",
    "Bei 1:100 sind 1 cm auf dem Plan 1 m in echt.":
        "At 1:100, 1 cm on the plan is 1 m in real life.",
    "Fläche ÷ 87² · Gewicht ÷ 87³": "Area ÷ 87² · weight ÷ 87³",
    "Bei 1:87: Flächen ÷ 87², Volumen und Gewicht ÷ 87³.":
        "At 1:87: areas ÷ 87², volume and weight ÷ 87³.",
    "Der Tagerechner zählt Tage zwischen zwei Daten, rechnet ein Datum plus Tage und zeigt Arbeitstage und Wochentag. Ob der letzte Tag mitzählt, entscheidest du selbst, genau da entstehen die meisten Fehler.":
        "The day calculator counts days between two dates, adds days to a date and shows working days and the weekday. Whether the last day counts is your choice, that is where most mistakes happen.",
    "Ein Schlafzyklus dauert im Schnitt 90 Minuten. Wachst du am Ende eines Zyklus auf, fühlst du dich frischer als mitten darin. Der Rechner zeigt dir die passenden Zeiten zum Einschlafen und Aufwachen.":
        "One sleep cycle lasts 90 minutes on average. Waking at the end of a cycle feels fresher than waking in the middle. The calculator shows the right times to fall asleep and wake up.",
    "Was vom Gehalt wirklich übrig bleibt? Bei 3.500 € brutto im Monat sind es 2.333,25 € netto (Steuerklasse I, kinderlos, ohne Kirche), der Rest geht für Lohnsteuer und Sozialabgaben weg. Gerechnet nach dem amtlichen Programmablaufplan 2026, im Standardfall wie auf deiner Lohnabrechnung.":
        "What is really left of your salary? At €3,500 gross per month it is €2,333.25 net (tax class I, no children, no church tax), the rest goes to wage tax and social contributions. Calculated with the official 2026 payroll procedure, in the standard case like your payslip.",
    "Der Kinderfreibetrag senkt nur Solidaritätszuschlag und Kirchensteuer, nicht die Lohnsteuer. Kindergeld (259 € pro Kind, 2026) kommt extra dazu, es ist hier nicht drin.":
        "The child allowance only lowers the solidarity surcharge and church tax, not wage tax. Child benefit (€259 per child, 2026) comes on top, it is not included here.",
    "Minijob und Jobcenter: was wird angerechnet?":
        "Mini-job and Jobcenter: what is counted?",
    "Bekommst du Grundsicherungsgeld (früher Bürgergeld), zählt der Minijob als Einkommen. Die ersten 100 € im Monat bleiben frei und werden nicht angerechnet. Darüber steigt dein Freibetrag mit dem Verdienst, du behältst also immer einen Teil. Wie viel insgesamt herauskommt, schätzt der":
        "If you receive Grundsicherungsgeld (formerly Bürgergeld), the mini-job counts as income. The first €100 per month stays free and is not counted. Above that your allowance rises with earnings, so you always keep part of it. The",
    "Höchststunden je Stundenlohn, 2026 und 2027 · Stand: 20. Dezember 2026":
        "Maximum hours by hourly wage, 2026 and 2027 · As of 20 December 2026",
    "Maßstab 1:100 berechnen: 1 cm auf dem Plan sind 1 m in echt. Grundrisse und Baupläne: 1 cm auf dem Plan ist genau 1 m auf der Baustelle.":
        "Calculate scale 1:100: 1 cm on the plan is 1 m in real life. Floor plans and building plans: 1 cm on the plan is exactly 1 m on site.",
    "Maßstab 1:100 Grundriss & Bauplan berechnen":
        "Scale 1:100 floor plan & building plan calculator",
    "Maßstab 1:10.000 berechnen: 1 cm auf der Karte sind 100 m in echt, 4 cm sind 400 m. Maßstab umrechnen mit Rechner, Tabelle und Beispielen zur DTK10.":
        "Calculate scale 1:10,000: 1 cm on the map is 100 m in real life, 4 cm is 400 m. Convert the scale with calculator, table and examples for the DTK10.",
    "Übersicht zu dieser Seite öffnen: Maßstab 1:10.000. Für topografische Übersichtskarten (DTK10).":
        "Open overview of this page: Scale 1:10,000. For topographic overview maps (DTK10).",
    "Maßstab 1:500 berechnen: 1 cm auf dem Plan sind 5 m in echt. Lageplan und Bebauungsplan lesen: Grundstück, Straßen, Plätze und Baufelder.":
        "Calculate scale 1:500: 1 cm on the plan is 5 m in real life. Read site plans and development plans: plot, streets, squares and building plots.",
    "Maßstab 1:500 Lageplan & Bebauungsplan berechnen":
        "Scale 1:500 site plan & development plan calculator",
    "Eine Länge teilt sich durch 87. Eine Fläche aber durch 87 mal 87 - und ein Gewicht sogar durch 87 mal 87 mal 87. Darum wiegt ein Modell so wenig, obwohl es genauso aussieht wie das Original. Fläche ÷ 87² · Gewicht ÷ 87³":
        "A length divides by 87. An area divides by 87 times 87, and a weight even by 87 times 87 times 87. That is why a model weighs so little although it looks just like the original. Area ÷ 87² · weight ÷ 87³",
    "Was ist ein Maßstab? Er sagt, wie klein die echte Welt auf Papier ist: Bei 1:100 sind 1 cm auf dem Plan 1 m in echt. Die 3 Arten, einfach erklärt.":
        "What is a scale? It says how small the real world is on paper: at 1:100, 1 cm on the plan is 1 m in real life. The 3 types, simply explained.",
    "Grundsicherungsgeld-Rechner": "Grundsicherungsgeld calculator",
    ", den Bescheid macht das Jobcenter.":
        " estimates the total, the Jobcenter makes the decision.",
}
# dynamic result-context strings per scale page
for page in sorted((ROOT / "massstabsrechner").glob("*-zu-*/index.html")):
    t = page.read_text(encoding="utf-8")
    m = re.search(r'id="result-context">([^<]+)</p>', t)
    m2 = re.search(r'id="result-also">([^<]+)</p>', t)
    if m:
        s = m.group(1)
        en = (s.replace("auf dem Plan", "on the plan")
               .replace("auf der Karte", "on the map")
               .replace("sind bei", "at")
               .replace("in echt", "in real life is")
               .replace(" lang.", " long."))
        # German decimal comma to English point in numbers
        en = re.sub(r"(\d),(\d)", r"\1.\2", en)
        en = en.replace("1:10.000", "1:10,000").replace("1:25.000", "1:25,000") \
               .replace("1:50.000", "1:50,000").replace("1:100.000", "1:100,000") \
               .replace("1:200.000", "1:200,000").replace("1:2.000", "1:2,000") \
               .replace("1:2.500", "1:2,500").replace("1:5.000", "1:5,000") \
               .replace("1:1.000", "1:1,000")
        new_entries.setdefault(s, en)
    if m2:
        s = m2.group(1)
        en = re.sub(r"(\d),(\d)", r"\1.\2",
                    s.replace("Das sind auch:", "That is also:"))
        en = re.sub(r"(\d)\.(\d{3}) ", r"\1,\2 ", en)
        new_entries.setdefault(s, en)
added = 0
for k, v in new_entries.items():
    if k not in d:
        d[k] = v
        added += 1
dict_path.write_text(json.dumps(d, ensure_ascii=False,
                                separators=(",", ":")) + "\n",
                     encoding="utf-8")
print("EN dict entries added", added, "total", len(d))
