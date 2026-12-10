# Handoff: Python learning pages

This file is for any AI assistant (or person) continuing this work. Read it fully before changing anything.

> Privacy: this repo is public and served on GitHub Pages. Keep personal details (email, full name, employer, anything about job applications or tests) out of every file here, including this one.

> **No built-in progress.** The site is for anyone revising. Never bake progress into the HTML: no hard-coded "done / in progress / skipped" chips, no "solved" or "your solution" notes, no "last updated" lines, and no default progress in scripts. Every visitor starts blank, and their progress lives only in their own browser's localStorage (see "Saved progress" below). Labels that describe content (Pattern, Syntax, Reference, For code review, Worked example) are fine.

## 1. The learner and how to teach them

- Learning Python, data structures and algorithms for its own sake, at their own pace. There's no test or deadline any more, so don't add exam-specific content (platform formats, dates, submission rules).
- Comfortable with stacks, BFS, heaps, hash maps and binary search. Weaker on Python syntax details and on dynamic programming.
- **Teaching style that works:** plain loops, short answers, one hint at a time. Have them fill in blanks or trace small examples by hand (e.g. `[2, 5, 3, 7]`) before showing full code. Step-by-step traces and visuals help a lot.
- Write solutions as plain functions, not `class Solution` wrappers.
- Uses a Windows desktop (various window sizes) and an iPhone (Safari).

## 2. Where they're up to

- Most recent lesson: **longest increasing subsequence** (the `best[i]` idea and the O(n²) two-loop version). They understand it now. The comparison is `nums[j] < nums[i]`: they first wrote it backwards. Suggested practice: LeetCode 300, 674, 673.
- Their own ticks live in their browser like every visitor's, not in the files.
- Next up: **dynamic programming** (stage 6 of the learning path), then trees, recursion/backtracking, heaps and graphs.
- Other subjects: **APIs, SQL and OOP** are recap pages for things the learner has done before (refreshers, not new material). **Software architecture** is new to them: client-server was the only pattern they knew, and they'd forgotten why and when to use it.

## 3. Files

| File | What it is |
|---|---|
| `index.html` | Home page with one link card per page below. |
| `python-prep.html` | **Study page**: a 10-stage learning path, a topic map, 11 lesson sections with quizzes, and a cheat sheet. |
| `python-drill-log.html` | **Drill log**: pattern templates, syntax notes, code-review bug patterns, quick-reference tables, and a per-visitor progress tracker. |
| `architecture.html` | **Architecture page**: software architecture beyond LeetCode (client-server, layers/MVC, monolith vs microservices, queues and pub/sub, building blocks, P2P, serverless, a worked example), with diagrams and quizzes. |
| `apis.html` | **Web APIs recap**: requests and responses, methods, status codes, JSON, REST, auth, errors, and calling and building APIs, in Python and JavaScript. |
| `sql.html` | **SQL recap**: tables and keys, SELECT, NULL, changing data, GROUP BY, joins, subqueries, SQLite from Python and practice queries, plus short extras (window functions, normalisation, indexes, transactions, SQL vs NoSQL). |
| `plan.html` | **Study plan**: an interactive 4-week plan (2 LeetCode problems plus one subject page a day), then a "staying ready" routine. Ticks, streak, shift, redo list, mock log, and Copy/Paste progress for moving every page's progress between devices. |
| `oop.html` | **OOP recap**: objects, classes, how classes connect, inheritance, interfaces, polymorphism, Python specifics, composition and SOLID, with Python and Java side by side. |
| `interview.html` | **Interview skills**: clarifying and restating, talking while you solve, testing out loud, a worked mock interview, STAR behavioural answers (with per-visitor saved notes), online assessments, and questions to ask. |
| `git.html` | **Git and GitHub recap**: what Git is, everyday commands, branches and HEAD, merging and conflicts, rebase vs merge, remotes, the GitHub pull-request workflow, undoing things safely, and good habits. |
| `testing.html` | **Testing and debugging**: why test, first pytest tests, choosing test cases, `pytest.raises` / parametrize / fixtures, mocks and fakes, TDD, debugging habits (tracebacks, shrinking, pdb), and common Python bugs with the test that catches each. |
| `sync_nav.py` | Writes the shared navbar into every page (see "Site navbar" below). |
| `check_examples.py` | Checks every `>>>` example in a page gives the output shown. Use it on the study, architecture and OOP pages. It needs a `<section id="cheatsheet">` and only checks examples above it. |
| `HANDOFF.md` | This file. |

