#!/usr/bin/env python3
"""Overview pill 2026-12-18 (page overview): fixed Uebersicht pill
bottom right on all 79 pages. Panel is generated per page from the
page itself: H1 title, hero/direct-answer summary, page type
(Rechner / Ratgeber / ...), table of contents from the page H2s,
key-section chips (Rechner, Fazit, Fragen, Quellen), related
tools/guides from the page's more-tools cards, author/date line
where the page carries one. Not a site overview.
Keyboard accessible, mobile bottom sheet, back-to-top lifted above
the pill, hidden while cookie banner shows. Idempotent: the widget
is stripped and regenerated from page content on every run."""
import html
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

CSS = """
/* Page overview pill 2026-12-18 - fixed bottom right, panel about
   the currently open page. Distinction panel, generous spacing. */
.overview-pill { position: fixed; right: 16px; bottom: 16px; z-index: 55;
  display: inline-flex; align-items: center; gap: 10px;
  min-height: 52px; padding: 12px 22px; border: 0; border-radius: 999px;
  background: var(--green-dark); color: #fffefa;
  font: 700 16px var(--sans); cursor: pointer;
  box-shadow: 0 12px 28px #293e3038;
  transition: background .2s ease, transform .2s ease; }
.overview-pill:hover { background: var(--green); transform: translateY(-2px); }
.overview-pill:focus-visible { outline: 3px solid var(--orange); outline-offset: 2px; }
.overview-pill .overview-dot { width: 10px; height: 10px; border-radius: 50%;
  background: var(--orange); flex: none; }
.overview-panel { position: fixed; right: 16px; bottom: 80px; z-index: 56;
  width: min(400px, calc(100vw - 32px));
  max-height: min(640px, calc(100dvh - 112px)); overflow-y: auto;
  background: var(--surface); color: var(--ink, #1d2925);
  border: 1px solid var(--panel-line); border-top: 5px solid var(--orange);
  border-radius: 20px; box-shadow: 0 24px 56px #293e3040;
  padding: 28px 28px 24px; }
.overview-panel[hidden] { display: none; }
.overview-head { display: flex; align-items: flex-start; gap: 16px; }
.overview-head h2 { font-size: 26px; line-height: 1.15; margin: 0 0 8px; }
.overview-close { margin-left: auto; flex: none; width: 40px; height: 40px;
  border: 1px solid var(--panel-line); border-radius: 50%;
  background: var(--surface); color: inherit; font-size: 20px;
  line-height: 1; cursor: pointer; display: grid; place-items: center; }
.overview-close:hover { background: #eef1e6; }
.overview-close:focus-visible, .overview-panel a:focus-visible {
  outline: 3px solid var(--orange); outline-offset: 2px; }
.overview-panel p { font-size: 16px; line-height: 1.65; margin: 0 0 16px; }
.overview-panel h3 { font-size: 15px; letter-spacing: .04em;
  text-transform: uppercase; color: var(--green);
  margin: 24px 0 10px; }
.overview-links { list-style: none; margin: 0; padding: 0;
  display: grid; gap: 4px; }
.overview-links a { display: block; padding: 9px 12px; border-radius: 10px;
  font-weight: 600; text-decoration: none; }
.overview-links a:hover { background: #eef1e6; }
.overview-how { margin: 0; padding-left: 22px; display: grid; gap: 8px;
  font-size: 16px; line-height: 1.6; }
.overview-foot { margin-top: 24px; padding-top: 18px;
  border-top: 1px solid var(--panel-line); font-size: 15px; }
.overview-foot p { margin: 0 0 8px; }
/* Back-to-top sits above the pill, never on it (inline JS sets bottom
   near the footer, the translate keeps the clearance). */
.back-to-top.is-visible { transform: translateY(-68px); }
body.has-cookie-banner .overview-pill,
body.has-cookie-banner .overview-panel { display: none; }
@media (max-width: 680px) {
  .overview-pill { right: 12px; bottom: 12px; min-height: 50px;
    padding: 11px 20px; }
  .overview-panel { left: 0; right: 0; bottom: 0; width: auto;
    max-height: 86dvh; border-radius: 22px 22px 0 0;
    padding: 24px 20px 28px; }
  .back-to-top.is-visible { transform: translateY(-64px); }
}
@media print { .overview-pill, .overview-panel { display: none !important; } }
/* Page-overview panel content: type badge, summary, key chips, TOC. */
.overview-eyebrow { font-size: 13px; font-weight: 700; letter-spacing: .06em;
  text-transform: uppercase; color: var(--green); margin: 0 0 6px; }
.overview-head h2.overview-page-title { font-size: 23px; line-height: 1.25; }
.overview-type { display: inline-block; padding: 4px 12px; border-radius: 999px;
  background: #eef1e6; border: 1px solid var(--panel-line);
  font-size: 14px; font-weight: 700; color: var(--green-dark);
  margin: 2px 0 14px; }
.overview-summary { font-size: 16px; line-height: 1.65; margin: 0 0 6px; }
.overview-meta { font-size: 14px; color: var(--muted, #5a6a61);
  margin: 0 0 4px; }
.overview-chips { list-style: none; margin: 14px 0 2px; padding: 0;
  display: flex; flex-wrap: wrap; gap: 8px; }
.overview-chips a { display: inline-block; padding: 7px 14px;
  border-radius: 999px; border: 1px solid var(--green);
  font-size: 14px; font-weight: 700; text-decoration: none; }
.overview-chips a:hover { background: var(--green); color: #fffefa; }
.overview-toc { list-style: none; margin: 0; padding: 0; display: grid; gap: 2px;
  counter-reset: overview-toc; }
.overview-toc a { display: flex; gap: 10px; align-items: baseline;
  padding: 8px 12px; border-radius: 10px; font-weight: 600;
  text-decoration: none; line-height: 1.45; }
.overview-toc a::before { counter-increment: overview-toc;
  content: counter(overview-toc); flex: none; min-width: 22px; height: 22px;
  display: inline-grid; place-items: center; border-radius: 50%;
  background: #eef1e6; color: var(--green-dark);
  font-size: 12px; font-weight: 800; transform: translateY(3px); }
.overview-toc a:hover { background: #eef1e6; }
.overview-toc-plain a::before { content: none; }
"""

