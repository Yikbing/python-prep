"""Regenerate the embedded file browsers from the companion source files.
Run from the repository root: python tools/build_architecture_guides.py
"""
from pathlib import Path
from html import escape
import json, re, sys, zipfile

ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
PAGE=ROOT/'architecture.html'
manifest=json.loads((ROOT/'architecture-examples/manifest.json').read_text(encoding='utf-8'))
src=PAGE.read_text(encoding='utf-8')

def replace_div(text,ident,replacement):
    match=re.search(r'<div\b[^>]*\bid="'+re.escape(ident)+r'"[^>]*>',text)
    if not match: raise ValueError('Missing block '+ident)
    depth=1
    for token in re.finditer(r'</?div\b[^>]*>',text[match.end():]):
        depth+=-1 if token[0].startswith('</') else 1
        if depth==0:
            end=match.end()+token.end()
            return text[:match.start()]+replacement+text[end:]
    raise ValueError('Unclosed block '+ident)

def tree(entries,selected,prefix):
    data={}
    for item in entries:
        current=data
        for name in item['path'].split('/')[:-1]: current=current.setdefault(name,{})
        current[item['path'].split('/')[-1]]=item
    def branch(node):
        result=''
        for name,value in sorted(node.items(),key=lambda x:('path' in x[1],x[0])):
            if 'path' in value:
                ident=prefix+'-'+str(entries.index(value))
                result+='<button type="button" class="source-file" data-source="'+ident+'" aria-pressed="'+str(value['path']==selected).lower()+'"><span aria-hidden="true">▤ </span>'+escape(name)+'</button>'
            else:
                result+='<details class="source-folder" open><summary>'+escape(name)+'/</summary><div>'+branch(value)+'</div></details>'
        return result
    return branch(data)

def browser(section,project,selected,subset=None):
    entries=[dict(x,code=(ROOT/'architecture-examples'/project/x['path']).read_text(encoding='utf-8')) for x in manifest[project] if subset is None or x['path'] in subset]
    templates=''
    for i,item in enumerate(entries):
        templates+='<template id="source-'+section+'-'+str(i)+'"><p class="source-path"><code>'+escape(item['path'])+'</code></p><p>'+escape(item['role'])+'</p><p><a href="architecture-examples/'+project+'/'+item['path']+'">Open the actual file</a></p><pre class="plain source-code"><code>'+escape(item['code'] or '# Empty package marker\n')+'</code></pre></template>'
    item=next(x for x in entries if x['path']==selected)
    first='<p class="source-path"><code>'+escape(item['path'])+'</code></p><p>'+escape(item['role'])+'</p><p><a href="architecture-examples/'+project+'/'+item['path']+'">Open the actual file</a></p><pre class="plain source-code"><code>'+escape(item['code'] or '# Empty package marker\n')+'</code></pre>'
    return '<p class="source-root"><b>Project root:</b> <code>architecture-examples/'+project+'/</code></p><p>Select a filename to see its contents and responsibility. Folders can be collapsed. The files are included in the download.</p><div class="source-browser"><div class="source-tree" role="group" aria-label="'+escape(project)+' files">'+tree(entries,selected,'source-'+section)+'</div><div class="source-panel" aria-live="polite">'+first+'</div>'+templates+'</div>'

def steps(items): return '<ol class="steps">'+''.join('<li>'+item+'</li>' for item in items)+'</ol>'
def command(text): return '<pre class="plain build-command">'+escape(text)+'</pre>'
def block(section,title,body):
    global src
    src=replace_div(src,section+'-files','<div class="project-detail build-guide" id="'+section+'-files"><h3>'+title+'</h3>'+body+'</div>')

book='01-layered-bookshop'; micro='02-split-services'; queue='03-queue-worker'; peer='04-peer-demo'; function='05-serverless-function'

