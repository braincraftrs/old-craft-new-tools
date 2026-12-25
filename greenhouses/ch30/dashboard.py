"""The whole dashboard: one page, no framework, works on a phone."""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from store import Store

PAGE = Path(__file__).with_name("page.html")

class Handler(BaseHTTPRequestHandler):
    path_db = "house.db"

    def do_GET(self):
        url = urlparse(self.path)
        ask = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path == "/":
            return self.reply(PAGE.read_bytes(), "text/html")
        store = Store(self.path_db)
        if url.path == "/now":
            data = [dict(zip(("node", "name", "value", "time"), r))
                    for r in store.latest()]
        elif url.path == "/series":
            hours = min(24 * 31, float(ask.get("hours", 48)))
            data = store.series(ask["node"], ask["name"],
                                time.time() - hours * 3600,
                                max(60, int(hours * 12)))
        else:
            return self.send_error(404)
        self.reply(json.dumps(data).encode(), "application/json")

    def reply(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    if len(sys.argv) > 1:
        Handler.path_db = sys.argv[1]
    print("open http://localhost:8080")
    ThreadingHTTPServer(("", 8080), Handler).serve_forever()
