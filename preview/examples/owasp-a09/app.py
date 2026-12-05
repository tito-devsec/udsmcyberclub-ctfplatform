"""A09:2025 Security Logging & Alerting Failures.

The club site was raided last night and nobody noticed, because the logs are written but
never read and nothing raises an alert. Everything the attacker did is sitting in the
access log in plain sight. Read it, find the one request that should have set off an alarm
-- a successful export using a leaked token -- and replay it to see what was taken. One
copy runs per student; the flag arrives in GZCTF_FLAG.
"""

import os
import secrets
import signal
import sys
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

FLAG = os.environ.pop("GZCTF_FLAG", "udsm{no_flag_was_provided}")

# The token the intruder used. It is random per machine and appears once, in the log.
TOKEN = secrets.token_hex(8)

ACCESS_LOG = f"""197.250.17.4 - - [03/Dec/2026:21:58:02] "GET / HTTP/1.1" 200
197.250.17.4 - - [03/Dec/2026:21:58:05] "GET /shop HTTP/1.1" 200
41.78.64.12 - - [03/Dec/2026:22:01:11] "GET / HTTP/1.1" 200
41.78.64.12 - - [03/Dec/2026:22:01:18] "GET /about HTTP/1.1" 200
10.10.14.9 - - [03/Dec/2026:02:14:30] "GET /admin HTTP/1.1" 404
10.10.14.9 - - [03/Dec/2026:02:14:31] "GET /backup HTTP/1.1" 404
10.10.14.9 - - [03/Dec/2026:02:14:33] "GET /.git/config HTTP/1.1" 404
10.10.14.9 - - [03/Dec/2026:02:14:40] "GET /admin/export HTTP/1.1" 401
10.10.14.9 - - [03/Dec/2026:02:15:02] "GET /admin/export?token={TOKEN} HTTP/1.1" 200
197.250.17.4 - - [03/Dec/2026:22:30:51] "GET /shop HTTP/1.1" 200
41.78.64.12 - - [03/Dec/2026:22:40:09] "GET / HTTP/1.1" 200"""


def page(title, body):
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:sans-serif;max-width:46rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}pre{{background:#0f1826;color:#d7e9f8;padding:1rem;border-radius:8px;overflow-x:auto;font-size:.82rem}}
.card{{border:1px solid #d7e9f8;border-radius:10px;padding:1rem 1.25rem;background:#f1f6fc}}</style>
</head><body><h1>{title}</h1>{body}</body></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path == "/":
            body = ("<p>Something happened last night. The raw access log is at "
                    "<a href='/logs'>/logs</a>. No one was watching it.</p>")
            return self.reply(200, page("Incident", body))
        if path == "/logs":
            return self.reply(200, page("Access log", f"<pre>{escape(ACCESS_LOG)}</pre>"))
        if path == "/admin/export":
            token = parse_qs(query).get("token", [""])[0]
            if token == TOKEN:
                # The request the logs show succeeding. Replaying it exports the member data.
                body = f"<div class='card'><p>Member data export:</p><p><code>{FLAG}</code></p></div>"
                return self.reply(200, page("Export", body))
            return self.reply(401, page("Export", "<p>Missing or wrong export token.</p>"))
        self.reply(404, page("Not found", "<p>There is no page here.</p>"))

    def reply(self, status, body):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
ThreadingHTTPServer(("", 80), Handler).serve_forever()