block('client-server','Build it: a complete client and server file layout',
'''<p>This is a small working bookshop: plain browser JavaScript, Python and SQLite. Start here and create the files in the order below. All Python dependencies are in the standard library. The earlier Vue/Python tree was an illustrative shape; these are the actual files of this runnable example.</p>'''+browser('client-server',book,'client/src/main.js')+
'''<h4>Create and connect the files in this order</h4>'''+steps([
'Create <code>migrations/001_books.sql</code> with the table and sample books. Create <code>server/app/db/connection.py</code> to open SQLite and initialise that schema. The generated database lives in <code>var/</code>.',
'Create <code>repositories/book_repo.py</code> for SQL reads, then <code>services/book_service.py</code> for the rule “show books with stock”. Its optional cache lives in <code>infrastructure/cache.py</code>.',
'Create <code>routes/books.py</code> to call the use case. Create <code>main.py</code> to register <code>/api/books</code>, encode JSON and start the HTTP server. In a framework, decorators/router registration would perform this dispatch.',
'Create <code>client/index.html</code>, then <code>src/main.js</code>, <code>pages/books.js</code> and <code>api/books.js</code>. The API helper calls <code>fetch()</code>; the page displays the returned data.',
'Create the <code>__init__.py</code> package markers and run from the project root. Python imports use dotted module paths; JavaScript imports use relative file paths.'
])+'''<h4>Run it</h4><p>Open a terminal in <code>architecture-examples/01-layered-bookshop/</code>:</p>'''+command('python -m server.app.main\n# Open http://127.0.0.1:8000\n# Stop the server with Ctrl+C\npython -m unittest discover -s tests -v')+
'''<p><b>You should see:</b> Dune in the browser, with the zero-stock book excluded. This server serves both the frontend and API on port 8000, so the sample needs neither a separate frontend dev server nor CORS configuration.</p><h4>Follow the real imports</h4><p><code>index.html → main.js → pages/books.js → api/books.js</code>, then HTTP <code>GET /api/books</code>, then <code>main.py → routes/books.py → services/book_service.py → repositories/book_repo.py → db/connection.py</code>. Open each file above and find that connection in its contents.</p><p><b>Try building a change:</b> add a third book in the seed SQL using a new ID, restart, and check whether the service includes it for stock 0 versus stock 1. Then change only the browser list presentation. This separates data, rules and screen changes.</p>''')

block('layers','Build it: put controller, business logic and SQL in their files',
'''<p>Use the <a href="#client-server-files">same working bookshop</a>. These are the backend files, filtered to show the layers. They run in one process; the folder boundaries organise responsibilities.</p>'''+browser('layers',book,'server/app/services/book_service.py',[
'server/app/main.py','server/app/routes/books.py','server/app/services/book_service.py','server/app/repositories/book_repo.py','server/app/db/connection.py','tests/test_books.py'])+
'''<h4>Which file do I edit?</h4><div class="tbl"><table><tr><th>Change to build</th><th>Start here</th></tr><tr><td>Add a new URL or HTTP response</td><td><code>routes/</code> plus registration in <code>main.py</code></td></tr><tr><td>Change which books a user may see</td><td><code>services/</code>; add domain models if rules need them</td></tr><tr><td>Change an SQL query</td><td><code>repositories/</code></td></tr><tr><td>Change connection settings</td><td><code>db/</code> or <code>config/</code></td></tr><tr><td>Change the schema</td><td><code>migrations/</code></td></tr><tr><td>Change page layout</td><td><code>client/src/pages/</code> or <code>components/</code></td></tr></table></div>
<p><b>Why a model folder is optional here:</b> rows are small dictionaries. A larger system might add <code>domain/book.py</code> for business objects and <code>schemas/book_response.py</code> for request/response validation. Create them when those responsibilities exist, rather than putting empty classes in every example.</p><p><b>Common framework names:</b> Laravel often uses <code>app/Http/Controllers</code>, <code>app/Models</code>, <code>routes</code> and <code>resources/views</code>; Django commonly groups <code>models.py</code>, <code>views.py</code> and <code>urls.py</code> within a feature app. Framework naming differs; follow the calls and ownership. Frontend <code>api/</code> helpers are network clients, while backend <code>services/</code> contain use cases.</p>''')

block('monolith','Build it: what moves when one backend becomes separate services?',
'''<p>The first bookshop is one deployable backend even though its source has many folders. This second example has two entry points: books on port 8001 and orders on port 8002. It provides a read-only quote; no payment or order is created.</p>'''+browser('monolith',micro,'services/orders/book_client.py')+
'''<h4>Build order</h4>'''+steps([
'Build <code>services/books/repository.py</code> and <code>services/books/main.py</code>. Start this service and verify <code>GET /books/7</code>.',
'Build <code>services/orders/book_client.py</code>. It requests book data over HTTP instead of importing the books repository.',
'Build <code>orders/service.py</code> for quote rules, then <code>orders/main.py</code> for the incoming <code>POST /quotes</code> endpoint.',
'Start each entry point separately. In a larger system, each service would own its dependency manifest, tests, persistent schema and release/deployment settings. One shared repository is still possible.'
])+command('# Terminal 1, from 02-split-services/\npython -m services.books.main\n# Terminal 2, same project root\npython -m services.orders.main\n# Terminal 3, PowerShell\nInvoke-RestMethod -Method Post -Uri http://127.0.0.1:8002/quotes -ContentType application/json -Body \'{"book_id":7,"quantity":2}\'')+
'''<p><b>Expected:</b> <code>total_cents</code> is 2400. Stop books and repeat: orders reports an unavailable upstream. The important new file is the outbound API client; the important new runtime boundary is the separately running service. In the original monolith, the equivalent connection could be an ordinary Python import/function call.</p>''')

