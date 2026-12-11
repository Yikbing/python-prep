# Layered bookshop

Requires Python 3.10+. Open a terminal in this folder.

Run: `python -m server.app.main`

Visit http://127.0.0.1:8000. The page should list Dune; the zero-stock book is filtered out.

Tests: `python -m unittest discover -s tests -v`

This combines client-server communication, backend layers and a monolithic backend. The Python server serves both the static frontend and the JSON API. It is a local teaching server.

Add a new book rule in services; a SQL query in repositories; an API mapping in routes/main; a screen in client/src/pages. Run from this root so Python can resolve the server package.

Data is generated in var/. The cache is process-local and expires after five seconds. There is no write endpoint, login or stock reservation in this read-only example.

Optional second replica: `python -m server.app.main 8003`. Both commands use the same source. deployment/nginx.example.conf shows how a separately installed Nginx could route port 8080 to the two replicas; that configuration is illustrative and has not been executed here.
