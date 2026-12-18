#!/usr/bin/env python3
"""Image on every page 2026-12-18: homepage hero photo, second descriptive
diagram for 1-image guides, per-scale diagram for all 35 scale pages,
appropriate illustration for legal/about/contact/404/ratgeber index.
Idempotent. Experiments only, no commit, live domain untouched."""
import html as htmlmod
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
ASSETS = BASE / "assets"

def esc(s): return htmlmod.escape(s)

def wrap(label, x, y, size=21, fill="#22301f", weight="600", maxlen=16):
    words, lines, cur = label.split(), [], ""
    for w in words:
        if len(cur + " " + w) > maxlen and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    tspans = "".join(
        f'<tspan x="{x}" dy="{0 if i==0 else size+6}">{esc(l)}</tspan>'
        for i, l in enumerate(lines))
    return (f'<text x="{x}" y="{y - (len(lines)-1)*(size+6)//2}" text-anchor="middle" '
            f'font-family="system-ui,sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}">{tspans}</text>')

def svg_doc(title, body, caption):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 520" role="img">\n'
            f'<rect width="800" height="520" fill="#f7f5ee"/>\n'
            f'<text x="64" y="72" font-family="system-ui,sans-serif" font-size="30" font-weight="700" fill="#22301f">{esc(title)}</text>\n'
            f'{body}\n'
            + wrap(caption, 400, 462, size=19, fill="#4a5a46", weight="400", maxlen=62)
            + '\n</svg>\n')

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
                        fill="#ffffff" if i == 2 else "#22301f", maxlen=34))
    return svg_doc(title, rows, caption)

def figure(src, alt, caption, w=800, h=520):
    return (f'<figure class="erklaer-figure"><img src="{src}" width="{w}" height="{h}" '
            f'alt="{esc(alt)}" loading="lazy"><figcaption>{esc(caption)}</figcaption></figure>\n')

def patch(path, marker, insert, anchor):
    p = BASE / path
    t = p.read_text()
    if marker in t:
        return False
    assert anchor in t, f"anchor missing {path}: {anchor[:60]}"
    p.write_text(t.replace(anchor, insert + anchor, 1))
    return True

changed = []

# --- 1. Homepage hero photo (reuse hub storyboard photo, appropriate: map measuring) ---
home = BASE / "index.html"
t = home.read_text()
if "home-hero-massklar" not in t:
    old_visual = re.search(r'<div class="hero-visual" aria-label="Drei Rechner auf einen Blick">.*?</div>\s*<span class="hero-index">16 RECHNER LIVE</span>', t, re.S)
    assert old_visual, "home hero-visual not found"
    new_visual = ('<div class="hero-visual"><figure class="home-hero-figure">'
                  '<img src="assets/hub-hero-massstabsrechner.webp" '
                  'srcset="assets/hub-hero-massstabsrechner-800.webp 800w, assets/hub-hero-massstabsrechner.webp 1200w" '
                  'sizes="(max-width: 860px) 92vw, 560px" width="1200" height="675" fetchpriority="high" '
                  'alt="Hände messen mit einem Messing-Lineal eine Strecke auf einer Wanderkarte, daneben liegt ein Kompass">'
                  '<figcaption>Vier Zentimeter auf der Karte, ein Kilometer in echt. So einfach rechnet maßklar.</figcaption></figure></div>')
    # marker class for idempotence
    new_visual = new_visual.replace('class="home-hero-figure"', 'class="home-hero-figure home-hero-massklar"')
    t = t[:old_visual.start()] + new_visual + t[old_visual.end():]
    home.write_text(t)
    changed.append("index.html hero photo")