block('events','Build it: a producer folder, a broker adapter and a worker folder',
'''<p>This local example has a producer command and a separately running receipt worker. A small SQLite-backed queue adapter keeps jobs between commands. It deliberately supports one worker; a production broker adds multi-worker claiming, delivery controls and subscriptions.</p>'''+browser('events',queue,'workers/receipt_worker.py')+
'''<h4>Build order</h4>'''+steps([
'Create <code>messaging/broker.py</code> with three operations: publish, get the next job, acknowledge completion. This is the storage/communication boundary.',
'Create <code>app/publish.py</code>. It describes the job and calls the broker; it does not generate the receipt.',
'Create <code>workers/receipt_worker.py</code>. It performs the slow work and acknowledges after success. The folder becomes a running worker only when you start its entry point.'
])+command('# From 03-queue-worker/\npython -m app.publish\npython -m workers.receipt_worker --once\n# Open var/receipts/order-42.txt')+
'''<p><b>Expected:</b> the receipt appears after the worker runs. Without <code>--once</code>, the worker keeps polling. This illustrates a work queue, not a pub/sub implementation. For pub/sub, add event contracts and separate subscriptions/consumer entry points for receipts, analytics and other listeners. Multiple consumers sharing this one pending-job table would need an atomic claiming design first.</p>''')

block('blocks','Build it: where cache, database and deployment settings belong',
'''<p>These are the actual infrastructure-related files from the first bookshop. The database and cache adapters are called by Python. The proxy configuration is consumed by a separate web-server program.</p>'''+browser('blocks',book,'server/app/infrastructure/cache.py',[
'server/app/main.py','server/app/services/book_service.py','server/app/infrastructure/cache.py','server/app/db/connection.py','migrations/001_books.sql','deployment/nginx.example.conf','.gitignore'])+
'''<h4>Build and inspect</h4>'''+steps([
'Run the original bookshop. <code>connection.py</code> creates <code>var/books.sqlite3</code> and initialises the SQL schema.',
'Find the <code>remember()</code> call in <code>book_service.py</code>. The first call loads SQL data; later calls can reuse the cached result for five seconds. The demo cache belongs to one process.',
'Start a second app replica from the same source with <code>python -m server.app.main 8003</code>. There is no second copy of the source tree.',
'Inspect <code>deployment/nginx.example.conf</code>: its upstream lists ports 8000 and 8003; its server listens on 8080. Nginx would read this configuration. This optional configuration has not been executed here.'
])+'''<p><b>Where does a real Redis client go?</b> Usually in <code>infrastructure/cache.py</code> or a similarly named adapter, with connection settings in configuration. Business code requests a cached value through that boundary. The Redis server itself is a separately running process; a folder called <code>redis/</code> does not start one.</p>''')

block('p2p','Build it: one peer package with send and receive entry points',
'''<p>Run the same peer source on two local ports. Each peer software package can send and receive. Addresses are entered manually so you can see the communication path before adding discovery.</p>'''+browser('p2p',peer,'peer/transport.py')+
'''<h4>Build order</h4>'''+steps([
'Define the message format in <code>protocol.py</code>. Both sending and receiving use it.',
'Implement outbound communication in <code>transport.py</code>, the receiver in <code>main.py</code>, and a small send command in <code>send.py</code>.',
'Run two receivers using different ports. Send a message in both directions. A larger app could start sending and receiving together under one UI or entry point.'
])+command('# From 04-peer-demo/, separate terminals\npython -m peer.main --port 8011\npython -m peer.main --port 8012\n# Send from another terminal\npython -m peer.send --to http://127.0.0.1:8012 --text "Hello B"\npython -m peer.send --to http://127.0.0.1:8011 --text "Hello A"')+
'''<p><b>Expected:</b> each receiving terminal prints its message. To grow into file sharing, add <code>discovery.py</code> for locating peers, <code>pieces.py</code> for chunk tracking/verification and <code>storage.py</code> for local persistence. This messaging demo does not implement those features or internet NAT traversal.</p>''')

