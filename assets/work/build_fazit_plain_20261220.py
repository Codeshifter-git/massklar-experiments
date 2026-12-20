import pathlib,re
root=pathlib.Path('.')
css="""
/* Fazit plain heading text, no card (2026-12-20) */
.fazit-panel{background:transparent;border:0;border-left:0;border-radius:0;box-shadow:none;padding:0;width:min(800px,100%)}
.fazit-panel h2{font-size:30px;margin:0 0 14px}
.fazit-panel p{margin:0 0 14px}
.fazit-panel p:last-child{margin-bottom:0}
@media(max-width:640px){.fazit-panel{padding:0;border-radius:0}.fazit-panel h2{font-size:26px}}
"""
for name in ['styles.css','styles.min.css']:
 p=root/name; s=p.read_text()
 if 'Fazit plain heading text' not in s: p.write_text(s.rstrip()+css)
for p in root.rglob('*.html'):
 s=p.read_text(errors='ignore'); n=re.sub(r'styles\.min\.css\?v=\d+','styles.min.css?v=78',s)
 if n!=s:p.write_text(n)
