#!/usr/bin/env python3
"""Hub content cut 2026-12-18: remove duplicated sections, keep tool/formula/example/table/mistakes/Fazit/FAQ8.
Idempotent: markers absent on second run = no change."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "massstabsrechner/index.html"
s = P.read_text()
orig = s

def cut_between(start, end, keep_end=True):
    global s
    i = s.find(start)
    if i < 0: return
    j = s.find(end, i)
    if j < 0: return
    s = s[:i] + (s[j:] if keep_end else s[j+len(end):])

# Remove duplicated / low-value sections
cut_between('<section class="overview-section"', '<section class="quick-examples"')
cut_between('<section class="table-section length-section"', '<section class="guide-section"')
cut_between('<section class="practice-section"', '<section class="compare-section"')
cut_between('<section class="compare-section"', '<!-- HUB-ONLY-START -->')
cut_between('<section class="ruler-section"', '<section class="faq-section">')
# Table figures (descriptive human images kept later = 2)
s = re.sub(r'\s*<figure class="content-img">.*?</figure>', '', s, flags=re.S)
# Guide steps 04 area + 05 volume (area calc section covers it)
s = re.sub(r'\s*<article class="guide-step"><span class="step-number">0[45]</span>.*?</article>', '', s, flags=re.S)
# HUB-ONLY block -> compact mistakes + Fazit + sources line
i, j = s.find('<!-- HUB-ONLY-START -->'), s.find('<!-- HUB-ONLY-END -->')
if i >= 0 and j > i:
    block = '''<section class="table-section" id="fehler">
        <div class="quick-title"><span class="eyebrow">Nicht stolpern</span><h2>Drei Fehler, die fast alle machen.</h2></div>
        <p><strong>Einheiten mischen.</strong> Erst alles in cm bringen. Dann mal die Maßstabszahl. Sonst fehlt schnell eine Null.</p>
        <p><strong>Fläche nur einmal mal nehmen.</strong> Bei einer Fläche zählt die Zahl doppelt. Bei 1:100 heißt das mal 100 mal 100.</p>
        <p><strong>Ausdruck vertrauen.</strong> Drucker verkleinern oft heimlich. Stell auf „Tatsächliche Größe“ oder 100 %. Dann stimmt der Plan wieder.</p>
        <p>Mehr dazu: <a href="../ratgeber/grundriss-massstab-berechnen/">Grundriss-Maßstab lesen</a> und <a href="../ratgeber/kartenmassstab-luftlinie-berechnen/">Luftlinie auf der Karte</a>.</p>
      </section>
      <section class="table-section" id="fazit">
        <div class="quick-title"><span class="eyebrow">Fazit</span><h2>Mehr ist es nicht.</h2></div>
        <p>Plan-Länge mal Maßstabszahl ist die echte Länge. Andersherum teilst du. Der Rest ist nur Einheit wechseln. Wer das einmal gesehen hat, braucht keine Formel mehr auswendig.</p>
        <p class="table-intro">Maßstäbe geprüft gegen DIN 1356, <a href="https://www.morop.org/images/NEM_register/NEM_E/nem010_en_2011.pdf" target="_blank" rel="noopener">NEM 010</a> und amtliche Karten TK25/TK50. Von <a href="../ueber-massklar.html">Hastle</a>.</p>
      </section>
    '''
    s = s[:i] + block + s[j+len('<!-- HUB-ONLY-END -->'):]
# FAQ 10 -> 8 visible + schema (drop TK25, kurvige Wege)
for q in ['Was bedeutet TK25?', 'Stimmt die Länge bei kurvigen Wegen?']:
    s = re.sub(r'\s*<details><summary>' + re.escape(q) + r'</summary>.*?</details>', '', s, flags=re.S)
    s = re.sub(r'\s*\{\s*"@type": "Question",\s*"name": "' + re.escape(q) + r'".*?\n      \},?', '', s, flags=re.S)
s = s.replace('    },\n    },\n', '    },\n')
# Trim intros / author / more-tools descriptions
s = s.replace('Hier siehst du es auf einen Blick, von klein nach groß sortiert, für Karten, Grundrisse und technische Zeichnungen. Tipp eine Zeile an, und der Rechner rechnet mit genau diesem Maßstab weiter.',
              'Tipp eine Zeile an. Der Rechner nimmt genau diesen Maßstab.')
s = s.replace('Jeder Maßstab hat seine eigene Seite, der Rechner ist schon darauf eingestellt, mit der Längentabelle dazu und einem Beispiel aus der Praxis.',
              'Jeder Maßstab hat seine eigene Seite mit Tabelle und Beispiel.')
s = s.replace('Eine Fläche auf dem Plan ist viel kleiner als in echt, sie wächst mit dem Quadrat der Maßstabszahl. Tipp die Plan-Fläche und den Maßstab ein.',
              'Fläche wächst mit dem Quadrat der Zahl. Plan-Fläche und Maßstab eintippen, fertig.')
s = re.sub(r'(<span class="tool-desc">).*?(</span>)', r'\1\2', s)
if s != orig:
    P.write_text(s)
print('changed' if s != orig else 'no change')
