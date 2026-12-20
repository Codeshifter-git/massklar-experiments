#!/usr/bin/env python3
"""Redesign layer 2026-12-20 (experiments): design tokens, homepage
search + popular shortcuts, Ratgeber search/filter + reading time,
calculator UX consistency. Idempotent. Preserves approved distinction
panels/bands, spacing, photo heroes, Hastle author."""
import json, pathlib, re, html
ROOT = pathlib.Path(__file__).resolve().parents[2]

CSS_MARK = "/* Redesign layer 2026-12-20"
CSS = CSS_MARK + """ - design tokens + discovery.
   Tokens name what the approved Dec-18 design already uses; components
   below consume them so new UI cannot drift from the identity. */
:root {
  --radius-s: 6px; --radius-m: 8px; --radius-l: 12px;
  --shadow-card: 0 2px 10px #293e300d;
  --shadow-lift: 0 10px 28px #293e3018;
  --space-1: 4px; --space-2: 8px; --space-3: 12px;
  --space-4: 16px; --space-5: 24px; --space-6: 32px;
  --tap: 44px;
}
/* Homepage + Ratgeber discovery search */
.discovery { position: relative; max-width: 560px; margin: 26px 0 0; }
.discovery label { display: block; margin-bottom: var(--space-2); color: var(--green-dark); font-size: 14px; font-weight: 700; }
.discovery-box { display: flex; align-items: center; gap: var(--space-3); min-height: 54px; padding: 0 16px; border: 1.5px solid #cfd8c8; border-radius: var(--radius-m); background: var(--white); box-shadow: var(--shadow-card); transition: border-color .2s, box-shadow .2s; }
.discovery-box:focus-within { border-color: var(--green); box-shadow: 0 0 0 3px #245c4822; }
.discovery-box svg { flex-shrink: 0; color: var(--green); }
.discovery-box input { width: 100%; min-width: 0; border: 0; outline: 0; background: transparent; color: var(--ink); font-size: 16px; }
.discovery-box input::placeholder { color: #6b7a70; }
.discovery-status { min-height: 22px; margin: var(--space-2) 0 0; color: var(--muted); font-size: 13.5px; }
.discovery-results { position: absolute; z-index: 30; top: calc(100% + 6px); left: 0; right: 0; max-height: 62vh; overflow: auto; padding: 6px; border: 1px solid var(--line); border-radius: var(--radius-l); background: var(--white); box-shadow: var(--shadow-lift); }
.discovery-results[hidden] { display: none; }
.discovery-hit { display: block; padding: 11px 13px; border-radius: var(--radius-s); }
.discovery-hit:hover, .discovery-hit:focus-visible { background: #eef1e6; }
.discovery-hit strong { display: block; color: var(--green-dark); font-size: 15.5px; }
.discovery-hit span { display: block; margin-top: 2px; color: var(--muted); font-size: 13.5px; line-height: 1.5; }
.popular-row { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2); margin-top: 14px; }
.popular-row > span { color: var(--muted); font-size: 13.5px; font-weight: 600; }
.popular-chip { display: inline-flex; align-items: center; min-height: 36px; padding: 6px 13px; border: 1px solid #cfd8c8; border-radius: 999px; background: var(--white); color: var(--green); font-size: 13.5px; font-weight: 700; transition: background .18s, border-color .18s; }
.popular-chip:hover { background: #eef1e6; border-color: var(--green); }
/* Ratgeber filter chips + card meta */
.filter-row { display: flex; flex-wrap: wrap; gap: var(--space-2); max-width: 1050px; margin: 18px auto 0; }
.filter-chip { min-height: var(--tap); padding: 8px 16px; border: 1.5px solid #cfd8c8; border-radius: 999px; background: var(--white); color: var(--green-dark); font-size: 14px; font-weight: 700; cursor: pointer; transition: background .18s, color .18s, border-color .18s; }
.filter-chip:hover { border-color: var(--green); }
.filter-chip.is-active { background: var(--green); border-color: var(--green); color: var(--white); }
.ratgeber-discovery { max-width: 1050px; margin: 0 auto; }
.ratgeber-discovery .discovery { margin-top: 0; }
.tool-meta { display: block; margin-top: 8px; color: var(--muted); font: 500 12px var(--mono); letter-spacing: .4px; text-transform: uppercase; }
.tool-card[hidden] { display: none; }
/* Calculator consistency: prominent result, clear invalid state,
   tabular numbers so results do not jitter while typing. */
.result-value, .result-panel output, .calc-result { font-variant-numeric: tabular-nums; }
input[aria-invalid="true"], select[aria-invalid="true"] { border-color: var(--error) !important; }
.field-error, .form-error[role="alert"] { font-weight: 600; }
@media (max-width: 680px) {
  .discovery { max-width: none; }
  .popular-chip { min-height: var(--tap); }
  .discovery-results { max-height: 54vh; }
}
@media (prefers-reduced-motion: reduce) {
  .discovery-box, .popular-chip, .filter-chip { transition: none; }
}
"""

