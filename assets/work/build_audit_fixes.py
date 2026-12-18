#!/usr/bin/env python3
"""Audit fixes 2026-12-18: tool diagrams, Fazit/Quellen naming, long
paragraphs, UI glyphs to inline SVG, workshop title/links, sources.
Idempotent. Experiments only, no commit."""
import html as htmlmod
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
ASSETS = BASE / "assets"

# --- descriptive diagrams: 2 per tool, money pages first ---
# (path, [(title, [3 box labels], caption), (title, [3 bar labels], caption)])
TOOLS = [
 ("brutto-netto-rechner", [("Vom Brutto zum Netto", ["Brutto", "Steuern und Abgaben", "Netto"], "Vom Brutto gehen erst Steuern und Abgaben ab. Was übrig bleibt, ist dein Netto."),
   ("Wohin das Geld geht", ["Lohnsteuer", "Sozialabgaben", "Netto auf dem Konto"], "Drei Blöcke, ein Gehalt. Der letzte Block landet auf deinem Konto.")]),
 ("buergergeld-rechner", [("So setzt sich der Bedarf zusammen", ["Regelsatz", "Miete und Heizung", "Gesamtbedarf"], "Regelsatz plus Miete und Heizung. Das ist der Bedarf, den das Amt prüft."),
   ("Einkommen wird angerechnet", ["Verdienst", "Freibetrag bleibt", "Rest wird abgezogen"], "Nicht jeder Euro zählt voll. Ein Teil bleibt als Freibetrag bei dir.")]),
 ("kreditrechner", [("So entsteht deine Rate", ["Kreditsumme", "Zins und Laufzeit", "Monatsrate"], "Summe, Zins und Laufzeit zusammen ergeben deine Monatsrate."),
   ("Rate oder Gesamtkosten", ["Monatsrate", "Zinsen gesamt", "Rückzahlung gesamt"], "Kleine Rate klingt gut. Schau dir auch die Zinsen gesamt an.")]),
 ("steuerklassenrechner", [("Steuerklasse wirkt nur monatlich", ["Klasse wählen", "Lohnsteuer im Monat", "Ausgleich am Jahresende"], "Die Klasse ändert nur den Monat. Am Jahresende gleicht die Steuererklärung aus."),
   ("Zwei Gehälter, zwei Klassen", ["Gehalt eins", "Gehalt zwei", "Kombination prüfen"], "Bei Paaren zählt die Kombination. Nicht nur ein Gehalt allein.")]),
 ("grundsteuer-rechner", [("Drei Zahlen, eine Steuer", ["Grundsteuerwert", "Steuermesszahl", "Hebesatz der Gemeinde"], "Wert mal Messzahl mal Hebesatz. So entsteht deine Grundsteuer."),
   ("Der Hebesatz entscheidet", ["Gleiche Immobilie", "Gemeinde A", "Gemeinde B"], "Gleiches Haus, andere Gemeinde, andere Steuer. Der Hebesatz macht den Unterschied.")]),
 ("indexmiete-rechner", [("Miete folgt dem Index", ["Alte Miete", "Index steigt", "Neue Miete"], "Steigt der Verbraucherpreisindex, darf die Miete mitsteigen. Wenn es im Vertrag steht."),
   ("Punkte sind keine Prozent", ["Index alt", "Index neu", "Prozent ausrechnen"], "Erst die Punkte vergleichen, dann Prozent ausrechnen. Nicht einfach addieren.")]),
 ("prozentrechner", [("Prozent heißt von hundert", ["Grundwert", "Prozentsatz", "Prozentwert"], "Grundwert mal Prozentsatz durch hundert. Mehr ist Prozent nicht."),
   ("Rabatt richtig lesen", ["Alter Preis", "Rabatt abziehen", "Neuer Preis"], "30 Prozent Rabatt klingt groß. Rechne nach, was du wirklich zahlst.")]),
 ("stundenlohn-rechner", [("Vom Monatslohn zur Stunde", ["Monatsgehalt", "Stunden im Monat", "Stundenlohn"], "Gehalt durch Stunden teilen. Dann weißt du, was eine Stunde wert ist."),
   ("Mehr Stunden, weniger Wert", ["Gleiche Bezahlung", "Mehr Stunden", "Stundenlohn sinkt"], "Überstunden ohne Ausgleich drücken deinen Stundenlohn. Rechne es nach.")]),
 ("minijob-rechner", [("Minijob bis zur Grenze", ["Verdienst", "Grenze prüfen", "Status bleibt Minijob"], "Unter der Grenze bleibt es ein Minijob. Darüber wird es ein Midijob."),
   ("Wer zahlt was", ["Arbeitgeber zahlt pauschal", "Du zahlst wenig", "Netto fast wie Brutto"], "Beim Minijob zahlt der Arbeitgeber pauschal. Bei dir bleibt fast alles übrig.")]),
 ("altersrechner", [("Alter auf den Tag genau", ["Geburtsdatum", "Heute", "Jahre, Monate, Tage"], "Nicht nur Jahre zählen. Monate und Tage machen das Alter genau."),
   ("Countdown zum Geburtstag", ["Heute", "Tage zählen", "Nächster Geburtstag"], "Wie viele Tage noch? Der Countdown sagt es dir sofort.")]),
 ("tage-rechner", [("Tage zwischen zwei Daten", ["Startdatum", "Enddatum", "Tage dazwischen"], "Zwei Daten wählen, Tage ablesen. Auch über Monatsgrenzen hinweg."),
   ("Kalendertage oder Arbeitstage", ["Alle Tage", "Wochenenden raus", "Arbeitstage"], "Urlaub zählt anders als Arbeit. Schau dir beide Zahlen an.")]),
 ("stunden-rechner", [("Arbeitszeit zusammenzählen", ["Start", "Pause abziehen", "Ende"], "Start bis Ende minus Pause. So entsteht deine Arbeitszeit."),
   ("Über Mitternacht", ["Abends anfangen", "Mitternacht", "Morgens enden"], "Nachtschicht über Mitternacht? Der Rechner zählt trotzdem richtig.")]),
 ("schlafzyklus-rechner", [("In Zyklen schlafen", ["Einschlafen", "90 Minuten Zyklus", "Wach aufwachen"], "Ein Schlafzyklus dauert etwa 90 Minuten. Am Ende wachst du leichter auf."),
   ("Rückwärts vom Wecker", ["Weckzeit", "Zyklen zurück", "Schlafenszeit"], "Vom Wecker rückwärts zählen. So findest du deine Schlafenszeit.")]),
 ("bmi-rechner", [("BMI aus Gewicht und Größe", ["Gewicht", "Größe im Quadrat", "BMI-Wert"], "Gewicht durch Größe zum Quadrat. Das ist die ganze BMI-Formel."),
   ("Bereiche einordnen", ["Untergewicht", "Normalbereich", "Übergewicht"], "Die Zahl allein sagt wenig. Erst der Bereich ordnet sie ein.")]),
 ("massstabsrechner/modellbau", [("Echt wird Modell", ["Echte Länge", "Durch Maßstab teilen", "Modelllänge"], "Echte Länge durch die Maßstabszahl teilen. Fertig ist die Modelllänge."),
   ("Spuren im Vergleich", ["H0 1:87", "Spur N 1:160", "Spur Z 1:220"], "Größere Zahl, kleineres Modell. H0 ist größer als Spur N und Z.")]),
]

