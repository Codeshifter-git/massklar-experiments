#!/usr/bin/env python3
"""Replace generic erklaer diagrams with immersive photo figures.
Storyboarded new photos: age/birthday kitchen, BMI scale+height ruler,
household finance desk, room measuring. Other topics reuse existing
guide hero photos per topic. FAQ sections keep heading+list inline:
photo figure is moved before the FAQ section, never inside its grid.
Bottom stray second diagrams are removed. Guides/home/hub already have
a photo hero, so their FAQ diagram is removed outright."""
import re, shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = {
 "photo-altersrechner.webp": "/tmp/massklar-photo/media-generation-documentary-photo-wide-16-10-s-0-7d2b8554-198e-4cdf-87fa-0d74a400fbd0.webp",
 "photo-bmi-rechner.webp": "/tmp/massklar-photo/media-generation-documentary-photo-wide-16-10-s-0-89629248-8a35-40b8-8c4f-4162a193e6af.webp",
 "photo-finanzen.webp": "/tmp/massklar-photo/media-generation-documentary-photo-wide-16-10-s-0-1ed9f66b-68b3-4523-8866-dc1984ac501e.webp",
 "photo-quadratmeter.webp": "/tmp/massklar-photo/media-generation-documentary-photo-wide-16-10-s-0-d7672be0-1226-4000-b135-d3fefb8d2634.webp",
}
for name, src in SRC.items():
    im = Image.open(src).convert("RGB")
    im.resize((1200, 750)).save(ROOT / "assets" / name, quality=82, method=6)
    im.resize((800, 500)).save(ROOT / "assets" / name.replace(".webp", "-800.webp"), quality=82, method=6)

# page dir -> (photo, alt, caption)
MAP = {
 "altersrechner": ("photo-altersrechner.webp", "Mutter und Sohn lachen am Küchentisch, Geburtstagskuchen und Wandkalender daneben", "Geburtstag in Sicht: Jahre, Monate und Tage zählen, dann weißt du es genau."),
 "bmi-rechner": ("photo-bmi-rechner.webp", "Frau steht barfuß auf einer Waage neben einer Messlatte an der Wand", "Gewicht auf der Waage, Größe an der Wand. Mehr braucht der BMI nicht."),
 "brutto-netto-rechner": ("photo-finanzen.webp", "Mann prüft abends Lohnzettel und Rechnungen am Schreibtisch", "Lohnzettel auf dem Tisch: Brutto steht oben, netto landet auf dem Konto."),
 "buergergeld-rechner": ("guide-hero-brutto-netto-2027.webp", "Haushalt plant seine Kosten am Küchentisch", "Miete, Essen, Strom: Erst der ganze Haushalt zeigt, ob das Geld reicht."),
 "grundsteuer-rechner": ("guide-hero-grundsteuer-berechnen.webp", "Haus und Grundstück von außen", "Haus und Grundstück sind die Grundlage für die Grundsteuer."),
 "indexmiete-rechner": ("guide-hero-indexmiete-berechnen.webp", "Mieter prüft seinen Mietvertrag in der Wohnung", "Mietvertrag prüfen: Steigt die Miete mit dem Preisindex, steht es hier drin."),
 "kreditrechner": ("photo-finanzen.webp", "Mann rechnet abends am Schreibtisch mit Unterlagen und Taschenrechner", "Vor dem Kredit einmal ehrlich rechnen: Rate, Zinsen, Laufzeit."),
 "minijob-rechner": ("guide-hero-minijob-berechnen.webp", "Person bei der Arbeit im Minijob", "Minijob heißt: kleine Stunden, klare Grenze beim Verdienst."),
 "prozentrechner": ("guide-hero-prozent-berechnen.webp", "Einkaufen mit Rabatt im Geschäft", "Rabatt im Laden: Prozent runter heißt nicht halb so teuer."),
 "quadratmeter-rechner": ("photo-quadratmeter.webp", "Frau misst mit einem Maßband die Wand eines leeren Zimmers", "Maßband an der Wand: Länge mal Breite ergibt die Quadratmeter."),
 "schlafzyklus-rechner": ("guide-hero-schlafzyklus-verstehen.webp", "Person schläft ruhig im Bett, Wecker daneben", "Gut aufwachen heißt: am Ende eines Schlafzyklus, nicht mittendrin."),
 "steuerklassenrechner": ("photo-finanzen.webp", "Paar prüft Unterlagen und Lohnzettel am Tisch", "Steuerklasse wählen heißt: jeden Monat mehr oder weniger netto."),
 "stunden-rechner": ("guide-hero-tage-bis-rente.webp", "Kalender und Uhr auf einem Schreibtisch", "Arbeitszeit zählen: Anfang, Ende und Pause gehören dazu."),
 "stundenlohn-rechner": ("guide-hero-minijob-berechnen.webp", "Person arbeitet und prüft ihre Stunden", "Stunden mal Lohn: So viel bringt die Arbeit wirklich."),
 "tage-rechner": ("guide-hero-tage-bis-rente.webp", "Kalenderblätter und Notizen auf einem Tisch", "Tage zählen bis zum Ziel: Der Kalender lügt nicht."),
 "massstabsrechner/modellbau": ("guide-hero-modellgroesse-berechnen.webp", "Modellbauer arbeitet an einem kleinen Modell", "Modellbau lebt vom Maßstab: klein gebaut, groß gedacht."),
 "ratgeber": ("guide-hero-massstab-berechnen.webp", "Hände messen mit Lineal auf einem Plan", "Unsere Ratgeber erklären Schritt für Schritt, ohne Fachchinesisch."),
}
SCALE_PHOTOS = [
 ("hub-hero-massstabsrechner.webp", "Hände messen mit Messinglineal und Zirkel auf einer Karte"),
 ("guide-hero-was-ist-ein-massstab.webp", "Karte und Lineal auf einem Tisch"),
 ("guide-hero-massstab-berechnen.webp", "Hände messen mit Lineal auf einem Plan"),
 ("guide-hero-kartenmassstab-luftlinie-berechnen.webp", "Karte mit eingezeichneter Strecke"),
 ("guide-hero-grundriss-massstab-berechnen.webp", "Grundriss eines Zimmers auf Papier"),
 ("guide-hero-massstab-technische-zeichnung.webp", "Technische Zeichnung mit Lineal"),
 ("guide-hero-modellgroesse-berechnen.webp", "Modellbauer arbeitet an einem kleinen Modell"),
]
FIG = re.compile(r'\s*<figure class="erklaer-figure">.*?</figure>', re.S)

