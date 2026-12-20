#!/usr/bin/env python3
"""SEO recovery 2026-12-20 (experiments): GSC-evidence fixes.
Homepage categories, dead scale anchors, CTR titles/descriptions for
priority pages, contextual links to 1:10000 / 1:2000, sitemap lastmod.
Idempotent: already-applied replacements are skipped."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
def edit(rel, pairs):
    p = ROOT / rel; h = p.read_text(encoding="utf-8"); orig = h
    for old, new in pairs:
        if new and new in h: continue
        if old in h: h = h.replace(old, new)
        elif new: raise SystemExit(f"MISSING in {rel}: {old[:80]}")
    if h != orig: p.write_text(h, encoding="utf-8"); print("edited", rel)

# 1 Homepage categories: Minijob + Stundenlohn into Geld & Finanzen (17/17)
edit("index.html", [(
 '<li><a href="buergergeld-rechner/">Grundsicherungsgeld-Rechner</a></li>',
 '<li><a href="buergergeld-rechner/">Grundsicherungsgeld-Rechner</a></li>\n'
 '              <li><a href="minijob-rechner/">Minijob-Rechner</a></li>\n'
 '              <li><a href="stundenlohn-rechner/">Stundenlohn-Rechner</a></li>')])

# 2 Dead anchors on 35 numeric scale pages + 404
for d in sorted((ROOT/"massstabsrechner").glob("*/index.html")):
    if d.parent.name == "modellbau": continue
    edit(str(d.relative_to(ROOT)), [
        ('<a href="#beispiele">Beispiele</a>', '<a href="#rechenbeispiele">Beispiele</a>'),
        ('<a href="#tabelle">Tabelle</a>', '<a href="#laengen">Tabelle</a>')])
edit("404.html", [('        <a href="#fragen">Fragen</a>\n', '')])
# Generator: fix inherited hub nav anchors on regeneration
edit("massstabsrechner/work/build_scale_pages.py", [(
 "    html = rep(html, '<a class=\"header-cta\" href=\"../kontakt.html\">Kontakt</a>',",
 "    html = html.replace('<a href=\"#beispiele\">Beispiele</a>', '<a href=\"#rechenbeispiele\">Beispiele</a>')\n"
 "    html = html.replace('<a href=\"#tabelle\">Tabelle</a>', '<a href=\"#laengen\">Tabelle</a>')\n"
 "    html = rep(html, '<a class=\"header-cta\" href=\"../kontakt.html\">Kontakt</a>',")])

# 3 CTR titles/descriptions (query evidence: dotted variants, berechnen intent)
edit("massstabsrechner/1-zu-10000/index.html", [
 ("Maßstab 1:10000 Übersichtskarte berechnen | maßklar",
  "Maßstab 1:10.000 berechnen: 1 cm = 100 m | maßklar"),
 ("Maßstab 1:10000 berechnen: 1 cm auf der Karte sind 100 m in echt. Topografische Übersichtskarten: Wege, Orte und Höhen im großen Überblick.",
  "Maßstab 1:10.000 berechnen: 1 cm auf der Karte sind 100 m in echt, 4 cm sind 400 m. Mit Rechner, Tabelle und Beispielen zur DTK10.")])
edit("massstabsrechner/1-zu-2000/index.html", [
 ("Maßstab 1:2000 Übersichtsplan berechnen | maßklar",
  "Maßstab 1:2.000 berechnen: 1 cm = 20 m | maßklar"),
 ("Maßstab 1:2000 berechnen: 1 cm auf dem Plan sind 20 m in echt. Übersichtspläne und Erschließung: ganze Quartiere auf einem Blatt Papier.",
  "Maßstab 1:2.000 berechnen: 1 cm auf dem Plan sind 20 m in echt, 5 cm sind 100 m. Mit Rechner, Tabelle und Beispielen zum Übersichtsplan.")])
edit("tage-rechner/index.html", [
 ("Tagesrechner: Tage zwischen zwei Daten zählen | maßklar",
  "Tage-Rechner: Tage zwischen zwei Daten zählen | maßklar"),
 ("Tagesrechner: Tage zwischen zwei Daten zählen oder ein Datum plus Tage rechnen",
  "Tage-Rechner: Tage zwischen zwei Daten zählen oder ein Datum plus Tage rechnen")])
edit("quadratmeter-rechner/index.html", [
 ("Quadratmeter-Rechner: m² für Zimmer &amp; Boden | maßklar",
  "Quadratmeter berechnen: m²-Rechner für Zimmer | maßklar"),
 ("Quadratmeter-Rechner: m² für Zimmer & Boden | maßklar",
  "Quadratmeter berechnen: m²-Rechner für Zimmer | maßklar")])

# 4 Contextual links to weak-indegree priority scale pages
edit("massstabsrechner/index.html", [(
 'Mehr dazu: <a href="../ratgeber/grundriss-massstab-berechnen/">Grundriss-Maßstab lesen</a> und <a href="../ratgeber/kartenmassstab-luftlinie-berechnen/">Luftlinie auf der Karte</a>.',
 'Mehr dazu: <a href="../ratgeber/grundriss-massstab-berechnen/">Grundriss-Maßstab lesen</a> und <a href="../ratgeber/kartenmassstab-luftlinie-berechnen/">Luftlinie auf der Karte</a>. Einzelne Maßstäbe: <a href="1-zu-10000/">Maßstab 1:10.000</a> und <a href="1-zu-2000/">Maßstab 1:2.000</a>.')])
edit("ratgeber/was-ist-ein-massstab/index.html", [(
 'Für die Schule gibt es <a href="../massstab-uebungen-mit-loesungen/">Übungsaufgaben mit Lösungsweg</a>,',
 'Für die Schule gibt es <a href="../massstab-uebungen-mit-loesungen/">Übungsaufgaben mit Lösungsweg</a>. Zwei Maßstäbe einzeln erklärt: <a href="../../massstabsrechner/1-zu-10000/">Maßstab 1:10.000</a> und <a href="../../massstabsrechner/1-zu-2000/">Maßstab 1:2.000</a>,')])

# 5 Sitemap: lastmod for changed pages + messfehler consistency
sm = ROOT/"sitemap.xml"; s = sm.read_text(encoding="utf-8")
for url in ["https://massklar-rechner.de/", "https://massklar-rechner.de/massstabsrechner/",
 "https://massklar-rechner.de/massstabsrechner/1-zu-10000/",
 "https://massklar-rechner.de/massstabsrechner/1-zu-2000/",
 "https://massklar-rechner.de/ratgeber/was-ist-ein-massstab/",
 "https://massklar-rechner.de/tage-rechner/",
 "https://massklar-rechner.de/quadratmeter-rechner/"]:
    s = re.sub(r'(<loc>'+re.escape(url)+r'</loc>\s*<lastmod>)[^<]+', r'\g<1>2026-12-20', s)
sm.write_text(s, encoding="utf-8"); print("sitemap lastmod updated")

# 6 EN dictionary for new strings
dp = ROOT/"assets/lang-en.json"; d = json.loads(dp.read_text(encoding="utf-8"))
new = {
 "Maßstab 1:10.000 berechnen: 1 cm = 100 m | maßklar": "Scale 1:10,000 calculator: 1 cm = 100 m | maßklar",
 "Maßstab 1:10.000 berechnen: 1 cm auf der Karte sind 100 m in echt, 4 cm sind 400 m. Mit Rechner, Tabelle und Beispielen zur DTK10.":
  "Calculate scale 1:10,000: 1 cm on the map is 100 m in real life, 4 cm is 400 m. With calculator, table and DTK10 examples.",
 "Maßstab 1:2.000 berechnen: 1 cm = 20 m | maßklar": "Scale 1:2,000 calculator: 1 cm = 20 m | maßklar",
 "Maßstab 1:2.000 berechnen: 1 cm auf dem Plan sind 20 m in echt, 5 cm sind 100 m. Mit Rechner, Tabelle und Beispielen zum Übersichtsplan.":
  "Calculate scale 1:2,000: 1 cm on the plan is 20 m in real life, 5 cm is 100 m. With calculator, table and overview-plan examples.",
 "Tage-Rechner: Tage zwischen zwei Daten zählen | maßklar": "Days calculator: count days between two dates | maßklar",
 "Tage-Rechner: Tage zwischen zwei Daten zählen oder ein Datum plus Tage rechnen – mit Wochen, Arbeitstagen und Wochentag. Kostenlos, ohne Anmeldung.":
  "Days calculator: count days between two dates or add days to a date - with weeks, working days and weekday. Free, no sign-up.",
 "Quadratmeter berechnen: m²-Rechner für Zimmer | maßklar": "Calculate square metres: m² calculator for rooms | maßklar",
 ". Einzelne Maßstäbe:": ". Individual scales:",
 ". Zwei Maßstäbe einzeln erklärt:": ". Two scales explained individually:",
}
added = [k for k,v in new.items() if d.get(k) != v]
for k,v in new.items(): d[k] = v
dp.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":"))+"\n", encoding="utf-8")
print("EN dict entries set:", len(added))
