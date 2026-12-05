"""Burp lab 1: intercept and change a request.

A tiny site where the browser tells the server "I am a guest" inside the request. The
page gives you no way to become an admin. The point of the lab is to catch the request
in Burp's Proxy while it is in flight and change that one word before it reaches the
server. One copy runs per student; the flag arrives in GZCTF_FLAG.
"""

import os
import signal
import sys
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

FLAG = os.environ.pop("GZCTF_FLAG", "udsm{no_flag_was_provided}")


def page(title, body):
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:sans-serif;max-width:40rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}.card{{border:1px solid #d7e9f8;border-radius:10px;padding:1rem 1.25rem;background:#f1f6fc}}
button{{background:#0864af;color:#fff;border:0;border-radius:6px;padding:.5rem 1rem;font-size:1rem}}</style>
</head><body><h1>{title}</h1>{body}</body></html>"""


HOME = """<p>Welcome to the UDSM Cyber Club staff door. The club keeps one notice behind it
that only staff may read.</p>
<div class="card">
<p>Your browser signs every visit as a <b>guest</b>. The button below opens the staff door
and sends your role with it.</p>
<form method="post" action="/door">
<input type="hidden" name="role" value="guest">
<button>Open the staff door</button>
</form>
</div>
<p style="color:#5d6d86">There is no "become staff" button on purpose. Catch this request in
Burp's Proxy and change the role to <code>admin</code> before it is sent.</p>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?", 1)[0] != "/":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))
        self.reply(200, page("Staff door", HOME))

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/door":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))

        length = min(int(self.headers.get("Content-Length") or 0), 10_000)
        form = parse_qs(self.rfile.read(length).decode(errors="replace"))
        # The server trusts whatever role the request carries. It never checks it against a
        # real account, so a role of "admin" in the request is treated as an admin.
        role = form.get("role", [""])[0]

        if role == "admin":
            body = f"<div class='card'><p>The door opens. Staff notice:</p><p>Flag: <code>{FLAG}</code></p></div>"
            return self.reply(200, page("Welcome, staff", body))
        body = (
            f"<p>The door stays shut for role <b>{escape(role) or '(none)'}</b>.</p>"
            "<p><a href='/'>Back</a></p>"
        )
        self.reply(403, page("Staff door", body))

    def reply(self, status, body):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass  # keep the container log quiet


signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
ThreadingHTTPServer(("", 80), Handler).serve_forever()