def esc(s): return htmlmod.escape(s)

def wrap(label, x, y, size=21, fill="#22301f", weight="600"):
    words, lines, cur = label.split(), [], ""
    for w in words:
        if len(cur + " " + w) > 16 and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    tspans = "".join(
        f'<tspan x="{x}" dy="{0 if i==0 else size+6}">{esc(l)}</tspan>'
        for i, l in enumerate(lines))
    return (f'<text x="{x}" y="{y - (len(lines)-1)*(size+6)//2}" text-anchor="middle" '
            f'font-family="system-ui,sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}">{tspans}</text>')

def diagram_flow(title, labels, caption):
    boxes = ""
    for i, lab in enumerate(labels):
        x = 64 + i * 240
        boxes += (f'<rect x="{x}" y="170" width="192" height="170" rx="14" fill="#ffffff" stroke="#2e6b34" stroke-width="2"/>'
                  + wrap(lab, x + 96, 262))
        if i < 2:
            ax = x + 200
            boxes += (f'<path d="M{ax} 255 H{ax+32} M{ax+22} 243 L{ax+34} 255 L{ax+22} 267" '
                      f'fill="none" stroke="#2e6b34" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg_doc(title, boxes, caption)

def diagram_bars(title, labels, caption):
    rows = ""
    widths = [560, 400, 250]
    for i, lab in enumerate(labels):
        y = 150 + i * 96
        rows += (f'<rect x="64" y="{y}" width="{widths[i]}" height="52" rx="10" fill="{"#2e6b34" if i==2 else "#cfe0cb"}"/>'
                 + wrap(lab, 64 + widths[i] // 2, y + 34, size=20,
                        fill="#ffffff" if i == 2 else "#22301f"))
    return svg_doc(title, rows, caption)

def svg_doc(title, body, caption):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 520" role="img">\n'
            f'<rect width="800" height="520" fill="#f7f5ee"/>\n'
            f'<text x="64" y="72" font-family="system-ui,sans-serif" font-size="30" font-weight="700" fill="#22301f">{esc(title)}</text>\n'
            f'{body}\n'
            + wrap(caption, 400, 462, size=19, fill="#4a5a46", weight="400")
            + '\n</svg>\n')

