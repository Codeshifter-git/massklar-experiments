# maßklar Editor (experiments)

WordPress-style editor for this repo. Static, no build, no login.
It never writes to the repo or the live site by itself.

## Open it

- Online: https://codeshifter-git.github.io/massklar-experiments/admin/
- Local: `python3 -m http.server` in the repo root, then http://localhost:8000/admin/
  (file:// does not work - the editor fetches pages.)

## What you can do

- Search / filter all 79 pages and articles (list from `admin/pages.json`).
- The page opens **exactly as it looks on the site** (real styles, images,
  layout) in the editor canvas. Click any text to edit it in place.
- Hover or tap a section to get its toolbar: drag **⠿ Move** to move the
  section, or use ↑ ↓ (phone friendly). Duplicate ⧉, delete ✕, **+ Section**
  adds a new section after the selected one.
- **⚑ Report** on any section (or **Report page** in the toolbar) opens a
  panel with a **Not correct** checkbox and a "what is not correct" box.
  Flagged sections get a red outline and a count in the toolbar.
- **Edit / Preview** toggle: preview is the clean page, nothing editable.
  **Desktop / Phone** toggle checks both widths. Header and footer are
  locked. Page title and meta description live under **Page settings**.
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
- Editing keeps the section HTML; heavy restructuring inside a section is
  still code work. Calculator inputs can be clicked but their values are not
  saved - only text, section order and reports are.
