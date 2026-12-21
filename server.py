"""Serve only the public resources of SOLO on the loopback interface."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from database import browser_catalog

ROOT = Path(__file__).resolve().parent / "docs"
TYPES = {".html": "text/html; charset=utf-8", ".py": "text/plain; charset=utf-8",
         ".jpg": "image/jpeg", ".js": "application/javascript"}
FILES = {"/" + p.relative_to(ROOT).as_posix(): p for p in ROOT.rglob("*")
         if p.is_file() and p.suffix in TYPES and not p.is_symlink()}
FILES["/"] = ROOT / "index.html"


class Site(BaseHTTPRequestHandler):
    def do_GET(self):
        path = FILES.get(urlsplit(self.path).path)
        if not path:
            self.send_error(404)
            return
        if path == ROOT / "catalog.py":
            data = browser_catalog().encode("utf-8")
        else:
            data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", TYPES[path.suffix])
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Salon-Page", "18")
        self.end_headers()
        if self.command == "GET":
            self.wfile.write(data)

    do_HEAD = do_GET


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8018), Site) as server:
        server.serve_forever()