FAZIT = {
 "brutto-netto-rechner": "Brutto ist nicht dein Geld. Erst nach Steuern und Abgaben weißt du, was bleibt. Rechne mit deinem echten Gehalt, nicht mit der Zahl im Vertrag.",
 "buergergeld-rechner": "Der Bedarf ist nur die halbe Rechnung. Einkommen wird angerechnet, ein Freibetrag bleibt. Prüfe beide Seiten, bevor du dich auf eine Zahl verlässt.",
 "kreditrechner": "Die Monatsrate ist nur ein Teil der Wahrheit. Zinsen gesamt zeigen, was der Kredit wirklich kostet. Vergleiche immer beide Zahlen.",
 "steuerklassenrechner": "Die Steuerklasse ändert nur den Monat, nicht das Jahr. Am Ende gleicht die Steuererklärung alles aus. Wähle die Kombination, die monatlich hilft.",
 "grundsteuer-rechner": "Drei Zahlen bestimmen deine Grundsteuer. Den Hebesatz setzt deine Gemeinde fest. Darum zahlt das gleiche Haus woanders anders.",
 "indexmiete-rechner": "Indexmiete steigt nur, wenn es im Vertrag steht. Punkte sind keine Prozent. Rechne die Steigerung nach, bevor du zahlst.",
 "prozentrechner": "Prozent ist keine Magie. Grundwert, Satz, Wert, mehr braucht es nicht. Bei Rabatt zählt nur der Endpreis.",
 "stundenlohn-rechner": "Dein Stundenlohn zeigt, was deine Zeit wert ist. Mehr Stunden ohne mehr Geld drücken ihn. Rechne nach, bevor du ja sagst.",
 "altersrechner": "Alter auf den Tag genau ist mehr als eine Jahreszahl. Monate und Tage gehören dazu. Und der nächste Geburtstag kommt schneller, als du denkst.",
 "massstabsrechner": ("Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455, Kartenmaßstäbe beschreibt das Bundesamt für Kartographie und Geodäsie.",
   "https://www.din.de/", "DIN, Deutsches Institut für Normung"),
 "quadratmeter-rechner": ("Wohnfläche wird nach der Wohnflächenverordnung berechnet, Balkone zählen anteilig.",
   "https://www.gesetze-im-internet.de/woflv/", "Wohnflächenverordnung bei Gesetze im Internet"),
 "prozentrechner": ("Prozentrechnung ist elementare Mathematik: Prozent heißt von hundert.",
   "https://www.destatis.de/", "Destatis"),
 "tage-rechner": "Tage zählen klingt einfach, bis Monatsgrenzen kommen. Kalendertage und Arbeitstage sind zwei verschiedene Zahlen. Nimm die richtige für deinen Zweck.",
 "stunden-rechner": "Arbeitszeit ist Start bis Ende minus Pause. Auch über Mitternacht. Schreib sie auf, sonst verschenkst du Stunden.",
 "schlafzyklus-rechner": "Schlaf läuft in Zyklen von etwa 90 Minuten. Wer am Zyklusende aufwacht, fühlt sich wacher. Plane rückwärts vom Wecker.",
 "bmi-rechner": "Der BMI ist eine grobe Zahl, kein Urteil. Er ordnet ein, mehr nicht. Muskeln und Körperbau sieht die Formel nicht.",
 "bmi": "Der BMI ist eine grobe Zahl, kein Urteil.",
 "schlafzyklus-rechner": ("Schlafzyklen und Schlafbedarf sind in der Schlafforschung beschrieben, Studien findest du bei PubMed.",
   "https://pubmed.ncbi.nlm.nih.gov/", "PubMed, Studien zur Schlafforschung"),
 "massstabsrechner": ("Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455, Kartenmaßstäbe beschreibt das Bundesamt für Kartographie und Geodäsie.",
   "https://www.din.de/", "DIN, Deutsches Institut für Normung"),
 "quadratmeter-rechner": ("Wohnfläche wird nach der Wohnflächenverordnung berechnet, Balkone zählen anteilig.",
   "https://www.gesetze-im-internet.de/woflv/", "Wohnflächenverordnung bei Gesetze im Internet"),
 "prozentrechner": ("Prozentrechnung ist elementare Mathematik: Prozent heißt von hundert.",
   "https://www.destatis.de/", "Destatis"),
 "tage-rechner": ("Kalender- und Datumsrechnung nach dem gregorianischen Kalender, Feiertage je Bundesland.",
   "https://www.destatis.de/", "Destatis"),
 "massstabsrechner/modellbau": "Echte Länge durch Maßstab teilen, fertig. Größere Zahl heißt kleineres Modell. Miss das Modell nach, bevor du baust.",
 "massstabsrechner": "Maßstab ist ein Verhältnis, keine Zauberzahl. Plan mal Zahl ergibt echt. Miss zweimal, dann rechne einmal.",
 "quadratmeter-rechner": "Fläche ist Länge mal Breite, Raum für Raum. Balkon zählt nur zum Teil. Miss nach, bevor du eine Wohnung unterschreibst.",
}