SEARCH_SVG = ('<svg viewBox="0 0 24 24" width="19" height="19" fill="none" '
  'stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
  '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.8-3.8"/></svg>')

def sub_once(path, old, new, label):
    h = path.read_text(encoding="utf-8")
    if new.split("\n")[0][:60] in h:
        print("skip", label); return h
    assert h.count(old) == 1, f"{label}: anchor count {h.count(old)} in {path}"
    h = h.replace(old, new)
    path.write_text(h, encoding="utf-8")
    print("done", label)
    return h

# --- CSS layer + cache bump ---
css = ROOT / "styles.css"
h = css.read_text(encoding="utf-8")
if CSS_MARK not in h:
    css.write_text(h.rstrip() + "\n\n" + CSS, encoding="utf-8")
    print("css appended")
# append same layer minified to styles.min.css (established pattern)
minp = ROOT / "styles.min.css"
mt = minp.read_text(encoding="utf-8")
if ".discovery-box" not in mt:
    layer = re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)
    layer = re.sub(r"\s+", " ", layer)
    layer = re.sub(r"\s*([{}:;,>])\s*", r"\1", layer).replace(";}", "}")
    minp.write_text(mt.rstrip() + layer.strip(), encoding="utf-8")
    print("min layer appended", len(layer))
for f in ROOT.rglob("*.html"):
    if "admin" in f.parts: continue
    t = f.read_text(encoding="utf-8")
    if "styles.min.css?v=67" in t:
        f.write_text(t.replace("styles.min.css?v=67", "styles.min.css?v=68"), encoding="utf-8")

# --- Homepage: search + popular (GSC demand order) ---
home = ROOT / "index.html"
block = f'''          <form class="discovery" data-discovery="results" data-cards="#rechner .tool-card, #ratgeber .tool-card" role="search">
            <label for="home-search">Welchen Rechner suchst du?</label>
            <div class="discovery-box">{SEARCH_SVG}<input id="home-search" type="search" autocomplete="off" placeholder="Zum Beispiel: Maßstab, Prozent, Minijob" aria-describedby="home-search-status"></div>
            <p class="discovery-status" id="home-search-status" data-discovery-status aria-live="polite"></p>
            <div class="discovery-results" data-discovery-results hidden></div>
          </form>
          <div class="popular-row"><span>Beliebt:</span>
            <a class="popular-chip" href="massstabsrechner/">Maßstabsrechner</a>
            <a class="popular-chip" href="prozentrechner/">Prozentrechner</a>
            <a class="popular-chip" href="tage-rechner/">Tage-Rechner</a>
            <a class="popular-chip" href="quadratmeter-rechner/">Quadratmeter-Rechner</a>
            <a class="popular-chip" href="brutto-netto-rechner/">Brutto-Netto-Rechner</a>
            <a class="popular-chip" href="minijob-rechner/">Minijob-Rechner</a>
          </div>
'''
sub_once(home, '          <div class="hero-actions">', block + '          <div class="hero-actions">', "home search")
# load discovery.js before </body>
for rel, src in [("index.html", "assets/discovery.js?v=1"),
                 ("ratgeber/index.html", "../assets/discovery.js?v=1")]:
    p = ROOT / rel
    t = p.read_text(encoding="utf-8")
    if "discovery.js" not in t:
        assert t.count("</body>") == 1, rel
        p.write_text(t.replace("</body>", f'    <script src="{src}" defer></script>\n  </body>'), encoding="utf-8")
        print("script", rel)

