"""A08:2025 Software or Data Integrity Failures.

The site puts your role in a cookie and "protects" it with a checksum: role, a dot, and
the MD5 of the role. There is no secret in that checksum, so anyone can compute it for any
role they like and forge a valid-looking admin cookie. A real integrity check needs a
secret the server alone knows (an HMAC). The admin panel holds the flag. One copy runs
per student; the flag arrives in GZCTF_FLAG.
"""

import hashlib
import os
import signal
import sys
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FLAG = os.environ.pop("GZCTF_FLAG", "udsm{no_flag_was_provided}")


def tag(role):
    # The "integrity" tag: just MD5 of the role, with no secret key. Forgeable by anyone.
    return hashlib.md5(role.encode()).hexdigest()


def make_token(role):
    return f"{role}.{tag(role)}"


def role_from(token):
    role, _, mac = token.partition(".")
    if mac and mac == tag(role):  # passes for ANY role, because the attacker can compute tag() too
        return role
    return None


def page(title, body):
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:sans-serif;max-width:42rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}code{{background:#eef3fb;padding:.1rem .3rem;border-radius:4px;overflow-wrap:anywhere}}
.card{{border:1px solid #d7e9f8;border-radius:10px;padding:1rem 1.25rem;background:#f1f6fc}}</style>
</head><body><h1>{title}</h1>{body}</body></html>"""


class Handler(BaseHTTPRequestHandler):
    def token(self):
        jar = SimpleCookie(self.headers.get("Cookie", ""))
        return jar["auth"].value if "auth" in jar else None

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/":
            token = self.token()
            if token is None:
                token = make_token("guest")
                body = (
                    "<p>Signed in as <b>guest</b>. Your role is stored in the <code>auth</code> cookie, "
                    "with a checksum so it cannot be tampered with (the club hopes).</p>"
                    f"<div class='card'><p><code>auth={token}</code></p>"
                    "<p>The <a href='/panel'>admin panel</a> is for admins only.</p></div>"
                )
                self.send_response(200)
                self.send_header("Set-Cookie", f"auth={token}; Path=/")
                return self.finish_body(body, "Club portal")
            role = role_from(token)
            return self.reply(200, page("Club portal", f"<p>Your role reads as <b>{role}</b>. "
                                        "Try the <a href='/panel'>admin panel</a>.</p>"))
        if path == "/panel":
            role = role_from(self.token() or "")
            if role == "admin":
                return self.reply(200, page("Admin panel", f"<div class='card'><p>Flag: <code>{FLAG}</code></p></div>"))
            return self.reply(403, page("Admin panel", f"<p>Admins only. Your role reads as <b>{role}</b>.</p>"))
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
