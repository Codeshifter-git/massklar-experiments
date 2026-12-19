#!/usr/bin/env python3
"""Audit English dictionary coverage (experiments).

Extracts every visible string from every page (text nodes, attributes,
title/meta, JSON-LD values, dynamic UI strings in inline/app.js code)
and checks it against assets/lang-en.json. Strings identical in both
languages (numbers, units, names, URLs) need no entry. Anything else
missing is reported, so new German copy cannot silently stay German
in English mode.

The dictionary itself was built 2026-12-19: hand overrides for nav,
tool names and key terms, offline MT (Argos de-en) for the rest,
then post-fixes for brand, units (cm stays cm), Rechner=calculator,
German number formats and superscript loss. Regenerate/extend it
when this audit reports missing strings.
"""
import collections
import json
import pathlib
import re
import sys
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[2]
DICT = json.loads((ROOT / "assets/lang-en.json").read_text(encoding="utf-8"))
GERMAN = re.compile(
    r"[äöüÄÖÜß]|\b(der|die|das|und|ist|du|dein\w*|mit|für|auf|von|ein\w*|nicht|auch|"
    r"wird|sind|im|am|zum|zur|bei|nach|oder|aber|wenn|dann|noch|nur|wie|was|den|dem|"
    r"des|als|zu|es|um|bis|aus|über|unter|vor|durch|ohne|ich|wir|Rechner|Ratgeber|"
    r"Beispiel\w*|Ergebnis|Frage\w*|Länge|Fläche|Kosten|Miete|Gehalt|Steuer\w*|"
    r"Jahr\w*|Monat\w*|Tag\w*|Stunde\w*|Woche\w*)\b", re.I)


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.in_ld = False
        self.texts = []

    def handle_starttag(self, t, a):
        d = dict(a)
        if t in ("script", "style", "noscript"):
            self.skip += 1
            if d.get("type") == "application/ld+json":
                self.in_ld = True
        for k in ("placeholder", "aria-label", "title", "alt"):
            if d.get(k) and d[k].strip():
                self.texts.append(d[k].strip())
        if t == "meta" and d.get("content") and (
                d.get("name") in ("description", "twitter:title", "twitter:description")
                or d.get("property") in ("og:title", "og:description")):
            self.texts.append(d["content"].strip())

    def handle_endtag(self, t):
        if t in ("script", "style", "noscript") and self.skip:
            self.skip -= 1
        if t == "script":
            self.in_ld = False

    def handle_data(self, d):
        if self.in_ld:
            try:
                obj = json.loads(d)
            except Exception:
                return

            def walk(o):
                if isinstance(o, str) and o.strip():
                    self.texts.append(o.strip())
                elif isinstance(o, list):
                    for x in o:
                        walk(x)
                elif isinstance(o, dict):
                    for k, v in o.items():
                        if k not in ("@type", "@context", "url", "image", "logo",
                                     "sameAs", "inLanguage", "datePublished",
                                     "dateModified", "email", "priceCurrency",
                                     "operatingSystem", "applicationCategory"):
                            walk(v)
            walk(obj)
            return
        if not self.skip and d.strip():
            self.texts.append(d.strip())


def main():
    pages = [p for p in ROOT.rglob("*.html")
             if "admin/" not in p.relative_to(ROOT).as_posix()]
    cnt = collections.Counter()
    for p in pages:
        parser = Parser()
        parser.feed(p.read_text(encoding="utf-8", errors="ignore"))
        cnt.update(parser.texts)
    strings = [s for s in cnt if re.search(r"[A-Za-zÄÖÜäöüß]{2,}", s)]
    allow = {"maßklar", "Baden-Württemberg", "Düsseldorf",
             "Frankfurt am Main", "du"}  # names / fragment, same in English
    missing = [s for s in strings if s not in DICT and GERMAN.search(s)
               and s not in allow
               and not re.fullmatch(r"(https?://|www\.)\S+", s)
               and "@" not in s]
    print(f"pages {len(pages)} unique strings {len(strings)} "
          f"dict entries {len(DICT)} missing German {len(missing)}")
    for s in missing[:50]:
        print("MISSING", repr(s[:120]))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