SOURCES_ADD = {
 "altersrechner": ("Kalender- und Datumsrechnung nach dem gregorianischen Kalender. Bevölkerungsdaten beim Statistischen Bundesamt (Destatis).",
   "https://www.destatis.de/", "Destatis"),
 "stunden-rechner": ("Arbeitszeit und Pausen regelt das Arbeitszeitgesetz (ArbZG).",
   "https://www.gesetze-im-internet.de/arbzg/", "Arbeitszeitgesetz bei Gesetze im Internet"),
 "schlafzyklus-rechner": ("Schlafzyklen und Schlafbedarf sind in der Schlafforschung beschrieben, Studien findest du bei PubMed.",
   "https://pubmed.ncbi.nlm.nih.gov/", "PubMed, Studien zur Schlafforschung"),
 "massstabsrechner": ("Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455, Kartenmaßstäbe beschreibt das Bundesamt für Kartographie und Geodäsie.",
   "https://www.din.de/", "DIN, Deutsches Institut für Normung"),
 "quadratmeter-rechner": ("Wohnfläche wird nach der Wohnflächenverordnung berechnet, Balkone zählen anteilig.",
   "https://www.gesetze-im-internet.de/woflv/", "Wohnflächenverordnung bei Gesetze im Internet"),
 "prozentrechner": ("Prozentrechnung ist elementare Mathematik: Prozent heißt von hundert.",
   "https://www.destatis.de/", "Destatis"),
 "tage-rechner": ("Kalender- und Datumsrechnung nach dem gregorianischen Kalender, Feiertage je Bundesland.",
   "https://www.destatis.de/", "Destatis"),
 "massstabsrechner/modellbau": ("Modellbahn-Maßstäbe folgen den NEM-Normen des MOROP-Verbands.",
   "https://www.morop.org/", "MOROP, NEM-Normen"),
}

