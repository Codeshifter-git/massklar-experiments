#!/usr/bin/env python3
"""Apply an HTML file exported from admin/index.html to the repo, safely.

Usage:
  python3 admin/apply.py <exported.html> <target/path/in/repo.html> [--new]

Checks before writing: doctype, <title>, exactly one <h1>, <main> present,
no new <script> tags vs the current file. Backs up the old file to
admin/backups/ and prints git diff --stat. Never commits - that stays a
human call (auto-commit to experiments after QA, promote only on request).
"""
import re, shutil, subprocess, sys
from datetime import datetime
from pathlib import Path

root = Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if a != '--new']
is_new = '--new' in sys.argv
if len(args) != 2:
    sys.exit(__doc__)
src, target = Path(args[0]).expanduser(), root / args[1]
if not src.exists():
    sys.exit(f'Exported file not found: {src}')
html = src.read_text(encoding='utf-8')
problems = []
if not html.lstrip().lower().startswith('<!doctype html'):
    problems.append('missing <!DOCTYPE html>')
if not re.search(r'<title>.+?</title>', html, re.S):
    problems.append('missing <title>')
h1 = len(re.findall(r'<h1[\s>]', html))
if h1 != 1:
    problems.append(f'expected exactly one <h1>, found {h1}')
if '<main' not in html:
    problems.append('missing <main>')
if target.exists() and not is_new:
    old = target.read_text(encoding='utf-8', errors='ignore')
    if len(re.findall(r'<script', html)) > len(re.findall(r'<script', old)):
        problems.append('new <script> tags vs current file - refused')
elif target.exists() and is_new:
    problems.append(f'{args[1]} already exists - drop --new to overwrite')
if problems:
    sys.exit('Refused:\n- ' + '\n- '.join(problems))
if target.exists():
    backup = root / 'admin' / 'backups' / (args[1].replace('/', '__') + '.' + datetime.now().strftime('%Y%m%d-%H%M%S'))
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(target, backup)
    print('Backup:', backup.relative_to(root))
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(html, encoding='utf-8')
print('Wrote', args[1], len(html), 'bytes')
subprocess.run(['git', '-C', str(root), 'diff', '--stat', '--', args[1]])
print('Review the diff, QA in Chromium, then commit to experiments.')
