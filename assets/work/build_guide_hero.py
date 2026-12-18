#!/usr/bin/env python3
"""Guide hero + author/date template. Experiments. Idempotent.
Spacing rule: hero SVG 1200x675, 64px margins, three zones
(left prop 110-310, centre card 400-800, right prop 890-1090),
label pill own row y=556. Nothing overlaps.
"""
import re, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
GUIDES = {
 # slug: (motif, big, label, alt, caption, bg1, bg2)
 'massstab-berechnen':('ruler','1 : 25.000','4 cm auf der Karte = 1 km in echt','Lineal auf einer Landkarte, 4 Zentimeter Strecke bei Maßstab 1 zu 25000','Erst messen, dann malnehmen. So wird aus Zentimetern ein Kilometer.','#f7e8c9','#e8b07d'),
 'was-ist-ein-massstab':('map','1 cm = 250 m','Die kleine Zahl in der Kartenecke','Landkarte mit Kompass und der Maßstabszahl in der Ecke','Die Zahl in der Ecke sagt, wie weit der See wirklich weg ist.','#dcebd7','#9fc49a'),
 'grundriss-massstab-berechnen':('house','1 : 50','8 cm auf dem Plan = 4 m Wand','Grundriss einer Wohnung mit Lineal auf dem Papier','Passt das Bett an die Wand? Der Plan weiß es, wenn du ihn liest.','#f3e2cf','#d9a679'),
 'kartenmassstab-luftlinie-berechnen':('map','Luftlinie','Gerade Linie, ehrliche Entfernung','Papierkarte mit gerader Linie zwischen zwei Orten und Kompass','Die Luftlinie ist kürzer als jeder Weg. Darum zählt sie.','#d7e8ef','#8fb8c9'),
 'massstab-technische-zeichnung':('pencil','M 1 : 2','60 mm auf dem Blatt, 120 mm in echt','Technische Zeichnung eines Bauteils mit Bleistift und Maßlinie','In der Werkstatt entscheidet eine Zahl, ob das Teil passt.','#e8e2d4','#b8a888'),
 'massstab-uebungen-mit-loesungen':('pencil','1 : 100','6 cm auf dem Blatt, wie lang in echt?','Schulheft mit Maßstab-Aufgabe, Lineal und Bleistift auf dem Küchentisch','Hausaufgaben am Küchentisch. Eine Aufgabe, ein klarer Weg.','#f7e8c9','#e0aa6e'),
 'modellgroesse-berechnen':('plane','1 : 72','4,5 m Flugzeug wird 62,5 mm Modell','Modellflugzeug neben einer Münze auf dem Tisch','Echte Länge durch den Maßstab. Mehr ist es nicht.','#dce6f2','#93aed4'),
 'brutto-netto-2026':('coin','3.000 €','Brutto rein, netto raus','Gehaltsabrechnung und Taschenrechner auf dem Küchentisch','Von 3.000 Euro brutto bleibt weniger übrig, als du denkst.','#e6efdc','#a9c48f'),
 'brutto-netto-2027':('coin','+1,17 €','Was sich 2027 wirklich ändert','Neue Gehaltsabrechnung für Januar 2027 neben einem Kalender','Ein Euro mehr im Monat. Lohnt sich der Blick? Ja, kurz.','#e6efdc','#93b87e'),
 'grundsteuer-berechnen':('house','Hebesatz','Drei Zahlen, eine Steuer','Haus mit Steuerbescheid und Taschenrechner','Der Bescheid kommt. Die Rechnung dahinter ist kurz.','#efe0d2','#c99b76'),
 'indexmiete-berechnen':('house','Index','Miete folgt den Preisen','Mietvertrag und Schlüssel neben einem Preisindex-Diagramm','Der Brief vom Vermieter. Jetzt zählt, was im Vertrag steht.','#f0e3d0','#d3a97f'),
 'minijob-berechnen':('clock','603 €','Die Grenze für 2026','Arbeitszeit-Uhr und Lohnzettel eines Minijobs','Ein Euro über der Grenze, und alles ändert sich.','#e2ecdf','#8fb996'),
 'prozent-berechnen':('tag','30 %','89,90 € Jacke, 62,93 € zahlen','Preisschild mit 30 Prozent Rabatt im Schaufenster','Rabatt im Fenster. Zahlst du den echten Preis oder rätst du?','#f6dfd8','#e0a08c'),
 'bmi-frauen-maenner':('scale','BMI','Gleiche Zahl, anderer Körper','Waage und Maßband nebeneinander','Die Zahl ist gleich. Der Körper dahinter ist es nicht.','#e3ece6','#9db8a6'),
 'idealgewicht-berechnen':('scale','Broca','Größe minus 100, grob','Waage, Maßband und ein Notizzettel mit der Broca-Formel','Ein Bereich, keine magische Zahl. Das ist ehrlicher.','#e3ece6','#8aa893'),
 'hundealter-berechnen':('paw','15 + 9','Das erste Jahr zählt am meisten','Hund neben einem Geburtstagskalender mit Pfotenabdruck','Sieben Menschenjahre pro Hundejahr? Stimmt so nicht.','#f3e6cf','#d8ab72'),
 'schlafzyklus-verstehen':('moon','90 Min.','5 Zyklen sind 7,5 Stunden','Bett, Wecker und Mond am Fenster bei Nacht','Aufwachen am falschen Punkt macht den Morgen kaputt.','#d9deef','#8d97c4'),
 'tage-bis-rente':('calendar','67','Jeder Tag zählt runter','Kalender mit markiertem Rentendatum und Stift','Ein Datum, viele Tage dazwischen. Zähl sie ehrlich.','#eee4d3','#c8a97e'),
}
OPENINGS = {
 'modellgroesse-berechnen':'Das Flugzeug im Laden ist winzig, 62,5 mm nur. In echt ist es 4,5 m lang. <strong>1 : 72 heißt: echte Länge durch 72.</strong> So rechnest du jede Modellgröße, ohne zu raten.',
 'grundsteuer-berechnen':'Der Bescheid liegt auf dem Tisch, eine Zahl, kein Weg dahin. Dabei sind es nur drei Zahlen: Grundsteuerwert mal Messzahl mal Hebesatz. <strong>Rechne sie nach, bevor du zahlst.</strong>',
 'indexmiete-berechnen':'Der Brief vom Vermieter sagt: Miete steigt. Um wie viel, steht nicht im Brief, sondern im Preisindex. <strong>Neue Miete gleich alte Miete mal neuer Index durch alter Index.</strong>',
 'minijob-berechnen':'603 € im Monat, mehr geht nicht, Stand 2026. Ein Euro drüber und aus dem Minijob wird ein normaler Job. <strong>Du zahlst nur 3,6 Prozent Rente, oder gar nichts.</strong>',
 'schlafzyklus-verstehen':'Der Wecker klingelt, du bist wie gerädert, obwohl du 8 Stunden geschlafen hast. Falscher Punkt im Zyklus. <strong>Etwa 90 Minuten dauert einer, 5 Zyklen sind 7,5 Stunden.</strong>',
 'tage-bis-rente':'15. Juni 1970 geboren, mit 67 in Rente, also 15. Juni 2037. Klingt weit weg. <strong>In Tagen ist es eine ehrliche Zahl, und sie wird jeden Tag kleiner.</strong>',
 'idealgewicht-berechnen':'Die Waage sagt eine Zahl, der Spiegel sagt etwas anderes. Ein einzelnes Idealgewicht gibt es nicht, nur einen gesunden Bereich. <strong>Broca ist der schnelle Start: Größe minus 100.</strong>',
}
def prop(kind,x,y,c):
    if kind=='ruler': return f'<g transform="translate({x},{y}) rotate(-18)"><rect width="200" height="46" rx="8" fill="#e9c46a"/><path d="M20 0v18M50 0v24M80 0v18M110 0v24M140 0v18M170 0v24" stroke="#193f34" stroke-width="5"/></g>'
    if kind=='house': return f'<g transform="translate({x},{y})"><path d="M10 90 100 10 190 90" fill="none" stroke="{c}" stroke-width="16"/><rect x="35" y="90" width="130" height="105" fill="#fffefa"/><rect x="82" y="135" width="36" height="60" fill="{c}"/></g>'
    if kind=='paw': return f'<g fill="{c}"><ellipse cx="{x+100}" cy="{y+125}" rx="58" ry="46"/><circle cx="{x+35}" cy="{y+62}" r="24"/><circle cx="{x+82}" cy="{y+38}" r="26"/><circle cx="{x+128}" cy="{y+38}" r="26"/><circle cx="{x+168}" cy="{y+64}" r="24"/></g>'
    if kind=='moon': return f'<path d="M{x+150} {y} A95 95 0 1 0 {x+150} {y+190} A76 76 0 1 1 {x+150} {y}" fill="#e9c46a"/>'
    if kind=='calendar': return f'<g transform="translate({x},{y})"><rect width="200" height="195" rx="14" fill="#fffefa"/><rect width="200" height="48" rx="14" fill="{c}"/><path d="M28 82h144M28 118h144M28 154h92" stroke="#c9d2c6" stroke-width="12"/></g>'
    if kind=='tag': return f'<g transform="translate({x},{y}) rotate(-12)"><path d="M0 30 130 0l70 70-110 110-90-90z" fill="{c}"/><circle cx="48" cy="48" r="15" fill="#fffefa"/></g>'
    if kind=='coin': return f'<g><circle cx="{x+100}" cy="{y+98}" r="92" fill="#e9c46a"/><circle cx="{x+100}" cy="{y+98}" r="72" fill="none" stroke="#b9822e" stroke-width="6"/><text x="{x+100}" y="{y+128}" text-anchor="middle" font-size="84" font-weight="700" fill="#7a5514" font-family="Georgia,serif">€</text></g>'
    if kind=='plane': return f'<path d="M{x} {y+120} L{x+200} {y+30} L{x+150} {y+150} L{x+105} {y+112} L{x+55} {y+165} Z" fill="{c}"/>'
    if kind=='map': return f'<g transform="translate({x},{y})"><circle cx="100" cy="98" r="92" fill="#fffefa"/><circle cx="100" cy="98" r="72" fill="none" stroke="{c}" stroke-width="6"/><path d="M100 34 122 98 100 162 78 98Z" fill="{c}"/><circle cx="100" cy="98" r="10" fill="#193f34"/></g>'
    if kind=='pencil': return f'<g transform="translate({x},{y}) rotate(24)"><rect width="46" height="190" fill="#e9c46a"/><path d="M0 190h46l-23 44z" fill="#f2d5b8"/><path d="M14 218h18l-9 16z" fill="#193f34"/><rect width="46" height="26" fill="#e07a5f"/></g>'
    if kind=='clock': return f'<g><circle cx="{x+100}" cy="{y+98}" r="92" fill="#fffefa"/><circle cx="{x+100}" cy="{y+98}" r="92" fill="none" stroke="{c}" stroke-width="10"/><path d="M{x+100} {y+98} V{y+42} M{x+100} {y+98} L{x+148} {y+122}" stroke="#193f34" stroke-width="10" stroke-linecap="round"/></g>'
    if kind=='scale': return f'<g transform="translate({x},{y})"><rect width="200" height="195" rx="22" fill="#fffefa"/><rect x="55" y="24" width="90" height="42" rx="8" fill="{c}"/><path d="M35 130q65-42 130 0" fill="none" stroke="#c9d2c6" stroke-width="12"/></g>'
    return ''
