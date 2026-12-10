# Handoff: Python learning pages

This file is for any AI assistant (or person) continuing this work. Read it fully before changing anything.

> Privacy: this repo is public and served on GitHub Pages. Keep personal details (email, full name, employer, anything about job applications or tests) out of every file here, including this one.

## 1. The learner and how to teach them

- Learning Python, data structures and algorithms for its own sake, at their own pace. There's no test or deadline any more, so don't add exam-specific content (platform formats, dates, submission rules).
- Comfortable with stacks, BFS, heaps, hash maps and binary search. Weaker on Python syntax details and on dynamic programming.
- **Teaching style that works:** plain loops, short answers, one hint at a time. Have them fill in blanks or trace small examples by hand (e.g. `[2, 5, 3, 7]`) before showing full code. Step-by-step traces and visuals help a lot.
- Write solutions as plain functions, not `class Solution` wrappers.
- Uses a Windows desktop (various window sizes) and an iPhone (Safari).

## 2. Where they're up to

- Most recent lesson: **longest increasing subsequence** (the `best[i]` idea and the O(n²) two-loop version). They understand it now. The comparison is `nums[j] < nums[i]`: they first wrote it backwards. Suggested practice: LeetCode 300, 674, 673.
- Drill log progress card:

| Topic | Status |
|---|---|
| Stack, queue/deque + BFS, heap, hash maps/sets, binary search | Done |
| Binary tree, two pointers / sliding window, lists/strings/built-ins, code review practice | Partly done |
| Recursion / backtracking | Not started |

- Next up: **dynamic programming** (stage 6 of the learning path), then trees, recursion/backtracking, heaps and graphs.

## 3. Files

| File | What it is |
|---|---|
| `index.html` | Home page with one link card per page below. |
| `python-prep.html` | **Study page**: a 10-stage learning path, a topic map, 11 lesson sections with quizzes, and a cheat sheet. |
| `python-drill-log.html` | **Drill log**: pattern templates, syntax notes, code-review bug patterns, quick-reference tables, and a progress card. |
| `architecture.html` | **Architecture page**: software architecture beyond LeetCode (client-server, layers/MVC, monolith vs microservices, queues and pub/sub, building blocks, P2P, serverless, a worked example), with diagrams and quizzes. |
| `sync_nav.py` | Writes the shared navbar into every page (see "Site navbar" below). |
| `check_examples.py` | Checks every `>>>` example in a page gives the output shown (works on the study page and the architecture page). |
| `HANDOFF.md` | This file. |

All pages are single self-contained HTML files: inline CSS and JS, no build step, no frameworks. Only Google Fonts load from the web; they fall back to system fonts offline.

### Site navbar (every page)

- A slim sticky bar at the very top of every page: **Home · Study · Drill log · Architecture · APIs · SQL · OOP**. The current page's link has `aria-current="page"` (accent colour and underline).
- **`sync_nav.py` is the only place to edit it.** Its `PAGES` list holds every page (file, label); the CSS, markup and a small script live in the same file. `python sync_nav.py` writes the block between `<!-- site-nav start ... -->` and `<!-- site-nav end -->` into every page, marking that page as current. A page in `PAGES` only gets a link once its file exists, so `apis.html`, `sql.html` and `oop.html` are already listed and appear the first time the script runs after they're created. Never hand-edit inside the markers: the next run overwrites it.
- A page that doesn't have the markers yet gets the block inserted right after its `<body>` tag. It's a `div role="navigation"`, deliberately not a `<nav>`: the study page styles every bare `nav`. Its CSS uses only the shared token names (`--bg`, `--fg`, `--muted`, `--line`, `--accent`), so it picks up each page's own light/dark colours. `index.html` sets `--nav-max: 640px` in its own CSS so the links line up with its narrow column.
- **Phones:** 7 links don't fit at 375px, so the bar scrolls sideways. On load the current page is scrolled into the middle, and the edge with more links fades out as a hint. Tap targets are 44px tall. On desktop all links fit in one row.
- `--navh` (45px + the iPhone safe-area inset) is the bar's height. A page's own sticky parts must add it: sidebars use `top: calc(var(--navh) + 24px)`, phone chip bars use `top: calc(var(--navh) - 1px)` (a 1px overlap so no content peeks through), and `scroll-padding-top` / `scroll-margin-top` include it so jumps land below the bar.
- The bar is full-bleed: it assumes the body has `margin: 0`, side padding of `max(16px, env(safe-area-inset-left/right))` and **no top padding** (put any top gap on the main wrapper instead, as `.wrap`/`.layout` `margin-top` does).

