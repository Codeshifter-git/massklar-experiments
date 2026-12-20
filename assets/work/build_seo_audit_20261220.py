#!/usr/bin/env python3
"""SEO/content audit fixes 2026-12-20 (experiments only, no commit).

Idempotent-ish: every edit checks whether it is already applied.
Scale pages are NOT regenerated here (that would overwrite the uncommitted
calculator JS/input changes); only a WebPage dateModified JSON-LD block and
the stylesheet version are scripted onto them. The scale generator
(massstabsrechner/work/build_scale_pages.py) carries the same WebPage node
for future regenerations.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "https://massklar-rechner.de"
ORG = {
    "@type": "Organization",
    "@id": BASE + "/#organization",
    "name": "maßklar",
    "url": BASE + "/",
    "logo": {"@type": "ImageObject", "url": BASE + "/assets/logo-mark.svg"},
}
AUTHOR = {"@type": "Person", "name": "Hastle", "alternateName": "Hastle",
          "description": "BSCS-Student", "url": BASE + "/ueber-massklar.html"}

changed = []


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


def write(p, s):
    old = read(p)
    if old != s:
        (ROOT / p).write_text(s, encoding="utf-8")
        changed.append(p)


def rep(s, old, new, count=1, label=""):
    if new in s:
        return s
    if old not in s:
        raise AssertionError(f"not found ({label}): {old[:90]!r}")
    return s.replace(old, new, count)


def rep_all(s, old, new, label=""):
    if old not in s:
        return s
    return s.replace(old, new)


PAGES = sorted(
    [str(p.relative_to(ROOT)) for p in ROOT.glob("**/index.html")]
    + ["index.html", "404.html", "kontakt.html", "ueber-massklar.html",
       "datenschutz.html", "impressum.html", "nutzungsbedingungen.html"])
PAGES = [p for p in dict.fromkeys(PAGES)
         if not p.startswith("admin/") and "/work/" not in p]

# ---------------------------------------------------------------- generic head
BRAND_FIX = ["prozentrechner/index.html", "quadratmeter-rechner/index.html",
             "schlafzyklus-rechner/index.html", "stunden-rechner/index.html",
             "ueber-massklar.html"]
for p in PAGES:
    s = read(p)
    if 'name="theme-color"' not in s:
        s, n = re.subn(r'(<meta name="viewport" content="width=device-width, initial-scale=1(?:\.0)?">)',
                       r'\1\n    <meta name="theme-color" content="#f5f4ed">', s, count=1)
        assert n == 1, p + " theme"
    s = rep_all(s, 'href="http://www.gesetze-im-internet.de/',
                'href="https://www.gesetze-im-internet.de/')
    s = rep_all(s, "styles.min.css?v=65", "styles.min.css?v=66")
    if p in BRAND_FIX:
        def add_brand(m):
            t = m.group(1)
            return m.group(0) if t.endswith("| maßklar") else \
                m.group(0).replace(t, t + " | maßklar")
        s = re.sub(r"<title>([^<]+)</title>", add_brand, s, count=1)
        s = re.sub(r'(<meta property="og:title" content=")([^"]+)(")',
                   lambda m: m.group(0) if m.group(2).endswith("| maßklar")
                   else m.group(1) + m.group(2) + " | maßklar" + m.group(3), s, count=1)
        s = re.sub(r'(<meta name="twitter:title" content=")([^"]+)(")',
                   lambda m: m.group(0) if m.group(2).endswith("| maßklar")
                   else m.group(1) + m.group(2) + " | maßklar" + m.group(3), s, count=1)
    write(p, s)

# heading skip h1->h3 on finance tools: first note heading becomes h2
for p in ["brutto-netto-rechner/index.html", "grundsteuer-rechner/index.html",
          "kreditrechner/index.html", "steuerklassenrechner/index.html",
          "stundenlohn-rechner/index.html"]:
    s = read(p)
    s = re.sub(r'(<div class="[a-z]+-note">\s*)<h3>([^<]+)</h3>',
               r"\1<h2>\2</h2>", s, count=1)
    write(p, s)
for css in ["styles.css", "styles.min.css"]:
    s = read(css)
    rule = (".bruttonetto-note h2,.grundsteuer-note h2,.kredit-note h2"
            "{margin:0 0 8px;color:var(--green-dark);font:700 18px var(--display)}")
    if ".bruttonetto-note h2" not in s:
        s = s.rstrip() + "\n" + rule + "\n"
    write(css, s)

# ---------------------------------------------------------------- 404 + robots
s = read("404.html")
s = re.sub(r'\s*<link rel="canonical"[^>]*>', "", s)
s = re.sub(r'\s*<meta property="og:url"[^>]*>', "", s)
if 'name="robots"' not in s:
    s = rep(s, '<meta name="theme-color" content="#f5f4ed">',
            '<meta name="theme-color" content="#f5f4ed">\n'
            '    <meta name="robots" content="noindex, follow">', label="404 robots")
s = rep_all(s, "Alle 15 Rechner von maßklar", "Alle 17 Rechner von maßklar")
write("404.html", s)

s = read("robots.txt")
if "Disallow: /admin/" not in s:
    s = rep(s, "Allow: /\n", "Allow: /\nDisallow: /admin/\n", label="robots")
write("robots.txt", s)

# ---------------------------------------------------------------- Bürgergeld
p = "buergergeld-rechner/index.html"
s = read(p)
s = rep_all(s, "Seit 1. Juli 2026 heißt die Leistung offiziell Grundsicherungsgeld "
               "(früher Bürgergeld), an der Höhe hat sich dadurch nichts geändert.",
            "Seit 1. Juli 2026 heißt die Leistung Grundsicherungsgeld "
            "(früher Bürgergeld), an der Höhe hat sich dadurch nichts geändert.")
s = rep(s, "Die Regelsätze bleiben bis 30. Juni 2028 gleich: alleinstehend 563 €. "
           "Die nächste Anpassung folgt am 1. Juli 2028.",
        "Nach dem Gesetz sollen die Regelsätze bis 30. Juni 2028 gleich bleiben: "
        "alleinstehend 563 €. Die nächste Anpassung folgt am 1. Juli 2028. "
        "Offiziell gilt das erst, wenn das Gesetz im Bundesgesetzblatt verkündet ist.",
        label="bg nullrunde")
s = rep(s, "Nein, es ist eine Nullrunde: Am 1. Januar 2027 steigen die Regelsätze nicht. "
           "Sie bleiben bis 30. Juni 2028 gleich, alleinstehend 563 € im Monat. "
           "Die nächste Anpassung folgt erst am 1. Juli 2028.",
        "Nein, es ist eine Nullrunde: Am 1. Januar 2027 steigen die Regelsätze nicht. "
        "Sie sollen bis 30. Juni 2028 gleich bleiben, alleinstehend 563 € im Monat. "
        "Die nächste Anpassung folgt erst am 1. Juli 2028. Offiziell gilt die Nullrunde "
        "erst nach der Verkündung im Bundesgesetzblatt.", label="bg faq visible")
# Antrag semantic sentence, right before Fazit link paragraph about Minijob
s = rep(s, '<p class="table-intro">Du verdienst etwas dazu, zum Beispiel im Minijob?',
        "<p>Das Geld kommt nicht von allein: <strong>Grundsicherungsgeld gibt es nur auf "
        "Antrag beim Jobcenter.</strong> Der Antrag wirkt ab dem Monat, in dem du ihn "
        "stellst. Stell ihn also früh, auch wenn noch Unterlagen fehlen.</p>\n"
        '          <p class="table-intro">Du verdienst etwas dazu, zum Beispiel im Minijob?',
        label="bg antrag")
# Quellen with real BMAS / SGB II links
s = rep(s, "<p>Quellen: Regelsätze 2026 nach dem SGB II (Stufe 1: 563 €, alle sechs "
           "Stufen stehen in der Tabelle oben). Seit 1. Juli 2026 heißt die Leistung "
           "Grundsicherungsgeld (13. SGB-II-Änderungsgesetz), die Sätze sind gleich geblieben.</p>",
        '<p>Quellen: <a href="https://www.bmas.de/DE/Arbeit/Grundsicherung-fuer-Arbeitsuchende/'
        'Leistungen-und-Bedarfe-in-der-Grundsicherung-fuer-Arbeitsuchende/'
        'leistungen-und-bedarfe-in-der-grundsicherung-fuer-arbeitsuchende-art.html" '
        'target="_blank" rel="noopener">BMAS - Leistungen und Bedarfe in der Grundsicherung '
        'für Arbeitsuchende (Regelbedarfe 2026)</a>; '
        '<a href="https://www.gesetze-im-internet.de/sgb_2/" target="_blank" rel="noopener">'
        'SGB II - Grundsicherung für Arbeitsuchende</a> (Stufe 1: 563 €, alle sechs Stufen '
        'stehen in der Tabelle oben). Seit 1. Juli 2026 heißt die Leistung '
        'Grundsicherungsgeld (13. SGB-II-Änderungsgesetz), die Sätze sind gleich geblieben.</p>',
        label="bg quellen")
s = rep(s, "Freibetrag bei Arbeit: § 11b SGB II.",
        'Freibetrag bei Arbeit: <a href="https://www.gesetze-im-internet.de/sgb_2/__11b.html" '
        'target="_blank" rel="noopener">§ 11b SGB II</a>.', label="bg 11b")
s = rep(s, "(Drucksache 688/26). Das Gesetz kann jetzt ausgefertigt und im "
           "Bundesgesetzblatt verkündet werden.</p>",
        "(Drucksache 688/26). Das Gesetz kann jetzt ausgefertigt und im "
        "Bundesgesetzblatt verkündet werden. Bis zur Verkündung ist die Nullrunde "
        "beschlossen, aber noch nicht offiziell in Kraft.</p>",
        label="bg quellen verk")
s = rep_all(s, "Stand: November 2026", "Stand: Dezember 2026")
s = rep_all(s, "Stand November 2026", "Stand Dezember 2026")
s = rep_all(s, "Zuletzt geprüft am 19. Dezember 2026", "Zuletzt geprüft am 20. Dezember 2026")
write(p, s)

# ---------------------------------------------------------------- homepage
p = "index.html"
s = read(p)
s = rep_all(s, "zuletzt geprüft am 2. Dezember 2026", "zuletzt geprüft am 20. Dezember 2026")
s = rep_all(s, "Aktualisiert: 18. Dezember 2026", "Aktualisiert: 20. Dezember 2026")
ICON_BOOK = ('<svg viewBox="0 0 24 24" width="20" height="20" fill="none" '
             'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
             'stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>'
             '<path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>')
ARROW = ('<span class="tool-arrow" aria-hidden="true"><svg class="icon" viewBox="0 0 24 24" '
         'width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '
         'focusable="false"><path d="M7 17L17 7"/><path d="M8 7h9v9"/></svg></span>')
def card(href, title, desc):
    return (f'<a class="tool-card" href="{href}"><span class="tool-icon" aria-hidden="true">'
            f'{ICON_BOOK}</span><span class="tool-text"><span class="tool-title">{title}</span>'
            f'<span class="tool-desc">{desc}</span></span>{ARROW}</a>')
anchor = re.search(r'<a class="tool-card" href="ratgeber/massstab-uebungen-mit-loesungen/">.*?</a>', s, re.S)
assert anchor, "homepage uebungen card"
if "ratgeber/massstab-technische-zeichnung/" not in s.split("overview")[0]:
    add = ("\n          " + card("ratgeber/massstab-technische-zeichnung/",
           "Maßstab technische Zeichnung",
           "Normreihe nach DIN ISO 5455, Schriftfeld und Beispiele: welcher Maßstab wann gilt.")
           + "\n          " + card("ratgeber/messfehler-werkstatt-vermeiden/",
           "Messfehler in der Werkstatt",
           "7 Fehler, die dein Regal ruinieren: zweimal messen, Holzstärke und Schnittfuge."))
    s = s[:anchor.end()] + add + s[anchor.end():]
write(p, s)

# ---------------------------------------------------------------- ratgeber index
p = "ratgeber/index.html"
s = read(p)
new_desc = ("19 Ratgeber von maßklar, einfach erklärt: Maßstab, Messfehler, Prozent, "
            "Schlafzyklus, BMI, Brutto-Netto, Minijob, Grundsteuer und Indexmiete.")
s = re.sub(r'Ratgeber von maßklar: 18 Anleitungen[^"]*', new_desc, s)
s = s.replace("Achtzehn Anleitungen zum Nachlesen", "Neunzehn Anleitungen zum Nachlesen")
s = s.replace("Grundsteuer, Indexmiete und Minijob.</p>",
              "Grundsteuer, Indexmiete, Minijob und Messfehler in der Werkstatt.</p>")
anchor = re.search(r'<a class="tool-card" href="modellgroesse-berechnen/">.*?</a>', s, re.S)
assert anchor, "ratgeber modell card"
if 'href="messfehler-werkstatt-vermeiden/"' not in s:
    c = card("messfehler-werkstatt-vermeiden/", "Messfehler in der Werkstatt",
             "7 Fehler, die dein Regal ruinieren: zweimal messen, Holzstärke und Schnittfuge.")
    # ratgeber cards use ui-icon arrow; keep homepage arrow, visually same
    s = s[:anchor.end()] + "\n          " + c + s[anchor.end():]
write(p, s)

# ---------------------------------------------------------------- brutto 2027
p = "ratgeber/brutto-netto-2027/index.html"
s = read(p)
s = rep(s, "Die Grenze steigt, weil der Mindestlohn steigt: 14,60 € × 40 Stunden × 52 ÷ 12 = 633 €.",
        "Die Grenze steigt, weil der Mindestlohn steigt: 14,60 € × 10 Stunden pro Woche "
        "× 52 ÷ 12 = 632,67 €, aufgerundet 633 €.", label="brutto2027 arith")
short = ("Brutto-Netto 2027: Mindestlohn 14,60 €, Minijob 633 €, neue Beitragsgrenzen. "
         "Steuerreform bis 18. Dezember 2026 nicht beschlossen.")
s = re.sub(r'Brutto-Netto 2027: Mindestlohn 14,60 €, Minijob 633 € und neue Beitragsgrenzen\. '
           r'Die Steuerreform wurde bis 18\. Dezember 2026 nicht beschlossen, im Januar gelten '
           r'die Steuerwerte von 2026\.', short, s)
s = rep_all(s, "Aktualisiert am 19. Dezember 2026", "Aktualisiert am 20. Dezember 2026")
write(p, s)

# ---------------------------------------------------------------- minijob guide
p = "ratgeber/minijob-berechnen/index.html"
s = read(p)
for old, new in [
    ("<td>43,4 Stunden</td><td>43,4 Stunden</td>", "<td>43,38 Stunden</td><td>43,36 Stunden</td>"),
    ("Das sind 43,4 Stunden im Monat, etwa 10 Stunden in der Woche.",
     "Das sind 43,38 Stunden im Monat, etwa 10,01 Stunden in der Woche."),
    ("Bei 20 € die Stunde sind es 30,1 Stunden.", "Bei 20 € die Stunde sind es 30,15 Stunden."),
    ("187,95 €", "187,96 €"), ("790,95 €", "790,96 €"),
    ("Aktualisiert am 14. Dezember 2026", "Aktualisiert am 20. Dezember 2026"),
]:
    s = rep_all(s, old, new)
# remove competitor calculator source links (whole <li> or inline anchor + separator)
for dom in ["lohnhelden.net", "fixrechner.de", "genauerrechner.de", "quickrechner.de",
            "finanz.de", "unterhaltsrechner.info"]:
    s = re.sub(r'<li><a href="https?://[^"]*' + re.escape(dom) + r'[^"]*"[^>]*>.*?</a></li>\s*',
               "", s, flags=re.S)
    s = re.sub(r'<a href="https?://[^"]*' + re.escape(dom) + r'[^"]*"[^>]*>.*?</a>\s*[·;,]?\s*',
               "", s, flags=re.S)
write(p, s)

# ---------------------------------------------------------------- BMI quellen
for p in ["bmi-rechner/index.html", "ratgeber/bmi-frauen-maenner/index.html"]:
    s = read(p)
    for dom in ["derfitness.guru", "getanomalie.com", "contacal.com",
                "hirslanden.ch", "de.wikipedia.org"]:
        s = re.sub(r'<li><a href="https?://[^"]*' + re.escape(dom) + r'[^"]*"[^>]*>.*?</a></li>\s*',
                   "", s, flags=re.S)
        s = re.sub(r'\s*[·;,]\s*<a href="https?://[^"]*' + re.escape(dom) +
                   r'[^"]*"[^>]*>.*?</a>', "", s, flags=re.S)
        s = re.sub(r'<a href="https?://[^"]*' + re.escape(dom) + r'[^"]*"[^>]*>.*?</a>\s*[·;,]?\s*',
                   "", s, flags=re.S)
    write(p, s)
s = read("bmi-rechner/index.html")
s = rep_all(s, "Zuletzt geprüft am 30. November 2026", "Zuletzt geprüft am 20. Dezember 2026")
write("bmi-rechner/index.html", s)

# ---------------------------------------------------------------- semantic gaps
# hub: Dreisatz paragraph in "Maßstab berechnen: so funktioniert's"
p = "massstabsrechner/index.html"
s = read(p)
if "Dreisatz" not in s:
    m = re.search(r'(<h3>Wie lang ist es in echt\?</h3>\s*<p>.*?</p>)', s, re.S)
    assert m, "hub dreisatz anchor"
    add = ("\n            <p>Das ist ein <strong>Dreisatz</strong>: 1 cm auf dem Plan sind "
           "bei 1:50 genau 50 cm in echt. 4 cm sind viermal so viel, also 200 cm. "
           "Erst den Wert für 1 cm finden, dann malnehmen. Mehr geht nicht schief.</p>")
    s = s[:m.end()] + add + s[m.end():]
write(p, s)

# tage: Kalenderwoche paragraph after Arbeitstage step
p = "tage-rechner/index.html"
s = read(p)
if "Kalenderwoche" not in s:
    m = re.search(r'(<h3>Arbeitstage</h3>\s*<p>.*?</p>)', s, re.S)
    assert m, "tage kw anchor"
    add = ("\n            <p>Und die <strong>Kalenderwoche</strong>? Sie beginnt am Montag. "
           "Die erste Kalenderwoche ist die Woche mit dem ersten Donnerstag im Jahr. "
           "Darum kann der 1. Januar noch zur letzten Kalenderwoche des alten Jahres gehören.</p>")
    s = s[:m.end()] + add + s[m.end():]
write(p, s)

# messfehler: Messschieber/Toleranz in fehler-3, Anreißen in fehler-5, Quellen
p = "ratgeber/messfehler-werkstatt-vermeiden/index.html"
s = read(p)
if "Messschieber" not in s:
    m = re.search(r'(<section class="table-section" id="fehler-3">.*?</p><p>.*?</p>)', s, re.S)
    assert m, "messfehler 3 anchor"
    add = ("<p>Für kleine Maße ist der <strong>Messschieber</strong> das ehrlichere Werkzeug. "
           "Er misst Brettstärke und Bohrer auf Zehntelmillimeter genau. Aber auch er braucht "
           "eine <strong>Toleranz</strong>: Plus minus 1 mm ist beim Regal okay, beim "
           "Scharnierloch nicht.</p>")
    s = s[:m.end()] + add + s[m.end():]
if "Anreißen" not in s:
    m = re.search(r'(<section class="table-section" id="fehler-5">.*?</p><p>.*?</p>)', s, re.S)
    assert m, "messfehler 5 anchor"
    add = ("<p>Besser ist <strong>Anreißen</strong> statt Anzeichnen: Mit Streichmaß oder "
           "Anreißnadel ritzt du eine feine Linie ins Holz. Die Säge findet diese Linie "
           "genau. Ein dicker Bleistiftstrich lässt dir dagegen zwei Schnittkanten zur Wahl.</p>")
    s = s[:m.end()] + add + s[m.end():]
if 'id="quellen"' not in s:
    s = rep(s, '<section class="author-card guide-author"',
            '<section class="table-section" id="quellen"><div style="max-width:800px;margin:0 auto">'
            '<h2>Quellen</h2><p class="sources-line">Quellen: '
            '<a href="https://Standards.Iteh.ai/catalog/standards/iso/94a8ea84-51ee-4962-b165-'
            '0e3d424fd571/iso-5455-1979" target="_blank" rel="noopener">ISO 5455 - Technical '
            'drawings, Scales (Maßstäbe in technischen Zeichnungen)</a>; '
            '<a href="https://de.wikibooks.org/wiki/Holzverarbeitung_f%C3%BCr_zwischendurch:'
            'Tischlerei:_Handwerkzeug_und_Handmaschinen" target="_blank" rel="noopener">'
            'Wikibooks - Tischlerei: Handwerkzeug und Handmaschinen (Messschieber, Streichmaß, '
            'Anreißen)</a>. Zuletzt geprüft am 20. Dezember 2026.</p></div></section>\n'
            '<section class="author-card guide-author"', label="messfehler quellen")
s = rep_all(s, "Aktualisiert am 18. Dezember 2026", "Aktualisiert am 20. Dezember 2026")
write(p, s)

# ---------------------------------------------------------------- internal links
# (page, anchor regex, sentence html inserted after anchor paragraph)
LINKS = [
    # Stundenlohn from brutto tool + arbeitszeit tool
    ("brutto-netto-rechner/index.html", r"Was der Rechner braucht",
     None),
]
def insert_after_para(page, needle, sentence):
    s = read(page)
    if sentence.split('href="')[1].split('"')[0] in s and needle in s and \
            sentence[:40] in s:
        return
    i = s.find(needle)
    assert i >= 0, f"{page}: needle {needle[:50]}"
    j = s.find("</p>", i)
    assert j >= 0
    s = s[:j + 4] + "\n            <p>" + sentence + "</p>" + s[j + 4:]
    write(page, s)

insert_after_para("brutto-netto-rechner/index.html", "Was der Rechner braucht",
    'Willst du wissen, was deine Stunde wert ist? Der '
    '<a href="../stundenlohn-rechner/">Stundenlohn-Rechner</a> teilt dein Gehalt '
    'durch deine Stunden, brutto und netto.')
insert_after_para("stunden-rechner/index.html", "Zeitumstellung",
    'Nach der Nachtschicht zählt der Schlaf. Der Ratgeber '
    '<a href="../ratgeber/schlafzyklus-verstehen/">Schlafzyklus verstehen</a> '
    'zeigt, warum du am besten am Ende eines Zyklus aufwachst. Und was deine '
    'Stunde wert ist, rechnet der <a href="../stundenlohn-rechner/">Stundenlohn-Rechner</a>.')
insert_after_para("ratgeber/massstab-technische-zeichnung/index.html", "DIN ISO 5455",
    'Und in der Werkstatt? Die <a href="../messfehler-werkstatt-vermeiden/">'
    '7 Messfehler in der Werkstatt</a> ruinieren mehr Regale als jeder falsche Maßstab.')
insert_after_para("ratgeber/brutto-netto-2026/index.html", "Steuerklasse I",
    'Welche Klasse sich für euch lohnt, zeigt der '
    '<a href="../../steuerklassenrechner/">Steuerklassenrechner</a> im Vergleich '
    'III/V gegen IV/IV.')
insert_after_para("ratgeber/brutto-netto-2027/index.html", "Minijob-Grenze 633",
    'Für Paare bleibt die Klassenfrage: Der '
    '<a href="../../steuerklassenrechner/">Steuerklassenrechner</a> vergleicht '
    'III/V mit IV/IV.')
insert_after_para("ratgeber/minijob-berechnen/index.html", "Midijob",
    'Reicht der Minijob allein nicht, kann Aufstocken helfen: Der '
    '<a href="../../buergergeld-rechner/">Grundsicherungsgeld-Rechner</a> schätzt, '
    'was das Jobcenter dazuzahlt.')
insert_after_para("indexmiete-rechner/index.html", "Kappungsgrenze",
    'Steigt die Miete, steigt oft auch die Nebenkostenfrage: Was die '
    '<a href="../grundsteuer-rechner/">Grundsteuer</a> im Jahr kostet und ob dir '
    '<a href="../buergergeld-rechner/">Grundsicherungsgeld</a> zusteht, '
    'rechnen die beiden Rechner daneben.')
insert_after_para("ratgeber/indexmiete-berechnen/index.html", "Verbraucherpreisindex",
    'Zur Miete kommen die Nebenkosten. Wie die '
    '<a href="../grundsteuer-berechnen/">Grundsteuer berechnet</a> wird, '
    'steht im eigenen Ratgeber daneben.')
insert_after_para("ratgeber/tage-bis-rente/index.html", "Rentendatum",
    'Bis dahin zählen auch die Nächte: Der Ratgeber '
    '<a href="../schlafzyklus-verstehen/">Schlafzyklus verstehen</a> erklärt '
    'die 90-Minuten-Regel fürs Aufwachen.')

print("content edits:", len(changed))
for c in changed:
    print(" ", c)

# ---------------------------------------------------------------- schema
# tool: (path, url-path, name, category, dateModified)
TOOLS = [
    ("massstabsrechner/index.html", "/massstabsrechner/", "Maßstabsrechner", "UtilitiesApplication", "2026-12-20"),
    ("massstabsrechner/modellbau/index.html", "/massstabsrechner/modellbau/", "Modellbau-Maßstabsrechner", "UtilitiesApplication", "2026-11-16"),
    ("altersrechner/index.html", "/altersrechner/", "Altersrechner", "UtilitiesApplication", "2026-11-16"),
    ("prozentrechner/index.html", "/prozentrechner/", "Prozentrechner", "UtilitiesApplication", "2026-11-25"),
    ("bmi-rechner/index.html", "/bmi-rechner/", "BMI-Rechner", "HealthApplication", "2026-12-20"),
    ("tage-rechner/index.html", "/tage-rechner/", "Tage-Rechner", "UtilitiesApplication", "2026-12-20"),
    ("stunden-rechner/index.html", "/stunden-rechner/", "Arbeitszeitrechner", "UtilitiesApplication", "2026-11-26"),
    ("indexmiete-rechner/index.html", "/indexmiete-rechner/", "Indexmiete-Rechner", "FinanceApplication", "2026-12-11"),
    ("quadratmeter-rechner/index.html", "/quadratmeter-rechner/", "Quadratmeter-Rechner", "UtilitiesApplication", "2026-12-18"),
    ("schlafzyklus-rechner/index.html", "/schlafzyklus-rechner/", "Schlafzyklus-Rechner", "HealthApplication", "2026-11-26"),
    ("buergergeld-rechner/index.html", "/buergergeld-rechner/", "Grundsicherungsgeld-Rechner", "FinanceApplication", "2026-12-20"),
    ("grundsteuer-rechner/index.html", "/grundsteuer-rechner/", "Grundsteuer-Rechner", "FinanceApplication", "2026-11-30"),
    ("kreditrechner/index.html", "/kreditrechner/", "Kreditrechner", "FinanceApplication", "2026-12-14"),
    ("brutto-netto-rechner/index.html", "/brutto-netto-rechner/", "Brutto-Netto-Rechner", "FinanceApplication", "2026-11-30"),
    ("steuerklassenrechner/index.html", "/steuerklassenrechner/", "Steuerklassenrechner", "FinanceApplication", "2026-11-30"),
    ("minijob-rechner/index.html", "/minijob-rechner/", "Minijob-Rechner", "FinanceApplication", "2026-12-14"),
    ("stundenlohn-rechner/index.html", "/stundenlohn-rechner/", "Stundenlohn-Rechner", "FinanceApplication", "2026-12-01"),
]
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)

def ld_blocks(s):
    return [(m, json.loads(m.group(1))) for m in LD_RE.finditer(s)]

def dump_ld(obj):
    return ('<script type="application/ld+json">\n'
            + json.dumps(obj, ensure_ascii=False, indent=2) + "\n    </script>")

def meta_desc(s):
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    return m.group(1) if m else ""

for path, urlp, name, cat, dmod in TOOLS:
    s = read(path)
    blocks = ld_blocks(s)
    has_app = any('"WebApplication"' in json.dumps(d) for _, d in blocks)
    if not has_app:
        graph = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebApplication", "name": name, "url": BASE + urlp,
             "applicationCategory": cat, "operatingSystem": "Web", "inLanguage": "de",
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
             "description": meta_desc(s), "author": AUTHOR, "publisher": ORG,
             "dateModified": dmod},
            {"@type": "WebPage", "@id": BASE + urlp + "#webpage", "url": BASE + urlp,
             "name": name, "inLanguage": "de", "author": AUTHOR, "publisher": ORG,
             "dateModified": dmod}]}
        # insert before first existing ld+json, else before </head>
        m = LD_RE.search(s)
        if m:
            s = s[:m.start()] + dump_ld(graph) + "\n    " + s[m.start():]
        else:
            s = s.replace("</head>", "    " + dump_ld(graph) + "\n  </head>", 1)
    else:
        # existing WebApplication (hub, quadrat, minijob): sync dateModified,
        # publisher @id/logo, add WebPage node if missing (minijob)
        for m, d in reversed(blocks):
            txt = json.dumps(d, ensure_ascii=False)
            if '"WebApplication"' not in txt:
                continue
            nodes = d.get("@graph", [d])
            for n in nodes:
                if n.get("@type") in ("WebApplication", "WebPage"):
                    n["dateModified"] = dmod
                    n["publisher"] = ORG
            if not any(n.get("@type") == "WebPage" for n in nodes):
                nodes.append({"@type": "WebPage", "@id": BASE + urlp + "#webpage",
                              "url": BASE + urlp, "name": name, "inLanguage": "de",
                              "author": AUTHOR, "publisher": ORG, "dateModified": dmod})
                d["@graph"] = nodes
            s = s[:m.start()] + dump_ld(d) + s[m.end():]
            break
    write(path, s)

# guides: Article image/mainEntity/publisher, date sync
GUIDE_DATES = {  # substantive edits today or visible/schema mismatch (later date wins)
    "messfehler-werkstatt-vermeiden": "2026-12-20",
    "minijob-berechnen": "2026-12-20",
    "brutto-netto-2027": "2026-12-20",
    "bmi-frauen-maenner": "2026-12-20",
    "indexmiete-berechnen": "2026-12-11",
}
guide_dates = {}
for gdir in sorted((ROOT / "ratgeber").iterdir()):
    if not gdir.is_dir():
        continue
    path = f"ratgeber/{gdir.name}/index.html"
    s = read(path)
    if gdir.name == "bmi-frauen-maenner":
        s = s.replace("Aktualisiert am 30. November 2026", "Aktualisiert am 20. Dezember 2026")
    hero = re.search(r'<img src="\.\./\.\./(assets/[^"]+)"', s)
    for m, d in reversed(ld_blocks(s)):
        if d.get("@type") != "Article":
            continue
        if hero and not d.get("image"):
            d["image"] = [BASE + "/" + hero.group(1)]
        d["mainEntityOfPage"] = {"@type": "WebPage",
                                 "@id": f"{BASE}/ratgeber/{gdir.name}/"}
        d["publisher"] = ORG
        if gdir.name in GUIDE_DATES:
            d["dateModified"] = GUIDE_DATES[gdir.name]
        guide_dates[gdir.name] = d.get("dateModified")
        s = s[:m.start()] + dump_ld(d) + s[m.end():]
        break
    # Messfehler breadcrumb (only guide without one)
    if gdir.name == "messfehler-werkstatt-vermeiden" and '"BreadcrumbList"' not in s:
        bc = {"@context": "https://schema.org", "@type": "BreadcrumbList",
              "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "Startseite", "item": BASE + "/"},
                  {"@type": "ListItem", "position": 2, "name": "Ratgeber", "item": BASE + "/ratgeber/"},
                  {"@type": "ListItem", "position": 3, "name": "Messfehler in der Werkstatt",
                   "item": BASE + "/ratgeber/messfehler-werkstatt-vermeiden/"}]}
        m = LD_RE.search(s)
        s = s[:m.start()] + dump_ld(bc) + "\n    " + s[m.start():]
    write(path, s)

# homepage + ratgeber index WebPage dateModified
for path, urlp, dmod in [("index.html", "/", "2026-12-20"),
                         ("ratgeber/index.html", "/ratgeber/", "2026-12-20")]:
    s = read(path)
    done = False
    for m, d in reversed(ld_blocks(s)):
        nodes = d.get("@graph", [d])
        for n in nodes:
            if n.get("@type") == "WebPage" and n.get("url", BASE + urlp).rstrip("/") == (BASE + urlp).rstrip("/"):
                n["dateModified"] = dmod
                n.setdefault("@id", BASE + urlp + "#webpage")
                n["publisher"] = ORG
                done = True
        if done:
            s = s[:m.start()] + dump_ld(d) + s[m.end():]
            break
    if not done:
        node = {"@context": "https://schema.org", "@type": "WebPage",
                "@id": BASE + urlp + "#webpage", "url": BASE + urlp, "inLanguage": "de",
                "author": AUTHOR, "publisher": ORG, "dateModified": dmod}
        m = LD_RE.search(s)
        s = s[:m.start()] + dump_ld(node) + "\n    " + s[m.start():]
    write(path, s)

# scale pages: WebPage dateModified from visible "Aktualisiert: 10. Dezember 2026"
MONTHS = {"Januar": 1, "Februar": 2, "März": 3, "April": 4, "Mai": 5, "Juni": 6,
          "Juli": 7, "August": 8, "September": 9, "Oktober": 10, "November": 11, "Dezember": 12}
scale_dates = {}
for p in PAGES:
    if not re.match(r"massstabsrechner/[^/]+/index\.html$", p) or "modellbau" in p:
        continue
    s = read(p)
    m = re.search(r"Aktualisiert:\s*(\d{1,2})\.\s*(\w+)\s+(\d{4})", s)
    assert m, p + " visible date"
    dmod = f"{m.group(3)}-{MONTHS[m.group(2)]:02d}-{int(m.group(1)):02d}"
    urlp = "/" + p.replace("index.html", "")
    scale_dates[urlp] = dmod
    if '"WebPage"' not in s:
        title = re.search(r"<title>([^<]+)</title>", s).group(1).replace(" | maßklar", "")
        node = {"@context": "https://schema.org", "@type": "WebPage",
                "@id": BASE + urlp + "#webpage", "url": BASE + urlp, "name": title,
                "inLanguage": "de", "author": AUTHOR, "publisher": ORG,
                "dateModified": dmod}
        mm = LD_RE.search(s)
        s = s[:mm.start()] + dump_ld(node) + "\n    " + s[mm.start():]
        write(p, s)

# ---------------------------------------------------------------- sitemap sync
lastmod = {BASE + "/": "2026-12-20", BASE + "/ratgeber/": "2026-12-20"}
for _, urlp, _, _, dmod in TOOLS:
    lastmod[BASE + urlp] = dmod
for g, dmod in guide_dates.items():
    if dmod:
        lastmod[f"{BASE}/ratgeber/{g}/"] = dmod
for urlp, dmod in scale_dates.items():
    lastmod[BASE + urlp] = dmod
s = read("sitemap.xml")
def sync(m):
    loc, old = m.group(1), m.group(2)
    return f"<loc>{loc}</loc><lastmod>{lastmod.get(loc, old)}</lastmod>"
s = re.sub(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", sync, s)
s = re.sub(r"(<loc>https://massklar-rechner\.de/ratgeber/messfehler-werkstatt-vermeiden/</loc>\s*"
           r"<lastmod>)[^<]+(</lastmod>)", r"\g<1>2026-12-20\g<2>", s)
write("sitemap.xml", s)

# ---------------------------------------------------------------- llms.txt / index.md
s = read("llms.txt")
s = s.replace("- [Bürgergeld-Rechner](https://massklar-rechner.de/buergergeld-rechner/)",
              "- [Grundsicherungsgeld-Rechner](https://massklar-rechner.de/buergergeld-rechner/)")
if "messfehler-werkstatt-vermeiden" not in s:
    s = s.replace("- [Indexmiete berechnen](https://massklar-rechner.de/ratgeber/indexmiete-berechnen/)",
                  "- [Indexmiete berechnen](https://massklar-rechner.de/ratgeber/indexmiete-berechnen/)\n"
                  "- [Messfehler in der Werkstatt vermeiden](https://massklar-rechner.de/ratgeber/messfehler-werkstatt-vermeiden/)")
if "## Rechner (17)" not in s:
    s = s.replace("## Wichtigste Rechner", "## Rechner (17)")
    s = s.replace("## Maßstabsrechner im Detail", "## Maßstabsrechner im Detail (35 Maßstäbe)")
    s = s.replace("## Ratgeber\n", "## Ratgeber (19)\n")
write("llms.txt", s)

s = read("index.md")
# refresh inventory: add missing tools + guides, correct counts + name
s = s.replace("## Rechner (14)", "## Rechner (17)")
s = s.replace("## Ratgeber (12)", "## Ratgeber (19)")
s = s.replace("[Bürgergeld-Rechner]", "[Grundsicherungsgeld-Rechner]")
add_tools = [
    ("steuerklassenrechner", "- [Steuerklassenrechner](https://massklar-rechner.de/steuerklassenrechner/) - III/V oder IV/IV: Welche Steuerklassen-Kombination bringt euch im Monat mehr netto?"),
    ("minijob-rechner", "- [Minijob-Rechner](https://massklar-rechner.de/minijob-rechner/) - 603 € Grenze 2026, 633 € ab 2027: Verdienst, Höchststunden und Arbeitgeberkosten."),
    ("stundenlohn-rechner", "- [Stundenlohn-Rechner](https://massklar-rechner.de/stundenlohn-rechner/) - Was ist deine Stunde wert? Gehalt durch Stunden, brutto und netto."),
]
for slug, line in add_tools:
    if slug not in s:
        s = s.replace("\n## Ratgeber (19)", "\n" + line + "\n\n## Ratgeber (19)")
add_guides = [
    ("brutto-netto-2027", "- [Brutto-Netto 2027](https://massklar-rechner.de/ratgeber/brutto-netto-2027/) - Mindestlohn 14,60 €, Minijob 633 € und die Steuerreform, die noch nicht beschlossen ist."),
    ("grundriss-massstab-berechnen", "- [Grundriss Maßstab berechnen](https://massklar-rechner.de/ratgeber/grundriss-massstab-berechnen/) - 1:100 und 1:50 am Bauplan lesen: Zimmer, Sofa und Tür mit dem Lineal ausmessen."),
    ("kartenmassstab-luftlinie-berechnen", "- [Luftlinie berechnen](https://massklar-rechner.de/ratgeber/kartenmassstab-luftlinie-berechnen/) - Mit Lineal und Kartenmaßstab: Aus Zentimetern auf der Karte werden Kilometer in echt."),
    ("massstab-technische-zeichnung", "- [Maßstab technische Zeichnung](https://massklar-rechner.de/ratgeber/massstab-technische-zeichnung/) - Normreihe nach DIN ISO 5455, Schriftfeld und Beispiele: welcher Maßstab wann gilt."),
    ("massstab-uebungen-mit-loesungen", "- [Maßstab Übungen mit Lösungen](https://massklar-rechner.de/ratgeber/massstab-uebungen-mit-loesungen/) - 15 Aufgaben zum Ausdrucken, von leicht bis schwer, jede Lösung mit Rechenweg."),
    ("messfehler-werkstatt-vermeiden", "- [Messfehler in der Werkstatt](https://massklar-rechner.de/ratgeber/messfehler-werkstatt-vermeiden/) - 7 Fehler, die dein Regal ruinieren: zweimal messen, Holzstärke und Schnittfuge."),
    ("minijob-berechnen", "- [Minijob berechnen](https://massklar-rechner.de/ratgeber/minijob-berechnen/) - 603 € im Monat 2026, 633 € ab 2027, was bleibt netto, was zahlt der Arbeitgeber."),
]
for slug, line in add_guides:
    if slug not in s:
        s = s.replace("\n## Über maßklar", "\n" + line + "\n\n## Über maßklar")
if "35 Maßstab-Seiten" not in s:
    s = s.replace("\n## Über maßklar",
                  "\nDazu kommen 35 Maßstab-Seiten von 1:1 bis 1:200.000 und 10:1, "
                  "alle unter https://massklar-rechner.de/massstabsrechner/ verlinkt.\n\n## Über maßklar")
write("index.md", s)

print("schema/date edits done; total changed entries:", len(changed))

# ---------------------------------------------------------------- EN dictionary
en_path = ROOT / "assets/lang-en.json"
en = json.loads(en_path.read_text(encoding="utf-8"))
EN_NEW = {
    "Am schnellsten geht es über die Rechner unten weiter. Alle 17 Rechner von maßklar sind kostenlos, brauchen keine Anmeldung und zeigen dir das Ergebnis sofort. Suchst du lieber eine Erklärung statt eines Rechners, findest du sie im":
        "The fastest way on is through the calculators below. All 17 maßklar calculators are free, need no sign-up and show your result right away. If you would rather have an explanation than a calculator, you will find it in the",
    ", zuletzt geprüft am 20. Dezember 2026.": ", last checked on 20 December 2026.",
    "Messfehler in der Werkstatt": "Measuring mistakes in the workshop",
    "7 Fehler, die dein Regal ruinieren: zweimal messen, Holzstärke und Schnittfuge.":
        "7 mistakes that ruin your shelf: measure twice, board thickness and saw kerf.",
    "Von Hastle, zuletzt geprüft am 20. Dezember 2026.": "By Hastle, last checked on 20 December 2026.",
    "Über maßklar – kostenlose Online-Rechner | maßklar": "About maßklar – free online calculators | maßklar",
    "Zuletzt geprüft am 20. Dezember 2026.": "Last checked on 20 December 2026.",
    "Willst du wissen, was deine Stunde wert ist? Der": "Want to know what your hour is worth? The",
    "teilt dein Gehalt durch deine Stunden, brutto und netto.":
        "divides your salary by your hours, gross and net.",
    "Nein, es ist eine Nullrunde: Am 1. Januar 2027 steigen die Regelsätze nicht. Sie sollen bis 30. Juni 2028 gleich bleiben, alleinstehend 563 € im Monat. Die nächste Anpassung folgt erst am 1. Juli 2028. Offiziell gilt die Nullrunde erst nach der Verkündung im Bundesgesetzblatt. Der Bundestag hat das Haushaltsbegleitgesetz 2027 am 27. November 2026 verabschiedet, der Bundesrat hat es am 18. Dezember 2026 ohne Vermittlungsausschuss passieren lassen.":
        "No, it is a zero round: on 1 January 2027 the standard rates do not rise. They are set to stay the same until 30 June 2028, €563 a month for a single person. The next adjustment only follows on 1 July 2028. Officially, the zero round only applies once it is promulgated in the Federal Law Gazette. The Bundestag passed the 2027 Budget Accompanying Act on 27 November 2026, and the Bundesrat let it pass on 18 December 2026 without a mediation committee.",
    "Seit 1. Juli 2026 heißt die Leistung Grundsicherungsgeld (früher Bürgergeld), an der Höhe hat sich dadurch nichts geändert. Alleinstehend bekommst du 563 € Regelbedarf im Monat, dazu die Miete. Bei 520 € Warmmiete sind das 1.083 € Bedarf im Monat.":
        "Since 1 July 2026 the benefit is called Grundsicherungsgeld (formerly Bürgergeld), and the amount did not change because of that. Living alone you get €563 standard need per month, plus your rent. With €520 warm rent that is €1,083 of need per month.",
    "Ich bin schwanger (ab der 13. Woche) -": "I am pregnant (from week 13) -",
    "Das Ergebnis ist nur ein Richtwert zur Orientierung. Verbindlich entscheidet das Jobcenter per Bescheid, es prüft auch dein Vermögen und ob deine Miete angemessen ist. Stand: Dezember 2026.":
        "The result is only a guide value. The Jobcenter decides bindingly by official notice; it also checks your assets and whether your rent is reasonable. As of December 2026.",
    "Regelsätze 2026 · Stand: Dezember 2026": "Standard rates 2026 · As of December 2026",
    "Der Bundestag hat das Haushaltsbegleitgesetz 2027 am 27. November 2026 verabschiedet. Der Bundesrat hat am 18. Dezember 2026 keinen Vermittlungsausschuss angerufen. Das Gesetz kann jetzt ausgefertigt und im Bundesgesetzblatt verkündet werden. Nach dem Gesetz sollen die Regelsätze bis 30. Juni 2028 gleich bleiben: alleinstehend 563 €. Die nächste Anpassung folgt am 1. Juli 2028. Offiziell gilt das erst, wenn das Gesetz im Bundesgesetzblatt verkündet ist.":
        "The Bundestag passed the 2027 Budget Accompanying Act on 27 November 2026. The Bundesrat did not call a mediation committee on 18 December 2026. The act can now be signed and promulgated in the Federal Law Gazette. Under the act, the standard rates are to stay the same until 30 June 2028: €563 for a single person. The next adjustment follows on 1 July 2028. Officially, that only applies once the act is promulgated in the Federal Law Gazette.",
    "Freibetrag bei Arbeit (§ 11b SGB II) · Stand: Dezember 2026":
        "Earnings allowance (§ 11b SGB II) · As of December 2026",
    "Das Geld kommt nicht von allein:": "The money does not come on its own:",
    "Grundsicherungsgeld gibt es nur auf Antrag beim Jobcenter.":
        "Grundsicherungsgeld is only paid if you apply at the Jobcenter.",
    "Der Antrag wirkt ab dem Monat, in dem du ihn stellst. Stell ihn also früh, auch wenn noch Unterlagen fehlen.":
        "The application counts from the month you file it. So file early, even if some documents are still missing.",
    "BMAS - Leistungen und Bedarfe in der Grundsicherung für Arbeitsuchende (Regelbedarfe 2026)":
        "BMAS - Benefits and needs in basic income support for jobseekers (standard needs 2026)",
    "SGB II - Grundsicherung für Arbeitsuchende": "SGB II - Basic income support for jobseekers",
    "(Stufe 1: 563 €, alle sechs Stufen stehen in der Tabelle oben). Seit 1. Juli 2026 heißt die Leistung Grundsicherungsgeld (13. SGB-II-Änderungsgesetz), die Sätze sind gleich geblieben.":
        "(Level 1: €563, all six levels are in the table above). Since 1 July 2026 the benefit is called Grundsicherungsgeld (13th SGB II Amendment Act); the rates stayed the same.",
    "Freibetrag bei Arbeit:": "Earnings allowance:",
    ". Haushaltsbegleitgesetz 2027: Bundestag am 27. November 2026, Bundesrat am 18. Dezember 2026 ohne Vermittlungsausschuss (Drucksache 688/26). Das Gesetz kann jetzt ausgefertigt und im Bundesgesetzblatt verkündet werden. Bis zur Verkündung ist die Nullrunde beschlossen, aber noch nicht offiziell in Kraft.":
        ". 2027 Budget Accompanying Act: Bundestag on 27 November 2026, Bundesrat on 18 December 2026 without a mediation committee (printed paper 688/26). The act can now be signed and promulgated in the Federal Law Gazette. Until promulgation, the zero round is decided but not yet officially in force.",
    "Steigt die Miete, steigt oft auch die Nebenkostenfrage: Was die":
        "When the rent rises, the service-charge question often rises too: what",
    "im Jahr kostet und ob dir": "costs per year and whether",
    "zusteht, rechnen die beiden Rechner daneben.":
        "is yours to claim is what the two calculators next door work out.",
    ": 1 cm auf dem Plan sind bei 1:50 genau 50 cm in echt. 4 cm sind viermal so viel, also 200 cm. Erst den Wert für 1 cm finden, dann malnehmen. Mehr geht nicht schief.":
        ": 1 cm on the plan is exactly 50 cm in real life at 1:50. 4 cm is four times that, so 200 cm. First find the value for 1 cm, then multiply. That is all that can go wrong.",
    "Prozentrechner – Prozentwert, Rabatt & mehr berechnen | maßklar":
        "Percentage calculator – calculate percentage value, discount & more | maßklar",
    "Quadratmeter-Rechner: m² für Zimmer & Boden | maßklar":
        "Square metre calculator: m² for rooms & floors | maßklar",
    "19 Ratgeber von maßklar, einfach erklärt: Maßstab, Messfehler, Prozent, Schlafzyklus, BMI, Brutto-Netto, Minijob, Grundsteuer und Indexmiete.":
        "19 maßklar guides, explained simply: scale, measuring mistakes, percentages, sleep cycles, BMI, gross to net, minijobs, property tax and index-linked rent.",
    "Schlafzyklus-Rechner: Schlafenszeit berechnen | maßklar":
        "Sleep cycle calculator: calculate your bedtime | maßklar",
    "Ein Gehalt liegt im Mini- oder Midijob-Bereich: Bis 603 € im Monat zahlst du keine Lohnsteuer, nur den Rentenbeitrag (3,6 %, außer du bist befreit), von 603,01 bis 2.000 € weniger Sozialabgaben (Gleitzone). Die Midijob-Rechnung ist eine Näherung (± ein paar Euro).":
        "A salary is in the mini or midijob range: up to €603 a month you pay no income tax, only the pension contribution (3.6%, unless you are exempt); from €603.01 to €2,000 you pay reduced social contributions (transition zone). The midijob calculation is an approximation (± a few euros).",
    "Arbeitszeitrechner: Arbeitszeit & Stunden berechnen | maßklar":
        "Working time calculator: calculate working time & hours | maßklar",
    "Nach der Nachtschicht zählt der Schlaf. Der Ratgeber":
        "After a night shift, sleep is what counts. The guide",
    "zeigt, warum du am besten am Ende eines Zyklus aufwachst. Und was deine Stunde wert ist, rechnet der":
        "shows why you wake up best at the end of a cycle. And what your hour is worth is worked out by the",
    "Und die": "And the",
    "? Sie beginnt am Montag. Die erste Kalenderwoche ist die Woche mit dem ersten Donnerstag im Jahr. Darum kann der 1. Januar noch zur letzten Kalenderwoche des alten Jahres gehören.":
        "? It starts on Monday. The first calendar week is the week with the first Thursday of the year. That is why 1 January can still belong to the last calendar week of the old year.",
    "Von Hastle · Veröffentlicht am 30. November 2026 · Aktualisiert am 20. Dezember 2026":
        "By Hastle · Published on 30 November 2026 · Updated on 20 December 2026",
    "Welche Klasse sich für euch lohnt, zeigt der": "Which class pays off for you is shown by the",
    "im Vergleich III/V gegen IV/IV.": "comparing III/V with IV/IV.",
    "Brutto-Netto 2027: Mindestlohn 14,60 €, Minijob 633 €, neue Beitragsgrenzen. Steuerreform bis 18. Dezember 2026 nicht beschlossen.":
        "Gross to net 2027: minimum wage €14.60, minijob €633, new contribution ceilings. Tax reform not passed by 18 December 2026.",
    "Für Paare bleibt die Klassenfrage: Der": "For couples the class question remains: the",
    "vergleicht III/V mit IV/IV.": "compares III/V with IV/IV.",
    "Von Hastle · Veröffentlicht am 1. Dezember 2026 · Aktualisiert am 20. Dezember 2026":
        "By Hastle · Published on 1 December 2026 · Updated on 20 December 2026",
    "Sagen wir, du hast einen Minijob an der Grenze. Die Grenze steigt, weil der Mindestlohn steigt: 14,60 € × 10 Stunden pro Woche × 52 ÷ 12 = 632,67 €, aufgerundet 633 €. Wer 2026 an der Grenze war, darf 2027 30 € mehr verdienen.":
        "Say you have a minijob right at the limit. The limit rises because the minimum wage rises: €14.60 × 10 hours per week × 52 ÷ 12 = €632.67, rounded up to €633. If you were at the limit in 2026, you may earn €30 more in 2027.",
    "Zur Miete kommen die Nebenkosten. Wie die": "On top of the rent come the service charges. How",
    "wird, steht im eigenen Ratgeber daneben.": "is calculated is in its own guide next door.",
    "Reicht der Minijob allein nicht, kann Aufstocken helfen: Der":
        "If the minijob alone is not enough, topping up can help: the",
    "schätzt, was das Jobcenter dazuzahlt.": "estimates what the Jobcenter adds.",
    "Von Hastle · Veröffentlicht am 2. Dezember 2026 · Aktualisiert am 20. Dezember 2026":
        "By Hastle · Published on 2 December 2026 · Updated on 20 December 2026",
    "nur das Gehalt zählt. Zum Mindestlohn kannst du etwa 43 Stunden im Monat arbeiten. Bei 15 € die Stunde sind 603 € genau 40,2 Stunden im Monat. Bei 20 € die Stunde sind es 30,15 Stunden.":
        "only the pay counts. At minimum wage you can work about 43 hours a month. At €15 an hour, €603 is exactly 40.2 hours a month. At €20 an hour it is 30.15 hours.",
    "43,38 Stunden": "43.38 hours",
    "43,36 Stunden": "43.36 hours",
    "ein Betrieb 187,96 € an Beiträgen,": "a business €187.96 in contributions,",
    "der Job kostet also insgesamt 790,96 € im Monat. Ein Privathaushalt zahlt 88,16 €, der gleiche Job kostet also 691,16 € im Monat.":
        "so the job costs €790.96 a month in total. A private household pays €88.16, so the same job costs €691.16 a month.",
    "Du nutzt die ganze Grenze im Betrieb, zum Mindestlohn. Das sind 43,38 Stunden im Monat, etwa 10,01 Stunden in der Woche.":
        "You use the full limit at a business, at minimum wage. That is 43.38 hours a month, about 10.01 hours a week.",
    "Arbeitgeber: 603,00 € + 187,96 € Beiträge (31,17 %) =":
        "Employer: €603.00 + €187.96 contributions (31.17%) =",
    "790,96 € Kosten": "€790.96 costs",
    "Lösung: 790,96 € im Monat.": "Answer: €790.96 a month.",
    "Rechenweg: 603,00 € Lohn + 187,96 € Beiträge (31,17 %) = 790,96 €. Mit Befreiung behältst du die vollen 603 €.":
        "Working: €603.00 pay + €187.96 contributions (31.17%) = €790.96. With exemption you keep the full €603.",
    "Bis dahin zählen auch die Nächte: Der Ratgeber":
        "Until then, the nights count too: the guide",
    "erklärt die 90-Minuten-Regel fürs Aufwachen.":
        "explains the 90-minute rule for waking up.",
    "Und in der Werkstatt? Die": "And in the workshop? The",
    "7 Messfehler in der Werkstatt": "7 measuring mistakes in the workshop",
    "ruinieren mehr Regale als jeder falsche Maßstab.":
        "ruin more shelves than any wrong scale.",
    "Von Hastle · Veröffentlicht am 18. Dezember 2026 · Aktualisiert am 20. Dezember 2026":
        "By Hastle · Published on 18 December 2026 · Updated on 20 December 2026",
    "Für kleine Maße ist der": "For small measurements, the",
    "das ehrlichere Werkzeug. Er misst Brettstärke und Bohrer auf Zehntelmillimeter genau. Aber auch er braucht eine":
        "is the more honest tool. It measures board thickness and drill bits to a tenth of a millimetre. But even it needs a",
    ": Plus minus 1 mm ist beim Regal okay, beim Scharnierloch nicht.":
        ": plus or minus 1 mm is fine for a shelf, not for a hinge hole.",
    "Besser ist": "Better is",
    "Anreißen": "scribing",
    "statt Anzeichnen: Mit Streichmaß oder Anreißnadel ritzt du eine feine Linie ins Holz. Die Säge findet diese Linie genau. Ein dicker Bleistiftstrich lässt dir dagegen zwei Schnittkanten zur Wahl.":
        "instead of marking: with a marking gauge or scriber you scratch a fine line into the wood. The saw finds that line exactly. A thick pencil line, by contrast, leaves you two cut edges to choose from.",
    "ISO 5455 - Technical drawings, Scales (Maßstäbe in technischen Zeichnungen)":
        "ISO 5455 - Technical drawings, Scales",
    "Wikibooks - Tischlerei: Handwerkzeug und Handmaschinen (Messschieber, Streichmaß, Anreißen)":
        "Wikibooks - Carpentry: hand tools and hand machines (calipers, marking gauge, scribing)",
    ". Zuletzt geprüft am 20. Dezember 2026.": ". Last checked on 20 December 2026.",
    "Neunzehn Anleitungen zum Nachlesen: Was ein Maßstab ist, wie du ihn berechnest, wie groß ein Modell wird, wie alt dein Hund in Menschenjahren ist und jetzt auch Prozent, Schlafzyklus, die Tage bis zur Rente, Idealgewicht, BMI, Brutto-Netto 2026 und 2027, Grundsteuer, Indexmiete, Minijob und Messfehler in der Werkstatt.":
        "Nineteen guides to read up on: what a scale is, how you calculate it, how big a model gets, how old your dog is in human years, and now also percentages, sleep cycles, the days until retirement, ideal weight, BMI, gross to net 2026 and 2027, property tax, index-linked rent, minijobs and measuring mistakes in the workshop.",
    "Neunzehn Anleitungen zum Nachlesen: Was ein Maßstab ist, wie du ihn berechnest, wie groß ein Modell wird, wie alt dein Hund in Menschenjahren ist und jetzt auch Prozent, Schlafzyklus, die Tage bis zur Rente, Idealgewicht, BMI, Brutto-Netto 2026 und 2027, Grundsteuer, Indexmiete …":
        "Nineteen guides to read up on: what a scale is, how you calculate it, how big a model gets, how old your dog is in human years, and now also percentages, sleep cycles, the days until retirement, ideal weight, BMI, gross to net 2026 and 2027, property tax, index-linked rent …",
}
for k, v in EN_NEW.items():
    en.setdefault(k, v)
# scale WebPage names = page titles without brand suffix
for k in list(en):
    if k.startswith("Maßstab ") and k.endswith(" | maßklar"):
        en.setdefault(k[: -len(" | maßklar")],
                      en[k].replace(" | maßklar", ""))
en_path.write_text(json.dumps(en, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
print("EN dict entries:", len(en))
