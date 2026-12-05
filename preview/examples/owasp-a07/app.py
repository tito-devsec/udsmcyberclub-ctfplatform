"""A07:2025 Authentication Failures.

The admin account can be reset with a 4-digit PIN. The PIN is random, but the site never
limits how many you may try and never locks the account, so all 10,000 PINs can simply be
tried in turn. This is where Burp Intruder, or a short loop, earns its keep. The right PIN
resets the admin and shows the flag. One copy runs per student; the flag arrives in
GZCTF_FLAG.
"""

import os
import secrets
import signal
import sys
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

FLAG = os.environ.pop("GZCTF_FLAG", "udsm{no_flag_was_provided}")

# A fresh 4-digit PIN each time the machine starts. It is never shown to anyone.
PIN = f"{secrets.randbelow(10000):04d}"


def page(title, body):
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:sans-serif;max-width:42rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}input{{padding:.4rem;font-size:1rem}}button{{background:#0864af;color:#fff;border:0;border-radius:6px;padding:.5rem 1rem}}
.card{{border:1px solid #d7e9f8;border-radius:10px;padding:1rem 1.25rem;background:#f1f6fc}}</style>
</head><body><h1>{title}</h1>{body}</body></html>"""


FORM = """<form method="post" action="/reset">
<p><label>Admin reset PIN <input name="pin" maxlength="4" placeholder="0000"></label></p>
<button>Reset admin</button></form>"""

HOME = ("<p>Forgot the admin password? Enter the 4-digit reset PIN that was sent to the club "
        "phone. There is no limit on tries.</p>" + FORM +
        "<p style='color:#5d6d86'>The PIN is one of 0000 to 9999. Nothing slows you down.</p>")


class Handler(BaseHTTPRequestHandler):
    # Keep the connection open between tries, so a brute-force sweep runs over one socket.
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        if self.path.split("?", 1)[0] != "/":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))
        self.reply(200, page("Admin reset", HOME))

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/reset":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))
        length = min(int(self.headers.get("Content-Length") or 0), 10_000)
        form = parse_qs(self.rfile.read(length).decode(errors="replace"))
        pin = form.get("pin", [""])[0].strip()
        # The bug: no rate limit, no lockout, no delay. Every guess is answered the same way.
        if pin == PIN:
            body = f"<div class='card'><p>Admin reset. You are in.</p><p>Flag: <code>{FLAG}</code></p></div>"
            return self.reply(200, page("Reset complete", body))
        self.reply(401, page("Admin reset", f"<p>PIN <b>{escape(pin) or '(empty)'}</b> is wrong.</p>" + FORM))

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