# --- Ratgeber: categories, reading time, search + chips ---
CATS = {
 "was-ist-ein-massstab": "massstab", "massstab-berechnen": "massstab",
 "massstab-technische-zeichnung": "massstab", "kartenmassstab-luftlinie-berechnen": "massstab",
 "massstab-uebungen-mit-loesungen": "massstab", "grundriss-massstab-berechnen": "massstab",
 "modellgroesse-berechnen": "massstab", "messfehler-werkstatt-vermeiden": "massstab",
 "hundealter-berechnen": "alltag", "prozent-berechnen": "mathe",
 "schlafzyklus-verstehen": "alltag", "tage-bis-rente": "geld",
 "idealgewicht-berechnen": "alltag", "bmi-frauen-maenner": "alltag",
 "brutto-netto-2026": "geld", "brutto-netto-2027": "geld",
 "minijob-berechnen": "geld", "grundsteuer-berechnen": "geld",
 "indexmiete-berechnen": "geld",
}
CAT_LABEL = {"massstab": "Maßstab & Modellbau", "mathe": "Mathematik",
             "geld": "Geld & Arbeit", "alltag": "Gesundheit & Alltag"}

MINUTES = {"bmi-frauen-maenner":10,"brutto-netto-2026":9,"brutto-netto-2027":14,
 "grundriss-massstab-berechnen":9,"grundsteuer-berechnen":12,"hundealter-berechnen":6,
 "idealgewicht-berechnen":11,"indexmiete-berechnen":9,"kartenmassstab-luftlinie-berechnen":8,
 "massstab-berechnen":6,"massstab-technische-zeichnung":8,"massstab-uebungen-mit-loesungen":13,
 "messfehler-werkstatt-vermeiden":6,"minijob-berechnen":12,"modellgroesse-berechnen":6,
 "prozent-berechnen":6,"schlafzyklus-verstehen":6,"tage-bis-rente":5,"was-ist-ein-massstab":9}
def reading_minutes(slug):
    if slug in MINUTES: return MINUTES[slug]
    h = (ROOT / "ratgeber" / slug / "index.html").read_text(encoding="utf-8")
    m = re.search(r"<main.*?</main>", h, re.S)
    text = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", " ", m.group(0) if m else h, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return max(1, round(len(text.split()) / 200))

