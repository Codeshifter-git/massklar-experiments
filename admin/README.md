# maßklar Editor (experiments)

WordPress-style editor for this repo. Static, no build, no login.
It never writes to the repo or the live site by itself.

## Open it

- Online: https://codeshifter-git.github.io/massklar-experiments/admin/
- Local: `python3 -m http.server` in the repo root, then http://localhost:8000/admin/
  (file:// does not work - the editor fetches pages.)

## What you can do

- Search / filter all 79 pages and articles (list from `admin/pages.json`).
- **🌐 Site map** (top bar) opens the whole site as a tree graph: Home in
  the middle, clusters for Tools, Guides, Scale pages, Legal / info and
  Pages. Click a node to see its related pages as lines (blue = links out,
  green = links in, from links inside the content) plus a related list;
  double-click or **Open in editor** edits it. Search highlights matches
  (Enter centers the first), drag pans, wheel / + / − zooms. On phone it
  opens as a grouped list, Graph toggle still available. Data:
  `admin/graph.json`, regenerate with `assets/work/build_admin_graph.py`
  after adding pages or changing internal links.
- The page opens **exactly as it looks on the site** (real styles, images,
  layout) in the editor canvas. Click any text to edit it in place.
- Hover or tap a section to get its toolbar: drag **⠿ Move** to move the
  section, or use ↑ ↓ (phone friendly). Duplicate ⧉, delete ✕, **+ Section**
  adds a new section after the selected one.
- **⚑ Report** on any section (or **Report page** in the toolbar) opens a
  panel with a **Not correct** checkbox and a "what is not correct" box.
  Flagged sections get a red outline and a count in the toolbar.
  **⚑ Send report to Turtle** (top bar, report panel, page settings)
  opens GitHub with the report filled in as an issue - press
  **Submit new issue** and Turtle checks for it every 15 minutes
  (`admin/check_reports.py`). See `admin/reports/README.md`.
- **Edit / Preview** toggle: preview is the clean page, nothing editable.
  **Desktop / Phone** toggle checks both widths. Header and footer are
  locked. Page title and meta description live under **Page settings**.
- **+ New article** starts a guide draft (hero, section, Fazit).
- **🌐 English** (toolbar, or the button at the top of the Write panel)
  converts the whole open page to English in place, header and footer
  included. Click any text and write in English right on the page.
  Switch back to **Deutsch** or export and English edits convert back
  to Deutsch; untouched text restores its exact original Deutsch.
  Drafts and exports always stay Deutsch. New English sentences are
  dictionary conversion, so check the Deutsch after switching back.
  The mode stays on while you open other pages.
- **↩ Undo** reverts the last section add / delete / duplicate / move /
  insert. A section's toolbar button is labelled **✕ Delete**.
- **✎ Write EN ⇄ DE** opens the writing panel. Write in English and
  convert to Deutsch, or load the selected section / whole page and
  convert existing Deutsch to English. Conversion uses the site
  dictionary (`assets/lang-en.json`, reverse map for English ->
  Deutsch) plus longest-phrase and word fallback. The panel shows
  dictionary coverage and unknown words: existing site sentences
  convert exactly, new English sentences need a grammar check before
  inserting. Blank line = paragraph, `##` = heading, `-` = list point.
  **Copy result**, **Insert as new section** (after the selected
  section, or at the end) and **Add to selected section** put the
  edited result into the page draft. The writing draft auto-saves in
  the browser, separate from page drafts.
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

## Why reports go through a GitHub issue (options checked)

- **GitHub token in the editor page: no.** A static page's code is public;
  anyone could copy the token and write to the repo.
- **Prefilled GitHub issue: chosen.** Free, no backend, no secret in the
  page. Hasnan submits with his own login; Turtle's checker reads open
  `[Admin report]` issues from his machine (gh CLI login already there,
  token never leaves it; the unauthenticated public API rate-limits this
  machine's shared IP, verified 2026-12-19). Cost: one extra click on
  GitHub, and issues are public like the repo.
- **Supabase / Cloudflare Worker / form services: possible later, needs
  Hasnan.** Each needs an account/project he creates and a secret stored
  server-side (Worker secret, Supabase row-level security insert-only).
  That buys one-click sending without the GitHub tab. Not set up - no
  credentials were available and none should be pasted into chat or code.
- **Local endpoint on Turtle's machine: no.** The editor is served over
  https from GitHub Pages; it cannot reach a private local server.

## Limits (honest)

- A static page cannot write to GitHub by itself, so page edits still go
  export + apply.py, and reports go through the prefilled issue above.
- New articles get a bare template (no site header/footer/nav yet) - Turtle
  wires those in when the article is built for real.
- Editing keeps the section HTML; heavy restructuring inside a section is
  still code work. Calculator inputs can be clicked but their values are not
  saved - only text, section order and reports are.

## Publish / SEO / Media (WordPress-style, 2026-12-20)

**Publish / SEO / Media** button in the toolbar opens: status
(draft / scheduled / publish), schedule date/time, category, tags,
menu label + order, focus keyword with live SEO checks (title/meta
length, keyword in title/meta/text, word count, featured image),
media library (55 site images from `admin/media.json`, search, insert
as section, set featured), revisions (save/restore, last 10, browser),
export bundle (JSON: page HTML + settings + feedback), and
**Publish / schedule via Turtle**.

Publish sends the exact edited text + settings as a prefilled
`[Admin publish]` GitHub issue (Hasnan submits with his own login,
one click). The 15-minute checker (`check_reports.py`) picks up both
`[Admin report]` and `[Admin publish]`; Turtle fact-checks, fixes
human flow + semantic/LSI, applies category/tags/menu/featured,
QA, commits to experiments, reports links. Scheduled requests are
held until their date/time. No export/upload needed from Hasnan.
True direct publishing would need a backend/GitHub App with
server-side secrets - a static page must never hold a token.

## Direct publish to experiments + changelog watch (2026-12-20)

Hasnan can publish straight to this repo from **Publish / SEO / Media →
Direct publish to experiments**:

1. He creates a **fine-grained personal access token** himself:
   Repository access = only `massklar-experiments`, Permissions →
   Contents: Read and write, short expiration.
2. He pastes it into the editor. It is kept in **sessionStorage only**
   (that tab, gone when the tab closes) - never in localStorage,
   drafts, exports, feedback, this repo, or chat - and sent only to
   `api.github.com` as an Authorization header.
3. **Verify token** checks login + push access. **Publish directly**
   validates the page (site `.html` path only, never `admin/`, one H1,
   title, main, no new scripts) and lands **one atomic commit** via
   the Git Data API: the page HTML + an `admin/CHANGELOG.md` entry,
   message tagged `[admin-direct]`. No force-push; if experiments
   moved mid-publish it fails cleanly and nothing is overwritten.
4. Turtle checks for changes every 15 minutes
   (`admin/check_changelog.py`, cron `massklar-changelog-watch`):
   new `[admin-direct]` commits get a fact-check of Hasnan's exact
   change, mistakes corrected keeping human flow, semantic/LSI
   keywords cross-checked, QA in Chromium, corrections committed to
   experiments with links reported in chat. Never main without his
   separate call, never the live domain.

Publish via Turtle (prefilled issue) stays as the no-token path and
the only path for scheduled publishes.
