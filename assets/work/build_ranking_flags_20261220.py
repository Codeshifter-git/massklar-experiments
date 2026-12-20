#!/usr/bin/env python3
"""Ranking-flags check 2026-12-20: trim over-long titles/descriptions.
Titles >62 chars truncate in SERPs; legal descs were 162 chars.
Idempotent: exact-string replaces, no-op when already applied."""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
REPLACEMENTS = [
    ("prozentrechner/index.html",
     "Prozentrechner – Prozentwert, Rabatt &amp; mehr berechnen | maßklar",
     "Prozentrechner: Prozentwert &amp; Rabatt berechnen | maßklar"),
    ("ratgeber/grundsteuer-berechnen/index.html",
     "Grundsteuer berechnen: Formel, Beispiel &amp; Hebesatz | maßklar",
     "Grundsteuer berechnen: Beispiel &amp; Hebesatz | maßklar"),
    ("stunden-rechner/index.html",
     "Arbeitszeitrechner: Arbeitszeit &amp; Stunden berechnen | maßklar",
     "Arbeitszeitrechner: Stunden berechnen | maßklar"),
    ("datenschutz.html",
     "Wir messen nur anonym, wie lange eine Seite offen ist.",
     "Wir messen anonym, wie lange eine Seite offen ist."),
    ("nutzungsbedingungen.html",
     "Die Ergebnisse sind Richtwerte und ersetzen keine professionelle Beratung.",
     "Ergebnisse sind Richtwerte und ersetzen keine professionelle Beratung."),
]
for rel, old, new in REPLACEMENTS:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n:
        p.write_text(s.replace(old, new), encoding="utf-8")
    print(rel, "replaced", n)
