#!/usr/bin/env python3
"""Hub 'Drei Fehler' paragraphs -> bullet list (2026-12-20, user request).

The three highlighted error paragraphs become one <ul> with three <li>.
Text is unchanged, so the EN dictionary still matches. The following
Massstabsleiste paragraph stays a paragraph after the list.
List styling already exists: main section ul/li (prose size, orange
markers). Idempotent: asserts exactly one occurrence, no-op if applied.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAGE = ROOT / "massstabsrechner" / "index.html"

OLD = """        <p><strong>Einheiten mischen.</strong> Erst alles in cm bringen. Dann mal die Maßstabszahl. Sonst fehlt schnell eine Null.</p>
        <p><strong>Fläche nur einmal mal nehmen.</strong> Bei einer Fläche zählt die Zahl doppelt. Bei 1:100 heißt das mal 100 mal 100.</p>
        <p><strong>Ausdruck vertrauen.</strong> Drucker verkleinern oft heimlich. Stell auf „Tatsächliche Größe“ oder 100 %.</p><p>Hat der Plan eine Maßstabsleiste,"""

NEW = """        <ul>
          <li><strong>Einheiten mischen.</strong> Erst alles in cm bringen. Dann mal die Maßstabszahl. Sonst fehlt schnell eine Null.</li>
          <li><strong>Fläche nur einmal mal nehmen.</strong> Bei einer Fläche zählt die Zahl doppelt. Bei 1:100 heißt das mal 100 mal 100.</li>
          <li><strong>Ausdruck vertrauen.</strong> Drucker verkleinern oft heimlich. Stell auf „Tatsächliche Größe“ oder 100 %.</li>
        </ul>
        <p>Hat der Plan eine Maßstabsleiste,"""


def main() -> None:
    html = PAGE.read_text(encoding="utf-8")
    if NEW in html:
        print("already applied, no change")
        return
    count = html.count(OLD)
    assert count == 1, f"expected exactly 1 occurrence, found {count}"
    PAGE.write_text(html.replace(OLD, NEW), encoding="utf-8")
    print("hub fehler bullets applied")


if __name__ == "__main__":
    main()
