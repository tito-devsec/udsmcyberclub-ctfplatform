"""A02:2025 Security Misconfiguration.

An admin panel shipped with debug mode left on and the vendor's default password never
changed. Debug mode prints a verbose banner that gives the defaults away; the default
login then opens the panel and its flag. One copy runs per student; the flag arrives in
GZCTF_FLAG.
"""

import os
import signal
import sys
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

FLAG = os.environ.pop("GZCTF_FLAG", "udsm{no_flag_was_provided}")

# The vendor ships every copy with this account and tells you to change it on first run.
# This copy was never changed -- that is the misconfiguration.
DEFAULT_USER = "admin"
DEFAULT_PASS = "admin"
DEBUG = True  # left on from testing; it should be off in production


def page(title, body):
    banner = ""
    if DEBUG:
        banner = (
            "<pre style='background:#fff3cd;border:1px solid #ffe69c;padding:.6rem 1rem;"
            "border-radius:8px;color:#664d03'>DEBUG=1  PortalAdmin 1.0\n"
            f"first-run default login: {DEFAULT_USER} / {DEFAULT_PASS}  (change this!)\n"
            "config: /etc/portaladmin/portal.conf</pre>"
        )
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:sans-serif;max-width:40rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}input{{padding:.4rem;font-size:1rem}}button{{background:#0864af;color:#fff;border:0;border-radius:6px;padding:.5rem 1rem}}
.card{{border:1px solid #d7e9f8;border-radius:10px;padding:1rem 1.25rem;background:#f1f6fc}}</style>
</head><body><h1>{title}</h1>{banner}{body}</body></html>"""


FORM = """<form method="post" action="/login">
<p><label>Username <input name="username"></label></p>
<p><label>Password <input name="password" type="password"></label></p>
<button>Sign in</button></form>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?", 1)[0] != "/":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))
        self.reply(200, page("PortalAdmin", "<p>Club admin panel. Staff sign in.</p>" + FORM))

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/login":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))
        length = min(int(self.headers.get("Content-Length") or 0), 10_000)
        form = parse_qs(self.rfile.read(length).decode(errors="replace"))
        user = form.get("username", [""])[0]
        password = form.get("password", [""])[0]
        if user == DEFAULT_USER and password == DEFAULT_PASS:
            body = f"<div class='card'><p>Signed in as admin.</p><p>Flag: <code>{FLAG}</code></p></div>"
            return self.reply(200, page("PortalAdmin", body))
        self.reply(401, page("PortalAdmin", f"<p>Wrong login for <b>{escape(user) or '(none)'}</b>.</p>" + FORM))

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
