#!/usr/bin/env python3
"""Bootstrap scale_template.html + scale_slots.json from current scale pages.

Why this exists (2026-12-23 generator audit): the old generator derived
scale pages from the hub template. The hub drifted (length table, compare
tool, guide steps 04/05, 2 FAQs, immersive, per-scale hero/overview/Fazit
and the Quellen split exist only on scale pages), so a hub regen deleted
approved content on all 35 pages. The scale page itself is now the
template source: lines shared by all 35 pages live once in
scale_template.html, per-scale lines live in scale_slots.json.

Normal regen is build_scale_pages.py. Run this extractor ONLY to
re-bootstrap after intentional edits to the built pages, then re-run
build_scale_pages.py and check the diff is empty.
"""
import difflib
import json
import re
from pathlib import Path

WORK = Path(__file__).resolve().parent
BASE = WORK.parent
REF_SLUG = "1-zu-25000"
MERGE_GAP = 3  # merge slots separated by <=3 shared lines


def slugs():
    return sorted(
        p.name for p in BASE.iterdir()
        if p.is_dir() and (p / "index.html").exists()
        and p.name not in ("modellbau", "work"))


RAW_COUNTS = {}
RENAMES = {
    "head": "head-meta", "head-2": "schema-webpage",
    "slot": "faq-schema-1", "slot-2": "faq-schema-2",
    "slot-3": "faq-schema-3", "slot-4": "faq-schema-4",
    "slot-5": "faq-schema-5", "slot-6": "faq-schema-6",
    "slot-7": "faq-schema-7", "slot-8": "faq-schema-8",
    "slot-9": "faq-schema-9", "slot-10": "faq-schema-10",
    "slot-11": "breadcrumb", "slot-12": "howto-schema",
    "slot-13": "howto-step-1", "slot-14": "howto-step-2",
    "slot-15": "howto-step-3", "slot-16": "howto-step-4",
    "slot-17": "howto-step-5", "inhalt": "hero",
    "massstaebe": "carousel-laengen-intro",
    "massstaebe-2": "laengen-table-1", "massstaebe-3": "laengen-table-2",
    "compare-result-panel": "compare-result-tail-sections",
}


def slot_name(template_lines, used):
    """Name a slot after the nearest preceding section id / heading / tag."""
    context = "".join(template_lines[-40:])
    ids = re.findall(r'id="([a-z0-9-]+)"', context)
    if ids:
        base = ids[-1]
    elif "<head" in context and "</head>" not in context:
        base = "head"
    elif "<header" in context and "</header>" not in context:
        base = "header"
    else:
        base = "slot"
    # Apply the readable rename for this occurrence, if any.
    seen = RAW_COUNTS.get(base, 0)
    RAW_COUNTS[base] = seen + 1
    occurrence = base if seen == 0 else f"{base}-{seen + 1}"
    base = RENAMES.get(occurrence, base)
    name, n = base, 2
    while name in used:
        name = f"{base}-{n}"
        n += 1
    used.add(name)
    return name


def main():
    names = slugs()
    assert len(names) == 35, names
    pages = {s: (BASE / s / "index.html").read_text(encoding="utf-8")
             .splitlines(True) for s in names}
    ref = pages[REF_SLUG]

    maps = {}
    anchor_sets = []
    for s in names:
        sm = difflib.SequenceMatcher(None, ref, pages[s], autojunk=False)
        m = {}
        for a, b, n in sm.get_matching_blocks():
            for i in range(n):
                m[a + i] = b + i
        maps[s] = m
        anchor_sets.append(set(m))
    anchors = sorted(set.intersection(*anchor_sets))

    raw_slots, prev = [], -1
    for a in anchors + [len(ref)]:
        if a > prev + 1:
            raw_slots.append((prev + 1, a))
        prev = a
    slots = []
    for a, b in raw_slots:
        if slots and a - slots[-1][1] <= MERGE_GAP:
            slots[-1] = (slots[-1][0], b)
        else:
            slots.append((a, b))

    template, used, slot_names = [], set(), []
    pos = 0
    for a, b in slots:
        template.extend(ref[pos:a])
        name = slot_name(template, used)
        slot_names.append(name)
        template.append(f"{{{{SLOT:{name}}}}}\n")
        pos = b
    template.extend(ref[pos:])

    data = {}
    for s in names:
        entry = {}
        for (a, b), name in zip(slots, slot_names):
            start = maps[s][a - 1] + 1 if a > 0 else 0
            end = maps[s][b] if b < len(ref) else len(pages[s])
            entry[name] = "".join(pages[s][start:end])
        data[s] = entry
        # Proof: template + slots must rebuild the page byte for byte.
        rebuilt = "".join(template)
        for name in slot_names:
            rebuilt = rebuilt.replace(f"{{{{SLOT:{name}}}}}\n", entry[name], 1)
        assert rebuilt == "".join(pages[s]), f"reconstruction failed: {s}"

    (WORK / "scale_template.html").write_text("".join(template), encoding="utf-8")
    (WORK / "scale_slots.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"template lines: {len(template)}, slots: {len(slots)}, "
          f"pages verified byte-identical: {len(names)}")


if __name__ == "__main__":
    main()