block('serverless','Build it: handler code and the file that wires its trigger',
'''<p>This example implements a greeting HTTP function. The Python handler can be tested locally. The AWS SAM template shows how a provider connects its URL to the code directory.</p>'''+browser('serverless',function,'template.yaml')+
'''<h4>Build order</h4>'''+steps([
'Write <code>functions/greeting/logic.py</code> as an ordinary function with no cloud event dependency.',
'Write <code>handler.py</code> to read event fields, call the logic and return a status/body.',
'Create <code>events/request.json</code> and the local test. Invoke the handler without deploying anything.',
'Read <code>template.yaml</code>: <code>CodeUri</code> points to the folder; <code>Handler: handler.handler</code> means <code>handler.py</code> → function <code>handler</code>; <code>Events</code> declares <code>GET /greeting</code>.'
])+command('# From 05-serverless-function/ — Python-only check\npython -m unittest discover -s tests -v\n# Optional, after installing SAM CLI and Docker\nsam validate\nsam build\nsam local start-api')+
'''<p><b>Verification:</b> the Python handler test passes. SAM/container execution and cloud deployment have not been run. The template uses Python 3.13 for its cloud runtime. An additional <code>requirements.txt</code> would go within the function code folder if third-party dependencies were needed.</p><p><a href="https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-resource-function.html">AWS SAM function properties</a> · <a href="https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-property-function-api.html">API trigger properties</a></p>''')

block('example','Build it yourself: turn the bookshop layout into the URL shortener',
'''<p>Use the first working project as a structural reference. The URL-shortener implementation is an exercise; the files below describe what you would add or rename.</p><pre class="plain project-tree">shortener/
  client/                       # form and result screen
  server/app/
    main.py                     # register API/redirect paths
    routes/links.py             # parse POST /links and GET /code
    services/link_service.py    # create/resolve short codes
    repositories/link_repo.py  # insert/look up persisted links
    db/connection.py           # database connections
  migrations/001_links.sql     # id, code, target URL
  tests/                       # create, resolve, unknown code
</pre>'''+steps([
'Build schema and repository first. Keep SQL here rather than in the browser or HTTP handler.',
'Add the code-generation/resolution use case in the service. Reuse the base-62 idea shown earlier, while ensuring codes are unique in the database.',
'Map <code>POST /links</code> to creation and <code>GET /code</code> to lookup plus the redirect response.',
'Build a frontend form and API helper. Add tests for saved links, unknown codes and invalid target URLs.',
'When a measured need appears, add cache/worker/proxy files in the locations demonstrated in the other source examples.'
])+'''<p><b>How you know where a feature belongs:</b> ask whether it handles a screen, an incoming request, a business decision, storage, another system, or background processing. That responsibility leads to the folder.</p>''')

orientation='''<div class="project-detail" id="build-understanding"><h3>Read the filesystem, then build through the files</h3><p>Each practical guide now contains an expandable project file browser. Select a file to inspect real code, its responsibility and its imports. Five small source projects are included; the client-server/layers/monolith lessons intentionally share one project so you can see how those choices combine.</p><p><a href="architecture-examples.zip" download>Download all five source examples</a> · <a href="#client-server-files">Start with the working bookshop</a></p><div class="tbl"><table><tr><th>Folder you commonly see</th><th>What goes inside</th></tr><tr><td><code>src/</code> or <code>app/</code></td><td>Application source; the outer name depends on the tools</td></tr><tr><td><code>pages/</code>, <code>components/</code>, <code>views/</code></td><td>Screens, reusable UI pieces or server-rendered templates</td></tr><tr><td><code>routes/</code>, <code>controllers/</code></td><td>Incoming URL/action handlers; parse requests and form responses</td></tr><tr><td><code>services/</code>, <code>domain/</code></td><td>Use cases, business rules and domain objects</td></tr><tr><td><code>repositories/</code>, <code>db/</code>, <code>migrations/</code></td><td>Persistence queries, connections and schema changes</td></tr><tr><td><code>infrastructure/</code>, <code>clients/</code>, <code>messaging/</code></td><td>Adapters for caches, external APIs, brokers and message contracts</td></tr><tr><td><code>workers/</code>, <code>functions/</code></td><td>Background entry points or managed function entry points</td></tr><tr><td><code>config/</code>, <code>deployment/</code></td><td>Runtime settings and instructions for running/deploying processes</td></tr><tr><td><code>tests/</code>, <code>scripts/</code></td><td>Verification and repeatable development/maintenance commands</td></tr><tr><td><code>var/</code>, <code>dist/</code>, <code>build/</code></td><td>Generated data or build outputs; generally excluded from source control as appropriate</td></tr></table></div><p>The examples use explicit Python imports and browser JavaScript so you can see the wiring. A framework often generates entry points or registers routes for you; its conventions change filenames but the responsibilities still need a home.</p></div>'''
if 'id="build-understanding"' in src: src=replace_div(src,'build-understanding',orientation)
else: src=src.replace('<div id="interview-understanding"',orientation+'\n<div id="interview-understanding"',1)