ICONS = {
 "↗": "M7 17 L17 7 M9 7 H17 V15",
 "→": "M4 12 H20 M14 6 L20 12 L14 18",
 "✓": "M4 12.5 L9.5 18 L20 6",
 "↓": "M12 4 V20 M6 14 L12 20 L18 14",
 "↑": "M12 20 V4 M6 10 L12 4 L18 10",
 "⧉": "M9 9 H20 V20 H9 Z M5 15 H4 V4 H15 V5",
 "⌖": "M12 3 V8 M12 16 V21 M3 12 H8 M16 12 H21 M12 12 m-3 0 a3 3 0 1 0 6 0 a3 3 0 1 0 -6 0",
 "⌂": "M4 11 L12 4 L20 11 M6 10 V20 H18 V10",
 "▧": "M4 4 H20 V20 H4 Z M4 12 H20 M12 4 V20",
}
def icon(g, size=14):
    return (f'<svg class="ui-icon" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true"><path d="{ICONS[g]}"/></svg>')

def fix_glyphs(t):
    # glyph inside UI spans
    def span_repl(m):
        return m.group(1) + icon(m.group(2)) + m.group(3)
    t = re.sub(r'(<span[^>]*(?:aria-hidden="true"|example-symbol|note-icon)[^>]*>)([↗→✓↓↑⧉⌖⌂▧])(</span>)', span_repl, t)
    # text-link down arrow, back-to-top up, submit up-right, result check
    t = re.sub(r'(<a class="text-link"[^>]*>[^<]*?)\s*↓(</a>)', lambda m: m.group(1) + " " + icon("↓") + m.group(2), t)
    t = re.sub(r'(<button[^>]*(?:id="back-to-top"|class="back-to-top")[^>]*>)\s*↑\s*(</button>)', lambda m: m.group(1) + icon("↑", 18) + m.group(2), t)
    t = t.replace('doi.org ↗</a>', 'doi.org ' + icon("↗") + '</a>')
    t = t.replace('<span class="map-compass">N ↑</span>', '<span class="map-compass">N ' + icon("↑") + '</span>')
    t = re.sub(r'(<button[^>]*type="submit"[^>]*>[^<]*?)\s*↗(</button>)', lambda m: m.group(1) + " " + icon("↗") + m.group(2), t)
    t = t.replace("DEIN ERGEBNIS ✓", "DEIN ERGEBNIS " + icon("✓"))
    t = re.sub(r'(<a href="\.\./">[^<]*?)\s*→(</a>)', lambda m: m.group(1) + " " + icon("→") + m.group(2), t)
    return t

def split_quellen(t):
    # Quellen paragraph with middle-dot separators -> list
    def repl(m):
        inner = m.group(1)
        if "·" not in inner or len(re.sub(r"<[^>]+>", " ", inner).split()) <= 55:
            return m.group(0)
        parts = [p.strip() for p in inner.split("·") if p.strip()]
        if len(parts) < 3:
            return m.group(0)
        items = "".join(f"<li>{p}</li>" for p in parts)
        return f'<ul class="quellen-list">{items}</ul>'
    return re.sub(r'<p[^>]*>(Quellen:.*?)</p>', repl, t, flags=re.S)