All pages are single self-contained HTML files: inline CSS and JS, no build step, no frameworks. Only Google Fonts load from the web; they fall back to system fonts offline.

### Site navbar (every page)

- A slim sticky bar at the very top of every page: **Home · Study · Drill log · Architecture · APIs · SQL · OOP · Plan · Interview · Git · Testing**. The current page's link has `aria-current="page"` (accent colour and underline).
- **`sync_nav.py` is the only place to edit it.** Its `PAGES` list holds every page (file, label); the CSS, markup and a small script live in the same file. `python sync_nav.py` writes the block between `<!-- site-nav start ... -->` and `<!-- site-nav end -->` into every page, marking that page as current. A page in `PAGES` only gets a link once its file exists, so `apis.html`, `sql.html` and `oop.html` are already listed and appear the first time the script runs after they're created. Never hand-edit inside the markers: the next run overwrites it.
- A page that doesn't have the markers yet gets the block where it has `<!-- site-nav goes here -->`, or else right after its `<body>` tag. It's a `div role="navigation"`, deliberately not a `<nav>`: the study page styles every bare `nav`. Its CSS uses only the shared token names (`--bg`, `--fg`, `--muted`, `--line`, `--accent`), so it picks up each page's own light/dark colours. `index.html` sets `--nav-max: 640px` in its own CSS so the links line up with its narrow column.
- **Phones:** the links don't all fit at 375px, so the bar scrolls sideways. On load the current page is scrolled into the middle, and the edge with more links fades out as a hint. Tap targets are 44px tall. On desktop all links fit in one row.
- `--navh` (45px + the iPhone safe-area inset) is the bar's height. A page's own sticky parts must add it: sidebars use `top: calc(var(--navh) + 24px)`, phone chip bars use `top: calc(var(--navh) - 1px)` (a 1px overlap so no content peeks through), and `scroll-padding-top` / `scroll-margin-top` include it so jumps land below the bar.
- The bar is full-bleed: it assumes the body has `margin: 0`, side padding of `max(16px, env(safe-area-inset-left/right))` and **no top padding** (put any top gap on the main wrapper instead, as `.wrap`/`.layout` `margin-top` does).

### Adding a new page

1. Build it as one self-contained HTML file in the same style: copy the `:root` colour tokens and dark-mode blocks from the study page; body `margin: 0`, side padding as above, no top padding.
2. Add `("newpage.html", "Label")` to `PAGES` in `sync_nav.py` and run `python sync_nav.py`. Every page's bar gets the new link.
3. Add a link card to `index.html` (copy an existing `<a class="card">`).
4. Add it to the files table and give it a section in this handoff.
5. Check it at 375px and desktop, in light and dark mode (section 4).
6. If it saves anything, use a new localStorage key, wrap every access in `try/catch`, start blank, and add the key to `SITE_KEYS` in `plan.html` and to the "Saved progress" table.

### Study page (`python-prep.html`)

- Sections are `<section id="..." data-title="...">`: `countdown` (holds the learning path; the id is kept so saved progress and links still work), `topics` (topic map), `basics`, `strings`, `lists`, `dicts`, `flow`, `stdlib`, `io`, `bigo`, `patterns`, `bugs`, `quiz`, `cheatsheet`.
  - 6 is the standard library (6.8 is itertools/string). 9 is the pattern templates (DP includes climbing stairs, coin change and LIS). 10 is code review with worked examples.
