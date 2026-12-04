# Checks every ">>>" example in python-prep.html prints what the page says.
# Usage: python check_examples.py python-prep.html   (expects "failed: 0")
# Blocks with <pre class="tpl"> are run as setup code; examples after the Test-day sheet are skipped.
import doctest, html, re, sys
src = open(sys.argv[1], encoding="utf-8").read()
src = src[:src.index('<section id="cheatsheet"')]
blocks = re.findall(r'<pre( class="tpl")?>(.*?)</pre>', src, re.S)
g = {}
exec("from collections import Counter, defaultdict, deque\nimport heapq, math, sys\nfrom bisect import bisect_left, bisect_right, insort\nfrom functools import lru_cache\n", g)
parser = doctest.DocTestParser(); fails = 0; n = 0
for idx, (tpl, body) in enumerate(blocks):
    if tpl:
        exec(html.unescape(body), g); continue
    if "&gt;&gt;&gt;" not in body: continue
    out = []
    for raw in body.split("\n"):
        if '<span class="err">' in raw:
            msg = html.unescape(re.sub(r"<[^>]+>", "", raw))
            while out and not out[-1].startswith((">>>", "...")): out.pop()
            out += ["Traceback (most recent call last):", "  ...", msg]; continue
        line = html.unescape(re.sub(r"<[^>]+>", "", raw))
        out.append("... " if line == "..." else line)
    t = parser.get_doctest("\n".join(out) + "\n", g, f"b{idx}", None, 0)
    r = doctest.DocTestRunner(optionflags=doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE).run(t, clear_globs=False)
    g.update(t.globs); fails += r.failed; n += r.attempted
print("examples:", n, "failed:", fails)
