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
| `index.html` | Home page linking to the two pages below. |
| `python-prep.html` | **Study page**: a 10-stage learning path, a topic map, 11 lesson sections with quizzes, and a cheat sheet. |
| `python-drill-log.html` | **Drill log**: pattern templates, syntax notes, code-review bug patterns, quick-reference tables, and a progress card. |
| `check_examples.py` | Checks every `>>>` example in the study page gives the output shown. |
| `HANDOFF.md` | This file. |

All pages are single self-contained HTML files: inline CSS and JS, no build step, no frameworks. Only Google Fonts load from the web; they fall back to system fonts offline.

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

### Layout on different screens (both pages)

- Desktop: sticky sidebar contents list with scroll highlighting.
- ≤980px (drill log) / ≤700px (study page): the sidebar becomes a sticky top bar with sideways-scrolling chips; the current chip auto-scrolls into view.
- ≤700px: smaller code text, tables fit the screen, bigger tap targets.
- Light and dark mode via CSS variables on `:root` (`prefers-color-scheme`).
- The page must never scroll sideways at 375px wide.

## 4. How to check changes

1. Examples (study page): `python check_examples.py python-prep.html` → must end `failed: 0` (638 examples as of this handoff).
2. JS syntax: extract the `<script>` contents and run `node --check` on them.
3. Look at it: from this folder run `python -m http.server 8765`, open `http://localhost:8765/`, and check desktop and phone widths (375px) in light and dark mode. Add `?v=2` etc. to the URL to dodge browser caching.

## 5. Publishing (git)

- This folder is a git repo. Remote: `https://github.com/Yikbing/python-prep.git`, branch `main`.
- Live site: **https://yikbing.github.io/python-prep/**. GitHub Pages deploys `main` (root folder) automatically about a minute after each push.
- Workflow: edit → run the checks above → `git add -A` → `git commit -m "..."` → `git push`. Ask the learner before pushing if they haven't said to.
- Each device keeps its own ticks and quiz marks (localStorage), so phone and laptop progress don't sync.
- Older claude.ai artifact copies of both pages exist but are out of date. This repo is the source of truth.