# CSS for home hero figure + erklaer already exists
for css_name in ["styles.css", "styles.min.css"]:
    css = BASE / css_name
    if css.exists():
        c = css.read_text()
        if ".erklaer-figure{width:min(800px,92%)}" not in c:
            c += ("\n.home-hero-figure{margin:0}.home-hero-figure img{width:100%;height:auto;display:block;border-radius:8px}"
                  ".home-hero-figure figcaption{margin-top:8px;font-size:14px;line-height:1.6}"
                  ".erklaer-figure{width:min(800px,92%)}"
                  "@media(max-width:860px){.home-hero-figure img{height:140px;object-fit:cover}}\n")
            css.write_text(c)
            changed.append(css_name)

# --- 2. Second descriptive diagram for guides with hero only ---
GUIDES = {
 "bmi-frauen-maenner": ("BMI ist nur ein Bereich", ["Unter 18,5", "18,5 bis 24,9", "Ab 25"], "Die Zahl allein sagt wenig. Erst der Bereich ordnet deinen BMI ein.", "bars"),
 "brutto-netto-2026": ("Vom Brutto zum Netto 2026", ["Brutto im Vertrag", "Steuern und Abgaben", "Netto auf dem Konto"], "Vom Brutto gehen erst Steuern und Abgaben ab. Übrig bleibt dein Netto.", "flow"),
 "grundriss-massstab-berechnen": ("Grundriss in echt", ["Auf dem Plan messen", "Mal Maßstabszahl", "Echte Länge im Raum"], "Erst auf dem Plan messen, dann mal die Maßstabszahl. So groß ist der Raum in echt.", "flow"),
 "grundsteuer-berechnen": ("Drei Zahlen, eine Steuer", ["Grundsteuerwert", "Steuermesszahl", "Hebesatz der Gemeinde"], "Wert mal Messzahl mal Hebesatz. So entsteht deine Grundsteuer.", "flow"),
 "hundealter-berechnen": ("Hundejahre sind nicht mal sieben", ["Welpe wächst schnell", "Erwachsen langsamer", "Senior zählt mehr"], "Ein Hundejahr ist nicht immer sieben Menschenjahre. Das Alter zählt am Anfang schneller.", "bars"),
 "idealgewicht-berechnen": ("Idealgewicht ist ein Bereich", ["Unterer Wert", "Wohlfühlbereich", "Oberer Wert"], "Es gibt nicht die eine richtige Zahl. Ein Bereich ist ehrlicher als ein Punkt.", "bars"),
 "indexmiete-berechnen": ("Miete folgt dem Index", ["Alte Miete", "Index steigt", "Neue Miete"], "Steigt der Verbraucherpreisindex, darf die Miete mitsteigen. Wenn es im Vertrag steht.", "flow"),
 "kartenmassstab-luftlinie-berechnen": ("Von der Karte in die Luftlinie", ["Strecke auf der Karte", "Mal Maßstabszahl", "Kilometer in echt"], "Auf der Karte sind es Zentimeter. In echt läufst du dafür Stunden.", "flow"),
 "massstab-berechnen": ("Die drei Formeln", ["Echte Länge", "Planlänge", "Maßstabszahl"], "Zwei Werte kennst du, den dritten rechnest du aus. Mehr ist Maßstab nicht.", "flow"),
 "massstab-technische-zeichnung": ("Welcher Maßstab wann", ["Großes Bauteil klein", "Normreihe wählen", "Im Schriftfeld lesen"], "Der Maßstab steht im Schriftfeld. Lies ihn, bevor du eine Länge abnimmst.", "flow"),
 "massstab-uebungen-mit-loesungen": ("Üben mit System", ["Aufgabe lesen", "Formel wählen", "Ergebnis prüfen"], "Erst die Formel, dann die Zahlen. Am Ende prüfen, ob das Ergebnis Sinn ergibt.", "flow"),
 "minijob-berechnen": ("Minijob bis zur Grenze", ["Verdienst", "Grenze prüfen", "Status bleibt Minijob"], "Unter der Grenze bleibt es ein Minijob. Darüber wird es ein Midijob.", "flow"),
 "modellgroesse-berechnen": ("Echt wird Modell", ["Echte Länge", "Durch Maßstab teilen", "Modelllänge"], "Echte Länge durch die Maßstabszahl teilen. Fertig ist die Modelllänge.", "flow"),
 "prozent-berechnen": ("Prozent heißt von hundert", ["Grundwert", "Prozentsatz", "Prozentwert"], "Grundwert mal Prozentsatz durch hundert. Mehr ist Prozent nicht.", "flow"),
 "schlafzyklus-verstehen": ("In Zyklen schlafen", ["Einschlafen", "90 Minuten Zyklus", "Wach aufwachen"], "Ein Schlafzyklus dauert etwa 90 Minuten. Am Ende wachst du leichter auf.", "flow"),
 "tage-bis-rente": ("Tage bis zur Rente", ["Heute", "Tage zählen", "Renteneintritt"], "Jeder Tag zählt runter. Die Zahl macht das Warten greifbar.", "flow"),
}
for slug, (title, labels, caption, kind) in GUIDES.items():
    name = f"erklaer-guide-{slug}.svg"
    svg = diagram_bars(title, labels, caption) if kind == "bars" else diagram_flow(title, labels, caption)
    (ASSETS / name).write_text(svg)
    alt = f"{title}: {', '.join(labels)}"
    fig = figure(f"../../assets/{name}", alt, caption)
    # insert before Fazit heading block
    anchor_re = re.compile(r'(<div class="quick-title"><span class="eyebrow">(?:Zusammenfassung|Fazit)</span><h2>Fazit</h2></div>)')
    p = BASE / f"ratgeber/{slug}/index.html"
    t = p.read_text()
    if name not in t:
        m = anchor_re.search(t)
        assert m, slug
        p.write_text(t[:m.start()] + fig + t[m.start():])
        changed.append(f"ratgeber/{slug}")

