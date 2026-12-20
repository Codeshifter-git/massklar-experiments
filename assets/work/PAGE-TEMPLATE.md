# maßklar page template - CSS consistency rules

Established 2026-12-20 after the CSS consistency audit (all 79 pages,
computed styles in Chromium). Every new page uses this template and the
existing classes. Do not invent a new design system, do not rewrite
`styles.css`, do not add a reset/framework, no `!important`, no new
global selectors (`body`, `html`, `*`, `h1`, `p`, `section`, `main`).

## Design system (already in styles.css - reuse, never duplicate)

- Colours: `--paper --white --ink --muted --green --green-dark --lime
  --orange --orange-dark --orange-text --line --error`
- Type: system stack `--sans`/`--display`, mono `--mono`. Body
  clamp(17px..18px)/1.7, prose `--prose-size` clamp(17.5..18.5px)/1.75,
  H1 clamp(34..56px), guide H1 clamp(29..40px), H2 clamp(26..36px).
- Spacing tokens: `--space-1..6` (4/8/12/16/24/32), `--section-y`
  clamp(40px,4.5vw,56px), `--gutter` clamp(20px,4vw,32px),
  `--radius-s/m/l` 6/8/12, `--shadow-card/lift`, `--tap` 44px.
- Container: 1280px. Every section, header, topbar and footer uses
  `padding-left/right: max(var(--gutter), calc((100% - 1280px)/2))`.
  Never percentage padding (the old 7.1%/5% rules caused the drift).
- Guide article measure: 800px (`--measure`), same formula with 800px.

## Page types

### Tool page (`<body class="tool-page">`)
Order: topbar, `.site-header`, `main` > `.hero` (title + short intro +
hero figure), `.calculator-section` (`.calculator` > `.calc-main` +
`.calc-aside`), `.quick-examples`, `.table-section` content sections,
`.practice-section`, `.fazit` (`.fazit-panel`), `.immersive-section`,
`.faq-section`, `.quellen` (`.quellen-panel`), `.more-tools`,
`section.author-card` where used, `.site-footer`.
Calculator width `min(1050px,100%)` centered - intentional, matches
`.human-grid`/`.human-callout`.

### Guide page (`<body class="guide-page">`)
Hero, article `.table-section`s, `.practice-section`, `.fazit`,
`.quellen` sit on the 800px measure. `.guide-section` (dark band),
`.faq-section` and `.more-tools` stay full-container bands on purpose:
distinction panels/bands are approved design, not drift. Author card
`section.author-card` width `min(var(--measure), 100% - 2*gutter)`.

### Home / hub / legal
Full 1280 container sections (`.tools-section`, `.categories-section`,
`.why-section`, `.faq-section`, `.table-section`). Hub hero may use
`.hub-hero` (1180px) - existing exception, do not copy elsewhere.

## Component rules

- Buttons: `.header-cta`/`.button-primary` (orange), `.btn-kontakt`,
  `.calculate-button`. Min height `--tap` (44px).
- Cards: `.tool-card`, `.example-card`, `.cat-card`, `.why-item`,
  padding clamp(18px,2vw,22px), gap 18px. Grids use
  `repeat(auto-fit, minmax(min(Npx,100%),1fr))` so 320px never overflows.
- Any new grid: children get `min-width: 0` (`.practice-grid > *`
  lesson: min-content overflow at 320px).
- Forms: `.field` + `.input-with-unit`/`.ratio-input`, labels always,
  error text `.form-error`, invalid state via `aria-invalid`.
- Tables inside `.table-wrap`; cells wrap (`overflow-wrap: break-word`).
- Figures: `.guide-figure`/`.erklaer-figure`/`.immersive-figure`,
  own row, caption below, objects never overlap.

## Page-specific styles

- Scope to a unique page wrapper class (e.g. `.page-<slug> .thing`).
- Reuse tokens above; no new hex colours, no duplicated rules.
- Inline `style=""` only for one-off data (bar widths, chart values),
  never for layout padding/margins. The head `<style>` block is the
  loading skeleton only - do not add page CSS there.
- CSS changes ship as an appended layer at the end of `styles.css`
  plus the same rules minified in `styles.min.css`, then bump
  `styles.min.css?v=N` on every page (generator in `assets/work/`).

## Validation before done

Real Chromium (never jsdom for layout) at 320, 390, 768, 1280, 1920:
no horizontal overflow, header brand aligns with content left edge,
one gutter per page, calculator still calculates, screenshots eyeballed.
Existing pages must not shift except where a fix intends it.
