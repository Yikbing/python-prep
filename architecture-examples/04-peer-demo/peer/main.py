import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from peer.protocol import validate

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != '/messages':
            self.send_error(404)
            return
        try:
            message = validate(json.loads(self.rfile.read(int(self.headers.get('Content-Length', '0')))))
        except (ValueError, TypeError):
            self.send_error(400)
            return
        print('Received:', message['text'], flush=True)
        self.send_response(204)
        self.end_headers()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, required=True)
    args = parser.parse_args()
    ThreadingHTTPServer(('127.0.0.1', args.port), Handler).serve_forever()
