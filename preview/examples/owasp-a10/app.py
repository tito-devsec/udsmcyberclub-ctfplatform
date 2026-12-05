"""A10:2025 Mishandling of Exceptional Conditions.

The vault releases its secret only to clearance level 5 or higher, and yours is 1. The
check reads your clearance as a number. The mistake is in what happens when that reading
goes wrong: instead of denying on error, the code's "except" branch lets you in. So a
clearance that is not a number at all throws, and the vault fails open. A safe system
fails closed. One copy runs per student; the flag arrives in GZCTF_FLAG.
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
<style>body{{font-family:sans-serif;max-width:42rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}code{{background:#eef3fb;padding:.1rem .3rem;border-radius:4px}}
.card{{border:1px solid #d7e9f8;border-radius:10px;padding:1rem 1.25rem;background:#f1f6fc}}</style>
</head><body><h1>{title}</h1>{body}</body></html>"""


HOME = """<p>The club vault opens for clearance level <b>5</b> and up. Yours is <b>1</b>.</p>
<div class="card">
<p>Check your access: <a href="/vault?clearance=1">/vault?clearance=1</a></p>
<p>The vault reads your clearance as a number and compares it to 5. Think about what the
code does if the clearance it is given cannot be read as a number at all.</p></div>"""


def may_open(clearance):
    try:
        return int(clearance) >= 5
    except Exception:
        # Mishandled: an unreadable clearance should be denied, but this returns True and
        # the vault opens. The exceptional case fails open instead of closed.
        return True


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path == "/":
            return self.reply(200, page("Club vault", HOME))
        if path == "/vault":
            clearance = parse_qs(query).get("clearance", ["1"])[0]
            if may_open(clearance):
                body = f"<div class='card'><p>Vault open. Flag: <code>{FLAG}</code></p></div>"
                return self.reply(200, page("Club vault", body))
            return self.reply(403, page("Club vault", f"<p>Clearance <b>{escape(clearance)}</b> "
                                        "is below level 5. The vault stays shut.</p>"))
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
