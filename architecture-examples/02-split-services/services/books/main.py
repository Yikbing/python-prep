import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from services.books.repository import find

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            prefix, book_id = self.path.rsplit('/', 1)
            book = find(int(book_id)) if prefix == '/books' else None
        except ValueError:
            book = None
        body = json.dumps(book or {'error': 'Book not found'}).encode()
        self.send_response(200 if book else 404)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', 8001), Handler).serve_forever()