def figure(prefix, photo, alt, cap):
    small = photo.replace(".webp", "-800.webp")
    return (f'\n<section class="immersive-section"><figure class="immersive-figure">'
            f'<img src="{prefix}assets/{photo}" srcset="{prefix}assets/{small} 800w, {prefix}assets/{photo} 1200w" '
            f'sizes="(max-width: 860px) 92vw, 1000px" width="1200" height="750" alt="{alt}" loading="lazy">'
            f'<figcaption>{cap}</figcaption></figure></section>\n')

changed = []
for page in sorted(ROOT.glob("**/index.html")):
    rel = page.relative_to(ROOT).as_posix()
    s = page.read_text(encoding="utf-8")
    if "erklaer-" not in s:
        continue
    if rel in ("buergergeld-rechner/index.html", "ratgeber/brutto-netto-2027/index.html"):
        continue  # uncommitted updates awaiting Hasnan commit/hold
    prefix = "../" * rel.count("/")
    d = rel[:-len("/index.html")] if rel != "index.html" else ""
    figs = FIG.findall(s)
    # remove all erklaer figures first
    s2 = FIG.sub("", s)
    insert = None
    if d in MAP:
        photo, alt, cap = MAP[d]
        insert = figure(prefix, photo, alt, cap)
        if d == "quadratmeter-rechner":
            insert += figure(prefix, "guide-hero-grundriss-massstab-berechnen.webp",
                             "Grundriss eines Zimmers auf Papier",
                             "Auch ein L-förmiges Zimmer geht: in Rechtecke teilen und addieren.")
    elif d.startswith("massstabsrechner/"):
        scale = d.split("/")[1].replace("-zu-", ":")
        idx = abs(hash(d)) % len(SCALE_PHOTOS)
        photo, alt = SCALE_PHOTOS[idx]
        insert = figure(prefix, photo, alt,
                        f"Maßstab {scale}: Auf dem Plan klein, in echt groß. Die Tabelle unten zeigt beides.")
    # guides, home, hub: hero photo already present -> no insert
    if insert:
        if '<section class="faq-section"' in s2:
            s2 = s2.replace('<section class="faq-section"', insert + '<section class="faq-section"', 1)
        elif "</main>" in s2:
            s2 = s2.replace("</main>", insert + "</main>", 1)
    if s2 != s:
        page.write_text(s2, encoding="utf-8")
        changed.append((rel, len(figs), bool(insert)))

# Altersrechner floating paragraph -> clear related panel
p = ROOT / "altersrechner/index.html"
s = p.read_text(encoding="utf-8")
old = re.search(r'\s*<p class="table-intro">Zwei Fragen kommen oft dazu:.*?</p>', s, re.S)
assert old, "alters floating paragraph not found"
new = ('\n<section class="related-note"><div class="related-panel">'
       '<h2>Passt dazu</h2>'
       '<p>Zwei Fragen hängen direkt mit deinem Alter zusammen. '
       'Erstens: <a href="../ratgeber/tage-bis-rente/">Wie viele Tage sind es noch bis zur Rente?</a> '
       'Zweitens: Warum schläfst du mit 60 anders als mit 20? '
       'Das erklärt der <a href="../ratgeber/schlafzyklus-verstehen/">Schlaf-Ratgeber</a> in einfachen Worten.</p>'
       '</div></section>\n')
p.write_text(s[:old.start()] + new + s[old.end():], encoding="utf-8")

CSS = """
/* Immersive photo figures + inline FAQ (admin reports 2026-12-19) */
.immersive-section{padding:8px max(32px,calc((100% - 1280px)/2)) 40px}
.immersive-figure{max-width:1000px;margin:0 auto}
.immersive-figure img{width:100%;height:auto;display:block;border-radius:14px;aspect-ratio:8/5;object-fit:cover}
.immersive-figure figcaption{margin-top:10px;font-size:15.5px;line-height:1.6;color:var(--muted,#5a6a60)}
.faq-section>.erklaer-figure{display:none}
.related-note{padding:8px max(32px,calc((100% - 1280px)/2)) 40px}
.related-panel{max-width:1000px;margin:0 auto;padding:24px 28px;border:1px solid var(--panel-line,#dfe5dc);border-radius:14px;background:var(--panel,#f4f7f2)}
.related-panel h2{margin:0 0 10px}
.related-panel p{margin:0}
@media(max-width:680px){.immersive-section,.related-note{padding-left:16px;padding-right:16px}}
"""
for name in ("styles.css", "styles.min.css"):
    f = ROOT / name
    c = f.read_text(encoding="utf-8")
    if "immersive-figure" not in c:
        f.write_text(c + CSS, encoding="utf-8")
for page in ROOT.glob("**/index.html"):
    c = page.read_text(encoding="utf-8")
    if "styles.min.css?v=61" in c:
        page.write_text(c.replace("styles.min.css?v=61", "styles.min.css?v=62"), encoding="utf-8")
print(len(changed), "pages changed")
for c in changed: print(c)
