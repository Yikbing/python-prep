import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from services.orders.service import quote

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            if self.path != '/quotes':
                status, data = 404, {'error': 'Not found'}
            else:
                request = json.loads(self.rfile.read(int(self.headers.get('Content-Length', '0'))))
                if not isinstance(request, dict):
                    raise ValueError('JSON object required')
                data = quote(request.get('book_id'), request.get('quantity'))
                status = 200
        except HTTPError as error:
            status, data = (404, {'error': 'Book not found'}) if error.code == 404 else (502, {'error': 'Books upstream failed'})
        except (URLError, TimeoutError):
            status, data = 502, {'error': 'Books service unavailable'}
        except (ValueError, TypeError):
            status, data = 400, {'error': 'Invalid quote request'}
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', 8002), Handler).serve_forever()