def main():
    changed = []
    # 1 diagrams
    for path, diagrams in TOOLS:
        page = BASE / path / "index.html"
        if not page.exists():
            print("MISSING", path); continue
        t = page.read_text(encoding="utf-8")
        slug = path.replace("/", "-")
        figs = []
        for i, (title, labels, caption) in enumerate(diagrams, 1):
            name = f"erklaer-{slug}-{i}.svg"
            svg = diagram_flow(title, labels, caption) if i == 1 else diagram_bars(title, labels, caption)
            (ASSETS / name).write_text(svg, encoding="utf-8")
            rel = "../" * (path.count("/") + 1) + "assets/" + name
            alt = f"{title}: " + ", ".join(labels)
            figs.append(f'<figure class="erklaer-figure"><img src="{rel}" width="800" height="520" '
                        f'alt="{esc(alt)}" loading="lazy"><figcaption>{esc(caption)}</figcaption></figure>')
        for i, fig in enumerate(figs, 1):
            if f"erklaer-{slug}-{i}.svg" in t:
                continue
            if i == 1:
                faq = re.search(r'(?:<div class="faq-heading">|<section class="faq-section">|<h2[^>]*>[^<]*(?:Häufige Fragen|Fragst du dich|Fragen))', t)
                if faq:
                    t = t[:faq.start()] + fig + "\n" + t[faq.start():]
                else:
                    t = t.replace("</main>", fig + "</main>", 1)
            else:
                m = re.search(r'<h2[^>]*>\s*Quellen', t) or re.search(r'<section class="more-tools">', t)
                if m:
                    t = t[:m.start()] + fig + "\n" + t[m.start():]
                else:
                    t = t.replace("</main>", fig + "</main>", 1)
            changed.append(path + f" diagram{i}")
        page.write_text(t, encoding="utf-8")
    # 2-6 sitewide text fixes
    for page in sorted(BASE.rglob("*.html")):
        if ".git" in str(page):
            continue
        rel = str(page.relative_to(BASE))
        t = page.read_text(encoding="utf-8")
        orig = t
        t = t.replace("Das Wichtigste in Kürze.", "Fazit").replace("Das Wichtigste in Kürze", "Fazit")
        t = t.replace("Woher die Zahlen kommen.", "Quellen")
        t = t.replace("<h2>Mehr ist es nicht.</h2>", "<h2>Fazit</h2>").replace("Woher die Zahlen kommen", "Quellen")
        t = split_quellen(t)
        t = fix_glyphs(t)
        # workshop title shorten
        t = t.replace("Messfehler in der Werkstatt: 7 Fehler, die dein Regal ruinieren | maßklar",
                      "Messfehler Werkstatt: 7 Fehler vermeiden | maßklar")
        # Fazit for tools missing it (not guides, not scale handled separately, not legal)
        tool_key = rel.replace("/index.html", "")
        if (tool_key in FAZIT and "<h2>Fazit</h2>" not in t and "Fazit" not in t):
            faq = re.search(r'(?:<div class="faq-heading">|<section class="faq-section">|<h2[^>]*>[^<]*(?:Häufige Fragen|Fragst du dich|Fragen))', t)
            block = f'<section class="fazit"><h2>Fazit</h2><p>{FAZIT[tool_key]}</p></section>\n'
            if faq:
                t = t[:faq.start()] + block + t[faq.start():]
        # sources add
        if tool_key in SOURCES_ADD and "<h2>Quellen</h2>" not in t:
            text, url, label = SOURCES_ADD[tool_key]
            block = (f'<section class="quellen"><h2>Quellen</h2><p>{text}</p>'
                     f'<p><a href="{url}" rel="noopener">{label}</a></p></section>\n')
            m = re.search(r'<ul class="quellen-list">', t)
            if m:
                t = t[:m.start()] + block + t[m.start():]
            else:
                m = re.search(r'<section class="more-tools">', t) or re.search(r'<h2[^>]*>[^<]*Mehr Rechner', t)
                if m:
                    t = t[:m.start()] + block + t[m.start():]
        if t != orig:
            page.write_text(t, encoding="utf-8")
            changed.append(rel)
    # workshop inbound links
    links = {
     "massstabsrechner/index.html": ('<p>Beim Bauen hilft dir auch: <a href="../ratgeber/messfehler-werkstatt-vermeiden/">Messfehler in der Werkstatt vermeiden</a>.</p>'),
     "ratgeber/grundriss-massstab-berechnen/index.html": ('<p>Und in der Werkstatt: <a href="../messfehler-werkstatt-vermeiden/">Messfehler vermeiden, bevor das Regal klemmt</a>.</p>'),
     "ratgeber/was-ist-ein-massstab/index.html": ('<p>Praxis dazu: <a href="../messfehler-werkstatt-vermeiden/">7 Messfehler in der Werkstatt vermeiden</a>.</p>'),
     "quadratmeter-rechner/index.html": ('<p>Regal für den Raum bauen? <a href="../ratgeber/messfehler-werkstatt-vermeiden/">Messfehler in der Werkstatt vermeiden</a>.</p>'),
    }
    for rel, block in links.items():
        page = BASE / rel
        t = page.read_text(encoding="utf-8")
        if "messfehler-werkstatt-vermeiden" not in t:
            faq = re.search(r'(?:<div class="faq-heading">|<section class="faq-section">|<h2[^>]*>[^<]*(?:Häufige Fragen|Fragst du dich|Fragen))', t)
            if faq:
                t = t[:faq.start()] + block + "\n" + t[faq.start():]
                page.write_text(t, encoding="utf-8")
                changed.append(rel + " workshop-link")
    # split two long guide paragraphs at sentence boundary
    for rel in ["ratgeber/massstab-technische-zeichnung/index.html",
                "ratgeber/massstab-uebungen-mit-loesungen/index.html",
                "buergergeld-rechner/index.html"]:
        page = BASE / rel
        t = page.read_text(encoding="utf-8")
        def splitp(m):
            inner = m.group(1)
            txt = re.sub(r"<[^>]+>", " ", inner)
            if len(txt.split()) <= 55 or "<a " in inner:
                return m.group(0)
            # split after sentence near middle
            sentences = re.split(r'(?<=[.!?])\s+', inner)
            if len(sentences) < 2:
                return m.group(0)
            half = len(sentences) // 2
            return "<p>" + " ".join(sentences[:half]) + "</p><p>" + " ".join(sentences[half:]) + "</p>"
        t2 = re.sub(r'<p[^>]*>(.*?)</p>', splitp, t, flags=re.S)
        if t2 != t:
            page.write_text(t2, encoding="utf-8")
            changed.append(rel + " split")
    css_rule = ".erklaer-figure{max-width:800px;margin:32px auto}.erklaer-figure img{width:100%;height:auto;display:block;border-radius:8px}.erklaer-figure figcaption{margin-top:8px}.ui-icon{vertical-align:-2px}"
    for name in ("styles.css", "styles.min.css"):
        f = BASE / name
        c = f.read_text(encoding="utf-8")
        if ".erklaer-figure{" not in c:
            f.write_text(c.rstrip() + "\n" + css_rule + "\n", encoding="utf-8")
            changed.append(name)
    # cache bump v49 -> v50 once
    for page in BASE.rglob("*.html"):
        if ".git" in str(page):
            continue
        c = page.read_text(encoding="utf-8")
        if "styles.min.css?v=49" in c:
            page.write_text(c.replace("styles.min.css?v=49", "styles.min.css?v=50"), encoding="utf-8")
    print("\n".join(changed))
    print("changed files:", len(changed))

if __name__ == "__main__":
    main()