JS = """
<script>
/* Page overview pill 2026-12-18: open/close, Esc, focus back to
   pill, in-page links close the panel so the section is visible. */
(function () {
  var pill = document.getElementById('overview-pill');
  var panel = document.getElementById('overview-panel');
  if (!pill || !panel) return;
  var closeBtn = panel.querySelector('.overview-close');
  function setOpen(open) {
    panel.hidden = !open;
    pill.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open && closeBtn) closeBtn.focus();
  }
  pill.addEventListener('click', function () { setOpen(panel.hidden); });
  if (closeBtn) closeBtn.addEventListener('click', function () {
    setOpen(false); pill.focus();
  });
  panel.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (a) setOpen(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !panel.hidden) { setOpen(false); pill.focus(); }
  });
  document.addEventListener('click', function (e) {
    if (!panel.hidden && !panel.contains(e.target) &&
        !pill.contains(e.target)) setOpen(false);
  });
})();
</script>
"""

WIDGET_RE = re.compile(
    r'\n?<button class="overview-pill".*?</script>\n?', re.S)
SKIP_TAGS = {"svg", "script", "style", "noscript"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "source", "track", "wbr"}


class Node:
    def __init__(self, tag, attrs, parent, offset):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.offset = offset
        self.children = []
        self.content = []  # str and Node, in document order

    def classes(self):
        return self.attrs.get("class", "").split()

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()

    def text(self):
        parts = []
        for item in self.content:
            if isinstance(item, str):
                parts.append(item)
            elif item.tag not in SKIP_TAGS:
                parts.append(item.text())
        return clean(" ".join(parts))


class Parser(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source = source
        self.line_offsets = [0]
        for m in re.finditer("\n", source):
            self.line_offsets.append(m.end())
        self.root = Node("root", [], None, 0)
        self.stack = [self.root]

    def pos_offset(self):
        line, col = self.getpos()
        return self.line_offsets[line - 1] + col

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.stack[-1], self.pos_offset())
        self.stack[-1].children.append(node)
        self.stack[-1].content.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, attrs, self.stack[-1], self.pos_offset())
        self.stack[-1].children.append(node)
        self.stack[-1].content.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if data.strip():
            self.stack[-1].content.append(data)


def clean(s):
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([.,;:!?%])", r"\1", s)
    s = re.sub(r"(?<=[a-zäöüß])\.(?=[A-ZÄÖÜ])", ". ", s)
    s = re.sub(r"\s+([)\]])", r"\1", s)
    s = re.sub(r"([(\[])\s+", r"\1", s)
    return s


def slugify(s):
    s = s.lower()
    for a, b in [("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")]:
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:60].strip("-") or "abschnitt"


def truncate(s, limit=280):
    if len(s) <= limit:
        return s
    cut = s[:limit]
    end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    if end > 120:
        return cut[:end + 1]
    return cut.rsplit(" ", 1)[0].rstrip(",;:") + " …"


