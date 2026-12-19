# maßklar Editor (experiments)

WordPress-style editor for this repo. Static, no build, no login.
It never writes to the repo or the live site by itself.

## Open it

- Online: https://codeshifter-git.github.io/massklar-experiments/admin/
- Local: `python3 -m http.server` in the repo root, then http://localhost:8000/admin/
  (file:// does not work - the editor fetches pages.)

## What you can do

- Search / filter all 79 pages and articles (list from `admin/pages.json`).
- Edit the page title and meta description.
- Click into any block and change the text directly.
- Move blocks: drag the handle, or use the up/down buttons (phone friendly).
- Duplicate or delete blocks, add a new text block, edit raw HTML if needed.
- Tick **Not correct** on the whole page or on any block, and write what is
  not correct. Flagged blocks get a red border and a count in the header.
- Preview tab shows the full page with real styles.
- **+ New article** starts a guide draft (hero, section, Fazit).
- Drafts auto-save in your browser (localStorage), per page. A dot in the
  page list means a draft exists. Discard draft reloads the original.

## Save to the repo (safe path)

1. **Export page HTML** downloads the edited file.
2. Apply it with checks and a backup:
   `python3 admin/apply.py ~/Downloads/<file> <path/in/repo>`
   New article: `python3 admin/apply.py ~/Downloads/<slug>-index.html ratgeber/<slug>/index.html --new`
   apply.py refuses broken exports (no doctype/title/main, not exactly one
   H1, new script tags) and backs up the old file to `admin/backups/`.
3. **Export feedback** downloads a .md with every "not correct" note, or
   **Copy feedback** to paste it in chat for Turtle to fix.
4. QA in Chromium (desktop + phone), then commit to experiments.
   Promotion to main stays a separate call.

## After adding/removing pages

`python3 admin/build_manifest.py` regenerates `admin/pages.json`.

## Limits (honest)

- A static page cannot write to GitHub, so export + apply.py is the save path.
- New articles get a bare template (no site header/footer/nav yet) - Turtle
  wires those in when the article is built for real.
- Editing inside a block keeps its HTML; heavy restructuring is raw-HTML work.