# --- 3. Per-scale diagram for all 35 scale pages ---
def fmt_real(cm):
    if cm >= 100000:
        v = cm / 100000
        s = f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")
        return f"{s} km"
    if cm >= 100:
        v = cm / 100
        s = f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")
        return f"{s} m"
    s = f"{cm:.2f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{s} cm"

def scale_diagram(a, b):
    # a:b, 1 cm on plan = b/a cm real
    ratio = b / a
    title = f"Maßstab {a}:{b} auf einen Blick"
    rows = ""
    for i, plan_cm in enumerate([1, 2, 5, 10]):
        y = 140 + i * 72
        real = fmt_real(plan_cm * ratio)
        label = f"{plan_cm} cm auf dem Plan = {real} in echt"
        w = 440 + i * 45
        rows += (f'<rect x="64" y="{y}" width="{w}" height="44" rx="10" fill="{"#2e6b34" if i==3 else "#cfe0cb"}"/>'
                 + wrap(label, 64 + w // 2, y + 30, size=19,
                        fill="#ffffff" if i == 3 else "#22301f", maxlen=44))
    caption = f"Bei {a}:{b} wird aus 1 cm auf dem Plan {fmt_real(ratio)} in echt. Miss, mal die Zahl, fertig."
    return svg_doc(title, rows, caption), caption

scale_dirs = sorted([d for d in (BASE / "massstabsrechner").iterdir()
                     if d.is_dir() and re.match(r"\d+-zu-\d+$", d.name)])
assert len(scale_dirs) == 35, len(scale_dirs)
for d in scale_dirs:
    a, b = map(int, d.name.split("-zu-"))
    name = f"erklaer-massstab-{d.name}.svg"
    svg, caption = scale_diagram(a, b)
    (ASSETS / name).write_text(svg)
    alt = f"Maßstab {a} zu {b}: 1 Zentimeter auf dem Plan sind {fmt_real(b/a)} in echt, dazu 2, 5 und 10 Zentimeter"
    fig = figure(f"../../assets/{name}", alt, caption)
    p = d / "index.html"
    t = p.read_text()
    if name not in t:
        anchor = '<section class="table-section" id="praxis-check">'
        assert anchor in t, d.name
        p.write_text(t.replace(anchor, fig + anchor, 1))
        changed.append(f"massstabsrechner/{d.name}")