def hero_svg(slug):
    motif,big,label,alt,cap,bg1,bg2 = GUIDES[slug]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" role="img" aria-label="{alt}">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient></defs>
<rect width="1200" height="675" fill="url(#bg)"/>
<circle cx="1064" cy="104" r="46" fill="#fff3cf" opacity=".85"/>
<rect y="500" width="1200" height="175" fill="#8a5a3b" opacity=".28"/>
{prop(motif,110,250,'#2f6b57')}
<rect x="400" y="150" width="400" height="300" rx="24" fill="#fffefa"/>
<path d="M448 214h304M448 262h304M448 310h208" stroke="#d8dfd2" stroke-width="14" stroke-linecap="round"/>
<text x="600" y="412" text-anchor="middle" font-size="58" font-weight="700" fill="#193f34" font-family="Georgia,serif">{big}</text>
{prop(motif,890,250,'#c96f4a')}
<rect x="64" y="556" width="640" height="56" rx="28" fill="#193f34"/>
<text x="96" y="592" font-size="27" fill="#fffefa" font-family="Verdana,sans-serif">{label}</text>
</svg>
'''
CSS = '''
/* Guide hero + author/date template */
.guide-breadcrumb{display:flex;flex-wrap:wrap;gap:var(--space-2);align-items:center;font-size:14px;color:var(--muted);margin-bottom:var(--space-4)}
.guide-breadcrumb a{color:var(--green);text-decoration:none}
.guide-hero-figure{width:min(800px,92%);margin:var(--space-6) auto}
.guide-hero-figure img{width:100%;height:auto;display:block;border-radius:18px}
.guide-hero-figure figcaption{color:var(--muted);font-size:14px;line-height:1.6;margin-top:var(--space-2);text-align:center}
.guide-author{width:min(800px,92%)}
'''
# Storyboard photo heroes override the SVG hero. Briefs: storyboards-guides.md
PHOTO_HEROES = {
 'massstab-berechnen': ('Hände messen ein Holzbrett mit dem Maßband, der Bleistift hält kurz vor dem Anzeichnen inne',
                        'Drei Millimeter zu viel, und das Regal passt nicht. Erst messen, dann rechnen.'),
 'kartenmassstab-luftlinie-berechnen': ('Eine Hand zeigt auf eine Wanderkarte auf einem Holztisch, daneben liegen Kompass und Bleistift',
                        'Auf der Karte sind es nur ein paar Zentimeter. In echt läufst du dafür Stunden.'),
 'grundriss-massstab-berechnen': ('Gedruckter Grundriss auf dem Schreibtisch, Maßband und Bleistift liegen daneben',
                        'Das Sofa sieht auf dem Plan klein aus. Miss nach, bevor du es bestellst.'),
 'modellgroesse-berechnen': ('Hände setzen mit einer Pinzette ein kleines Modellhaus auf ein Lineal, Farbtöpfe stehen dahinter',
                        'Klein sieht harmlos aus. Ein falscher Maßstab, und nichts passt zusammen.'),
 # Flow (Nano Banana 3) heroes, integrated 2026-12-18
 'was-ist-ein-massstab': ('Gefaltete Landkarte auf einem Holztisch, daneben liegen Messinglineal und Lupe',
                        'Die Karte passt auf den Tisch. Die echte Strecke nicht. Der Maßstab verbindet beide.'),
 'massstab-technische-zeichnung': ('Blaues Zeichenblatt mit Zahnrad, Messschieber und Stift auf einem Holztisch',
                        'Auf dem Blatt ist das Teil klein. In der Werkstatt muss es exakt passen.'),
 'massstab-uebungen-mit-loesungen': ('Hand zeichnet Dreiecke und Kreise in ein Heft, daneben Taschenrechner und Geodreieck',
                        'Üben heißt: erst selbst rechnen, dann Lösung prüfen. Nicht umgekehrt.'),
 'brutto-netto-2026': ('Lohnzettel, Taschenrechner, Münzen und Kaffeetasse auf einem Schreibtisch',
                        'Brutto klingt gut. Netto entscheidet, was am Monatsende bleibt.'),
 'brutto-netto-2027': ('Briefumschlag, Taschenrechner, Münzen und offenes Notizbuch auf einem Holztisch',
                        'Neues Jahr, neue Zahlen. Rechne nach, bevor du dich über mehr Netto freust.'),
 'grundsteuer-berechnen': ('Kleines Holzhaus, Taschenrechner, Schlüssel und Unterlagen auf einem Tisch',
                        'Das Haus ist deins. Die Grundsteuer kommt trotzdem jedes Jahr.'),
 # Muse storyboard heroes, integrated 2026-12-18
 'indexmiete-berechnen': ('Person sitzt am Küchentisch vor einem Brief, daneben Taschenrechner und Wohnungsschlüssel',
                        'Die Miete steigt, obwohl du nichts geändert hast. Der Index entscheidet mit.'),
 'minijob-berechnen': ('Café-Mitarbeiterin mit Schürze zählt Münzen auf einem Holztisch, daneben ein Glas mit Trinkgeld',
                        'Kleine Stunden, kleines Geld. Erst rechnen, dann Schicht annehmen.'),
 'prozent-berechnen': ('Hand hält zwei leere Preisschilder an einer Kleiderstange, andere Hand rechnet mit dem Handy',
                        '30 Prozent Rabatt klingt groß. Rechne nach, was du wirklich sparst.'),
 'hundealter-berechnen': ('Alter brauner Hund mit grauer Schnauze liegt auf einer Gartenbank, eine Hand streichelt sein Ohr',
                        'Graue Schnauze, ruhiger Blick. Dein Hund ist älter, als die Zahl sagt.'),
 # Muse storyboard heroes, final 4, integrated 2026-12-18 (18/18)
 'bmi-frauen-maenner': ('Waage auf Badezimmerfliesen, ein Maßband hängt über der Kante des Waschbeckens',
                        'Die Waage wartet schon. Die Zahl allein sagt noch nichts über dich.'),
 'idealgewicht-berechnen': ('Läuferin sitzt auf einer Parkbank und bindet ihren Schuh, Wasserflasche daneben, leerer Weg davor',
                        'Erst die Schuhe binden, dann los. Gesund ist ein Bereich, kein Punkt.'),
 'schlafzyklus-verstehen': ('Frau schläft im Bett, Wecker auf dem Nachttisch zeigt kurz vor zwölf, Vollmond vor dem Fenster',
                        'Kurz vor zwölf, und der Wecker wartet schon. Wann er klingelt, entscheidet über deinen Morgen.'),
 'tage-bis-rente': ('Ältere Hände halten eine Tasse auf einer Gartenbank, Kalender daneben mit rot eingekreistem 18., Lesebrille davor',
                        'Der 18. ist eingekreist. Ein Datum, und die Tage dazwischen werden weniger.'),
}
changed=[]
for slug,(motif,big,label,alt,cap,bg1,bg2) in GUIDES.items():
    (R/'assets'/f'guide-hero-{slug}.svg').write_text(hero_svg(slug))
    p=R/'ratgeber'/slug/'index.html'; h=p.read_text(); orig=h
    # breadcrumb before eyebrow
    if 'guide-breadcrumb' not in h:
        h=h.replace('<p class="eyebrow">','<nav class="guide-breadcrumb" aria-label="Brotkrumen"><a href="../../">Start</a><span aria-hidden="true">/</span><a href="../">Ratgeber</a></nav>\n          <p class="eyebrow">',1)
    # author/date line: keep honest dates already on page
    h=re.sub(r'Von (?:<a href="../../ueber-massklar\.html">Hastle</a>|Hastle) · Veröffentlicht',
             'Von Hastle · Veröffentlicht',h,count=1)
    h=re.sub(r'(<p class="sources-line">)Veröffentlicht',
             r'\1Von Hastle · Veröffentlicht',h,count=1)
    # hero figure after hero section
    if 'guide-hero-figure' not in h:
        fig=(f'<figure class="guide-hero-figure"><img src="../../assets/guide-hero-{slug}.svg" '
             f'width="1200" height="675" alt="{alt}" loading="eager" fetchpriority="high">'
             f'<figcaption>{cap}</figcaption></figure>\n      ')
        h=re.sub(r'(<section class="hero">.*?</section>)\s*(<section)',r'\1\n      '+fig+r'\2',h,count=1,flags=re.S)
    if slug in PHOTO_HEROES:
        palt,pcap = PHOTO_HEROES[slug]
        fig=(f'<figure class="guide-hero-figure"><img src="../../assets/guide-hero-{slug}.webp" '
             f'srcset="../../assets/guide-hero-{slug}-800.webp 800w, ../../assets/guide-hero-{slug}.webp 1200w" '
             f'sizes="(max-width: 860px) 92vw, 800px" width="1200" height="675" alt="{palt}" '
             f'loading="eager" fetchpriority="high"><figcaption>{pcap}</figcaption></figure>')
        h=re.sub(r'<figure class="guide-hero-figure">.*?</figure>',fig,h,count=1,flags=re.S)
    # author card before more-tools
    if 'guide-author' not in h:
        card=('''<section class="author-card guide-author" aria-label="Über den Autor"><div class="author-avatar" aria-hidden="true">H</div><div>