def page_type(rel):
    parts = rel.parts
    name = rel.name
    if rel == Path("index.html"):
        return "Startseite", "Alle Rechner und Ratgeber auf einen Blick."
    if name == "404.html":
        return "Fehlerseite", "Diese Seite gibt es nicht. Unten geht es weiter."
    if parts[0] == "ratgeber":
        if len(parts) == 2:
            return "Ratgeber-Übersicht", "Alle Ratgeber an einem Ort."
        return "Ratgeber", "Erklärung mit Beispielen, Fazit und Fragen."
    if parts[0] == "massstabsrechner" and len(parts) == 3:
        if parts[1] == "modellbau":
            return "Rechner", "Rechner oben, Erklärung und Beispiele darunter."
        return ("Maßstab-Rechner",
                "Rechner für genau diesen Maßstab, mit Tabelle und Beispielen.")
    if len(parts) == 1 and name.endswith(".html"):
        if name in ("impressum.html", "datenschutz.html",
                    "nutzungsbedingungen.html"):
            return "Rechtliches", "Die Angaben stehen direkt auf dieser Seite."
        return "Info-Seite", "Alles Wichtige steht direkt auf dieser Seite."
    return "Rechner", "Rechner oben, Erklärung und Beispiele darunter."


EXCLUDE_H2 = re.compile(
    r"^(Das gibt es noch|Mehr Rechner|Ein Mensch baut diese Seite)",
    re.I)


def extract(rel, source):
    parser = Parser(source)
    parser.feed(source)
    root = parser.root
    nodes = list(root.walk())

    h1 = next((n for n in nodes if n.tag == "h1"), None)
    title = h1.text() if h1 else clean(
        re.search(r"<title>(.*?)</title>", source, re.S).group(1))

    summary = ""
    hero = next((n for n in nodes
                 if "hero-description" in n.classes()), None)
    if hero:
        summary = hero.text()
    if not summary:
        m = re.search(r'<meta name="description" content="([^"]*)"',
                      source)
        summary = clean(m.group(1)) if m else ""
    summary = truncate(summary)

    existing_ids = {n.attrs["id"] for n in nodes if n.attrs.get("id")}
    toc = []
    id_inserts = []  # (offset, id) for H2s without any anchor
    for n in nodes:
        if n.tag != "h2":
            continue
        text = n.text()
        if not text or EXCLUDE_H2.match(text):
            continue
        anchor = n.attrs.get("id")
        if not anchor:
            anc = n.parent
            while anc is not None and not anc.attrs.get("id"):
                anc = anc.parent
            anchor = anc.attrs.get("id") if anc else None
        if not anchor:
            base = slugify(text)
            anchor = base
            i = 2
            while anchor in existing_ids:
                anchor = f"{base}-{i}"
                i += 1
            existing_ids.add(anchor)
            id_inserts.append((n.offset, anchor))
        toc.append((text, anchor))

    def find_anchor(pattern):
        for text, anchor in toc:
            if re.search(pattern, text, re.I):
                return anchor
        return None

    ptype, phint = page_type(rel)
    chips = []
    if ptype in ("Rechner", "Maßstab-Rechner") and "rechner" in existing_ids:
        chips.append(("Zum Rechner", "rechner"))
    for label, pattern in [("Fazit", r"^Fazit"),
                           ("Fragen", r"Fragen|Fragst du dich"),
                           ("Quellen", r"^Quellen")]:
        anchor = find_anchor(pattern)
        if anchor:
            chips.append((label, anchor))

    # Related: tool-cards inside more-tools, else any tool-card.
    cards = []
    for n in nodes:
        if n.tag == "a" and "tool-card" in n.classes():
            in_more = False
            anc = n.parent
            while anc is not None:
                if "more-tools" in anc.classes():
                    in_more = True
                    break
                anc = anc.parent
            cards.append((in_more, n))
    cards.sort(key=lambda c: not c[0])
    related = []
    seen = set()
    for _, a in cards:
        href = a.attrs.get("href", "")
        if not href or href.startswith(("#", "mailto:", "http")):
            continue
        title_node = next((d for d in a.walk()
                           if "tool-title" in d.classes()), None)
        label = title_node.text() if title_node else a.text()
        if not label or href in seen:
            continue
        target = (ROOT / rel).parent / href.split("#")[0]
        if target.resolve() == (ROOT / rel).resolve():
            continue  # never recommend the page itself
        seen.add(href)
        related.append((label, href))
        if len(related) >= 6:
            break

    # Author / date, only where the page itself carries it.
    meta = ""
    von = next((n for n in nodes if n.tag == "p"
                and n.text().startswith("Von Hastle")), None)
    fresh = next((n for n in nodes
                  if "hero-freshness" in n.classes()), None)
    has_author = any("author-card" in n.classes() for n in nodes)
    if von:
        meta = von.text()
    elif fresh and has_author:
        meta = "Von Hastle · " + fresh.text()
    elif fresh:
        meta = fresh.text()
    elif has_author:
        meta = "Von Hastle"

    return {
        "title": title, "summary": summary, "type": ptype,
        "hint": phint, "toc": toc, "chips": chips,
        "related": related, "meta": meta, "id_inserts": id_inserts,
    }


