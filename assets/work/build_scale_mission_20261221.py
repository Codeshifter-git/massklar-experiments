#!/usr/bin/env python3
"""Mission 2026-12-21: Maßstab calculator decimal precision + factual/source fixes.
Experiments only. Idempotent targeted edits; scale pages are generated copies,
so every page edit is mirrored in massstabsrechner/work/build_scale_pages.py DATA.
Restore point: commit 252661f.
"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]

OLD_FMT = '''const formatNumber = new Intl.NumberFormat("de-DE", { maximumSignificantDigits: 8 });'''
NEW_FMT = '''// Display rounding only (2026-12-21): 6,67 cm, not 6,6666667 cm.
// Math underneath keeps full precision; only the shown text is rounded.
const formatSmall = new Intl.NumberFormat("de-DE", { maximumSignificantDigits: 3 });
const formatByDigits = {
  0: new Intl.NumberFormat("de-DE", { maximumFractionDigits: 0 }),
  1: new Intl.NumberFormat("de-DE", { maximumFractionDigits: 1 }),
  2: new Intl.NumberFormat("de-DE", { maximumFractionDigits: 2 }),
  3: new Intl.NumberFormat("de-DE", { maximumFractionDigits: 3 }),
  5: new Intl.NumberFormat("de-DE", { maximumFractionDigits: 5 }),
};
const LENGTH_DIGITS = { mm: 1, cm: 2, m: 2, km: 3, in: 2, ft: 2, yd: 2, mi: 3, nmi: 3 };
const AREA_DIGITS = { "cm2": 2, "m2": 2, "km2": 5, "in2": 2, "ft2": 2 };'''

OLD_FORMAT_FN = '''function format(value) { return formatNumber.format(value); }'''
NEW_FORMAT_FN = '''function format(value, digits) {
  const d = digits == null ? 2 : digits;
  // Tiny values must not round to "0": below 0,01 keep 3 significant digits.
  if (value !== 0 && Math.abs(value) < 0.01) return formatSmall.format(value);
  return formatByDigits[d].format(value);
}
// Field write-back keeps 8 significant digits for precision, but in German
// notation: "1,234" must not come back as "1.234" (= 1234 when re-parsed).
function fieldValue(x) { return String(Number(x.toPrecision(8))).replace(".", ","); }'''

OLD_FL = '''function formatLength(meters, preferredUnit) {
  return `${format(meters / unitInMeters[preferredUnit])} ${preferredUnit}`;
}'''
NEW_FL = '''function formatLength(meters, preferredUnit) {
  return `${format(meters / unitInMeters[preferredUnit], LENGTH_DIGITS[preferredUnit])} ${preferredUnit}`;
}'''

def patch_js(path):
    t = path.read_text(encoding="utf-8")
    orig = t
    if OLD_FMT in t:
        t = t.replace(OLD_FMT, NEW_FMT)
    if OLD_FORMAT_FN in t:
        t = t.replace(OLD_FORMAT_FN, NEW_FORMAT_FN)
    if OLD_FL in t and "modellbau" not in str(path):
        t = t.replace(OLD_FL, NEW_FL)
    # area digits
    t = t.replace('return `${format(m2 / areaInM2[unit])} ${areaLabels[unit]}`;',
                  'return `${format(m2 / areaInM2[unit], AREA_DIGITS[unit])} ${areaLabels[unit]}`;')
    # write-backs -> German comma
    t = re.sub(r'String\(Number\((\(.+?\))\.toPrecision\(8\)\)\)',
               r'fieldValue(\1)', t)
    if t != orig:
        path.write_text(t, encoding="utf-8")
        return True
    return False

def main():
    changed = []
    js_files = [ROOT/"massstabsrechner/app.js", ROOT/"massstabsrechner/modellbau/app.js"]
    js_files += sorted(ROOT.glob("massstabsrechner/*/app.js"))
    seen = set()
    for p in js_files:
        if p in seen: continue
        seen.add(p)
        if patch_js(p): changed.append(str(p.relative_to(ROOT)))
    print(f"JS patched: {len(changed)}")
    patch_content()
    patch_en()
    patch_content2()
    for c in changed: print(" ", c)


# --- Content fixes (verified 2026-12-21 against official sources) ---
ADV = "https://www.adv-online.de/de/produkte/amtliche-topographische-karten-der-bundesrepublik-deutschland"
ABK_URL = "https://www.bezreg-koeln.nrw.de/geobasis-nrw/produkte-und-dienste/liegenschaftskataster/aktuelles-liegenschaftskataster/amtliche-basiskarte"
DGK5_URL = "https://www.bezreg-koeln.nrw.de/geobasis-nrw/produkte-und-dienste/topographische-karten/historische-topographische-karten/1937-2016"
SACHSEN_URL = "https://www.revosax.sachsen.de/vorschrift/17353.3"

SOURCES_OLD = '<section class="quellen"><div class="quellen-panel"><h2 id="quellen">Quellen</h2><p>Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455.</p><p><a href="https://www.din.de/" rel="noopener">DIN, Deutsches Institut für Normung</a></p></div></section>'
def sources_html(text, links):
    a = " · ".join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in links)
    return f'<section class="quellen"><div class="quellen-panel"><h2 id="quellen">Quellen</h2><p>{text}</p><p>{a}</p></div></section>'

DIN_LINK = ("DIN, Deutsches Institut für Normung", "https://www.din.de/")
ADV_LINK = ("AdV, Amtliche Topographische Karten", ADV)
MAP_SLUGS = {"1-zu-10000","1-zu-25000","1-zu-50000","1-zu-100000","1-zu-200000"}
BUILD_SLUGS = {"1-zu-100","1-zu-500"}

REPLACEMENTS = [
 # 1:5000 ABK/DGK5: NRW context, not universal (Geobasis NRW official pages)
 ("Früher war die Deutsche Grundkarte (DGK5) das amtliche topografische Basiskartenwerk in diesem Maßstab, heute ist es die Amtliche Basiskarte (ABK), ebenfalls 1:5000.",
  "In Nordrhein-Westfalen war die Deutsche Grundkarte (DGK5) bis Februar 2016 das topografische Basiskartenwerk in diesem Maßstab. Dort hat sie die Amtliche Basiskarte (ABK) abgelöst, ebenfalls 1:5000. Andere Bundesländer führen eigene Kartenwerke, die ABK ist kein deutschlandweites Produkt."),
 ("Die ABK ist die amtliche topografische Basiskarte im Maßstab 1:5000.",
  "Die ABK ist die amtliche topografische Basiskarte im Maßstab 1:5000 in Nordrhein-Westfalen."),
 # 1:10000 DTK10 not nationwide (AdV: nicht flächendeckend, full only eastern states)
 ("Die Digitale Topographische Karte 1:10.000 (DTK10) ist das amtliche Kartenwerk in diesem Maßstab.",
  "Die Digitale Topographische Karte 1:10.000 (DTK10) ist ein amtliches Kartenwerk in diesem Maßstab. Flächendeckend gibt es sie nur in den östlichen Bundesländern, nicht in ganz Deutschland."),
 # 1:25000 TK25 not most detailed; unverified Bayern sheet count/size removed
 ("1:25.000 ist der Maßstab der Wanderkarten, die TK25 ist die detaillierteste amtliche Karte in Deutschland.",
  "1:25.000 ist der Maßstab der Wanderkarten. Die TK25 zeigt Wege und Gelände sehr genau, noch genauere amtliche Karten gibt es in größeren Maßstäben wie 1:10.000 oder 1:5.000."),
 ("In Bayern stellen 237 Blätter die ganze Fläche dar, und ein Blatt deckt etwa 21 km × 22 km ab, genug für eine Tageswanderung mit allem drumherum.",
  "Ein Kartenblatt deckt ein Gebiet ab, das für eine Tageswanderung mit allem drumherum reicht."),
 # 1:100 overclaims softened; state rule example in sources
 ("1:100 ist der Maßstab, in dem die meisten Häuser geplant werden.",
  "1:100 ist ein üblicher Maßstab, in dem Häuser geplant werden."),
 ("Bauanträge enthalten fast immer Grundrisse in 1:100, weil das Bauamt damit arbeiten kann, ohne dass der Plan riesig wird.",
  "Bauzeichnungen werden oft in 1:100 gezeichnet. Manche Bauvorlagenverordnungen verlangen für Bauzeichnungen einen Maßstab nicht kleiner als 1:100, zum Beispiel in Sachsen."),
]

def patch_content():
    changed = []
    pages = sorted(ROOT.glob("massstabsrechner/*/index.html"))
    for p in pages:
        slug = p.parent.name
        t = p.read_text(encoding="utf-8"); orig = t
        for old, new in REPLACEMENTS:
            t = t.replace(old, new)
        if SOURCES_OLD in t:
            if slug == "1-zu-5000":
                t = t.replace(SOURCES_OLD, sources_html(
                    "Die Amtliche Basiskarte (ABK) und die frühere Deutsche Grundkarte (DGK5) beschreibt Geobasis NRW für Nordrhein-Westfalen. Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455.",
                    [("Geobasis NRW, Amtliche Basiskarte", ABK_URL),
                     ("Geobasis NRW, Deutsche Grundkarte DGK5", DGK5_URL), DIN_LINK]))
            elif slug in MAP_SLUGS:
                t = t.replace(SOURCES_OLD, sources_html(
                    "Die amtlichen topografischen Karten DTK10 bis DTK100 beschreibt die Arbeitsgemeinschaft der Vermessungsverwaltungen der Länder (AdV). Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455.",
                    [ADV_LINK, DIN_LINK]))
            elif slug in BUILD_SLUGS:
                t = t.replace(SOURCES_OLD, sources_html(
                    "Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455. Ein Beispiel für Bauzeichnungen und Lagepläne ist die sächsische Bauvorlagenverordnung.",
                    [DIN_LINK, ("REVOSax, Bauvorlagenverordnung Sachsen", SACHSEN_URL)]))
            else:
                t = t.replace(SOURCES_OLD, sources_html(
                    "Empfohlene Maßstäbe für technische Zeichnungen nennt die Norm DIN ISO 5455.",
                    [DIN_LINK]))
        if t != orig:
            p.write_text(t, encoding="utf-8"); changed.append(slug)
    # mirror text fixes in generator DATA (future regeneration keeps them)
    gen = ROOT/"massstabsrechner/work/build_scale_pages.py"
    g = gen.read_text(encoding="utf-8"); gorig = g
    for old, new in REPLACEMENTS:
        g = g.replace(old, new)
    if g != gorig:
        gen.write_text(g, encoding="utf-8"); changed.append("generator")
    print("Content patched:", changed)


EN_ADDITIONS = {
 "Empfohlene Maßstäbe für technische Zeichnungen nennt die Norm DIN ISO 5455.":
  "The DIN ISO 5455 standard lists recommended scales for technical drawings.",
 "1:100 ist ein üblicher Maßstab, in dem Häuser geplant werden. Ein Haus von 10 m × 8 m ist auf dem Plan 10 cm × 8 cm groß, das passt auf ein A4-Blatt, und man sieht trotzdem jedes Zimmer.":
  "1:100 is a common scale for planning houses. A house of 10 m × 8 m is 10 cm × 8 cm on the plan, which fits on an A4 sheet, and you can still see every room.",
 "Bauzeichnungen werden oft in 1:100 gezeichnet. Manche Bauvorlagenverordnungen verlangen für Bauzeichnungen einen Maßstab nicht kleiner als 1:100, zum Beispiel in Sachsen.":
  "Building drawings are often drawn at 1:100. Some building submission regulations require a scale no smaller than 1:100 for building drawings, for example in Saxony.",
 "Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455. Ein Beispiel für Bauzeichnungen und Lagepläne ist die sächsische Bauvorlagenverordnung.":
  "Scales in technical drawings are governed by the DIN ISO 5455 standard. One example for building drawings and site plans is the Saxon building submission regulation.",
 "1:10.000 ist der Maßstab der topografischen Übersichtskarten: Die Digitale Topographische Karte 1:10.000 (DTK10) ist ein amtliches Kartenwerk in diesem Maßstab. Flächendeckend gibt es sie nur in den östlichen Bundesländern, nicht in ganz Deutschland.":
  "1:10,000 is the scale of topographic overview maps: the Digital Topographic Map 1:10,000 (DTK10) is an official map series at this scale. It only covers the eastern federal states completely, not all of Germany.",
 "Die amtlichen topografischen Karten DTK10 bis DTK100 beschreibt die Arbeitsgemeinschaft der Vermessungsverwaltungen der Länder (AdV). Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455.":
  "The official topographic maps DTK10 to DTK100 are described by the Working Committee of the Surveying Authorities of the States (AdV). Scales in technical drawings are governed by the DIN ISO 5455 standard.",
 "1:25.000 ist der Maßstab der Wanderkarten. Die TK25 zeigt Wege und Gelände sehr genau, noch genauere amtliche Karten gibt es in größeren Maßstäben wie 1:10.000 oder 1:5.000. Auf ihr sieht man einzelne Häuser, Feldwege und sogar kleine Bäche, weil 1 cm auf der Karte nur 250 m in der Natur sind.":
  "1:25,000 is the scale of hiking maps. The TK25 shows paths and terrain in great detail, and even more detailed official maps exist at larger scales such as 1:10,000 or 1:5,000. You can see individual houses, field paths and even small streams, because 1 cm on the map is only 250 m in nature.",
 "Die Karte zeigt auch Höhenlinien, damit man sieht, ob es bergauf oder bergab geht. Ein Kartenblatt deckt ein Gebiet ab, das für eine Tageswanderung mit allem drumherum reicht.":
  "The map also shows contour lines, so you can see whether it goes uphill or downhill. One map sheet covers an area that is enough for a day hike with everything around it.",
 "Die ABK ist die amtliche topografische Basiskarte im Maßstab 1:5000 in Nordrhein-Westfalen. Sie zeigt Häuser, Straßen, Flurstücke und Grundstücksgrenzen so genau, dass man sie für Pläne und Anträge nutzen kann. Früher gab es dafür die Deutsche Grundkarte DGK5, in Nordrhein-Westfalen wurde sie im Februar 2016 von der ABK abgelöst.":
  "The ABK is the official topographic base map at a scale of 1:5000 in North Rhine-Westphalia. It shows houses, streets, parcels and property boundaries precisely enough to use it for plans and applications. Before that there was the Deutsche Grundkarte DGK5, which the ABK replaced in North Rhine-Westphalia in February 2016.",
 "1:5000 ist der klassische Kartenmaßstab für Grundkarten, Liegenschaftskarten und Stadtpläne. In Nordrhein-Westfalen war die Deutsche Grundkarte (DGK5) bis Februar 2016 das topografische Basiskartenwerk in diesem Maßstab. Dort hat sie die Amtliche Basiskarte (ABK) abgelöst, ebenfalls 1:5000. Andere Bundesländer führen eigene Kartenwerke, die ABK ist kein deutschlandweites Produkt.":
  "1:5000 is the classic map scale for base maps, cadastral maps and city maps. In North Rhine-Westphalia, the Deutsche Grundkarte (DGK5) was the topographic base map series at this scale until February 2016. There it was replaced by the Amtliche Basiskarte (ABK), also 1:5000. Other federal states run their own map series, the ABK is not a Germany-wide product.",
 "Die Amtliche Basiskarte (ABK) und die frühere Deutsche Grundkarte (DGK5) beschreibt Geobasis NRW für Nordrhein-Westfalen. Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455.":
  "The Amtliche Basiskarte (ABK) and the former Deutsche Grundkarte (DGK5) are described by Geobasis NRW for North Rhine-Westphalia. Scales in technical drawings are governed by the DIN ISO 5455 standard.",
 "1:100 ist ein üblicher Maßstab, in dem Häuser geplant werden. Ein Haus von 10 m × 8 m ist auf dem Plan 10 cm × 8 cm groß, das passt auf ein A4-Blatt, und man sieht trotzdem":
  "1:100 is a common scale for planning houses. A house of 10 m × 8 m is 10 cm × 8 cm on the plan, which fits on an A4 sheet, and you can still see",
}
def patch_en():
    import json
    p = ROOT/"assets/lang-en.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d.update(EN_ADDITIONS)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1)+"\n", encoding="utf-8")
    print("EN entries:", len(d))


REPLACEMENTS2 = [
 ("Tipp: Ein Bebauungsplan ist kein Lageplan, er ist ein Gesetz. Er legt fest, was auf einem Grundstück gebaut werden darf: wie hoch, wie groß, wo genau. Die Linien auf dem Plan sind verbindlich, und wer dagegen baut, riskiert den Abriss.",
  "Tipp: Ein Bebauungsplan ist kein Lageplan, er ist eine Satzung der Gemeinde. Er legt fest, was auf einem Grundstück gebaut werden darf: wie hoch, wie groß, wo genau. Die Festsetzungen sind verbindlich, Ausnahmen sind nur in engen Grenzen möglich."),
 ("Alles, was du bauen willst, muss innerhalb dieser Linie liegen.",
  "Hauptgebäude müssen in der Regel innerhalb dieser Linie liegen."),
 ("Auch Stadtpläne und Übersichtskarten von Stadtteilen nutzen 1:1000, weil man dort noch einzelne Häuser sieht, aber schon ein ganzes Viertel überblickt.",
  "Auch die Liegenschaftskarte und die Flurkarte nutzen oft 1:1000, weil man dort einzelne Häuser und Flurstücke sieht, aber schon ein ganzes Viertel überblickt."),
 ("Dazu kommen Liegenschafts- und Katasterkarten mit Flurstücken, Gebäuden und Grundstücksgrenzen, Stadtpläne und Übersichtspläne von Ortsteilen, Quartieren und Gewerbegebieten, Flächennutzungspläne der Gemeinden und Forst- und Landwirtschaft mit Übersichtskarten von Wald-, Acker- und Weideflächen.",
  "Dazu kommen Übersichtspläne von Ortsteilen, Quartieren und Gewerbegebieten und Flächennutzungspläne der Gemeinden. Die Liegenschaftskarte selbst hat meist einen größeren Maßstab, oft 1:1000 oder 1:2000."),
 ("Ein Kartenblatt deckt ein Gebiet ab, das für eine Tageswanderung mit allem drumherum reicht.",
  "In Bayern decken 237 Blätter der ATK25 das ganze Land ab, ein Blatt zeigt etwa 21 km × 22 km. Das reicht für eine Tageswanderung mit allem drumherum."),
 ("Dazu kommen Regional- und Flächennutzungsplanung über mehrere Gemeinden, Wander- und Radkarten, wenn 1:25.000 zu grob ist und du mehr Details sehen willst, Forst- und Landwirtschaft mit Übersichtskarten großer Wald- und Bewirtschaftungsflächen und Hochwasser- und Gefahrenkarten auf regionaler Ebene.",
  "Dazu kommen Regional- und Flächennutzungsplanung über mehrere Gemeinden und in Bayern Hochwasser-Gefahrenkarten in diesem Maßstab. Auch Wander- und Radkarten nutzen 1:10.000, wenn 1:25.000 zu grob ist."),
 ("Sie zeigt jeden Weg und jedes Haus, dafür brauchst du für eine lange Tour mehrere Blätter.",
  "Sie zeigt viele Wege und Häuser genauer, dafür brauchst du für eine lange Tour mehrere Blätter."),
 ("Ja, die meisten Bundesländer zeigen ihre DTK10 kostenlos in ihrem Geoportal im Internet.",
  "In mehreren Bundesländern kannst du die DTK10 im Geoportal im Internet ansehen, ob kostenlos, hängt vom Land ab."),
 ("Radfernwege sind auf der Karte als eigene Routen eingezeichnet, oft mit Namen und Wegweisern am Rand. Sie laufen meist auf ruhigen Wegen und kleinen Straßen, nicht auf großen Bundesstraßen. Folge der Route von Ort zu Ort, die Karte zeigt dir jeden Abzweig.",
  "Ob ein Radfernweg eingezeichnet ist, hängt von der Kartenausgabe ab. Prüfe die Legende deiner Karte und plane die Route von Ort zu Ort."),
 ("Dazu kommen Straßen- und Autokarten und Motorradkarten, Radfernwege und Tourenplanung über größere Distanzen mit mehrtägigen Etappen, Regional- und Landesplanung mit Verwaltungs- und Zuständigkeitskarten und Übersichten ganzer Landkreise und thematische Karten, zum Beispiel Geologie, Boden, Klima und Naturschutz.",
  "Dazu kommen Tourenplanung über größere Distanzen mit mehrtägigen Etappen und Übersichten ganzer Landkreise. In Bayern zeigt die ATK100 auch Radrouten des Bayernnetzes."),
 ("Zum Wandern ist 1:100.000 nicht geeignet: Die Karte ist zu grob, Pfade und Wegmarkierungen fehlen.",
  "Zum Wandern ist 1:100.000 meist zu grob: Viele kleine Pfade und Wegmarkierungen fehlen."),
 ("ATK100 ist der bayerische Name für die gleiche Karte, die im Rest von Deutschland DTK100 heißt. Die DTK100 kommt vom Bundesamt für Kartographie und Geodäsie, die ATK100 von der bayerischen Vermessungsverwaltung.",
  "ATK100 ist die gedruckte amtliche topografische Karte 1:100.000 in Bayern. DTK100 ist die digitale Karte in diesem Maßstab, ihre Daten kommen von den Vermessungsverwaltungen der Länder."),
]
def patch_content2():
    changed=[]
    for p in sorted(ROOT.glob("massstabsrechner/*/index.html")):
        t=p.read_text(encoding="utf-8"); orig=t
        for old,new in REPLACEMENTS2: t=t.replace(old,new)
        if t!=orig: p.write_text(t,encoding="utf-8"); changed.append(p.parent.name)
    gen=ROOT/"massstabsrechner/work/build_scale_pages.py"
    g=gen.read_text(encoding="utf-8"); go=g
    for old,new in REPLACEMENTS2: g=g.replace(old,new)
    if g!=go: gen.write_text(g,encoding="utf-8"); changed.append("generator")
    print("Content2 patched:",changed)

if __name__ == "__main__":
    main()
