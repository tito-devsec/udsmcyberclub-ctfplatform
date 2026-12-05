"""A01:2025 Broken Access Control.

The club's receipt page shows "your" receipt by its number. It never checks that the
number belongs to you, so changing the number in the URL shows anyone's receipt. The
club president's receipt (number 1) carries the flag. One copy runs per student; the
flag arrives in GZCTF_FLAG.
"""

import os
import signal
import sys
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

FLAG = os.environ.pop("GZCTF_FLAG", "udsm{no_flag_was_provided}")

YOU = 42
RECEIPTS = {
    1: ("admin", f"Club president. Private receipt note: {FLAG}"),
    2: ("neema", "Workshop lead. Paid for the Friday Linux session snacks."),
    3: ("baraka", "Treasurer. Collected this term's membership fees."),
    YOU: ("guest", "Your receipt. You paid 5 coins for a club sticker."),
}


def page(title, body):
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:sans-serif;max-width:40rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}.card{{border:1px solid #d7e9f8;border-radius:10px;padding:1rem 1.25rem;background:#f1f6fc}}</style>
</head><body><p>Signed in as <b>guest</b> &middot; <a href="/receipt?id={YOU}">My receipt</a></p>
<h1>{title}</h1>{body}</body></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path == "/":
            self.send_response(302)
            self.send_header("Location", f"/receipt?id={YOU}")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if path != "/receipt":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))
        try:
            rid = int(parse_qs(query).get("id", [""])[0])
        except ValueError:
            return self.reply(400, page("Receipt", "<p>A receipt number looks like <code>?id=42</code>.</p>"))
        if rid not in RECEIPTS:
            return self.reply(404, page("Receipt", "<p>No receipt has that number.</p>"))
        # The bug: it serves whatever receipt number is asked for, with no check that the
        # signed-in guest owns it. Access control that lives only in the link is no control.
        name, note = RECEIPTS[rid]
        body = f"<div class='card'><p>Receipt #{rid} &middot; account <b>{escape(name)}</b></p><p>{escape(note)}</p></div>"
        self.reply(200, page(f"{name}'s receipt", body))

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