def widget(info):
    esc = html.escape
    chips = ""
    if info["chips"]:
        items = "".join(
            f'<li><a href="#{esc(a)}">{esc(label)}</a></li>'
            for label, a in info["chips"])
        chips = f'<ul class="overview-chips">{items}</ul>\n  '
    toc = ""
    if info["toc"]:
        items = "".join(
            f'<li><a href="#{esc(a)}">{esc(t)}</a></li>'
            for t, a in info["toc"])
        plain = (" overview-toc-plain" if info["toc"] and
                 info["toc"][0][0][:1].isdigit() else "")
        toc = (f'<h3>Inhalt</h3>\n  '
               f'<ol class="overview-toc{plain}">{items}</ol>\n  ')
    related = ""
    if info["related"]:
        items = "".join(
            f'<li><a href="{esc(h, quote=True)}">{esc(t)}</a></li>'
            for t, h in info["related"])
        related = (f'<h3>Passend dazu</h3>\n  '
                   f'<ul class="overview-links">{items}</ul>\n  ')
    meta = (f'<p class="overview-meta">{esc(info["meta"])}</p>\n  '
            if info["meta"] else "")
    summary = (f'<p class="overview-summary">{esc(info["summary"])}</p>\n  '
               if info["summary"] else "")
    return f"""
<button class="overview-pill" id="overview-pill" type="button"
  aria-expanded="false" aria-controls="overview-panel"
  aria-label="Übersicht zu dieser Seite öffnen: {esc(info['title'], quote=True)}">
  <span class="overview-dot" aria-hidden="true"></span>Übersicht
</button>
<section class="overview-panel" id="overview-panel" hidden
  role="dialog" aria-modal="false" aria-labelledby="overview-title">
  <div class="overview-head">
    <div>
      <p class="overview-eyebrow">Auf dieser Seite</p>
      <h2 class="overview-page-title" id="overview-title">{esc(info['title'])}</h2>
    </div>
    <button class="overview-close" type="button"
      aria-label="Übersicht schließen">&times;</button>
  </div>
  <span class="overview-type">{esc(info['type'])}</span>
  {summary}{meta}<p class="overview-meta">{esc(info['hint'])}</p>
  {chips}{toc}{related}<div class="overview-foot">
    <p>Ein Hastle-Produkt</p>
  </div>
</section>
{JS}"""


def minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    return css.strip()


def main():
    css_path = ROOT / "styles.css"
    css = css_path.read_text()
    if "Page-overview panel content" not in css:
        # Replace the old site-overview block if present, else append.
        start = css.find("/* Overview pill 2026-12-18")
        if start != -1:
            css = css[:start].rstrip() + "\n" + CSS
        else:
            css = css.rstrip() + "\n" + CSS
        css_path.write_text(css)
        print("styles.css: page-overview block written")
    min_path = ROOT / "styles.min.css"
    mincss = min_path.read_text()
    if "overview-page-title" not in mincss:
        # Drop the old minified overview rules, append the new block.
        start = mincss.find(".overview-pill{")
        if start != -1:
            mincss = mincss[:start]
        min_path.write_text(mincss.rstrip() + minify(CSS))
        print("styles.min.css: page-overview block written")

    changed = 0
    pages = sorted(ROOT.rglob("*.html"))
    for page in pages:
        rel = page.relative_to(ROOT)
        s = page.read_text()
        orig = s
        s = WIDGET_RE.sub("\n", s, count=1)
        info = extract(rel, s)
        # Insert ids into H2s that had no anchor (back to front so
        # offsets stay valid).
        for offset, anchor in sorted(info["id_inserts"], reverse=True):
            tag_end = s.index(">", offset)
            s = s[:tag_end] + f' id="{anchor}"' + s[tag_end:]
        s = re.sub(r"\s*</body>",
                   lambda m: widget(info) + "\n</body>", s, count=1)
        s = s.replace("styles.min.css?v=56", "styles.min.css?v=57")
        if s != orig:
            page.write_text(s)
            changed += 1
    print(f"pages: {len(pages)}, changed: {changed}")


if __name__ == "__main__":
    main()
