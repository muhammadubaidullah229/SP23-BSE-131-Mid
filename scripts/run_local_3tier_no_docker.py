"""
Local 3-tier preview runner (without Docker):
Serves frontend/ static files on http://localhost:8080 and proxies /api/* and /health
to the Flask backend running on http://127.0.0.1:5000.
"""
import os
import sys
import threading
import urllib.request
import urllib.error
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FRONTEND_DIR = os.path.join(ROOT_DIR, 'frontend')
BACKEND_DIR = os.path.join(ROOT_DIR, 'backend')
BACKEND_URL = 'http://127.0.0.1:5000'


class ProxyFrontendHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=FRONTEND_DIR, **kwargs)

    def _should_proxy(self):
        return self.path.startswith('/api/') or self.path == '/health' or self.path.startswith('/health?')

    def _proxy(self):
        target = BACKEND_URL + self.path
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else None

        headers = {}
        for k in ('Content-Type', 'Authorization', 'Cookie', 'Accept'):
            if k in self.headers:
                headers[k] = self.headers[k]

        req = urllib.request.Request(target, data=body, headers=headers, method=self.command)
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
                self.send_response(resp.status)
                for hk, hv in resp.getheaders():
                    if hk.lower() not in ('transfer-encoding', 'connection'):
                        self.send_header(hk, hv)
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            data = e.read()
            self.send_response(e.code)
            self.send_header('Content-Type', e.headers.get('Content-Type', 'application/json'))
            self.end_headers()
            self.wfile.write(data)

    def do_GET(self):
        if self._should_proxy():
            self._proxy()
        else:
            super().do_GET()

    def do_POST(self):
        self._proxy()

    def do_PUT(self):
        self._proxy()

    def do_PATCH(self):
        self._proxy()

    def do_DELETE(self):
        self._proxy()

    def log_message(self, format, *args):
        pass


def start_backend():
    sys.path.insert(0, BACKEND_DIR)
    from app import create_app
    app = create_app()
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)


if __name__ == '__main__':
    t = threading.Thread(target=start_backend, daemon=True)
    t.start()
    print("EduCore Local 3-Tier Server running:")
    print("  Frontend : http://localhost:8080")
    print("  Backend  : http://127.0.0.1:5000")
    server = ThreadingHTTPServer(('127.0.0.1', 8080), ProxyFrontendHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
