#!/usr/bin/env python3
"""Goal Dashboard - Turso-backed server"""
import json, os, urllib.request
from http.server import HTTPServer, SimpleHTTPRequestHandler

DIR = os.path.dirname(os.path.abspath(__file__))
TURSO_URL = os.environ.get('TURSO_URL', '').replace('libsql://', 'https://')
TURSO_TOKEN = os.environ.get('TURSO_TOKEN', '')

def turso(sql, args=None):
    stmt = {"sql": sql}
    if args: stmt["args"] = args
    body = json.dumps({"requests": [{"type": "execute", "stmt": stmt}, {"type": "close"}]}).encode()
    req = urllib.request.Request(f"{TURSO_URL}/v2/pipeline", data=body,
        headers={"Authorization": f"Bearer {TURSO_TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

def get_val(key, default):
    res = turso("SELECT value FROM kv WHERE key=?", [{"type": "text", "value": key}])
    rows = res["results"][0]["response"]["result"]["rows"]
    return rows[0][0]["value"] if rows else default

def set_val(key, value):
    turso("INSERT OR REPLACE INTO kv(key,value) VALUES(?,?)",
        [{"type": "text", "value": key}, {"type": "text", "value": value}])

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=DIR, **kw)

    def do_OPTIONS(self):
        self._cors(); self.end_headers()

    def do_GET(self):
        if self.path == '/api/records':
            body = get_val('records', '[]').encode()
            self._cors()
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(body)
        elif self.path == '/api/stats':
            body = get_val('stats', '{"sends":0,"appts":0}').encode()
            self._cors()
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()

    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(n).decode()
        if self.path == '/api/records':
            set_val('records', body)
        elif self.path == '/api/stats':
            set_val('stats', body)
        else:
            self.send_response(404); self.end_headers(); return
        self._cors()
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(b'{"ok":true}')

    def _cors(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def log_message(self, *_): pass

if __name__ == '__main__':
    os.chdir(DIR)
    port = int(os.environ.get('PORT', 8888))
    print(f'Goal Dashboard: http://0.0.0.0:{port}')
    HTTPServer(('0.0.0.0', port), Handler).serve_forever()
