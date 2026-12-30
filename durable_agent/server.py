from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import sqlite3

from . import runtime, store


def submit(db, path, payload):
    run = payload["run"]
    if not isinstance(run, str):
        raise ValueError("expected run ID")
    if path == "/approve" and type(payload.get("step")) is int:
        return runtime.resume(db, run, approve=payload["step"])
    if path == "/resume":
        return runtime.resume(db, run)
    raise ValueError("invalid command")


class Handler(BaseHTTPRequestHandler):
    timeout = 10

    def do_GET(self):
        if self.path != "/":
            return self.send_error(404)
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            return self.send_error(403)
        from .ui import render
        self.reply(render(self.server.db), "text/html")

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 4096 or self.headers.get_content_type() != "application/json":
                return self.send_error(400)
            if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
                return self.send_error(403)
            c = submit(self.server.db, self.path, json.loads(self.rfile.read(size)))
            self.reply(store.canonical(dict(state=c.kind, result=c.data)), "application/json")
        except (ValueError, KeyError, OSError, sqlite3.Error, TypeError):
            self.send_error(409)

    def reply(self, text, mime):
        body = text.encode("utf-8", "backslashreplace")
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def serve(db, port):
    with HTTPServer(("127.0.0.1", port), Handler) as server:
        server.db = db
        print(server.server_port, flush=True)
        server.serve_forever()