- Code examples are REPL sessions inside `<pre>`: lines start with `&gt;&gt;&gt; ` or `... `, and output is wrapped in `<span class="out">`. Errors use `<span class="err">`. Template code that later examples rely on goes in `<pre class="tpl">`. Escape `<`, `>`, `&` in HTML.
- Each section ends with a "Check yourself" quiz: `<div class="quiz">` containing `<details><summary>Q…</summary><pre>code</pre><div class="ans">answer</div></details>`. Passing 75% ticks the section off automatically.
- **Topic map** (`#topics`): every LeetCode topic tag in three groups (Core, Next step, Advanced or rare), each with a description and one starter problem. In the HTML every topic is `<li class="t-new" data-topic="slug">` with a `<button class="tchip new">Not tried</button>`. **Never hard-code a status.** Each visitor taps the button to cycle Not tried → Seen, needs practice → Done; a small script at the end of the file saves it under `pyprep-topics-v1` (`{slug: "part"|"done"}`) and works out the three counts in `.tsum` and the "Still to try in Core" sentence (`#tcore`, from the first `.tmap`, which must stay the Core group). To add a topic, copy an `<li>` and give it a new unique `data-topic`; don't rename existing ones (saved statuses use them). Like `countdown` and `cheatsheet`, it's excluded from the numbered `STUDY` sections in the script.
- **Learning path:** the `var DAYS = [...]` array in the script, one object per stage: `{ title, items }`. Items are `["sec", n]` (section n's quiz), `["prob", "leetcode-slug"]` or `["task", "unique-id", "text"]`. Every problem slug must also be in the `PROBS` list above it (slug, title, `E`/`M`/`H`). `SPARE` is the extra-practice list. The first unfinished stage is marked "Up next".
- **Progress saving:** localStorage key `pyprep-v2` (`{sections, quiz, probs, plan}`), so never rename section ids, problem slugs or task ids that already exist. `readLocal()` returns blank progress when nothing is stored (it used to return built-in default progress: never add that back). When opened as a claude.ai artifact it also tries `window.claude.use("db")`; elsewhere that's skipped silently.
- `[hidden] { display: none !important; }` is at the top of the CSS on purpose. Without it the checkpoint pop-up can't be closed. Keep it.
- A `<noscript>` reading-mode note and static section list exist for viewers that don't run JS (like the iPhone Files preview). If you rename or add sections, update that list too.

### Drill log (`python-drill-log.html`)

- Layout: sidebar `<nav class="side">` + `<main>`. Groups are `<h2 class="group">`: Start here, Patterns, Python syntax, Code review, Quick reference. Each topic is `<section class="card" id="slug">`.
- **When adding a card, also add its link to the sidebar list** in the matching group.
- Tables use `class="c2"` (2 columns) or `class="c3"` (3 columns) for sensible column widths. Don't add `white-space: nowrap` to first columns; it squeezed the tables before.
- **Progress card** (`#progress`): a per-visitor tracker. Each topic is `<div class="prog-item todo" data-topic="key">` with a status chip and three buttons (Not started / In progress / Done). The HTML always says Not started; a script at the end saves choices under `drill-progress-v1` (`{key: "part"|"done"}`). To add a topic, copy an item with a new unique `data-topic`. No personal notes.
- The `.pill` labels on cards are content categories (Pattern, Syntax, Reference, For code review, Worked example), shown in a neutral colour. Don't use them for progress.
- There's no "Last updated" line any more; don't add one.

### Architecture page (`architecture.html`)

- Same look and tokens as the study page, except the light-mode code-comment colour `--comment` is `#566a6d` (not `#6f8285`) for better contrast (5.1:1 on the code background). The dark value is unchanged. All the newer pages (architecture, APIs, SQL, OOP, interview, Git, testing) use `#566a6d`; only the study page and drill log keep the old `#6f8285`.
- Sidebar `<nav class="toc">` (static list, so it works without JS) + `<main>`; at ≤700px it becomes a sticky chip bar under the navbar, like the study page.
- Sections: `start`, `client-server`, `layers`, `monolith`, `events`, `blocks`, `p2p`, `serverless`, `example`, `cheatsheet`. Each topic has: a one-line summary, an inline SVG diagram, why/how, a "Use it when / Avoid when" pair (`<div class="uw">`), real examples (`.ex`), and a quiz. Small Python REPL snippets tie ideas to things the learner knows (cache = dict, queue = deque, pub/sub = dict of lists); they use the same `<pre>` format as the study page and are checked by `check_examples.py` (33 examples).
- **Diagrams:** `<svg class="dg" viewBox="0 0 400 H">`, coloured only through classes (`.box`, `.acc`, `.dash`, `.ln`, `.lna`, text `.s` small / `.t` title) so they follow light/dark. Arrowheads are the shared markers `url(#arr)` and `url(#arra)` defined once at the top of `<body>`. Keep the viewBox 400 wide so text stays readable at 375px, and check labels don't overlap boxes.
- **Quizzes:** `section[data-quiz]` contains `<div class="quiz">` with `<div class="mcq" data-a="N">` (N = 0-based index of the right button), a `.q`, `.opts` buttons and a `.why` explanation shown once answered right. Getting all of a section's questions right marks it done (✓ in the sidebar). Progress is saved under localStorage key `arch-v1` (`{done: {sectionId: true}}`), so don't rename section ids. Non-HTTP code blocks use `<pre class="http">` / `<pre class="plain">` so the checker skips them.

### Recap pages: APIs, SQL, OOP (`apis.html`, `sql.html`, `oop.html`)

All three share the architecture page's look and layout: the same colour tokens, a sidebar `<nav class="toc">` that turns into a sticky chip bar at ≤700px, a `#cheatsheet` section at the end, and no saved progress (no localStorage). Their quizzes are click-to-reveal `<details><summary>question</summary><div class="ans">answer</div></details>`, like the study page's, but with no scoring.

- **APIs** (`apis.html`). Sections: `basics`, `methods`, `status`, `json`, `rest`, `auth`, `errors`, `calling`, `building`, `cheatsheet`. Python and JavaScript versions sit next to each other, each headed by a `<div class="lang">`. The code is shown as plain `<pre>` blocks, not `>>>` sessions, and **the request/response examples were not run** (they would need a real server). So `check_examples.py` has nothing to check here: read new examples carefully by hand.
- **SQL** (`sql.html`). Sections 1–9: `tables`, `select`, `null`, `changes`, `groups`, `joins`, `subqueries`, `python`, `practice` (after an unnumbered `start`). Then an "Extras" group: `windows`, `normalise`, `indexes`, `transactions`, `nosql`. Every example uses the same small school database, shown in `#start`. Queries are `<pre class="sql">` with `<span class="kw">` keywords, and each result is a `<div class="res">` table under its query. **The results came from real SQLite runs**: if you change a query or the sample data, run it again in SQLite (the Python setup in `#python` builds the database) and paste in the real output.
- **OOP** (`oop.html`). Sections: `what`, `objects`, `classes`, `links`, `inheritance`, `interfaces`, `polymorphism`, `python`, `composition`, `solid`, `cheatsheet`. Python comes first, with Java beside it (two columns that stack on phones). The Python examples are checked REPL sessions (`<pre>` with `>>>`, setup code in `<pre class="tpl">`): `check_examples.py oop.html` runs **66 examples**. Java blocks are `<pre class="java">` and aren't run.

### Interview page (`interview.html`)

- Same tokens, layout and sidebar `<nav class="toc">` as the recap pages (chip bar at ≤700px). Sections: `before`, `talking`, `testing`, `mock`, `behavioural`, `oa`, `ask`, `cheatsheet`. Interviewer phrasing is shown in `.say` boxes (`.say.no` for "avoid"), traps in `.trap`, and the mock interview is a `.tr` transcript with `.note` asides. Quizzes are click-to-reveal `<details>` with no scoring.
- The binary-search and Top K code are checked REPL sessions: `check_examples.py interview.html` runs **10 examples**.
- **STAR notes** (`#star`, in section 5): three stories with title, "questions it answers", S, T, A and R fields, plus a word count and a spoken-time estimate (140 words a minute, warning over 2.5 minutes). Saved per visitor under `interview-v1` (`{stories: [{title, fits, s, t, a, r} x3]}`), starting blank, every access in `try/catch`, with a visible note if storage is blocked.
- Online-assessment advice names no platform and hedges scoring rules on purpose (no exam-specific content).

### Git page (`git.html`)

- Same tokens, layout and sidebar as the recap pages. Sections: `what`, `everyday`, `branches`, `merging`, `rebase`, `remotes`, `github`, `undo`, `habits`, `cheatsheet`. Saves nothing. Quizzes are click-to-reveal `<details>`.
- 8 inline SVG diagrams use the shared diagram classes and the `url(#arr)` / `url(#arra)` markers.
- **Command output is real**, from Git 2.43 in a scratch repo with a made-up identity (Sam Student, sam@example.com), with a local bare repo standing in for GitHub. Paths are shortened and long outputs trimmed, each trim marked in grey (`p.cm`). The pull-request steps on github.com are prose and weren't run. If you change a command, run it again and paste the real output.
- Terminal blocks are bare `<pre>` with no `>>>`, so `check_examples.py git.html` reports 0 examples. The merge-conflict block is `<pre class="plain">` because its `>>>>>>>` marker would otherwise look like a prompt to the checker: keep it that way.
- `:root` sets `--navh: 0px` as a fallback; the navbar CSS later in the page overrides it.

### Testing page (`testing.html`)

- Same tokens, layout and sidebar as the recap pages. Sections: `why`, `first`, `cases`, `tools`, `mocks`, `tdd`, `debugging`, `bugs`, `cheatsheet`. Saves nothing.
- Code files are `<pre class="plain">` under a `<div class="file">` name; terminal output is `<pre class="term">`; neither is run by the checker. The small REPL snippets are checked: `check_examples.py testing.html` runs **33 examples**.
- **The pytest output on the page is real.** It came from running the files with pytest. If you change a test or the code under test, run it again in a scratch folder and paste the real output (the header lines are trimmed in places, and marked as trimmed).
- The testing pyramid is an inline SVG using the architecture page's diagram classes and `url(#arr)` marker.

### Plan page (`plan.html`)

- Same tokens, fonts and light/dark blocks as the architecture page; one centred column (no sidebar). Sections: `today` (Today card), `stats` (overall progress, streak, behind/ahead), `weeks`, `redo`, `mocks`, `after`, `sync` (Copy/Paste progress; the home page and drill log link to `plan.html#sync`), `settings`.
- **The plan is data at the top of the script.** To edit it:
  - `PROBS`: LeetCode number → `[slug, title, "E"|"M"|"H"]`. Every number used in `WEEKS` must be here; check slugs on leetcode.com.
  - `SECS`: for each subject page, section `id` → label. The ids must exist in that page (`<section id="...">`).
  - `WEEKS`: 4 weeks, each `{ title, page, subject, lc, days }`. `days` is 5 entries (Mon–Fri), each `[[problem, problem], [sectionId, ...]]`. A problem is a number, or `"sql50"` for "any problem from LeetCode's SQL 50".
  - A Saturday review day is added after each week automatically (mock, redo list, that page's quizzes, its cheat sheet). Sunday is rest.
  - Item ids are `w<week>d<day>:p<num>`, `w<week>d<day>:s:<sectionId>`, `w<week>d<day>:sql50-<n>` and `w<week>sat:mock|redo|quiz|sheet`. Saved ticks use these ids, so changing a day's content means visitors lose ticks for the changed items only.
- **Calendar:** `anchors` (`[{i: planIndex, d: "YYYY-MM-DD"}]`). The first is the start date; each plan day after an anchor takes the next calendar day, skipping Sundays. "Behind" = unfinished plan days dated before today. **Shift plan** adds an anchor that puts the first unfinished day on today (Monday if today is Sunday). Setting a new start date resets the anchors.
- **Streak:** consecutive days with at least one tick (plan ticks, redone problems, logged mocks, daily-tracker ticks). Sundays never break it, and it stays alive until the end of a day with no tick.
- **After week 4** (today later than the last plan day): the Today card becomes a daily checklist (2 problems from Top Interview 150; on Tuesday and Friday a cheat-sheet review rotating OOP → SQL → APIs → Architecture; a mock on Saturday), saved in `daily`.
- **Testing:** add `?today=YYYY-MM-DD` to the URL to pretend it's another day (ticks are then dated that day). Useful for checking the streak, Shift and Saturday mode.
- **Copy / Paste progress:** bundles every key in `SITE_KEYS` (see below) as JSON, deflate-compressed when the browser has `CompressionStream` (`PP2.` + base64url) or plain (`PP1.` + base64url). Paste shows a confirm that lists what will be overwritten, writes only the keys in the code, and leaves the rest. **If you add a new localStorage key anywhere on the site, add it to `SITE_KEYS` in `plan.html` and to the table below.**

### Saved progress (localStorage keys)

Every visitor starts blank. All storage access is wrapped in `try/catch`, and every page still works (without saving) if storage is blocked; the drill log and plan show a note when it is.

| Key | Page | Shape |
|---|---|---|
| `pyprep-v2` | Study page | `{sections, quiz, probs, plan}` (lesson ticks, quiz marks, learning-path problems and tasks) |
| `pyprep-done` | Study page | Old format, only read once to migrate. Never written now. |
| `pyprep-topics-v1` | Study page, topic map | `{topicSlug: "part"|"done"}` |
| `drill-progress-v1` | Drill log, progress card | `{topicKey: "part"|"done"}` |
| `arch-v1` | Architecture | `{done: {sectionId: true}}` |
| `interview-v1` | Interview, STAR notes | `{stories: [{title, fits, s, t, a, r}, x3]}` |
| `plan-v1` | Plan | `{anchors, ticks: {itemId: dateTicked}, redo: [{num, from, added, done}], mocks: [{d, solved, note}], daily: {date: {lc1, lc2, rev, mock}}}` |

The APIs, SQL, OOP, Git and testing pages save nothing.

### Layout on different screens (all pages)

- All pages: the site navbar sticks to the top; everything else sticks below it.
- Desktop: sticky sidebar contents list with scroll highlighting.
- ≤980px (drill log) / ≤700px (all the other pages): the sidebar becomes a sticky top bar with sideways-scrolling chips; the current chip auto-scrolls into view.
- ≤700px: smaller code text, tables fit the screen, bigger tap targets.
- Light and dark mode via CSS variables on `:root` (`prefers-color-scheme`).
- The page must never scroll sideways at 375px wide.

## 4. How to check changes

1. Examples: run `python check_examples.py <page>` on `python-prep.html`, `architecture.html`, `oop.html`, `interview.html`, `testing.html` and `git.html`. Each must end `failed: 0` (658, 33, 66, 10, 33 and 0 examples as of this handoff; `git.html` has none but must not crash). `apis.html` has no runnable examples. For `sql.html`, re-run any changed query in SQLite and compare with the result table on the page.
2. JS syntax: extract the `<script>` contents of each page and run `node --check` on them.
3. Navbar: `python sync_nav.py` should say every page is "already up to date". If it rewrites one, a page was hand-edited inside the markers.
4. Fresh-visitor check: in a private window (or after `localStorage.clear()`), every page must show no progress at all: no ticks, every topic Not tried / Not started, the plan asking for a start date.
5. Look at it: from this folder run `python -m http.server 8765`, open `http://localhost:8765/`, and check desktop and phone widths (375px) in light and dark mode. Add `?v=2` etc. to the URL to dodge browser caching.

## 5. Publishing (git)

- This folder is a git repo. Remote: `https://github.com/Yikbing/python-prep.git`, branch `main`.
- Live site: **https://yikbing.github.io/python-prep/**. GitHub Pages deploys `main` (root folder) automatically about a minute after each push.
- Workflow: edit → run the checks above → `git add <the files you changed>` → `git commit -m "..."` → `git push`. Ask the learner before pushing if they haven't said to.
- Each device keeps its own ticks and quiz marks (localStorage), so phone and laptop progress don't sync by themselves. Copy progress / Paste progress on the Plan page moves them by hand.
- Older claude.ai artifact copies of both pages exist but are out of date. This repo is the source of truth.

### Branches and the cloud pages (in progress)

- Only `main` is published. Work that isn't approved yet lives on other branches and is merged into `main` only after the learner says so.
- Four cloud sessions built these on their own branches. All are merged into `integrate-cloud-pages` (status below):

| Branch | Adds |
|---|---|
| `cloud/pattern-templates` | Backtracking, Greedy, Union Find, Dijkstra and Trie templates in section 9 of `python-prep.html`, plus cheat-sheet rows and quiz questions |
| `cloud/interview-page` | `interview.html`: problem-solving communication, mock transcript, STAR behavioural answers, online assessment tips |
| `cloud/git-page` | `git.html`: Git and GitHub recap |
| `cloud/testing-page` | `testing.html`: pytest and debugging |

- `integrate-cloud-pages` is the branch that pulls them together. `sync_nav.py` already lists `interview.html`, `git.html` and `testing.html`; links appear only once each file exists.
- **To integrate**, on `integrate-cloud-pages`:
  1. `git fetch origin`, then merge each `cloud/*` branch that's ready (by full ref, e.g. `git merge origin/cloud/git-page`).
  2. Run `python sync_nav.py` (this replaces each new page's `<!-- site-nav goes here -->` placeholder).
  3. Add an `index.html` card for each new page.
  4. Give each new page a section in this handoff and add it to the files table.
  5. Run all checks (section 4), including `check_examples.py` on `python-prep.html`.
  6. Ask the learner before merging into `main`.
- Once everything is merged, delete this subsection.

#### Integration status (orchestrator, 2026-12-10)

- **All four pages are merged into `integrate-cloud-pages`, and it's pushed. `main` is untouched.** At first, every push was refused with a 403, so three pages were copied between sessions as git bundles: sha256 matched and `git bundle verify` passed. After the owner reconnected GitHub, every `cloud/*` branch and `integrate-cloud-pages` was pushed. All branches are based on `main` `b927c29`.
- **Integrated on `integrate-cloud-pages`:**

| Branch (tip) | Merge commit | Fixes made after merging |
|---|---|---|
| `cloud/interview-page` (`dfc864d`) | `788e3ac` | `eeb791a`: the mock interview said the heap suits streams and saves memory "since it only keeps k items", but both versions build a full Counter. It now says the bucket trick needs counts bounded by n, while the heap works for any score. The quiz answer was changed to match. |
| `cloud/testing-page` (`8eea4bb`) | `636a12a` | None needed. |
| `cloud/pattern-templates` (`8de2357`) | `ac7ffd0` | None needed. It changes only `python-prep.html`: five section 9 templates (Backtracking, Greedy, Union Find, Dijkstra, Trie), quiz Q8–Q12 and 5 Pattern signals rows. The one line removed is the quiz pass mark, which went from 6 of 7 to 9 of 12; the script works it out as 75%, so they match. Existing sections are unchanged. |
| `cloud/git-page` (`220b831`) | `25b616b` | `e2bc2cd`: the conflict-marker block is now `class="plain"`; before, `check_examples.py` crashed on `>>>>>>>`. `4af0085`: three fixes. The push output after `pull --rebase` now shows `933b84d..0f39e5a`, with an explanatory sentence; this was checked in a scratch repo. "lists" became "list". Reflog expiry is now 90 days (30 for unreachable commits). |

- Wiring commits: `702dbd4` (interview and testing: home cards, `interview-v1` in `SITE_KEYS` and the Saved progress table, handoff sections), `3175f3e` (`sync_nav.py` navbar links) and `fb706ae` (the same for the git page). On the other pages, only navbar link lines changed.
- **Checks run on the final `integrate-cloud-pages` (all pass):**
  - `check_examples.py`: `python-prep.html` 658/0 failed, `architecture.html` 33/0, `oop.html` 66/0, `interview.html` 10/0, `testing.html` 33/0, `git.html` 0 (runs without crashing).
  - `node --check` on all 24 inline scripts: OK.
  - `sync_nav.py`: every page is up to date. All 11 pages have the 11 links, with the right `aria-current`.
  - Playwright on every page at 375px and 1280px, light and dark: no sideways scroll and no console errors.
  - pytest examples from `testing.html` run in a scratch folder (pytest 9.1.1, Python 3.13): the outputs match the page.
  - Interview STAR notes: start blank for a new visitor, survive a reload, and show a warning, without errors, when storage is blocked.
  - Light code-comment colour `#566a6d`, light and dark tokens, and no personal details were checked on all three pages.
- **Unsure:** git command outputs that I couldn't reproduce exactly (hashes, timings) are illustrative. Only the `pull --rebase` push range was checked by hand.
- **To finish (owner):**
  1. Review `integrate-cloud-pages` on GitHub.
  2. Merge it into `main` yourself, through a PR or with `git checkout main && git pull && git merge integrate-cloud-pages && git push`.
  3. Close the four draft PRs into `main` (#1 interview, #2 testing, #3 git, #4 pattern templates) once `integrate-cloud-pages` is merged. They hold the branches without the fixes and wiring above, so don't merge them on their own.
  4. Delete this subsection once everything is on `main`.

- **2026-12-10 re-check (scheduled run): verified, nothing to do.** All four cloud branches are merged into `integrate-cloud-pages`; `check_examples.py` passes (python-prep 658/0, architecture 33/0, oop 66/0, interview 10/0, testing 33/0, git 0/0), `node --check` passes on every inline script, and `sync_nav.py` reports every page up to date. Owner steps are unchanged (see 'To finish' above).