rat = ROOT / "ratgeber" / "index.html"
h = rat.read_text(encoding="utf-8")
if "data-discovery" not in h:
    # tag each guide card with category + meta line
    def tag(m):
        slug = m.group(2)
        if slug not in CATS: return m.group(0)
        card = m.group(0).replace('class="tool-card"',
            f'class="tool-card" data-cat="{CATS[slug]}"', 1)
        meta = (f'<span class="tool-meta">{CAT_LABEL[CATS[slug]]} · '
                f'{reading_minutes(slug)} Min. Lesezeit</span>')
        return card.replace("</span></span><span class=\"tool-arrow\"",
                            f"</span>{meta}</span><span class=\"tool-arrow\"", 1)
    h2, n = re.subn(r'<a class="tool-card" href="([a-z0-9-]+)/".*?</a>',
                    lambda m: tag(type("M", (), {"group": lambda s, i=0, m=m: m.group(i if i else 0) if i != 2 else m.group(1)})()),
                    h, flags=re.S)
    print("guide cards tagged:", h2.count("data-cat="))
    assert h2.count("data-cat=") == 19
    h = h2
    chips = "".join(
        f'<button type="button" class="filter-chip{" is-active" if k=="alle" else ""}" '
        f'data-filter="{k}" aria-pressed="{"true" if k=="alle" else "false"}">{v}</button>'
        for k, v in [("alle", "Alle")] + list(CAT_LABEL.items()))
    block = f'''        <div class="ratgeber-discovery" data-discovery="filter" data-cards=".tool-grid .tool-card[data-cat]">
          <form class="discovery" role="search" onsubmit="return false">
            <label for="ratgeber-search">Ratgeber durchsuchen</label>
            <div class="discovery-box">{SEARCH_SVG}<input id="ratgeber-search" type="search" autocomplete="off" placeholder="Zum Beispiel: Maßstab, Minijob, Schlaf" aria-describedby="ratgeber-search-status"></div>
            <p class="discovery-status" id="ratgeber-search-status" data-discovery-status aria-live="polite"></p>
          </form>
          <div class="filter-row" role="group" aria-label="Kategorie wählen">{chips}</div>
        </div>
'''
    anchor = '<div class="tool-grid">'
    assert h.count(anchor) >= 1
    h = h.replace(anchor, block + "        " + anchor, 1)
    rat.write_text(h, encoding="utf-8")
    print("ratgeber discovery inserted")


# refresh reading-time meta with audit method (main only, no svg/overview)
h = rat.read_text(encoding="utf-8")
def _meta(m):
    slug = m.group(1)
    if slug not in CATS: return m.group(0)
    return m.group(0).replace(m.group(2),
        f"{CAT_LABEL[CATS[slug]]} · {reading_minutes(slug)} Min. Lesezeit")
h2 = re.sub(r'href="([a-z0-9-]+)/".*?<span class="tool-meta">([^<]+)</span>',
            _meta, h, flags=re.S)
if h2 != h:
    rat.write_text(h2, encoding="utf-8"); print("reading times refreshed")

# --- EN dictionary for new strings ---
EN = {
 "Welchen Rechner suchst du?": "Which calculator are you looking for?",
 "Zum Beispiel: Maßstab, Prozent, Minijob": "For example: scale, percent, mini-job",
 "Beliebt:": "Popular:",
 "Ratgeber durchsuchen": "Search the guides",
 "Zum Beispiel: Maßstab, Minijob, Schlaf": "For example: scale, mini-job, sleep",
 "Kategorie wählen": "Choose a category",
 "Alle": "All",
 "Maßstab & Modellbau": "Scale & model building",
 "Mathematik": "Mathematics",
 "Geld & Arbeit": "Money & work",
 "Gesundheit & Alltag": "Health & everyday life",
 "Min. Lesezeit": "min read",
}
for k, v in CAT_LABEL.items():
    pass
dpath = ROOT / "assets" / "lang-en.json"
d = json.loads(dpath.read_text(encoding="utf-8"))
added = 0
for k, v in EN.items():
    if k not in d: d[k] = v; added += 1
# reading-time meta lines are whole text nodes like "Geld & Arbeit · 6 Min. Lesezeit"
for slug, cat in CATS.items():
    de = f"{CAT_LABEL[cat]} · {reading_minutes(slug)} Min. Lesezeit"
    if de not in d:
        d[de] = f"{EN[CAT_LABEL[cat]]} · {reading_minutes(slug)} min read"; added += 1
dpath.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("EN entries added:", added)
print("OK")

# --- Performance: lazy-load below-fold images (heroes keep priority) ---
lazy = 0
for f in ROOT.rglob("*.html"):
    if "admin" in f.parts: continue
    t = f.read_text(encoding="utf-8")
    def _lazy(m):
        global lazy
        img = m.group(0)
        if "loading=" in img or "fetchpriority" in img: return img
        lazy += 1
        return img.replace("<img ", '<img loading="lazy" decoding="async" ', 1)
    t2 = re.sub(r"<img [^>]+>", _lazy, t)
    if t2 != t: f.write_text(t2, encoding="utf-8")
print("images lazy-loaded:", lazy)
