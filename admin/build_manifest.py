#!/usr/bin/env python3
"""Regenerate admin/pages.json from the repo. Run after adding/removing pages."""
import json, re
from pathlib import Path
root = Path(__file__).resolve().parent.parent
pages = []
for f in sorted(root.rglob('*.html')):
    rel = f.relative_to(root).as_posix()
    if rel.startswith('admin/') or '/assets/' in rel:
        continue
    s = f.read_text(encoding='utf-8', errors='ignore')
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    title = re.sub(r'\s+', ' ', m.group(1)).strip() if m else rel
    title = title.replace('&amp;', '&')
    if rel == 'index.html': kind = 'Home'
    elif rel.startswith('ratgeber/') and rel != 'ratgeber/index.html': kind = 'Guide'
    elif re.match(r'massstabsrechner/\d', rel): kind = 'Scale page'
    elif rel in ('impressum.html','datenschutz.html','kontakt.html','ueber-massklar.html','nutzungsbedingungen.html','404.html'): kind = 'Legal / info'
    elif rel.endswith('-rechner/index.html') or 'rechner/index.html' in rel: kind = 'Tool'
    else: kind = 'Page'
    pages.append({'path': rel, 'title': title, 'kind': kind})
out = root / 'admin' / 'pages.json'
out.write_text(json.dumps(pages, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(pages), 'pages ->', out)
