"""A04:2025 Cryptographic Failures.

The site keeps who you are in a cookie that is only base64-encoded, not encrypted or
signed. Base64 is reversible by anyone, so you can decode the cookie, change guest to
admin, encode it again, and send it back. The admin page holds the flag. One copy runs
per student; the flag arrives in GZCTF_FLAG.
"""

import base64
import os
import signal
import sys
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FLAG = os.environ.pop("GZCTF_FLAG", "udsm{no_flag_was_provided}")


def make_cookie(user):
    # "Protecting" the value by base64 only. This hides nothing: it is an encoding, not a cipher.
    return base64.b64encode(f"user={user}".encode()).decode()


def read_cookie(value):
    try:
        text = base64.b64decode(value).decode(errors="replace")
    except Exception:
        return None
    if text.startswith("user="):
        return text[len("user="):]
    return None


def page(title, body):
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:sans-serif;max-width:42rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}code{{background:#eef3fb;padding:.1rem .3rem;border-radius:4px;overflow-wrap:anywhere}}
.card{{border:1px solid #d7e9f8;border-radius:10px;padding:1rem 1.25rem;background:#f1f6fc}}</style>
</head><body><h1>{title}</h1>{body}</body></html>"""


class Handler(BaseHTTPRequestHandler):
    def current_user(self):
        jar = SimpleCookie(self.headers.get("Cookie", ""))
        if "session" in jar:
            return read_cookie(jar["session"].value)
        return None

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/":
            user = self.current_user()
            if user is None:
                cookie = make_cookie("guest")
                body = (
                    "<p>Welcome. We signed you in as <b>guest</b> and set a session cookie.</p>"
                    f"<div class='card'><p>Your <code>session</code> cookie is <code>{cookie}</code>.</p>"
                    "<p>Only the admin may read the club secret at <a href='/secret'>/secret</a>.</p></div>"
                )
                self.send_response(200)
                self.send_header("Set-Cookie", f"session={cookie}; Path=/")
                return self.finish_body(body, "Club portal")
            return self.reply(200, page("Club portal", f"<p>Signed in as <b>{user}</b>. "
                                        "The club secret is at <a href='/secret'>/secret</a>.</p>"))
        if path == "/secret":
            user = self.current_user()
            if user == "admin":
                return self.reply(200, page("Club secret", f"<div class='card'><p>Flag: <code>{FLAG}</code></p></div>"))
            return self.reply(403, page("Club secret", f"<p>Only the admin may read this. You are <b>{user}</b>.</p>"))
        self.reply(404, page("Not found", "<p>There is no page here.</p>"))

    def finish_body(self, body, title):
        data = page(title, body).encode()
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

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