### Adding a new page

1. Build it as one self-contained HTML file in the same style: copy the `:root` colour tokens and dark-mode blocks from the study page; body `margin: 0`, side padding as above, no top padding.
2. Add `("newpage.html", "Label")` to `PAGES` in `sync_nav.py` and run `python sync_nav.py`. Every page's bar gets the new link.
3. Add a link card to `index.html` (copy an existing `<a class="card">`).
4. Add it to the files table and give it a section in this handoff.
5. Check it at 375px and desktop, in light and dark mode (section 4).

### Study page (`python-prep.html`)

- Sections are `<section id="..." data-title="...">`: `countdown` (holds the learning path; the id is kept so saved progress and links still work), `topics` (topic map), `basics`, `strings`, `lists`, `dicts`, `flow`, `stdlib`, `io`, `bigo`, `patterns`, `bugs`, `quiz`, `cheatsheet`.
  - 6 is the standard library (6.8 is itertools/string). 9 is the pattern templates (DP includes climbing stairs, coin change and LIS). 10 is code review with worked examples.
- Code examples are REPL sessions inside `<pre>`: lines start with `&gt;&gt;&gt; ` or `... `, and output is wrapped in `<span class="out">`. Errors use `<span class="err">`. Template code that later examples rely on goes in `<pre class="tpl">`. Escape `<`, `>`, `&` in HTML.
- Each section ends with a "Check yourself" quiz: `<div class="quiz">` containing `<details><summary>Q…</summary><pre>code</pre><div class="ans">answer</div></details>`. Passing 75% ticks the section off automatically.
- **Topic map** (`#topics`): every LeetCode topic tag in three groups (Core, Next step, Advanced or rare), each with a status and one starter problem. It's static HTML: `<li class="t-done|t-part|t-new">` with a matching `<span class="tchip done|part|new">`, sorted not-tried first. **When the learner finishes a topic, update its status here** and the three counts in `.tsum` and the "Still to try in Core" sentence at the top. Like `countdown` and `cheatsheet`, it's excluded from the numbered `STUDY` sections in the script.
- **Learning path:** the `var DAYS = [...]` array in the script, one object per stage: `{ title, items }`. Items are `["sec", n]` (section n's quiz), `["prob", "leetcode-slug"]` or `["task", "unique-id", "text"]`. Every problem slug must also be in the `PROBS` list above it (slug, title, `E`/`M`/`H`). `SPARE` is the extra-practice list. The first unfinished stage is marked "Up next".
- **Progress saving:** localStorage key `pyprep-v2` (`{sections, quiz, probs, plan}`), so never rename section ids, problem slugs or task ids that already exist. `readLocal()` returns built-in default progress when nothing is stored. When opened as a claude.ai artifact it also tries `window.claude.use("db")`; elsewhere that's skipped silently.
- `[hidden] { display: none !important; }` is at the top of the CSS on purpose. Without it the checkpoint pop-up can't be closed. Keep it.
- A `<noscript>` reading-mode note and static section list exist for viewers that don't run JS (like the iPhone Files preview). If you rename or add sections, update that list too.

### Drill log (`python-drill-log.html`)

- Layout: sidebar `<nav class="side">` + `<main>`. Groups are `<h2 class="group">`: Start here, Patterns, Python syntax, Code review, Quick reference. Each topic is `<section class="card" id="slug">`.
- **When adding a card, also add its link to the sidebar list** in the matching group.
- Tables use `class="c2"` (2 columns) or `class="c3"` (3 columns) for sensible column widths. Don't add `white-space: nowrap` to first columns; it squeezed the tables before.
- Progress items: `<div class="prog-item done|part|todo|skip">` with a matching `<span class="chip ...">`.
- Update the "Last updated" date in the header when you change it.

### Architecture page (`architecture.html`)

- Same look and tokens as the study page. Sidebar `<nav class="toc">` (static list, so it works without JS) + `<main>`; at ≤700px it becomes a sticky chip bar under the navbar, like the study page.
- Sections: `start`, `client-server`, `layers`, `monolith`, `events`, `blocks`, `p2p`, `serverless`, `example`, `cheatsheet`. Each topic has: a one-line summary, an inline SVG diagram, why/how, a "Use it when / Avoid when" pair (`<div class="uw">`), real examples (`.ex`), and a quiz. Small Python REPL snippets tie ideas to things the learner knows (cache = dict, queue = deque, pub/sub = dict of lists); they use the same `<pre>` format as the study page and are checked by `check_examples.py` (33 examples).
- **Diagrams:** `<svg class="dg" viewBox="0 0 400 H">`, coloured only through classes (`.box`, `.acc`, `.dash`, `.ln`, `.lna`, text `.s` small / `.t` title) so they follow light/dark. Arrowheads are the shared markers `url(#arr)` and `url(#arra)` defined once at the top of `<body>`. Keep the viewBox 400 wide so text stays readable at 375px, and check labels don't overlap boxes.
- **Quizzes:** `section[data-quiz]` contains `<div class="quiz">` with `<div class="mcq" data-a="N">` (N = 0-based index of the right button), a `.q`, `.opts` buttons and a `.why` explanation shown once answered right. Getting all of a section's questions right marks it done (✓ in the sidebar). Progress is saved under localStorage key `arch-v1` (`{done: {sectionId: true}}`), so don't rename section ids. Non-HTTP code blocks use `<pre class="http">` / `<pre class="plain">` so the checker skips them.

### Layout on different screens (all pages)

- All pages: the site navbar sticks to the top; everything else sticks below it.
- Desktop: sticky sidebar contents list with scroll highlighting.
- ≤980px (drill log) / ≤700px (study and architecture pages): the sidebar becomes a sticky top bar with sideways-scrolling chips; the current chip auto-scrolls into view.
- ≤700px: smaller code text, tables fit the screen, bigger tap targets.
- Light and dark mode via CSS variables on `:root` (`prefers-color-scheme`).
- The page must never scroll sideways at 375px wide.

## 4. How to check changes

1. Examples: `python check_examples.py python-prep.html` and `python check_examples.py architecture.html` → both must end `failed: 0` (638 and 33 examples as of this handoff).
2. JS syntax: extract the `<script>` contents of each page and run `node --check` on them.
3. Look at it: from this folder run `python -m http.server 8765`, open `http://localhost:8765/`, and check desktop and phone widths (375px) in light and dark mode. Add `?v=2` etc. to the URL to dodge browser caching.

## 5. Publishing (git)

- This folder is a git repo. Remote: `https://github.com/Yikbing/python-prep.git`, branch `main`.
- Live site: **https://yikbing.github.io/python-prep/**. GitHub Pages deploys `main` (root folder) automatically about a minute after each push.
- Workflow: edit → run the checks above → `git add -A` → `git commit -m "..."` → `git push`. Ask the learner before pushing if they haven't said to.
- Each device keeps its own ticks and quiz marks (localStorage), so phone and laptop progress don't sync.
- Older claude.ai artifact copies of both pages exist but are out of date. This repo is the source of truth.
