#!/usr/bin/env python3
"""Build ratgeber/messfehler-werkstatt-vermeiden from massstab guide shell.
Keyword map (10-15): Messfehler Werkstatt, Regal bauen messen, Maßband richtig
ablesen, zweimal messen einmal schneiden, Holzstärke berechnen, Schnittfuge
Sägeblatt, Kerf, Winkel prüfen Regal, Wasserwaage Regal, Bleistiftlinie
anzeichnen, Wand uneben messen, Innenmaß Außenmaß, Regal passt nicht.
"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
src = (ROOT/'ratgeber/massstab-berechnen/index.html').read_text()
head, rest = src.split('<main>',1)
_, after = rest.split('<section class="author-card',1)
author_footer = '<section class="author-card' + after

TITLE="Messfehler in der Werkstatt: 7 Fehler, die dein Regal ruinieren"
DESC="Regal 3 mm zu breit und passt nicht? 7 Messfehler in der Werkstatt, warum sie passieren und wie du sie vermeidest. Einfach erklärt, mit Beispielen."
head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', head)
head = re.sub(r'<title>[^<]*</title>', f'<title>{TITLE} | maßklar</title>', head)
head = head.replace('https://massklar-rechner.de/ratgeber/massstab-berechnen/','https://massklar-rechner.de/ratgeber/messfehler-werkstatt-vermeiden/')
head = re.sub(r'(<meta property="og:title" content=")[^"]*(")', rf'\g<1>{TITLE} | maßklar\g<2>', head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*(")', rf'\g<1>{DESC}\g<2>', head)
head = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', rf'\g<1>{TITLE} | maßklar\g<2>', head)
head = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', rf'\g<1>{DESC}\g<2>', head)
# replace JSON-LD blocks with Article + FAQ
head = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', '', head, flags=re.S)
faq=[("Was ist der häufigste Messfehler in der Werkstatt?","Nur einmal messen. Ein kleiner Ablesefehler reicht, und das Brett ist falsch geschnitten. Miss zweimal, dann schneide einmal."),
("Warum ist mein Regal 3 mm zu breit?","Oft fehlt die Holzstärke in der Rechnung oder die Wand ist nicht gerade. Miss die Nische an drei Stellen und rechne die Brettstärke dazu."),
("Was ist die Schnittfuge beim Sägen?","Das Sägeblatt frisst Material, meist 2 bis 3 mm pro Schnitt. Diese Breite heißt Schnittfuge. Plane sie ein, sonst wird das letzte Stück zu kurz."),
("Wie prüfe ich, ob mein Regal im Winkel ist?","Miss beide Diagonalen des Rahmens. Sind sie gleich lang, ist der Rahmen rechtwinklig. Danach prüfe mit der Wasserwaage, ob er gerade hängt."),
("Welches Werkzeug brauche ich zum genauen Messen?","Ein gutes Maßband, ein Stahllineal, einen spitzen Bleistift, einen Anschlagwinkel und eine Wasserwaage. Mehr brauchst du für ein Regal nicht.")]
import json
article={"@context":"https://schema.org","@type":"Article","headline":TITLE,"description":DESC,"inLanguage":"de",
 "author":{"@type":"Person","name":"Hastle","alternateName":"Hastle","description":"BSCS-Student","url":"https://massklar-rechner.de/ueber-massklar.html"},
 "publisher":{"@type":"Organization","name":"maßklar","url":"https://massklar-rechner.de/"},
 "datePublished":"2026-12-18","dateModified":"2026-12-18"}
faqld={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]}
ld = '<script type="application/ld+json">\n'+json.dumps(article,ensure_ascii=False,indent=2)+'\n</script>\n<script type="application/ld+json">\n'+json.dumps(faqld,ensure_ascii=False,indent=2)+'\n</script>\n'
head = head.replace('</head>', ld+'</head>')

def sec(id_,inner,label=None):
    a=f' aria-label="{label}"' if label else ''
    return f'<section class="table-section" id="{id_}"{a}><div style="max-width:800px;margin:0 auto">{inner}</div></section>\n'
def mistake(n,title,paras,avoid):
    lis=''.join(f'<li>{x}</li>' for x in avoid)
    ps=''.join(f'<p>{p}</p>' for p in paras)
    return sec(f'fehler-{n}', f'<h2>{n}. {title}</h2>{ps}<p><strong>So vermeidest du ihn:</strong></p><ul>{lis}</ul>')

main = f'''<main>
<section class="hero"><div class="hero-copy">
<nav class="guide-breadcrumb" aria-label="Brotkrumen"><a href="../../">Start</a><span aria-hidden="true">/</span><a href="../">Ratgeber</a></nav>
<p class="eyebrow"><span class="eyebrow-dot"></span> Ratgeber · Werkstatt</p>
<h1>Messfehler in der Werkstatt.<br><span>7 Fehler, die dein Regal ruinieren.</span></h1>
<p class="sources-line">Von Hastle · Veröffentlicht am 18. Dezember 2026 · Aktualisiert am 18. Dezember 2026</p>
<figure class="guide-hero-figure"><img src="../../assets/guide-hero-massstab-berechnen.webp" srcset="../../assets/guide-hero-massstab-berechnen-800.webp 800w, ../../assets/guide-hero-massstab-berechnen.webp 1200w" sizes="(max-width: 860px) 92vw, 800px" width="1200" height="675" alt="Hände messen ein Holzbrett mit dem Maßband, der Bleistift hält kurz vor dem Anzeichnen inne" loading="eager" fetchpriority="high"><figcaption>Drei Millimeter zu viel, und das Regal passt nicht. Erst messen, dann rechnen.</figcaption></figure>
<p class="hero-description">Das Regal ist fertig. Du schiebst es in die Nische. Es klemmt. <strong>3 mm zu breit.</strong> Kein Drama auf dem Papier, aber in echt heißt das: alles noch einmal. Fast immer steckt einer von sieben <strong>Messfehlern in der Werkstatt</strong> dahinter.</p>
<p>Die gute Nachricht: Keiner davon braucht Talent. Es sind Gewohnheiten. Wer zweimal misst und die Holzstärke mitrechnet, spart sich den zweiten Anlauf. Hier sind die sieben Fehler, ehrlich und ohne Fachchinesisch.</p>
</div></section>
'''
main += mistake(1,"Nur einmal messen",
 ["Du misst das Brett einmal, zeichnest an und sägst. Klingt schnell. Ist es auch, bis die Zahl falsch war. Ein verrutschtes Maßband reicht, und der Schnitt sitzt daneben.",
  "Der Fehler fällt erst beim Zusammenbau auf. Dann ist das Brett schon kurz. Holz wächst nicht nach."],
 ["Miss jedes Brett mindestens zweimal.","Lies die Zahl laut vor, bevor du anzeichnest.","Prüfe das Maß noch einmal direkt vor dem Schnitt.","Merksatz: zweimal messen, einmal schneiden."])
main += f'''<figure class="guide-figure" style="max-width:800px;margin:32px auto"><img src="../../assets/messfehler-zweimal-messen.svg" width="800" height="520" alt="Diagramm: Brett zweimal messen, beide Maße gleich, dann erst schneiden" loading="lazy"><figcaption>Zweimal dasselbe Maß, dann schneiden. Stimmen die Zahlen nicht überein, misst du ein drittes Mal.</figcaption></figure>\n'''
main += mistake(2,"Die Holzstärke vergessen",
 ["Dein Regal soll 80 cm breit werden. Du schneidest den Boden auf 80 cm. Dann kommen zwei Seitenbretter dazu, jedes 18 mm stark. Plötzlich ist das Regal 83,6 cm breit.",
  "Innenmaß und Außenmaß sind zwei verschiedene Dinge. Wer sie verwechselt, baut zu groß oder zu klein. Beides ärgert gleich viel."],
 ["Miss die echte Stärke jedes Bretts, nicht die auf dem Etikett.","Rechne Innenmaß und Außenmaß getrennt.","Zeichne eine kleine Skizze mit allen Stärken.","Bei Plänen hilft der <a href=\"../grundriss-massstab-berechnen/\">Grundriss im Maßstab</a>, bevor du sägst."])
main += mistake(3,"Mit kaputtem Werkzeug messen",
 ["Der Haken am Maßband ist verbogen. Die Zahlen auf dem Lineal sind halb weg. Du misst trotzdem. Jeder Schnitt erbt denselben Fehler, Stück für Stück.",
  "Ein kaputtes Maßband lügt immer gleich. Darum fällt es so spät auf: Alle Teile passen zueinander, nur nicht in die Nische."],
 ["Prüfe den Haken am Maßband vor dem Start.","Ersetze Lineale mit unlesbaren Markierungen.","Lagere Maßband und Winkel trocken und gerade.","Vergleiche dein Maßband einmal mit einem Stahllineal."])
main += mistake(4,"Glauben, die Wand ist gerade",
 ["Du misst die Nische an einer Stelle: 120 cm. Oben sind es aber nur 119,4 cm, weil die Wand schief läuft. Dein Regal misst ehrliche 120 cm. Es passt trotzdem nicht.",
  "Wände und Böden sind selten perfekt. Wer nur einmal misst, plant für ein Haus, das es nicht gibt."],
 ["Miss die Nische oben, in der Mitte und unten.","Nimm das kleinste Maß als deine Grenze.","Prüfe mit der Wasserwaage, wo es schief läuft.","Plane 2 bis 3 mm Luft ein, nicht null."])
main += mistake(5,"Falsch anzeichnen",
 ["Das Maß stimmt, aber der Strich ist dick wie ein Finger. Schneidest du links oder rechts vom Strich? Das sind schnell 2 mm Unterschied, und keiner weiß, wo sie herkommen.",
  "Auch die Bezugskante wechselt gern unbemerkt. Einmal misst du von links, einmal von rechts. Am Ende passt nichts zusammen."],
 ["Nimm einen spitzen Bleistift, keinen Marker.","Ziehe die Linie mit dem Anschlagwinkel.","Miss immer von derselben Kante.","Markiere die Abfallseite mit einem kleinen Kreuz."])
main += mistake(6,"Die Schnittfuge vergessen",
 ["Das Sägeblatt ist nicht null Millimeter breit. Es frisst bei jedem Schnitt 2 bis 3 mm Holz. Diese Breite heißt Schnittfuge, auf Englisch Kerf.",
  "Schneidest du vier Böden aus einem Brett, fehlen dir am Ende fast 1 cm. Das letzte Stück wird zu kurz, obwohl jede Zahl stimmte."],
 ["Miss die Schnittfuge deines Blatts an einem Probestück.","Rechne pro Schnitt 3 mm dazu, wenn du unsicher bist.","Lege das Blatt auf die Abfallseite der Linie.","Prüfe vor dem letzten Schnitt, was noch übrig ist."])
main += f'''<figure class="guide-figure" style="max-width:800px;margin:32px auto"><img src="../../assets/messfehler-schnittfuge.svg" width="800" height="520" alt="Diagramm: Sägeblatt frisst 3 Millimeter Holz, die Schnittfuge fehlt im nächsten Stück" loading="lazy"><figcaption>Das Blatt frisst mit. 3 mm pro Schnitt fehlen im Holz, nicht in deiner Rechnung, wenn du sie einplanst.</figcaption></figure>\n'''
main += mistake(7,"Winkel und Wasserwaage auslassen",
 ["Alle Bretter stimmen, aber der Rahmen ist schief wie ein Parallelogramm. Das Regal wackelt, die Türen klemmen, und von der Seite sieht es einfach falsch aus.",
  "Rechtwinklig wird ein Rahmen nicht von allein. Du musst es prüfen, bevor der Leim trocken ist und die Schrauben sitzen."],
 ["Prüfe jede Ecke mit dem Anschlagwinkel.","Miss beide Diagonalen: gleich lang heißt rechtwinklig.","Hänge das Regal mit der Wasserwaage auf.","Korrigiere, solange noch nichts fest verschraubt ist."])
main += sec('rechnen', '''<h2>Erst rechnen, dann sägen</h2>
<p>Viele Messfehler sind in Wahrheit Rechenfehler. Holzstärke, Schnittfuge, Innenmaß: Alles Zahlen, die du vorher klären kannst. In Ruhe, am Tisch, nicht mit der Säge in der Hand.</p>
<p>Wenn du Maße vom Plan in echte Längen übersetzt, hilft der <a href="../../massstabsrechner/">Maßstabsrechner</a>. Was ein Maßstab überhaupt ist, erklärt <a href="../was-ist-ein-massstab/">Was ist ein Maßstab?</a> Und für Flächen am Boden ist der <a href="../../quadratmeter-rechner/">Quadratmeter-Rechner</a> da.</p>''')
main += sec('fazit','''<h2>Fazit</h2>
<p>Ein Regal scheitert selten am Holz. Es scheitert an 3 mm, die keiner gesehen hat. Zweimal messen, Holzstärke mitrechnen, Schnittfuge einplanen, Wand ehrlich ausmessen.</p>
<p>Das kostet dich zwei Minuten. Der zweite Anlauf kostet dich einen Nachmittag und ein Brett. Miss langsam, dann passt es beim ersten Mal.</p>''')
faq_html=''.join(f'<div class="faq-item"><h3>{q}</h3><p>{a}</p></div>' for q,a in faq)
main += f'<section class="table-section"><div style="max-width:800px;margin:0 auto"><h2>Häufige Fragen</h2>{faq_html}</div></section>\n'

out = head + main + author_footer
d = ROOT/'ratgeber/messfehler-werkstatt-vermeiden'; d.mkdir(exist_ok=True)
(d/'index.html').write_text(out)

# diagrams, spacing rule: 800x520, 48 margins, title y64, content 104-424, annotation 452-492
def svg(title, body, note):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 520" role="img" aria-label="{title}">
<rect width="800" height="520" fill="#fffefa"/>
<text x="400" y="64" text-anchor="middle" font-family="system-ui,sans-serif" font-size="28" font-weight="700" fill="#193f34">{title}</text>
{body}
<text x="400" y="472" text-anchor="middle" font-family="system-ui,sans-serif" font-size="20" fill="#4f5f56">{note}</text>
</svg>'''
b1='''<rect x="96" y="160" width="608" height="72" rx="8" fill="#e8c39a" stroke="#193f34" stroke-width="3"/>
<rect x="96" y="128" width="608" height="24" fill="#f4d35e" stroke="#193f34" stroke-width="2"/>
<text x="400" y="146" text-anchor="middle" font-family="system-ui,sans-serif" font-size="18" fill="#193f34">1. Messung: 80,0 cm</text>
<rect x="96" y="264" width="608" height="24" fill="#f4d35e" stroke="#193f34" stroke-width="2"/>
<text x="400" y="282" text-anchor="middle" font-family="system-ui,sans-serif" font-size="18" fill="#193f34">2. Messung: 80,0 cm</text>
<text x="400" y="360" text-anchor="middle" font-family="system-ui,sans-serif" font-size="24" font-weight="700" fill="#1d7a4f">Gleich? Dann schneiden.</text>'''
(ROOT/'assets/messfehler-zweimal-messen.svg').write_text(svg('Zweimal messen, einmal schneiden',b1,'Stimmen die Maße nicht überein, misst du ein drittes Mal.'))
b2='''<rect x="96" y="180" width="240" height="80" rx="8" fill="#e8c39a" stroke="#193f34" stroke-width="3"/>
<rect x="352" y="180" width="32" height="80" fill="#c0392b"/>
<rect x="400" y="180" width="304" height="80" rx="8" fill="#e8c39a" stroke="#193f34" stroke-width="3"/>
<circle cx="368" cy="140" r="34" fill="none" stroke="#7f8c8d" stroke-width="8"/>
<text x="216" y="300" text-anchor="middle" font-family="system-ui,sans-serif" font-size="20" fill="#193f34">Stück 1</text>
<text x="368" y="300" text-anchor="middle" font-family="system-ui,sans-serif" font-size="20" font-weight="700" fill="#c0392b">3 mm weg</text>
<text x="552" y="300" text-anchor="middle" font-family="system-ui,sans-serif" font-size="20" fill="#193f34">Stück 2 wird kürzer</text>
<text x="400" y="372" text-anchor="middle" font-family="system-ui,sans-serif" font-size="24" font-weight="700" fill="#193f34">Schnittfuge immer einplanen</text>'''
(ROOT/'assets/messfehler-schnittfuge.svg').write_text(svg('Die Schnittfuge frisst Holz',b2,'Pro Schnitt fehlen 2 bis 3 mm. Vier Schnitte sind fast 1 cm.'))

# sitemap
sm=(ROOT/'sitemap.xml').read_text()
url='https://massklar-rechner.de/ratgeber/messfehler-werkstatt-vermeiden/'
if url not in sm:
    entry=f'  <url>\n    <loc>{url}</loc>\n    <lastmod>2026-12-18</lastmod>\n  </url>\n'
    sm=sm.replace('</urlset>', entry+'</urlset>')
    (ROOT/'sitemap.xml').write_text(sm)
print('built', len(out))
