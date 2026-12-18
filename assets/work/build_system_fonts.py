#!/usr/bin/env python3
"""System fonts for massklar (experiments).

Replaces self-hosted webfonts (Bitter / DM Sans / DM Mono) with the visitor's
default system font stack. Font files stay in fonts/ for rollback; nothing
references them, so browsers download zero webfonts.

Idempotent: second run changes nothing.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SANS = ('-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, '
        '"Helvetica Neue", Arial, sans-serif')
MONO = 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace'

HEADER = """/* System fonts: the visitor's default font, no webfont downloads.
   Headings use the same stack, heavier weight, tighter spacing.
   Old webfont files stay in fonts/ unused, for rollback. */
"""

# Appended once: heading weight/spacing tuned for system sans (Bitter serif
# carried 600; system sans needs 700 to hold the same hierarchy).
TUNE_MARKER = "/* System-font tuning */"
TUNE = """
/* System-font tuning */
h1, h2, h3 { font-weight: 700; letter-spacing: -0.02em; }
.hero h1 { letter-spacing: -0.03em; }
body { text-rendering: optimizeLegibility; }
"""


def minify(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()


def fix_css(css: str) -> str:
    # Drop the @font-face block and its comment at the top of styles.css.
    css = re.sub(r"/\* Self-hosted fonts.*?\*/\s*", HEADER + "\n", css,
                 count=1, flags=re.S)
    css = re.sub(r"@font-face\s*\{[^}]*\}\s*", "", css)
    css = css.replace('--mono: "DM Mono", monospace;', f"--mono: {MONO};")
    css = css.replace('--sans: "DM Sans", sans-serif;', f"--sans: {SANS};")
    css = css.replace('--display: "Bitter", serif;', f"--display: {SANS};")
    if TUNE_MARKER not in css:
        css = css.rstrip() + "\n" + TUNE
    return css


def fix_min(css: str) -> str:
    css = re.sub(r"@font-face\{[^}]*\}", "", css)
    css = css.replace('--mono:"DM Mono",monospace', f"--mono:{MONO}")
    css = css.replace('--sans:"DM Sans",sans-serif', f"--sans:{SANS}")
    css = css.replace('--display:Bitter,serif', f"--display:{SANS}")
    css = css.replace('--display:"Bitter",serif', f"--display:{SANS}")
    if "text-rendering:optimizeLegibility" not in css:
        css = css.rstrip() + minify(TUNE)
    return css


def main() -> None:
    for name, fn in (("styles.css", fix_css), ("styles.min.css", fix_min)):
        p = ROOT / name
        old = p.read_text()
        new = fn(old)
        if new != old:
            p.write_text(new)
            print(f"{name}: updated")
        else:
            print(f"{name}: already system fonts")

    preload = re.compile(
        r'[ \t]*<link rel="preload" href="[^"]*fonts/[^"]*" as="font"[^>]*>\n?')
    touched = preloads = bumped = 0
    for html in ROOT.rglob("*.html"):
        s = html.read_text()
        new, n = preload.subn("", s)
        preloads += n
        new = new.replace('"DM Sans", system-ui, sans-serif', SANS)
        if "styles.min.css?v=42" in new:
            new = new.replace("styles.min.css?v=42", "styles.min.css?v=43")
            bumped += 1
        if new != s:
            html.write_text(new)
            touched += 1
    print(f"html: {touched} files, {preloads} font preloads removed, "
          f"cache bump v42 -> v43 in {bumped} files")


if __name__ == "__main__":
    main()
