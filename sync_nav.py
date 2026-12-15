# Writes the site navbar into every page, so all pages share exactly the same bar.
# Usage: python sync_nav.py        (run from this folder after adding or renaming a page)
#
# The navbar lives between <!-- site-nav start --> and <!-- site-nav end --> in each page.
# Edit the bar HERE, never inside a page: running this script overwrites that block.
# A page in PAGES gets a link only once its file exists, so a page can be listed before it's built.
# A page without the markers yet gets the block where it has <!-- site-nav goes here -->,
# or else right after its <body> tag.
import os, re, sys

PAGES = [  # (file, label in the bar)
    ("index.html", "Home"),
    ("python-prep.html", "Study"),
    ("python-drill-log.html", "Drill log"),
    ("architecture.html", "Architecture"),
    ("apis.html", "APIs"),
    ("sql.html", "SQL"),
    ("sql-practice.html", "SQL Practice"),
    ("oop.html", "OOP"),
    ("plan.html", "Plan"),
    ("interview.html", "Interview"),
    ("git.html", "Git"),
    ("testing.html", "Testing"),
]

CSS = """
:root { --navh: calc(45px + env(safe-area-inset-top, 0px)); }
.sitenav { position: sticky; top: 0; z-index: 30; background: var(--bg); border-bottom: 1px solid var(--line);
  margin-left: calc(-1 * max(16px, env(safe-area-inset-left, 0px))); margin-right: calc(-1 * max(16px, env(safe-area-inset-right, 0px)));
  padding: env(safe-area-inset-top, 0px) max(16px, env(safe-area-inset-right, 0px)) 0 max(16px, env(safe-area-inset-left, 0px)); }
.sitenav-in { position: relative; max-width: var(--nav-max, 1180px); margin: 0 auto; height: 44px; display: flex; gap: 2px;
  overflow-x: auto; overflow-y: hidden; scrollbar-width: none; -webkit-overflow-scrolling: touch; }
.sitenav-in::-webkit-scrollbar { display: none; }
.sitenav-in.more-right { -webkit-mask-image: linear-gradient(to right, #000 calc(100% - 36px), transparent); mask-image: linear-gradient(to right, #000 calc(100% - 36px), transparent); }
.sitenav-in.more-left { -webkit-mask-image: linear-gradient(to left, #000 calc(100% - 36px), transparent); mask-image: linear-gradient(to left, #000 calc(100% - 36px), transparent); }
.sitenav-in.more-left.more-right { -webkit-mask-image: linear-gradient(to right, transparent, #000 36px, #000 calc(100% - 36px), transparent); mask-image: linear-gradient(to right, transparent, #000 36px, #000 calc(100% - 36px), transparent); }
.sitenav a { flex: none; display: flex; align-items: center; gap: 6px; padding: 0 10px; min-width: 44px; justify-content: center;
  color: var(--muted); text-decoration: none; font: inherit; font-size: 14.5px; font-weight: 500; line-height: 1; white-space: nowrap;
  border-bottom: 2px solid transparent; border-top: 2px solid transparent; }
.sitenav a:first-child { padding-left: 0; justify-content: flex-start; }
.sitenav a:last-child { padding-right: 0; }
.sitenav a:hover { color: var(--fg); }
.sitenav a[aria-current="page"] { color: var(--accent); border-bottom-color: var(--accent); font-weight: 600; }
.sitenav a:focus-visible { outline: 2px solid var(--accent); outline-offset: -6px; border-radius: 8px; }
.sitenav svg { width: 17px; height: 17px; flex: none; }
@media (max-width: 480px) { .sitenav a { padding: 0 8px; font-size: 14px; } }
"""

JS = """
// Site navbar: on narrow screens the bar scrolls sideways. Keep the current page in view and fade the edge that has more links.
(function () {
  var bar = document.querySelector(".sitenav-in");
  if (!bar) return;
  function edges() {
    bar.classList.toggle("more-left", bar.scrollLeft > 4);
    bar.classList.toggle("more-right", bar.scrollLeft + bar.clientWidth < bar.scrollWidth - 4);
  }
  var cur = bar.querySelector('[aria-current="page"]');
  function centre() {
    if (cur && bar.scrollWidth > bar.clientWidth) bar.scrollLeft = cur.offsetLeft - (bar.clientWidth - cur.offsetWidth) / 2;
    edges();
  }
  centre();
  // Web fonts can arrive after this runs and change the link widths, so centre again once they're in.
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(centre);
  window.addEventListener("load", centre);
  bar.addEventListener("scroll", edges, { passive: true });
  window.addEventListener("resize", edges);
})();
"""

HOME_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/></svg>')

START, END = "<!-- site-nav start", "<!-- site-nav end -->"
PLACEHOLDER = "<!-- site-nav goes here -->"  # a new page may mark the spot with this instead
BLOCK_RE = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)


def block(current, live):
    links = []
    for f, label in live:
        cur = ' aria-current="page"' if f == current else ""
        inner = HOME_SVG + label if f == "index.html" else label
        links.append(f'  <a href="{f}"{cur}>{inner}</a>')
    return "\n".join([
        START + ": made by sync_nav.py; edit it there, not here -->",
        "<style>" + CSS + "</style>",
        '<div class="sitenav" role="navigation" aria-label="Site pages"><div class="sitenav-in">',
        *links,
        "</div></div>",
        "<script>" + JS + "</script>",
        END,
    ])


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    live = [(f, label) for f, label in PAGES if os.path.exists(os.path.join(here, f))]
    for f, _ in live:
        path = os.path.join(here, f)
        with open(path, encoding="utf-8", newline="") as fh:
            src = fh.read()
        nl = "\r\n" if "\r\n" in src else "\n"
        text = src.replace("\r\n", "\n")
        new = block(f, live)
        if BLOCK_RE.search(text):
            out = BLOCK_RE.sub(lambda m: new, text, count=1)
        elif PLACEHOLDER in text:
            out = text.replace(PLACEHOLDER, new, 1)
        else:
            m = re.search(r"<body[^>]*>\n?", text)
            if not m:
                print(f"{f}: no markers and no <body> tag; paste the block in by hand, then rerun")
                continue
            out = text[:m.end()] + new + "\n" + text[m.end():]
        if out != text:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(out.replace("\n", nl))
            print(f"{f}: updated")
        else:
            print(f"{f}: already up to date")
    print("pages in the bar:", ", ".join(label for _, label in live))


if __name__ == "__main__":
    sys.exit(main())
