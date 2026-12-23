# Scale page generator

Pipeline (experiments only, generator files never go to main):

1. `python3 massstabsrechner/work/build_scale_pages.py`
2. `python3 assets/work/build_scale_differentiate.py`

Step 2 is idempotent. On current pages it changes nothing: Praxis-Check,
per-scale Fazit and the category Quellen split are already present.

## Why the template is a scale page, not the hub

Audit 2026-12-23: deriving scale pages from the hub template deleted
approved content on all 35 pages, because the hub no longer has the
length table (`laengen`), compare tool (`vergleichen`), guide steps
04/05, 2 of the 10 FAQs, the immersive section, per-scale hero and
overview, per-scale Fazit or the Quellen split, and it added hub-only
sections plus 280 wrong-depth links.

So the scale page is the template source:

- `scale_template.html` - lines shared by all 35 pages, once.
  Common edit (header, footer, calculator shell, pills, lang toggle)
  goes here.
- `scale_slots.json` - per-scale lines in 45 named slots (head-meta,
  faq-schema-1..10, howto-step-1..5, hero, wofuer,
  carousel-laengen-intro, laengen-table-1/2, anleitung, vergleich,
  vergleichen, compare-result-tail-sections with Praxis-Check, Fazit,
  immersive, visible FAQs and Quellen, overview slots).
  Per-scale edit goes here. Title/meta/H1 overrides, hero image,
  Fazit and Quellen category live in these slots.
- `build_scale_pages.py` renders template + slots and builds each
  `app.js` from the hub `app.js` with per-scale presets. Calculator
  precision (20 cm / 3 = 6,67 cm) comes from the hub JS unchanged.
  Guards assert laengen, vergleichen, praxis-check, fazit, immersive,
  Quellen, overview, 10 FAQ schema questions, 5 HowTo steps, canonical
  and dateModified on every page.
- `extract_scale_template.py` re-bootstraps template + slots from the
  built pages. Run it only after intentional edits to built pages,
  then re-run the pipeline and prove the diff is empty.

## Adding a scale

Add the ratio to `SCALES` and `DATA` in `build_scale_pages.py`, copy the
nearest scale entry in `scale_slots.json`, edit every slot to the new
scale, run the pipeline, then QA links, schema and Chromium.

## Proof 2026-12-23

Regen plus differentiate: byte-identical to the pages before the fold-in
(35 index.html + 35 app.js, md5 check), second run identical.
Before the fold-in, hub regen plus differentiate differed on 35/35
pages with 10,076 diff lines.