# --- 4. Legal / about / contact / 404 / ratgeber index illustrations ---
def icon_svg(title, caption, paths):
    body = (f'<circle cx="400" cy="255" r="105" fill="#ffffff" stroke="#2e6b34" stroke-width="3"/>'
            f'<g transform="translate(310,165) scale(7.5)" fill="none" stroke="#2e6b34" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{paths}</g>'
            f'<text x="400" y="405" text-anchor="middle" font-family="system-ui,sans-serif" '
            f'font-size="22" font-weight="700" fill="#22301f">Hastle</text>')
    return svg_doc(title, body, caption)

LEGAL = {
 "impressum.html": ("impressum", "Wer hinter maßklar steckt",
   "Name, Kontakt und Verantwortung stehen hier offen. Kein Versteckspiel.",
   '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path d="M9 12h6M9 16h6"/>'),
 "datenschutz.html": ("datenschutz", "Deine Daten bleiben deine",
   "Rechner laufen in deinem Browser. Was wir speichern, steht hier ehrlich drin.",
   '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/><path d="M9 12l2 2 4-4"/>'),
 "kontakt.html": ("kontakt", "Schreib uns einfach",
   "Fehler gefunden oder Idee im Kopf? Eine E-Mail reicht, wir lesen sie.",
   '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>'),
 "nutzungsbedingungen.html": ("nutzungsbedingungen", "Klare Regeln, kurz erklärt",
   "Rechner sind Richtwerte, keine Beratung. Die Regeln dazu stehen hier.",
   '<path d="M12 4v16M6 20h12M12 6H5m7 0h7"/><path d="M5 6l-2 5a3.5 3.5 0 0 0 4 0L5 6zM19 6l-2 5a3.5 3.5 0 0 0 4 0l-2-5z"/>'),
 "ueber-massklar.html": ("ueber-massklar", "Ein Mensch baut diese Seite",
   "maßklar ist ein Hastle-Produkt. Gebaut, geprüft und erklärt von Hand.",
   '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8v.01"/>'),
 "404.html": ("404", "Diese Seite gibt es nicht",
   "Vielleicht ein alter Link. Zurück zur Startseite und neu rechnen.",
   '<circle cx="12" cy="12" r="8.5"/><path d="M15 9l-2 6-4-2 2-6z"/>'),
 "ratgeber/index.html": ("ratgeber", "Erst lesen, dann rechnen",
   "Jede Anleitung erklärt ein Thema von Anfang an, mit Beispielen zum Nachrechnen.",
   '<path d="M5 4h13v16H5z"/><path d="M5 4v16M9 8h6M9 12h6"/>'),
}
for path, (slug, title, caption, paths) in LEGAL.items():
    name = f"erklaer-{slug}.svg"
    (ASSETS / name).write_text(icon_svg(title, caption, paths))
    prefix = "../assets/" if path.startswith("ratgeber/") else "assets/"
    fig = figure(f"{prefix}{name}", f"{title}: {caption}", caption)
    p = BASE / path
    t = p.read_text()
    if name not in t:
        # insert after hero section close, before next section
        m = re.search(r'(</section>\s*\n\s*<section)', t)
        assert m, path
        p.write_text(t[:m.start()] + "</section>\n" + fig + "<section" + t[m.end():])
        changed.append(path)

# cache bump styles version if present
for p in BASE.rglob("*.html"):
    if ".git" in p.parts: continue
    t = p.read_text()
    nt = re.sub(r"styles\.min\.css\?v=\d+", "styles.min.css?v=51", t)
    if nt != t: p.write_text(nt)

print("changed:", len(changed))
for c in changed: print(" ", c)
