"""A03:2025 Software Supply Chain Failures.

The club site updates itself from a "feed". It applies whatever the feed says without
checking that the feed is the real, signed one, so pointing it at an untrusted feed lets
that feed's content in. The official feed is signed and safe; an attacker-run feed is
not. To keep the lab offline, both feeds are served by this same app -- in the real world
the rogue feed would live on the attacker's own server. One copy runs per student; the
flag arrives in GZCTF_FLAG.
"""

import os
import signal
import sys
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

FLAG = os.environ.pop("GZCTF_FLAG", "udsm{no_flag_was_provided}")

# Two feeds this app can read. Only "official" is signed by the club. The updater below
# never checks the signature, so it will apply "rogue" just as readily.
FEEDS = {
    "official": {"version": "1.0", "signed": True, "note": "Club site, current and signed."},
    "rogue": {"version": "9.9", "signed": False, "note": f"Rogue build. {FLAG}"},
}


def page(title, body):
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:sans-serif;max-width:42rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}code,pre{{background:#eef3fb;padding:.1rem .3rem;border-radius:4px}}
.card{{border:1px solid #d7e9f8;border-radius:10px;padding:1rem 1.25rem;background:#f1f6fc}}</style>
</head><body><h1>{title}</h1>{body}</body></html>"""


HOME = """<p>UDSM Club site, version <b>1.0</b>.</p>
<div class="card">
<p>This site checks for updates from a feed. The updater reads the feed named in the
<code>feed</code> value and applies it:</p>
<p><a href="/update?feed=official">/update?feed=official</a></p>
<p>Updates should only ever come from the signed <code>official</code> feed. The updater,
though, applies <em>any</em> feed it is told to read and never checks the signature.</p>
</div>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path == "/":
            return self.reply(200, page("Club site", HOME))
        if path == "/update":
            feed = parse_qs(query).get("feed", ["official"])[0]
            if feed not in FEEDS:
                return self.reply(404, page("Update", f"<p>No feed named <b>{escape(feed)}</b>.</p>"))
            info = FEEDS[feed]
            # The bug: it applies the feed without verifying the signature or that the feed
            # is the official one. Untrusted content is trusted as if it were the real build.
            body = (
                f"<div class='card'><p>Applied update from feed <b>{escape(feed)}</b>, "
                f"version {info['version']} (signed: {info['signed']}).</p>"
                f"<p>{escape(info['note'])}</p></div>"
            )
            return self.reply(200, page("Update applied", body))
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
