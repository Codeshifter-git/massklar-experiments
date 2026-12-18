#!/usr/bin/env python3
"""Human-touch pilot: descriptive SVGs + author card. Experiments only.
Spacing system: viewBox 800x520, margin 48, title baseline 64,
content zone y 104-424, footer/annotation row y 452-492.
No object, label or annotation may cross another or the margin."""
import pathlib
R=pathlib.Path(__file__).resolve().parents[2]
A=R/'assets'
def svg(name,body,title):
    s=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 520" role="img" aria-label="{title}">
<title>{title}</title>
<rect width="800" height="520" fill="#fffefa"/>
<style>text{{font-family:'DM Sans',Arial,sans-serif;fill:#1d2925}} .h{{font-family:Bitter,Georgia,serif;font-weight:700}} .hand{{font-family:'Comic Sans MS',cursive;fill:#a45319}} .mut{{fill:#5a6a62}} .light{{fill:#fffefa}} .lime{{fill:#d7ed7b}}</style>
{body}</svg>'''
    (A/name).write_text(s,encoding='utf-8')

svg('erklaer-massstab-karte.svg','''
<text x="48" y="64" font-size="30" class="h">Auf der Karte klein. In echt groß.</text>
<rect x="48" y="104" width="312" height="248" rx="14" fill="#eef3e4" stroke="#245c48" stroke-width="3"/>
<path d="M96 304 C170 232 238 268 312 160" fill="none" stroke="#e79a62" stroke-width="7" stroke-dasharray="12 8"/>
<circle cx="96" cy="304" r="12" fill="#245c48"/><circle cx="312" cy="160" r="12" fill="#b34035"/>
<text x="96" y="340" font-size="20" text-anchor="middle">A</text>
<text x="312" y="136" font-size="20" text-anchor="middle">B</text>
<rect x="72" y="384" width="120" height="18" fill="#d7ed7b" stroke="#245c48" stroke-width="2"/>
<rect x="192" y="384" width="120" height="18" fill="#245c48"/>
<text x="72" y="428" font-size="19" text-anchor="middle">0</text>
<text x="192" y="428" font-size="19" text-anchor="middle">1 km</text>
<text x="312" y="428" font-size="19" text-anchor="middle">2 km</text>
<text x="424" y="152" font-size="24">Du misst:</text>
<text x="424" y="204" font-size="40" class="h">4 cm</text>
<text x="424" y="268" font-size="24">Maßstab 1:25.000 heißt:</text>
<text x="424" y="324" font-size="36" class="h">4 × 250 m = 1 km</text>
<text x="752" y="484" font-size="24" class="hand" text-anchor="end" transform="rotate(-2 752 484)">erst messen, dann mal nehmen!</text>''','Karte mit Strecke A bis B, 4 Zentimeter bei Maßstab 1 zu 25000 sind 1 Kilometer in echt')

svg('erklaer-massstab-formel.svg','''
<text x="48" y="64" font-size="30" class="h">Die Formel als Bild</text>
<rect x="48" y="144" width="216" height="136" rx="14" fill="#eef3e4" stroke="#245c48" stroke-width="3"/>
<text x="80" y="196" font-size="22">Plan</text>
<text x="80" y="248" font-size="36" class="h">3 cm</text>
<text x="320" y="224" font-size="34" text-anchor="middle">× 100</text>
<rect x="384" y="128" width="368" height="168" rx="14" fill="#245c48"/>
<text x="416" y="184" font-size="22" class="light">In echt</text>
<text x="416" y="248" font-size="40" class="h lime">300 cm = 3 m</text>
<path d="M156 344 V392 M556 344 V392 M156 392 H556" fill="none" stroke="#a45319" stroke-width="4"/>
<text x="356" y="440" font-size="23" text-anchor="middle">Zurück geht es mit ÷ 100</text>
<text x="752" y="492" font-size="24" class="hand" text-anchor="end" transform="rotate(-2 752 492)">mal = größer, teilen = kleiner</text>''','Formel Bild: 3 Zentimeter auf dem Plan mal 100 sind 300 Zentimeter, also 3 Meter in echt')

svg('erklaer-massstab-fehler.svg','''
<text x="48" y="64" font-size="30" class="h">Der Fehler, den fast jeder macht</text>
<rect x="72" y="128" width="144" height="144" fill="#eef3e4" stroke="#245c48" stroke-width="3"/>
<text x="144" y="312" font-size="21" text-anchor="middle">Plan: 1 cm × 1 cm</text>
<text x="288" y="216" font-size="40" text-anchor="middle">1:100</text>
<rect x="400" y="104" width="288" height="288" fill="#f7e8d8" stroke="#b34035" stroke-width="3"/>
<path d="M400 200 H688 M400 296 H688 M496 104 V392 M592 104 V392" stroke="#e79a62" stroke-width="2"/>
<text x="544" y="432" font-size="24" text-anchor="middle">In echt: 1 m × 1 m = 1 m²</text>
<text x="48" y="384" font-size="24" fill="#b34035">Nicht nur × 100!</text>
<text x="48" y="428" font-size="24">Fläche: 100 × 100</text>
<text x="752" y="492" font-size="24" class="hand" text-anchor="end" transform="rotate(-2 752 492)">Quadrat nicht vergessen</text>''','Häufiger Fehler: Bei Flächen muss die Maßstabszahl mal sich selbst genommen werden, 100 mal 100')

svg('erklaer-quadratmeter-l-raum.svg','''
<text x="48" y="64" font-size="30" class="h">L-Raum: in zwei Rechtecke teilen</text>
<path d="M96 120 H448 V264 H688 V408 H96 Z" fill="#eef3e4" stroke="#245c48" stroke-width="4"/>
<path d="M448 264 V408" stroke="#e79a62" stroke-width="4" stroke-dasharray="10 8"/>
<text x="272" y="224" font-size="32" class="h" text-anchor="middle">A</text>
<text x="272" y="272" font-size="24" text-anchor="middle">4 m × 5 m = 20 m²</text>
<text x="568" y="320" font-size="32" class="h" text-anchor="middle">B</text>
<text x="568" y="368" font-size="23" text-anchor="middle">2 m × 3 m = 6 m²</text>
<text x="48" y="472" font-size="28" class="h">Zusammen: 20 + 6 = 26 m²</text>
<text x="752" y="472" font-size="24" class="hand" text-anchor="end" transform="rotate(-2 752 472)">hier schneiden</text>''','L-förmiger Raum in zwei Rechtecke geteilt, 20 plus 6 sind 26 Quadratmeter')

svg('erklaer-quadratmeter-balkon.svg','''
<text x="48" y="64" font-size="30" class="h">Balkon zählt nicht voll zur Wohnfläche</text>
<rect x="48" y="128" width="336" height="224" fill="#eef3e4" stroke="#245c48" stroke-width="4"/>
<text x="96" y="216" font-size="26">Wohnzimmer</text>
<text x="96" y="280" font-size="34" class="h">20 m² = 20 m²</text>
<rect x="448" y="128" width="304" height="224" fill="#f7e8d8" stroke="#a45319" stroke-width="4"/>
<rect x="448" y="128" width="76" height="224" fill="#e79a62" opacity=".65"/>
<text x="560" y="192" font-size="26">Balkon 6 m²</text>
<text x="560" y="248" font-size="24">zählt oft nur</text>
<text x="560" y="304" font-size="32" class="h">1/4 bis 1/2</text>
<text x="48" y="416" font-size="24">6 m² Balkon = meist 1,5 m², höchstens 3 m² Wohnfläche.</text>
<text x="752" y="484" font-size="24" class="hand" text-anchor="end" transform="rotate(-2 752 484)">nicht voll zählen!</text>''','Balkon Regel: 6 Quadratmeter Balkon zählen zur Wohnfläche meist nur ein Viertel, höchstens die Hälfte')

svg('erklaer-quadratmeter-messen.svg','''
<text x="48" y="64" font-size="30" class="h">So misst du ein Zimmer richtig</text>
<text x="320" y="112" font-size="24" text-anchor="middle">1. Länge messen: 4,5 m</text>
<rect x="96" y="136" width="448" height="240" fill="#fffefa" stroke="#245c48" stroke-width="5"/>
<rect x="96" y="136" width="448" height="28" fill="#d7ed7b"/>
<rect x="96" y="136" width="28" height="240" fill="#e79a62"/>
<text x="576" y="240" font-size="24">2. Breite:</text>
<text x="576" y="284" font-size="24">3,2 m</text>
<text x="336" y="248" font-size="36" class="h" text-anchor="middle">4,5 × 3,2</text>
<text x="336" y="304" font-size="36" class="h" text-anchor="middle">= 14,4 m²</text>
<text x="48" y="440" font-size="23">3. Immer in Metern rechnen, nicht in Zentimetern.</text>
<text x="752" y="492" font-size="24" class="hand" text-anchor="end" transform="rotate(-2 752 492)">Meter, nicht cm!</text>''','Zimmer messen in drei Schritten: Länge 4,5 Meter, Breite 3,2 Meter, Fläche 14,4 Quadratmeter')

CSS='''
/* Human-touch pilot 2026-12-18 */
.human-grid{display:grid;grid-template-columns:1fr 1fr;gap:22px;max-width:1050px;margin:28px auto}
.human-figure{margin:0;background:var(--white);border:1px solid var(--line);border-radius:18px;padding:14px}
.human-figure img{width:100%;height:auto;display:block;border-radius:12px}
.human-figure figcaption{color:var(--muted);font-size:14px;line-height:1.6;margin-top:10px}
.human-callout{max-width:1050px;margin:22px auto;background:#fff7e8;border-left:5px solid var(--orange);border-radius:14px;padding:18px 22px}
.human-callout p{margin:0;max-width:760px}
.author-card{display:grid;grid-template-columns:84px 1fr;gap:20px;max-width:1050px;margin:24px auto;background:var(--green-dark);color:#fffefa;border-radius:20px;padding:26px}
.author-avatar{width:84px;height:84px;border-radius:50%;background:var(--lime);color:var(--green-dark);display:grid;place-items:center;font:700 30px var(--display)}
.author-card h3{margin:0 0 6px;font:600 22px var(--display)}
.author-card p{margin:0 0 10px;color:#dbe7dd;max-width:760px}
.author-card a{color:var(--lime)}
.author-sign{font-family:'Comic Sans MS',cursive;color:var(--orange-light)}
@media(max-width:760px){.human-grid{grid-template-columns:1fr}.author-card{grid-template-columns:1fr}.author-avatar{width:64px;height:64px}}
'''
css=R/'styles.css'; t=css.read_text()
if 'Human-touch pilot' not in t: css.write_text(t+CSS)

def fig(src,alt,cap,prefix='../'):
    return f'<figure class="human-figure"><img src="{prefix}assets/{src}" alt="{alt}" width="800" height="520" loading="lazy"><figcaption>{cap}</figcaption></figure>'

def author(prefix,note):
    return f'''<section class="table-section"><div class="quick-title"><span class="eyebrow">Wer dahinter steckt</span><h2>Ein Mensch baut diese Seite. Ich.</h2></div>
<div class="author-card"><div class="author-avatar" aria-hidden="true">H</div><div>
<h3>Hastle</h3>
<p>{note}</p>
<p>Jeden Rechner prüfe ich mit Beispielen, die ich von Hand nachrechne. Ein falscher Rechner ist schlimmer als gar keiner. Findest du einen Fehler, schreib mir an <a href="mailto:kontakt@massklar-rechner.de">kontakt@massklar-rechner.de</a>. Dann fixe ich ihn. Stehen lassen ist keine Option.</p>
<p>Aktualisiert: 18. Dezember 2026. <span class="author-sign">- Hastle</span></p>
</div></div></section>'''

# HUB
p=R/'massstabsrechner/index.html'; h=p.read_text()
if 'erklaer-massstab-karte' not in h:
    block='<div class="human-grid">'+fig('erklaer-massstab-karte.svg','Karte mit 4 Zentimeter Strecke, bei Maßstab 1 zu 25000 ist das 1 Kilometer in echt','Du misst 4 cm auf der Karte. Mal 250 m. Fertig: 1 km in echt. Mehr ist es nicht.')+fig('erklaer-massstab-formel.svg','Formel als Bild, 3 Zentimeter auf dem Plan mal 100 sind 3 Meter in echt','Die ganze Formel in einem Bild. Mal nehmen heißt größer. Teilen heißt kleiner. Das war es schon.')+'</div><div class="human-callout"><p><strong>Aus dem echten Leben:</strong> Dein Zimmer ist auf dem Plan 10 cm lang. Bei 1:50 sind das 5 m. Jetzt weißt du, ob dein Bett passt. Prüfen ist billiger als tragen.</p></div>'
    h=h.replace('</div>\n      </section>\n\n\n      <section class="area-section"', '</div>'+block+'\n      </section>\n\n\n      <section class="area-section"',1)
    block2='<div class="human-grid">'+fig('erklaer-massstab-fehler.svg','Flächen Fehler, bei Maßstab 1 zu 100 muss man 100 mal 100 rechnen','Hier stolpern fast alle. Bei einer Fläche zählt die Zahl doppelt. Nicht mal 100. Sondern mal 100 mal 100.')+'</div>'
    # insert before quellen section
    h=h.replace('<section class="why-section" id="quellen">', block2+'<section class="why-section" id="quellen">',1)
    import re
    h=re.sub(r'<section class="table-section">\s*<div class="quick-title"><span class="eyebrow">Wer dahinter steckt</span>.*?</section>', author('../','Ich bin selbst an Maßstäben hängen geblieben. Die Zahl steht auf dem Plan. Aber was heißt sie in echt, in Metern, in Schritten? Genau dafür habe ich diese Seite gebaut.'), h, count=1, flags=re.S)
    p.write_text(h)

# QUAD
p=R/'quadratmeter-rechner/index.html'; h=p.read_text()
if 'erklaer-quadratmeter-l-raum' not in h:
    block='<div class="human-grid">'+fig('erklaer-quadratmeter-l-raum.svg','L-förmiger Raum in zwei Rechtecke geteilt, zusammen 26 Quadratmeter','Kein Raum ist ein sauberes Rechteck. Schneid ihn in zwei Teile. Aus einem Problem werden zwei leichte Rechnungen.')+fig('erklaer-quadratmeter-messen.svg','Zimmer messen, Länge 4,5 Meter mal Breite 3,2 Meter sind 14,4 Quadratmeter','Länge messen. Breite messen. Mal nehmen. Immer in Metern, nie in Zentimetern. Das ist der ganze Trick.')+'</div><div class="human-grid">'+fig('erklaer-quadratmeter-balkon.svg','Balkon zählt zur Wohnfläche meist nur ein Viertel bis höchstens die Hälfte','Beim Mieten zählt der Balkon nicht voll. Meist ein Viertel. Höchstens die Hälfte. Den Rest zahlst du sonst für Luft.')+'</div><div class="human-callout"><p><strong>Aus dem echten Leben:</strong> Die Anzeige sagt 70 m². Der Balkon hat 6 m². In echt sind es oft nur etwa 65,5 m². Frag nach, bevor du unterschreibst. Danach ist es zu spät.</p></div>'
    h=h.replace('<section class="practice-section" id="ueben">', block+'<section class="practice-section" id="ueben">',1)
    import re
    h=re.sub(r'<section class="table-section">\s*<div class="quick-title"><span class="eyebrow">Wer dahinter steckt</span>.*?</section>', author('../','Wohnungsanzeigen klingen gern größer, als sie sind. Balkon voll gezählt. Dachschräge voll gezählt. Ich habe diesen Rechner gebaut, damit du siehst, was wirklich zählt.'), h, count=1, flags=re.S)
    p.write_text(h)

# HOME
p=R/'index.html'; h=p.read_text()
if 'author-card' not in h:
    block='<div class="human-grid">'+fig('erklaer-massstab-karte.svg','Karte mit 4 Zentimeter Strecke, bei Maßstab 1 zu 25000 ist das 1 Kilometer in echt','So erklärt maßklar: erst das Bild, dann die Zahl. Du siehst sofort, was sie in echt bedeutet.','')+'</div>'+author('','Ich baue maßklar allein, als BSCS-Student. Kein großes Team. Keine versteckten Kosten. Nur Rechner, die ich selbst brauche und selbst prüfe.')
    h=h.replace('<section class="faq-section" id="fragen">', block+'<section class="faq-section" id="fragen">',1)
    p.write_text(h)

# IDENTITY REFRESH (always runs, idempotent): author = Hastle only, no visible name
for rel in ['index.html','massstabsrechner/index.html','quadratmeter-rechner/index.html']:
    p=R/rel; h=p.read_text()
    h=h.replace('<h3>Muhammad Hasnan Ali, auch bekannt als Hastle, BSCS-Student</h3>','<h3>Hastle</h3>')
    h=h.replace('<p>BSCS-Student, Gründer von Hastle. Aktualisiert:','<p>Aktualisiert:')
    h=h.replace('"name": "Muhammad Hasnan Ali", "alternateName": "Hastle", "description": "Muhammad Hasnan Ali, auch bekannt als Hastle, BSCS-Student"',
                '"name": "Hastle", "alternateName": "Hastle", "description": "BSCS-Student"')
    h=h.replace('<meta name="author" content="Muhammad Hasnan Ali">','<meta name="author" content="Hastle">')
    h=h.replace('<span class="author-sign">- Hasnan</span>','<span class="author-sign">- Hastle</span>')
    h=h.replace('<div class="author-avatar" aria-hidden="true">MH</div>','<div class="author-avatar" aria-hidden="true">H</div>')
    h=h.replace('"author": { "@type": "Person", "name": "Muhammad Hasnan Ali", "description": "BSCS-Student, Gründer von Hastle" }',
                '"author": { "@type": "Person", "name": "Hastle", "alternateName": "Hastle", "description": "BSCS-Student" }')
    p.write_text(h)
print('done')
