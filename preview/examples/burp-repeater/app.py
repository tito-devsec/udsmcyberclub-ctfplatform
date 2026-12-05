"""Burp lab 2: replay and edit a request with Repeater.

A small shop. The page sells one sticker. There is a second item the shop will happily
sell if asked, but no button ever offers it. The lab teaches you to take a real request
from Burp's HTTP history, send it to Repeater, change one value, and send it again and
again without the browser. One copy runs per student; the flag arrives in GZCTF_FLAG.
"""

import os
import signal
import sys
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

FLAG = os.environ.pop("GZCTF_FLAG", "udsm{no_flag_was_provided}")

# The shop knows about two items. Only the sticker is ever shown to a visitor.
ITEMS = {"sticker": "Club sticker", "staff-pass": "Staff pass"}


def page(title, body):
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:sans-serif;max-width:40rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}.card{{border:1px solid #d7e9f8;border-radius:10px;padding:1rem 1.25rem;background:#f1f6fc}}
button{{background:#0864af;color:#fff;border:0;border-radius:6px;padding:.5rem 1rem;font-size:1rem}}</style>
</head><body><h1>{title}</h1>{body}</body></html>"""


HOME = """<p>The club shop is open. Buy a sticker below.</p>
<div class="card">
<form method="post" action="/buy">
<input type="hidden" name="item" value="sticker">
<button>Buy a club sticker</button>
</form>
</div>
<p style="color:#5d6d86">Buy the sticker once with Burp's Proxy on. Then find that POST in
HTTP history, send it to Repeater, and try other item names. Staff carry a different pass.</p>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?", 1)[0] != "/":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))
        self.reply(200, page("Club shop", HOME))

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/buy":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))

        length = min(int(self.headers.get("Content-Length") or 0), 10_000)
        form = parse_qs(self.rfile.read(length).decode(errors="replace"))
        item = form.get("item", [""])[0]

        # The server sells any item it knows, not only the one the page offered. Nothing
        # ties the request to the button a visitor was actually shown.
        if item == "staff-pass":
            body = f"<div class='card'><p>One staff pass, sold.</p><p>Flag: <code>{FLAG}</code></p></div>"
            return self.reply(200, page("Sold", body))
        if item == "sticker":
            return self.reply(200, page("Sold", "<div class='card'><p>One sticker, sold. Enjoy!</p></div>"))
        body = f"<p>The shop does not sell <b>{escape(item) or '(nothing)'}</b>.</p><p><a href='/'>Back</a></p>"
        self.reply(400, page("Club shop", body))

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
