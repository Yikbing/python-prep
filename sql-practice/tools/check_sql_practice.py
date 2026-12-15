import html, json, re, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT.parent
MANIFEST = ROOT / 'exercises.json'
SCHEMA = ROOT / 'schema.sql'
SEED = ROOT / 'seed.sql'
PAGE = BASE / 'sql-practice.html'

def fresh():
    con = sqlite3.connect(':memory:')
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys=ON')
    con.executescript(SCHEMA.read_text(encoding='utf-8-sig'))
    con.executescript(SEED.read_text(encoding='utf-8-sig'))
    return con

def verify(refresh=False):
    items = json.loads(MANIFEST.read_text(encoding='utf-8'))
    # Execute the stand-alone teaching queries and reversible mutation example.
    con = fresh()
    teaching_sql = [
        "SELECT title, list_price_cents FROM books WHERE genre IN ('Nature', 'Fiction') AND list_price_cents BETWEEN 1500 AND 3000 ORDER BY list_price_cents DESC, book_id LIMIT 3;",
        "SELECT name, COALESCE(city, 'Unknown') AS city, CASE WHEN city IS NULL THEN 'missing' ELSE 'known' END AS city_status FROM customers;",
        "SELECT genre, COUNT(*) AS books FROM books WHERE list_price_cents > 0 GROUP BY genre HAVING COUNT(*) >= 2 ORDER BY books DESC, genre;",
        "SELECT c.customer_id, c.name, n.customer_id AS next_customer_id, n.name AS next_customer FROM customers c LEFT JOIN customers n ON n.customer_id=(SELECT MIN(c2.customer_id) FROM customers c2 WHERE c2.customer_id>c.customer_id) ORDER BY c.customer_id;",
        "SELECT title, list_price_cents FROM books WHERE list_price_cents > (SELECT AVG(list_price_cents) FROM books) ORDER BY list_price_cents DESC, book_id;",
        "WITH daily AS (SELECT o.order_date,SUM(i.qty*i.unit_price_cents) AS cents FROM orders o JOIN order_items i ON i.order_id=o.order_id WHERE o.status='paid' GROUP BY o.order_date) SELECT order_date,cents,SUM(cents) OVER (ORDER BY order_date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_cents FROM daily ORDER BY order_date;",
        "SELECT o.order_id,c.customer_id,c.name,b.book_id,b.title,i.qty,i.unit_price_cents,o.order_date,o.status FROM orders o JOIN customers c ON c.customer_id=o.customer_id JOIN order_items i ON i.order_id=o.order_id JOIN books b ON b.book_id=i.book_id ORDER BY o.order_id,b.book_id;",
    ]
    for sql in teaching_sql:
        con.execute(sql).fetchall()
    # The companion query file is also runnable against this fresh in-memory fixture.
    query_text = "\n".join(line for line in (ROOT / 'queries.sql').read_text(encoding='utf-8-sig').splitlines() if not line.lstrip().startswith('--'))
    for raw in query_text.split(';'):
        statement = raw.strip()
        if statement:
            con.execute(statement).fetchall()
    con.execute('BEGIN')
    con.execute("INSERT INTO customers (customer_id,name,city) VALUES (5,'Em','Ipoh')")
    con.execute("UPDATE books SET list_price_cents=3100 WHERE book_id=10")
    con.execute("DELETE FROM customers WHERE customer_id=5")
    con.rollback()
    con.close()
    for ex in items:
        con = fresh()
        try:
            demo = ex.get('transaction_demo')
            if demo:
                before_cur = con.execute(demo['before_sql'])
                before = {'columns': [d[0] for d in before_cur.description], 'rows': [list(r) for r in before_cur.fetchall()]}
                con.execute('BEGIN')
                con.execute(demo['insert_sql'])
                inside_cur = con.execute(demo['inside_sql'])
                inside = {'columns': [d[0] for d in inside_cur.description], 'rows': [list(r) for r in inside_cur.fetchall()]}
                con.rollback()
                if refresh:
                    demo['expected_before'] = before
                    demo['expected_inside'] = inside
                elif before != demo['expected_before'] or inside != demo['expected_inside']:
                    raise SystemExit(f"{ex['id']} transaction snapshots mismatch: before={before}, inside={inside}")
            if ex.get('setup'):
                con.executescript(ex['setup'])
            cur = con.execute(ex['sql'])
            result = {'columns': [d[0] for d in cur.description or []], 'rows': [list(row) for row in cur.fetchall()]}
            if refresh:
                ex['expected'] = result
            elif ex.get('expected') != result:
                raise SystemExit(f"{ex['id']} mismatch\nexpected {ex.get('expected')}\nactual   {result}")
        except sqlite3.Error as exc:
            raise SystemExit(f"{ex['id']} SQLite error: {exc}")
        finally:
            con.close()
    # Regression case for the self-join: there is no customer id 5, so id 6 is the next greater key after 4.
    con = fresh()
    con.execute("INSERT INTO customers VALUES (6,'Echo','Ipoh')")
    gap_rows = [list(r) for r in con.execute(items[8]['sql']).fetchall()]
    con.close()
    if [r for r in gap_rows if r[0] == 4] != [[4, 'Dara', 6, 'Echo']]:
        raise SystemExit(f"e09 gap regression failed: {gap_rows}")
    if refresh:
        MANIFEST.write_text(json.dumps(items, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        print(f"Recorded SQLite outputs for {len(items)} exercises")
    else:
        print(f"SQLite outputs match exactly: {len(items)} exercises; transaction snapshots and self-join gap case pass")
    return items

def esc(x): return html.escape(str(x), quote=True)
def show(v):
    if v is None: return '<span class="null">NULL</span>'
    return esc(v)
def table(columns, rows):
    if not columns: return '<p class="muted">No columns (statement only).</p>'
    head = ''.join(f'<th scope="col">{esc(c)}</th>' for c in columns)
    body = ''.join('<tr>' + ''.join(f'<td>{show(v)}</td>' for v in row) + '</tr>' for row in rows)
    if not body: body = f'<tr><td colspan="{len(columns)}">(no rows)</td></tr>'
    return f'<div class="tbl"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

def build(items):
    nav = ''.join(f'<li><a href="#{i}">{label}</a></li>' for i,label in [
      ('start','Start'),('select','SELECT'),('null-case','NULL & CASE'),('aggregate','Groups'),('joins','JOINs'),('subqueries','Subqueries'),('windows','Windows'),('design','Table design'),('transactions','Changes'),('project','Project files'),('practice','Practice'),('cheatsheet','Cheat sheet')])
    exhtml=[]
    for n,e in enumerate(items,1):
        result=table(e['expected']['columns'],e['expected']['rows'])
        setup = f"<p><b>Isolated setup:</b> <code>{esc(e['setup'])}</code></p>" if e.get('setup') else ''
        demo = e.get('transaction_demo')
        if demo:
            sequence = demo['before_sql'] + '\nBEGIN;\n' + demo['insert_sql'] + '\n' + demo['inside_sql'] + '\nROLLBACK;\n' + e['sql']
            setup = f"<div class='box'><p>Checked transaction trace (before, inside, after rollback):</p><pre>{esc(sequence)}</pre><p>Before:</p>{table(demo['expected_before']['columns'],demo['expected_before']['rows'])}<p>Inside:</p>{table(demo['expected_inside']['columns'],demo['expected_inside']['rows'])}<p>After rollback:</p>{table(e['expected']['columns'],e['expected']['rows'])}</div>"
        exhtml.append(f'''<article class="exercise" id="{e['id']}">
<h3>{n}. {esc(e['topic'])}</h3><p><b>Task.</b> {esc(e['task'])}</p>
{setup}<details><summary>Hint</summary><div class="ans">{esc(e['hint'])}</div></details>
<details><summary>Expected rows</summary><div class="ans">{result}<p class="muted">These rows are generated from the fixture by <code>tools/check_sql_practice.py</code>.</p></div></details>
<details><summary>Solution and reasoning</summary><div class="ans"><pre class="sql">{esc(e['sql'])}</pre><p>{esc(e['why'])}</p></div></details></article>''')
    exercise_block='\n'.join(exhtml)
    htmlpage='''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#f6f8f8" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0f1617" media="(prefers-color-scheme: dark)">
<title>SQL Refresher &amp; Practice</title><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap">
<style>
[hidden]{display:none!important}:root{--bg:#f6f8f8;--surface:#fff;--fg:#172224;--muted:#5a6b6e;--line:#d7e0e1;--accent:#0f6f74;--accent-soft:#e0f0f0;--warn:#9a5b00;--warn-soft:#fbf0dc;--code-bg:#eef3f3;--comment:#566a6d;--f-display:"Space Grotesk","Segoe UI",system-ui,sans-serif;--f-body:"IBM Plex Sans","Segoe UI",system-ui,sans-serif;--f-mono:"IBM Plex Mono",Consolas,"Courier New",monospace}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0f1617;--surface:#162022;--fg:#e3ecec;--muted:#94a7a9;--line:#2a3a3c;--accent:#5cc4c9;--accent-soft:#1a3436;--warn:#f0b860;--warn-soft:#33281a;--code-bg:#1b2729;--comment:#7f9799;color-scheme:dark}}:root[data-theme="dark"]{--bg:#0f1617;--surface:#162022;--fg:#e3ecec;--muted:#94a7a9;--line:#2a3a3c;--accent:#5cc4c9;--accent-soft:#1a3436;--warn:#f0b860;--warn-soft:#33281a;--code-bg:#1b2729;--comment:#7f9799;color-scheme:dark}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:calc(var(--navh,45px) + 20px)}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 var(--f-body);padding:0 max(16px,env(safe-area-inset-right,0px)) 80px max(16px,env(safe-area-inset-left,0px))}.layout{max-width:1180px;margin:32px auto 0;display:grid;grid-template-columns:235px minmax(0,1fr);gap:44px}.toc{position:sticky;top:calc(var(--navh,45px) + 24px);align-self:start;max-height:calc(100vh - var(--navh,45px) - 48px);overflow:auto}.toc ol{list-style:none;padding:0;margin:0;display:grid;gap:2px}.toc a{display:block;padding:4px 9px;border-radius:6px;color:var(--fg);text-decoration:none}.toc a:hover,.toc a:focus-visible,.toc a[aria-current]{background:var(--accent-soft);color:var(--accent);outline:0}main{min-width:0}header{max-width:72ch;margin-bottom:36px}.eyebrow{font:12px var(--f-mono);text-transform:uppercase;letter-spacing:.08em;color:var(--accent)}h1,h2,h3{font-family:var(--f-display);line-height:1.2}h1{font-size:clamp(30px,5vw,44px);margin:8px 0}h2{font-size:26px;margin:0 0 8px}h3{font-size:18px;margin:24px 0 8px}.lede,.oneline,.muted{color:var(--muted)}section{border-top:1px solid var(--line);padding-top:36px;margin-top:36px;scroll-margin-top:calc(var(--navh,45px) + 20px)}p,li{max-width:78ch}.box,.trap{padding:12px 16px;border-radius:8px;margin:14px 0;max-width:82ch}.box{background:var(--accent-soft)}.trap{background:var(--warn-soft);border-left:3px solid var(--warn)}pre{white-space:pre;overflow:auto;max-width:82ch;background:var(--code-bg);border-radius:8px;padding:14px;font:13px/1.55 var(--f-mono)}code{font: .9em var(--f-mono);background:var(--code-bg);padding:1px 4px;border-radius:4px}.tbl{overflow-x:auto;max-width:100%;margin:12px 0}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:7px 9px;border-bottom:1px solid var(--line);vertical-align:top}th{font:500 12px var(--f-mono);text-transform:uppercase;color:var(--muted)}.null{color:var(--comment);font-style:italic}.exercise{padding:12px 0;border-bottom:1px solid var(--line)}details{background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:4px 14px;margin:9px 0;max-width:82ch}summary{cursor:pointer;padding:9px 0;font-weight:600}summary:focus-visible,a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}.ans{border-top:1px dashed var(--line);padding:8px 0}.twocol{display:grid;grid-template-columns:1fr 1fr;gap:16px}.flow{padding:12px;border:1px solid var(--line);background:var(--surface);border-radius:8px}@media(max-width:900px) and (min-width:701px){.layout{grid-template-columns:1fr;gap:16px}.toc{position:static;max-height:none}.toc ol{grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}}@media(max-width:700px){html{scroll-padding-top:calc(var(--navh,45px) + 110px)}.layout{display:block;margin-top:0}.toc{position:sticky;top:calc(var(--navh,45px) - 1px);z-index:20;background:var(--bg);margin:0 -16px;padding:8px 16px;border-bottom:1px solid var(--line);max-height:none}.toc ol{display:flex;overflow:auto;gap:6px;padding:4px 0;scrollbar-width:none}.toc li{flex:none}.toc a{white-space:nowrap;border:1px solid var(--line);border-radius:999px;background:var(--surface);padding:6px 11px;font-size:13px}header{margin:20px 0 28px}h1{font-size:30px}h2{font-size:23px}.twocol{grid-template-columns:1fr}pre{font-size:12px;padding:11px}th,td{padding:6px 5px}table{font-size:13px}}
</style></head><body><!-- site-nav goes here -->
<div class="layout"><nav class="toc" aria-label="SQL practice sections"><ol>__NAV__</ol></nav><main>
<header><div class="eyebrow">Local SQLite · beginner to moderate</div><h1>SQL Refresher &amp; Practice</h1><p class="lede">Read the small bookshop dataset, predict rows, then open the hints and solutions. Every displayed exercise result is checked against SQLite. This is a reading and local-running guide, not an in-browser SQL editor. Start blank; nothing is saved.</p><p>For a concise recap, see <a href="sql.html">SQL and databases</a>.</p></header>
<section id="start"><h2>Start here: bookshop data</h2><p>Four customers, six books, five orders, seven lines. Ari has two orders; Dara has none. One order is cancelled. Book 15 was never bought. Dara has a NULL city. Algorithms and SQL Basics share a 3000-cent list price, so the ranking exercises show tied rows. Historical line prices can differ from current list prices. Currency uses integer cents.</p>
<div class="tbl"><table><caption>customers</caption><tr><th>customer_id</th><th>name</th><th>city</th></tr><tr><td>1</td><td>Ari</td><td>Singapore</td></tr><tr><td>2</td><td>Bo</td><td>Singapore</td></tr><tr><td>3</td><td>Cleo</td><td>Penang</td></tr><tr><td>4</td><td>Dara</td><td><span class="null">NULL</span></td></tr></table></div>
<div class="tbl"><table><caption>books</caption><tr><th>book_id</th><th>title</th><th>genre</th><th>list_price_cents</th></tr><tr><td>10</td><td>Algorithms</td><td>Technology</td><td>3000</td></tr><tr><td>11</td><td>SQL Basics</td><td>Technology</td><td>3000</td></tr><tr><td>12</td><td>Moss Garden</td><td>Nature</td><td>1800</td></tr><tr><td>13</td><td>Ocean Atlas</td><td>Nature</td><td>2200</td></tr><tr><td>14</td><td>Quiet Stories</td><td>Fiction</td><td>1500</td></tr><tr><td>15</td><td>Unused Book</td><td>Fiction</td><td>1200</td></tr></table></div>
<div class="tbl"><table><caption>orders</caption><tr><th>order_id</th><th>customer_id</th><th>order_date</th><th>status</th></tr><tr><td>100</td><td>1</td><td>2026-01-03</td><td>paid</td></tr><tr><td>101</td><td>1</td><td>2026-01-10</td><td>paid</td></tr><tr><td>102</td><td>2</td><td>2026-01-11</td><td>cancelled</td></tr><tr><td>103</td><td>2</td><td>2026-02-01</td><td>paid</td></tr><tr><td>104</td><td>3</td><td>2026-02-03</td><td>paid</td></tr></table></div>
<div class="tbl"><table><caption>order_items</caption><tr><th>order_id</th><th>book_id</th><th>qty</th><th>unit_price_cents</th></tr><tr><td>100</td><td>10</td><td>1</td><td>3000</td></tr><tr><td>100</td><td>11</td><td>1</td><td>2500</td></tr><tr><td>101</td><td>10</td><td>1</td><td>2800</td></tr><tr><td>102</td><td>13</td><td>1</td><td>2200</td></tr><tr><td>103</td><td>12</td><td>2</td><td>1800</td></tr><tr><td>104</td><td>11</td><td>1</td><td>2400</td></tr><tr><td>104</td><td>14</td><td>1</td><td>1500</td></tr></table></div>
<div class="box"><b>Keys.</b> customers.customer_id, books.book_id, and orders.order_id are primary keys. order_items has composite primary key (order_id, book_id). Its two foreign keys point to orders and books. SQLite foreign-key checks must be enabled per connection.</div><p>From the project root, run <code>python sql-practice/run_queries.py</code> to create <code>practice.db</code>. The target is always a filename inside <code>sql-practice</code>, regardless of the current folder. Existing files are never overwritten unless you pass <code>--reset</code>, for example <code>python sql-practice/run_queries.py --db my-practice.db --reset</code>. The runner executes <code>queries.sql</code> and prints its result rows. It uses only Python's standard library and SQLite.</p></section>
<section id="select"><h2>SELECT and filtering</h2><p>SELECT names columns; FROM picks a source; WHERE filters rows; ORDER BY makes output deterministic; LIMIT truncates. DISTINCT removes duplicate projected rows. IN abbreviates repeated equality checks. LIKE uses % and _ wildcards. Specify a tie-breaker when order matters.</p><pre>SELECT title, list_price_cents
FROM books
WHERE genre IN ('Nature', 'Fiction')
  AND list_price_cents BETWEEN 1500 AND 3000
ORDER BY list_price_cents DESC, book_id
LIMIT 3;</pre><p><code>BETWEEN</code> includes both endpoints. Add a unique key to ORDER BY when tied values need stable display order.</p></section>
<section id="null-case"><h2>NULL and CASE</h2><p>NULL means missing or unknown. <code>city = NULL</code> is not true; use <code>IS NULL</code>. Comparisons involving NULL yield unknown, which WHERE does not keep. COALESCE supplies a fallback. CASE maps conditions to a value.</p><pre>SELECT name, COALESCE(city, 'Unknown') AS city,
       CASE WHEN city IS NULL THEN 'missing' ELSE 'known' END AS city_status
FROM customers;</pre></section>
<section id="aggregate"><h2>Aggregates and grouping</h2><p>COUNT(*) counts rows; COUNT(column) skips NULL. SUM and AVG also skip NULL inputs. GROUP BY makes one group per key; HAVING filters groups after aggregate values exist. Query-writing order is not the logical reasoning order:</p><pre>SELECT genre, COUNT(*) AS books
FROM books
WHERE list_price_cents &gt; 0
GROUP BY genre
HAVING COUNT(*) &gt;= 2
ORDER BY books DESC, genre;</pre><div class="box">Logical model: FROM/JOIN → WHERE → GROUP BY and aggregates → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT. This helps explain names and filters; SQLite's physical execution plan may reorder work while preserving results.</div><p>Intermediate result: paid revenue grouped by customer (cancelled orders excluded):</p>__GROUP_INTERMEDIATE__</section>
<section id="joins"><h2>Joins and row counts</h2><p>INNER JOIN keeps matching pairs; a one-to-many match repeats the one-side values once per child. LEFT JOIN preserves every left row and fills missing right columns with NULL. COUNT(right.key) gives zero for unmatched rows; COUNT(*) counts the preserved row.</p><div class="trap"><b>LEFT JOIN filter trap:</b> <code>WHERE orders.status='paid'</code> rejects NULL-extended rows, removing customers with no paid order. Put a match condition in <code>ON</code> when unmatched left rows must remain. Be deliberate about whether cancelled orders count.</div><p>Intermediate paid order lines:</p>__JOIN_INTERMEDIATE__<h3>Self-join: one table, two roles</h3><p>To compare each customer with the next id, alias the same table twice:</p><pre>SELECT c.customer_id, c.name, n.customer_id AS next_customer_id, n.name AS next_customer
FROM customers c
LEFT JOIN customers n ON n.customer_id = (
  SELECT MIN(c2.customer_id) FROM customers c2
  WHERE c2.customer_id > c.customer_id
)
ORDER BY c.customer_id;</pre><p>SQLite result:</p>__SELF_INTERMEDIATE__</section>
<section id="subqueries"><h2>Subqueries and CTEs</h2><p>A scalar subquery returns one value to the surrounding query. Here the inner query computes an average; the outer query keeps books priced above it:</p><pre>SELECT title, list_price_cents
FROM books
WHERE list_price_cents &gt; (SELECT AVG(list_price_cents) FROM books)
ORDER BY list_price_cents DESC, book_id;</pre><p>SQLite result:</p>__SCALAR_INTERMEDIATE__<p>EXISTS/NOT EXISTS asks if a related row exists and avoids multiplying outer rows. A CTE (<code>WITH name AS (...)</code>) names an intermediate result and makes multi-step queries easier to reason about. NOT EXISTS is a safe default for anti-joins when NULLs might occur.</p></section>
<section id="windows"><h2>Window functions</h2><p>A window computes across related rows but keeps each input row. ROW_NUMBER assigns unique positions; RANK and DENSE_RANK preserve ties (RANK leaves gaps). Top-per-group: partition by the group, order by score and a stable tie-break, then filter in an outer query. LAG reads a prior row.</p><p>Running totals should say their frame explicitly. Without a ROWS frame, the default frame often groups ordering peers together; explicit frames make intent clear.</p><p>Daily paid totals, then cumulative total:</p>__WINDOW_INTERMEDIATE__</section>
<section id="design"><h2>Practical table design: normalize in steps</h2><p>Normalization reduces repeated facts that cause update, insertion and deletion anomalies. Functional dependencies (FDs) use <code>X → Y</code> when X determines Y. The example uses this fixture's names: <code>customers.name</code> and <code>order_items.unit_price_cents</code>.</p><h3>Start with a repeating list (not 1NF)</h3><p>A row like <code>(order_id, customer_id, name, book1, qty1, book2, qty2)</code> has repeating slots. Adding a third book needs another column, and querying all books must inspect every slot.</p><h3>1NF: one value per cell, one row per order line</h3><div class="tbl"><table><caption>OrderLine (a flattened view of the fixture)</caption><tr><th>order_id</th><th>book_id</th><th>qty</th><th>customer_id</th><th>name</th><th>title</th><th>unit_price_cents</th></tr><tr><td>100</td><td>10</td><td>1</td><td>1</td><td>Ari</td><td>Algorithms</td><td>3000</td></tr><tr><td>100</td><td>11</td><td>1</td><td>1</td><td>Ari</td><td>SQL Basics</td><td>2500</td></tr></table></div><p>The candidate key is <code>(order_id, book_id)</code>. Relevant FDs: <code>(order_id, book_id) → qty, unit_price_cents</code>; <code>order_id → customer_id, order_date, status</code>; <code>book_id → title, genre, list_price_cents</code>; <code>customer_id → name, city</code>. Thus order_id and book_id each determine attributes that depend on only part of the composite key.</p><h3>2NF: remove partial dependencies</h3><p>2NF means 1NF and no non-prime attribute is partially dependent on any candidate key. Split attributes determined by only order_id or only book_id away from the line relation. Keep qty and the charged unit price on the line.</p><div class="twocol"><div class="flow"><b>Orders_2NF</b><pre>order_id PK
customer_id
name
order_date
status</pre><b>Books_2NF</b><pre>book_id PK
title
genre
list_price_cents</pre></div><div class="flow"><b>OrderItems_2NF</b><pre>order_id PK, FK
book_id PK, FK
qty
unit_price_cents</pre></div></div><p>Actual Orders_2NF rows (the name is still repeated for Ari's two orders):</p>__ORDERS_2NF__<p>This decomposition removes partial dependencies, but <code>order_id → customer_id → name, city</code> is transitive. Split the customer fact for 3NF.</p><h3>3NF: separate the transitive customer fact</h3><p>3NF requires that for each nontrivial FD <code>X → A</code>, X is a superkey or A is prime. Move <code>name</code> and <code>city</code> to the customer key; the resulting tables below are the fixture's actual schema and constraints:</p><pre>__SCHEMA_DDL__</pre><p>Joining the normalized tables reconstructs the flattened order-line facts. This exact query runs against the fixture:</p><pre>SELECT o.order_id, c.customer_id, c.name, b.book_id, b.title,
       i.qty, i.unit_price_cents, o.order_date, o.status
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items i ON i.order_id = o.order_id
JOIN books b ON b.book_id = i.book_id
ORDER BY o.order_id, b.book_id;</pre><p>SQLite result:</p>__NORMALIZED_JOIN__<div class="trap"><b>Anomalies avoided:</b> change a customer's name once; add a customer before an order; delete the last order line without erasing the book. <code>unit_price_cents</code> on an order line is historical transaction data and is not automatically redundant with the current <code>books.list_price_cents</code>.</div><p>Denormalization deliberately duplicates or precomputes data to make reads cheaper, at the cost of keeping copies consistent on writes. BCNF is stricter: every determinant of a nontrivial FD must be a superkey. 4NF addresses independent multivalued dependencies; 5NF concerns join dependencies. These are distinct forms, not alternate names for BCNF.</p></section>
<section id="transactions"><h2>Changing data and transactions</h2><p>INSERT adds rows, UPDATE changes rows, DELETE removes rows. Preview a WHERE condition with SELECT first; omitting WHERE can affect every row. Constraints may reject invalid writes, such as an order line pointing to a missing book.</p><pre>INSERT INTO customers (customer_id, name, city)
VALUES (5, 'Em', 'Ipoh');

UPDATE books
SET list_price_cents = 3100
WHERE book_id = 10;

DELETE FROM customers
WHERE customer_id = 5;</pre><p>A transaction groups related writes; rollback restores the starting state, commit makes the changes durable.</p><pre>BEGIN;
UPDATE books SET list_price_cents = 3100 WHERE book_id = 10;
-- Check the row, then choose one:
ROLLBACK; -- undo the tentative edit
-- COMMIT; -- save it instead</pre><p>ACID: atomicity (all or none), consistency (constraints stay valid), isolation (concurrent work is separated according to the database's rules), durability (committed work persists). SQLite PRAGMA foreign_keys must be enabled before the transaction begins.</p></section>
<section id="project"><h2>SQL in a small Python project</h2><p>The companion files are real and runnable. The tree separates schema, seed data, reusable queries and connection handling:</p><pre>sql-practice/
  schema.sql       tables, keys, constraints
  seed.sql         sample rows
  queries.sql      reusable SELECT examples
  run_queries.py   SQLite setup and runner
  exercises.json   practice tasks and expected rows
  tools/check_sql_practice.py  verifier and page builder</pre>
<details><summary><a href="sql-practice/schema.sql">schema.sql</a> — actual file</summary><pre>__SCHEMA_SOURCE__</pre></details>
<details><summary><a href="sql-practice/seed.sql">seed.sql</a> — actual file</summary><pre>__SEED_SOURCE__</pre></details>
<details><summary><a href="sql-practice/queries.sql">queries.sql</a> — actual file</summary><pre>__QUERIES_SOURCE__</pre></details>
<details><summary><a href="sql-practice/run_queries.py">run_queries.py</a> — actual file</summary><pre>__RUNNER_SOURCE__</pre></details>
<p><a href="sql-practice/exercises.json">Exercise manifest</a> · <a href="sql-practice/tools/check_sql_practice.py">SQLite checker and page generator</a></p>
<p>Always bind values with placeholders instead of formatting user input into SQL:</p><pre>import sqlite3
from pathlib import Path

def books_by_genre(con, genre):
    return con.execute(
        "SELECT title FROM books WHERE genre = ? ORDER BY book_id",
        (genre,),
    ).fetchall()

db = Path(__file__).resolve().parent / "practice.db"
con = sqlite3.connect(db)
con.execute("PRAGMA foreign_keys = ON")  # before a transaction
try:
    titles = books_by_genre(con, "Nature")
finally:
    con.close()</pre><p>From the project root, run <code>python sql-practice/run_queries.py</code> to create the named database and execute <code>queries.sql</code>. It refuses overwrite by default; add <code>--reset</code> only for that practice file. The checker runs with <code>python sql-practice/tools/check_sql_practice.py</code>. The webpage itself does not execute SQL.</p></section>
<section id="practice"><h2>Mixed practice</h2><p>Use the four sample tables above as input. Try each prompt before opening its hint, expected rows and solution. Work from easy filters toward joins, grouping and windows.</p>__EXERCISES__</section>
<section id="cheatsheet"><h2>Cheat sheet</h2><pre>SELECT ... FROM ... JOIN ... ON ...
WHERE row_condition
GROUP BY grouping_columns
HAVING group_condition
ORDER BY sort_key, unique_tie_breaker
LIMIT n;

-- Missing values: IS NULL / COALESCE
-- Keep unmatched left rows: LEFT JOIN; beware WHERE on right table
-- Existence: EXISTS / NOT EXISTS
-- Rank per group: ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)
-- Running total: SUM(x) OVER (ORDER BY ... ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)</pre><p>Logical query reasoning order: FROM/JOIN, WHERE, GROUP BY/aggregates, HAVING, SELECT, DISTINCT, ORDER BY, LIMIT. Physical execution may differ.</p><p>Read the <a href="sql.html">SQL recap</a> for short syntax reference.</p></section>
</main></div><script>
(function(){var links=[...document.querySelectorAll('.toc a')],current=null;function active(){var best=null;for(var a of links){var el=document.querySelector(a.getAttribute('href'));if(el&&el.getBoundingClientRect().top<150)best=a;}if(!best||best===current)return;if(current)current.removeAttribute('aria-current');current=best;current.setAttribute('aria-current','true');var rail=current.closest('.toc').querySelector('ol');var left=current.offsetLeft-rail.offsetLeft-rail.clientWidth/2+current.offsetWidth/2;rail.scrollTo({left:left,behavior:'auto'});}window.addEventListener('scroll',active,{passive:true});active();})();
</script></body></html>'''
    htmlpage=htmlpage.replace('__NAV__',nav).replace('__EXERCISES__',exercise_block)
    previous = PAGE.read_text(encoding='utf-8') if PAGE.exists() else ''
    nav_match = re.search(r'<!-- site-nav start.*?<!-- site-nav end -->', previous, re.S)
    if nav_match:
        htmlpage = htmlpage.replace('<!-- site-nav goes here -->', nav_match.group(0))
    # Precompute two intermediate outputs directly from the same fixture.
    con=fresh()
    jcols=[x[0] for x in con.execute("SELECT o.order_id,c.name,b.title,i.qty FROM orders o JOIN customers c USING(customer_id) JOIN order_items i USING(order_id) JOIN books b USING(book_id) WHERE o.status='paid' ORDER BY o.order_id,b.book_id").description]
    jrows=[list(r) for r in con.execute("SELECT o.order_id,c.name,b.title,i.qty FROM orders o JOIN customers c USING(customer_id) JOIN order_items i USING(order_id) JOIN books b USING(book_id) WHERE o.status='paid' ORDER BY o.order_id,b.book_id")]
    wsql="WITH daily AS (SELECT o.order_date,SUM(i.qty*i.unit_price_cents) AS cents FROM orders o JOIN order_items i ON i.order_id=o.order_id WHERE o.status='paid' GROUP BY o.order_date) SELECT order_date,cents,SUM(cents) OVER (ORDER BY order_date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_cents FROM daily ORDER BY order_date"
    wcur=con.execute(wsql); wcols=[x[0] for x in wcur.description]; wrows=[list(r) for r in wcur.fetchall()]
    gsql="SELECT c.name,SUM(i.qty*i.unit_price_cents) AS paid_cents FROM customers c JOIN orders o USING(customer_id) JOIN order_items i USING(order_id) WHERE o.status='paid' GROUP BY c.customer_id,c.name ORDER BY c.customer_id"
    gcur=con.execute(gsql); gcols=[x[0] for x in gcur.description]; grows=[list(r) for r in gcur.fetchall()]
    self_sql="SELECT c.customer_id,c.name,n.customer_id AS next_customer_id,n.name AS next_customer FROM customers c LEFT JOIN customers n ON n.customer_id=(SELECT MIN(c2.customer_id) FROM customers c2 WHERE c2.customer_id>c.customer_id) ORDER BY c.customer_id"
    selfcur=con.execute(self_sql); selfcols=[x[0] for x in selfcur.description]; selfrows=[list(r) for r in selfcur.fetchall()]
    htmlpage=htmlpage.replace('__JOIN_INTERMEDIATE__',table(jcols,jrows)).replace('__WINDOW_INTERMEDIATE__',table(wcols,wrows)).replace('__GROUP_INTERMEDIATE__',table(gcols,grows)).replace('__SELF_INTERMEDIATE__',table(selfcols,selfrows))
    scalar_sql="SELECT title,list_price_cents FROM books WHERE list_price_cents>(SELECT AVG(list_price_cents) FROM books) ORDER BY list_price_cents DESC,book_id"
    scalar_cur=con.execute(scalar_sql); scalar_table=table([x[0] for x in scalar_cur.description],[list(r) for r in scalar_cur.fetchall()])
    orders_sql="SELECT o.order_id,c.customer_id,c.name,o.order_date,o.status FROM orders o JOIN customers c USING(customer_id) ORDER BY o.order_id"
    orders_cur=con.execute(orders_sql); orders_table=table([x[0] for x in orders_cur.description],[list(r) for r in orders_cur.fetchall()])
    norm_sql="SELECT o.order_id,c.customer_id,c.name,b.book_id,b.title,i.qty,i.unit_price_cents,o.order_date,o.status FROM orders o JOIN customers c ON c.customer_id=o.customer_id JOIN order_items i ON i.order_id=o.order_id JOIN books b ON b.book_id=i.book_id ORDER BY o.order_id,b.book_id"
    norm_cur=con.execute(norm_sql); norm_table=table([x[0] for x in norm_cur.description],[list(r) for r in norm_cur.fetchall()])
    schema_ddl='\n'.join(line for line in SCHEMA.read_text(encoding='utf-8-sig').splitlines() if not line.lstrip().upper().startswith(('PRAGMA ', 'DROP TABLE ')))
    htmlpage=htmlpage.replace('__SCALAR_INTERMEDIATE__',scalar_table).replace('__ORDERS_2NF__',orders_table).replace('__NORMALIZED_JOIN__',norm_table).replace('__SCHEMA_DDL__',esc(schema_ddl))
    for marker, source in [('__SCHEMA_SOURCE__',SCHEMA),('__SEED_SOURCE__',ROOT/'seed.sql'),('__QUERIES_SOURCE__',ROOT/'queries.sql'),('__RUNNER_SOURCE__',ROOT/'run_queries.py')]:
        htmlpage=htmlpage.replace(marker,esc(source.read_text(encoding='utf-8-sig')))
    con.close()
    PAGE.write_text(htmlpage,encoding='utf-8')
    print(f'Generated {PAGE.name} from {len(items)} exercises')

if __name__=='__main__':
    refresh='--refresh-expected' in sys.argv
    items=verify(refresh=refresh)
    build(items)