<h3>Hastle</h3>
<p>Ich baue maßklar allein. Kein großes Team. Keine versteckten Kosten. Jeden Rechner prüfe ich mit Beispielen, die ich von Hand nachrechne.</p>
<p>Ein falscher Rechner ist schlimmer als gar keiner. Findest du einen Fehler, schreib mir an <a href="mailto:kontakt@massklar-rechner.de">kontakt@massklar-rechner.de</a>. Dann fixe ich ihn. <span class="author-sign">- Hastle</span></p>
</div></section>\n      ''')
        h=h.replace('<section class="more-tools">',card+'<section class="more-tools">',1)
    # opening fix
    if slug in OPENINGS and OPENINGS[slug][:40] not in h:
        h=re.sub(r'<p class="hero-description">.*?</p>',
                 '<p class="hero-description">'+OPENINGS[slug]+'</p>',h,count=1,flags=re.S)
    # schema Article author Person alternateName + publisher
    person=('"author": { "@type": "Person", "name": "Hastle", "alternateName": "Hastle", '
            '"description": "BSCS-Student", '
            '"url": "https://massklar-rechner.de/ueber-massklar.html" }, '
            '"publisher": { "@type": "Organization", "name": "maßklar", "url": "https://massklar-rechner.de/" },')
    h=re.sub(r'"author": \{ "@type": "Organization", "name": "maßklar"[^}]*\},',person,h,count=1)
    h=re.sub(r'"author": \{\s*"@type": "Organization",\s*"name": "maßklar"\s*\},',person,h,count=1)
    if h!=orig: p.write_text(h); changed.append(slug)
# CSS + min + cache bump
css=R/'styles.css'; t=css.read_text()
if 'Guide hero + author/date template' not in t: css.write_text(t+CSS)
mini=R/'styles.min.css'; m=mini.read_text()
if 'guide-hero-figure' not in m:
    mini.write_text(m+re.sub(r'\s+',' ',CSS).replace(' {','{').replace(': ',':').replace('; ',';'))
for f in R.rglob('*.html'):
    s=f.read_text()
    if 'styles.min.css?v=41' in s: f.write_text(s.replace('styles.min.css?v=41','styles.min.css?v=42'))
print('guides changed',len(changed),changed)
print('heroes',len(GUIDES))
