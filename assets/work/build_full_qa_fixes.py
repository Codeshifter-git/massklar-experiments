#!/usr/bin/env python3
"""Full CSS QA fixes 2026-12-18: tables wrap instead of sideways scroll,
back-to-top never overlaps overview pill, min 11px labels, fluid inputs."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
BLOCK = """
/* Full CSS QA fixes 2026-12-18 */
.scale-table th, .scale-table td, .length-table th, .length-table td {
  white-space: normal; overflow-wrap: break-word; hyphens: auto; }
.table-wrap { max-width: 100%; }
img, input, select, textarea { max-width: 100%; }
.calculator, .calc-main, .calc-aside { min-width: 0; }
.back-to-top { margin-bottom: 72px; }
.back-to-top.is-visible { transform: translateY(0); }
.hub-mini-label, .formula-card span, .formula-card .formula-eyebrow,
.map-card-top, .aside-number, .art-label, .percent-card-top, .bmi-card-top,
.tage-card-top, .stunden-card-top, .indexmiete-card-top,
.quadratmeter-card-top, .schlafzyklus-card-top, .bg-card-top,
.gs-card-top, .kredit-card-top { font-size: 11px; }
@media (max-width: 680px) {
  .back-to-top { margin-bottom: 68px; }
  .back-to-top.is-visible { transform: translateY(0); }
  .scale-table, .length-table { font-size: 13px; }
  .scale-table th, .scale-table td,
  .length-table th, .length-table td { padding: 10px 8px; }
}
"""
for name in ("styles.css", "styles.min.css"):
    p = ROOT / name
    css = p.read_text()
    if "Full CSS QA fixes 2026-12-18" not in css:
        p.write_text(css.rstrip() + "\n" + BLOCK)
        print("appended", name)
n = 0
for html in ROOT.rglob("*.html"):
    if "assets" in html.parts:
        continue
    t = html.read_text()
    t2 = re.sub(r"styles\.min\.css\?v=\d+", "styles.min.css?v=58", t)
    if t2 != t:
        html.write_text(t2); n += 1
print("cache bumped", n)
