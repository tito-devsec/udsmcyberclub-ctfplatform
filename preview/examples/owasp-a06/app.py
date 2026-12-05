"""A06:2025 Insecure Design.

Every single line here works exactly as written. The flaw is in the design: the order
total is price times quantity, and nobody ever decided what a negative quantity should
mean. Order a negative quantity and the "total" is negative, so instead of charging you
it pays you -- enough to afford the flag item. This is a missing abuse-case, not a typo.
One copy runs per student; the flag arrives in GZCTF_FLAG.
"""

import os
import signal
import sys
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

FLAG = os.environ.pop("GZCTF_FLAG", "udsm{no_flag_was_provided}")

PRICES = {"sticker": 5, "flag": 1000}
# A real app would keep this per session; one container is one student, so a module global is fine.
balance = {"coins": 10}


def page(title, body):
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:sans-serif;max-width:42rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}input,select{{padding:.4rem;font-size:1rem}}button{{background:#0864af;color:#fff;border:0;border-radius:6px;padding:.5rem 1rem}}
.card{{border:1px solid #d7e9f8;border-radius:10px;padding:1rem 1.25rem;background:#f1f6fc}}</style>
</head><body><h1>{title}</h1>{body}</body></html>"""


def shop():
    return f"""<p>Your balance: <b>{balance['coins']} coins</b></p>
<div class="card">
<form method="post" action="/order">
<p><label>Item
<select name="item"><option value="sticker">Club sticker (5 coins)</option>
<option value="flag">The flag (1000 coins)</option></select></label></p>
<p><label>Quantity <input name="quantity" value="1" size="6"></label></p>
<button>Place order</button></form></div>
<p style="color:#5d6d86">The shop only expected normal orders. Think about what the total
becomes if the quantity is not a normal number.</p>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?", 1)[0] != "/":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))
        self.reply(200, page("Club shop", shop()))

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/order":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))
        length = min(int(self.headers.get("Content-Length") or 0), 10_000)
        form = parse_qs(self.rfile.read(length).decode(errors="replace"))
        item = form.get("item", [""])[0]
        if item not in PRICES:
            return self.reply(400, page("Club shop", "<p>No such item.</p>" + shop()))
        try:
            qty = int(form.get("quantity", [""])[0])
        except ValueError:
            return self.reply(400, page("Club shop", "<p>Quantity must be a whole number.</p>" + shop()))

        # The design flaw: total = price * qty, with no rule that qty must be positive.
        total = PRICES[item] * qty
        if total > balance["coins"]:
            msg = f"<p>That costs {total} coins and you have {balance['coins']}.</p>"
            return self.reply(402, page("Club shop", msg + shop()))

        balance["coins"] -= total  # a negative total gives coins back
        if item == "flag" and qty >= 1:
            body = f"<div class='card'><p>Order placed. Flag: <code>{FLAG}</code></p></div>"
            return self.reply(200, page("Thank you", body))
        self.reply(200, page("Thank you", f"<p>Order placed for {qty} x {escape(item)}.</p>" + shop()))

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
