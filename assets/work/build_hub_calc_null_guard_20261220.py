#!/usr/bin/env python3
"""Hub calculator null guard + ?lang= preservation (2026-12-20).

Reported: "Cannot set properties of null (setting 'textContent')" in
English, Length-on-plan mode, with URL params. Two real defects in
that flow, fixed here for the hub and every scale-page copy of app.js:

1. updateShareURL() rebuilt the query from calculator params only,
   dropping ?lang=en before lang.js init read it (app.js is deferred
   first). An English link with calculator params silently loaded
   German. The lang param is now preserved.
2. Unguarded textContent/hidden/addEventListener on elements that do
   not exist on every page using this template (compare, length
   table, ruler on the hub; result/error nodes if markup changes).
   Every such access is now null-guarded, so a missing node can
   never throw and kill the calculator.

Also adds full-string EN dictionary entries for the three field
errors, which previously kept their German label in English mode
("Die Länge in echt: please type...").

Idempotent: each edit is skipped when its marker is already present.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
APPS = [ROOT / "massstabsrechner" / "app.js"] + sorted(
    a for a in ROOT.glob("massstabsrechner/*/app.js")
    if a.parent.name != "modellbau"  # different calculator, own logic
)

# (old, new, marker-that-means-already-applied)
EDITS = [
    # 1. Preserve ?lang= in the share URL
    (
        '    history.replaceState(null, "", `${location.pathname}?${params}`);',
        "    // Keep ?lang= : this runs before lang.js init reads it, so dropping\n"
        "    // it here would silently cancel an English link (?lang=en&t=...).\n"
        '    const lang = new URLSearchParams(location.search).get("lang");\n'
        '    if (lang === "en" || lang === "de") params.set("lang", lang);\n'
        '    history.replaceState(null, "", `${location.pathname}?${params}`);',
        'params.set("lang", lang)',
    ),
    # 2. Null guards
    (
        "function fail(message, badKey) {\n"
        "  errorMessage.textContent = message;\n"
        "  errorMessage.hidden = false;\n"
        "  resultPanel.hidden = true;",
        "function fail(message, badKey) {\n"
        "  if (errorMessage) {\n"
        "    errorMessage.textContent = message;\n"
        "    errorMessage.hidden = false;\n"
        "  }\n"
        "  if (resultPanel) resultPanel.hidden = true;",
        "if (errorMessage) {\n    errorMessage.textContent",
    ),
    (
        "  segmented.dataset.active = String(index);",
        "  if (segmented) segmented.dataset.active = String(index);",
        "if (segmented) segmented.dataset",
    ),
    (
        "    field.querySelectorAll(\"input\")",
        "    field?.querySelectorAll(\"input\")",
        "field?.querySelectorAll",
    ),
    (
        "  calculateButton.textContent =",
        "  if (calculateButton) calculateButton.textContent =",
        "if (calculateButton) calculateButton.textContent",
    ),
    (
        "  calculateButton.append(arrow);",
        "  calculateButton?.append(arrow);",
        "calculateButton?.append",
    ),
    (
        "    resultValue.textContent = value;\n"
        "    resultContext.textContent = context;\n"
        "    resultFormula.textContent = formula;",
        "    if (resultValue) resultValue.textContent = value;\n"
        "    if (resultContext) resultContext.textContent = context;\n"
        "    if (resultFormula) resultFormula.textContent = formula;",
        "if (resultValue) resultValue.textContent",
    ),
    (
        "      resultAlso.textContent =",
        "      if (resultAlso) resultAlso.textContent =",
        "if (resultAlso) resultAlso.textContent",
    ),
    (
        "      resultAlso.hidden = false;",
        "      if (resultAlso) resultAlso.hidden = false;",
        "if (resultAlso) resultAlso.hidden = false",
    ),
    (
        "      resultAlso.hidden = true;",
        "      if (resultAlso) resultAlso.hidden = true;",
        "if (resultAlso) resultAlso.hidden = true",
    ),
    (
        "    resultPanel.hidden = false;\n    copyButton.disabled = false;",
        "    if (resultPanel) resultPanel.hidden = false;\n"
        "    if (copyButton) copyButton.disabled = false;",
        "if (resultPanel) resultPanel.hidden = false",
    ),
    (
        "    resultPanel.classList.remove(\"flash\");",
        "    resultPanel?.classList.remove(\"flash\");",
        "resultPanel?.classList.remove",
    ),
    (
        "      void resultPanel.offsetWidth;\n      resultPanel.classList.add(\"flash\");",
        "      void resultPanel?.offsetWidth;\n"
        "      resultPanel?.classList.add(\"flash\");",
        "resultPanel?.classList.add",
    ),
    (
        "    if (silent) { errorMessage.hidden = true; copyButton.disabled = true; return; }",
        "    if (silent) {\n"
        "      if (errorMessage) errorMessage.hidden = true;\n"
        "      if (copyButton) copyButton.disabled = true;\n"
        "      return;\n"
        "    }",
        "if (copyButton) copyButton.disabled = true",
    ),
    (
        "form.addEventListener(\"submit\"",
        "form?.addEventListener(\"submit\"",
        "form?.addEventListener",
    ),
    (
        "for (const el of [drawingInput, drawingUnit, realInput, realUnit, scaleInput]) {",
        "for (const el of [drawingInput, drawingUnit, realInput, realUnit, scaleInput].filter(Boolean)) {",
        "scaleInput].filter(Boolean)",
    ),
    (
        "for (const el of [drawingInput, realInput, scaleInput]) {",
        "for (const el of [drawingInput, realInput, scaleInput].filter(Boolean)) {",
        "scaleInput].filter(Boolean)) {\n  el.addEventListener(\"focus\"",
    ),
    (
        "    document.querySelector(\"#rechner\").scrollIntoView",
        "    document.querySelector(\"#rechner\")?.scrollIntoView",
        '"#rechner")?.scrollIntoView',
    ),
    (
        "function renderLengthTable() {\n  const scale =",
        "function renderLengthTable() {\n"
        "  if (!lengthTableScale) return;\n"
        "  const scale =",
        "if (!lengthTableScale) return",
    ),
    (
        "for (const el of [compareLength, compareUnit, compareScaleA, compareScaleB]) {",
        "for (const el of [compareLength, compareUnit, compareScaleA, compareScaleB].filter(Boolean)) {",
        "compareScaleB].filter(Boolean)",
    ),
    (
        'document.querySelector("#reset-button").addEventListener',
        'document.querySelector("#reset-button")?.addEventListener',
        '"#reset-button")?.addEventListener',
    ),
    (
        "copyButton.addEventListener(\"click\"",
        "copyButton?.addEventListener(\"click\"",
        "copyButton?.addEventListener",
    ),
    (
        "function calculateArea(silent = false) {\n  areaError.hidden = true;",
        "function calculateArea(silent = false) {\n"
        "  if (!areaPlan || !areaScale || !areaError || !areaPanel) return;\n"
        "  areaError.hidden = true;",
        "if (!areaPlan || !areaScale",
    ),
    (
        "for (const el of [areaPlan, areaPlanUnit, areaScale, areaRealUnit]) {",
        "for (const el of [areaPlan, areaPlanUnit, areaScale, areaRealUnit].filter(Boolean)) {",
        "areaRealUnit].filter(Boolean)",
    ),
    (
        'document.querySelector("#area-form").addEventListener',
        'document.querySelector("#area-form")?.addEventListener',
        '"#area-form")?.addEventListener',
    ),
    (
        "function renderRuler(pxPer10cm) {",
        "function renderRuler(pxPer10cm) {\n"
        "  if (!rulerCalLine || !rulerNote || !rulerTicks) return;",
        "if (!rulerCalLine || !rulerNote",
    ),
    (
        "shareButton.addEventListener(\"click\"",
        "shareButton?.addEventListener(\"click\"",
        "shareButton?.addEventListener",
    ),
    (
        'document.querySelector("#print-button").addEventListener',
        'document.querySelector("#print-button")?.addEventListener',
        '"#print-button")?.addEventListener',
    ),
    (
        'document.querySelector("#current-year").textContent = new Date().getFullYear();',
        'const currentYear = document.querySelector("#current-year");\n'
        "if (currentYear) currentYear.textContent = new Date().getFullYear();",
        "if (currentYear) currentYear.textContent",
    ),
]

# Remaining bare errorMessage.hidden assignments (setTarget, calculate
# entry, copy/share catch blocks) get a plain guard.
BARE = [
    ("  errorMessage.hidden = true;\n  if (save) saveState();",
     "  if (errorMessage) errorMessage.hidden = true;\n  if (save) saveState();"),
    ("  if (event) event.preventDefault();\n  errorMessage.hidden = true;",
     "  if (event) event.preventDefault();\n  if (errorMessage) errorMessage.hidden = true;"),
    ("    errorMessage.textContent = \"Kopieren geht in diesem Browser leider nicht. Markiere das Ergebnis und kopiere es selbst.\";\n    errorMessage.hidden = false;",
     "    if (errorMessage) {\n"
     "      errorMessage.textContent = \"Kopieren geht in diesem Browser leider nicht. Markiere das Ergebnis und kopiere es selbst.\";\n"
     "      errorMessage.hidden = false;\n"
     "    }"),
    ("    errorMessage.textContent = \"Kopieren geht in diesem Browser leider nicht. Kopiere die Adresse oben aus der Adressleiste.\";\n    errorMessage.hidden = false;",
     "    if (errorMessage) {\n"
     "      errorMessage.textContent = \"Kopieren geht in diesem Browser leider nicht. Kopiere die Adresse oben aus der Adressleiste.\";\n"
     "      errorMessage.hidden = false;\n"
     "    }"),
]

EN_ENTRIES = {
    "Die Länge auf dem Plan: Bitte eine Zahl größer als 0 eintippen.":
        "The length on the plan: please type a number greater than 0.",
    "Die Länge in echt: Bitte eine Zahl größer als 0 eintippen.":
        "The real length: please type a number greater than 0.",
    "Der Maßstab: Bitte eine Zahl größer als 0 eintippen.":
        "The scale: please type a number greater than 0.",
}


def patch_app(path: pathlib.Path) -> int:
    js = path.read_text(encoding="utf-8")
    changed = 0
    # compareScales guard: hub had a weak guard, scale copies none.
    js, n = re.subn(
        r"function compareScales\(silent = false\) \{\n"
        r"(?:  if \(!compareLength(?: \|\| !compareError \|\| !comparePanel)?\) return;\n)?"
        r"  compareError\.hidden = true;",
        "function compareScales(silent = false) {\n"
        "  if (!compareLength || !compareError || !comparePanel) return;\n"
        "  compareError.hidden = true;",
        js,
    )
    assert n == 1, f"{path}: compareScales guard pattern found {n}"
    changed += 1
    for old, new, marker in EDITS:
        if marker in js:
            continue
        count = js.count(old)
        assert count >= 1, f"{path}: not found: {old[:70]!r}"
        js = js.replace(old, new)
        changed += count
    for old, new in BARE:
        if old in js:
            js = js.replace(old, new)
            changed += 1
    if changed:
        path.write_text(js, encoding="utf-8")
    return changed


def patch_dict() -> int:
    path = ROOT / "assets" / "lang-en.json"
    text = path.read_text(encoding="utf-8")
    added = 0
    for de, en in EN_ENTRIES.items():
        if f'"{de}"' in text:
            continue
        assert text.rstrip().endswith("}")
        body = text.rstrip()[:-1].rstrip()
        assert body.endswith('"')
        text = body + f',\n "{de}": "{en}"\n}}\n'
        added += 1
    if added:
        path.write_text(text, encoding="utf-8")
    return added


def main() -> None:
    total = 0
    for app in APPS:
        n = patch_app(app)
        total += n
        print(app.relative_to(ROOT), n)
    print("app edits:", total, "dict entries added:", patch_dict())


if __name__ == "__main__":
    main()