CSS='''/* build-guide styles start */
.source-root { overflow-wrap:anywhere; }
.source-browser { display:grid; grid-template-columns:minmax(165px, .8fr) minmax(0, 2fr); border:1px solid var(--line); border-radius:8px; margin:16px 0; overflow:hidden; }
.source-tree { padding:12px 8px; background:var(--surface); overflow:auto; max-height:650px; min-width:0; font-family:var(--f-mono); font-size:12px; }
.source-folder { margin:0; }
.source-folder summary { cursor:pointer; min-height:36px; padding:6px 0; overflow-wrap:anywhere; }
.source-folder > div { padding-left:10px; border-left:1px solid var(--line); }
.source-file { display:block; width:100%; text-align:left; font:inherit; color:var(--fg); background:transparent; border:0; border-radius:4px; min-height:36px; padding:6px 5px; cursor:pointer; overflow-wrap:anywhere; }
.source-file:hover, .source-file[aria-pressed="true"] { background:var(--accent-soft); color:var(--accent); }
.source-file:focus-visible, .source-folder summary:focus-visible { outline:2px solid var(--accent); outline-offset:-2px; }
.source-panel { min-width:0; padding:12px 16px; border-left:1px solid var(--line); }
.source-panel > p { font-size:14px; }
.source-panel .source-path { color:var(--accent); font-weight:600; overflow-wrap:anywhere; }
.source-code { font-size:12px; white-space:pre-wrap; overflow-wrap:anywhere; max-height:650px; overflow:auto; }
@media(max-width:700px) {
 .source-browser { grid-template-columns:minmax(0,1fr); }
 .source-tree { max-height:330px; }
 .source-file, .source-folder summary { min-height:44px; }
 .source-panel { border-left:0; border-top:1px solid var(--line); padding:10px 12px; }
}
/* build-guide styles end */'''
if '/* build-guide styles start */' in src: src=re.sub(r'/\* build-guide styles start \*/.*?/\* build-guide styles end \*/',lambda _:CSS,src,flags=re.S)
else: src=src.replace('/* ---- phone layout ---- */',CSS+'\n/* ---- phone layout ---- */',1)

JS='''<!-- build-guide script start -->
<script>
(function () {
  document.querySelectorAll('.source-browser').forEach(function (browser) {
    var panel = browser.querySelector('.source-panel');
    browser.querySelectorAll('.source-file').forEach(function (button) {
      button.addEventListener('click', function () {
        var source = document.getElementById(button.dataset.source);
        if (!source) return;
        browser.querySelectorAll('.source-file').forEach(function (peer) { peer.setAttribute('aria-pressed', 'false'); });
        button.setAttribute('aria-pressed', 'true');
        panel.replaceChildren(source.content.cloneNode(true));
      });
    });
  });
})();
</script>
<!-- build-guide script end -->'''
if '<!-- build-guide script start -->' in src: src=re.sub(r'<!-- build-guide script start -->.*?<!-- build-guide script end -->',lambda _:JS,src,flags=re.S)
else: src+='\n'+JS+'\n'
PAGE.write_text('\n'.join(x.rstrip() for x in src.splitlines())+'\n',encoding='utf-8',newline='\n')
with zipfile.ZipFile(ROOT/'architecture-examples.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
    for f in sorted((ROOT/'architecture-examples').rglob('*')):
        if f.is_file() and '__pycache__' not in f.parts and 'var' not in f.parts:
            archive.write(f,f.relative_to(ROOT))
print('Built seven source browsers, eight build guides and the source ZIP.')
