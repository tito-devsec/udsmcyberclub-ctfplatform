"""A05:2025 Injection.

A product search pastes what you type straight into an SQL query. Because your text
becomes part of the query, you can change what the query means and read rows the search
was never meant to return -- including a hidden staff note that holds the flag. A Debug
box under the results shows the exact query, so you can see your input change it. One copy
runs per student; the flag arrives in GZCTF_FLAG.
"""

import os
import signal
import sqlite3
import sys
import threading
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

FLAG = os.environ.pop("GZCTF_FLAG", "udsm{no_flag_was_provided}")

db = sqlite3.connect(":memory:", check_same_thread=False)
db.execute("CREATE TABLE products (name TEXT, note TEXT, hidden INTEGER)")
db.executemany(
    "INSERT INTO products VALUES (?, ?, ?)",
    [
        ("Club sticker", "Blue UDSM Cyber sticker.", 0),
        ("Club hoodie", "Warm, with the club shield.", 0),
        ("Lanyard", "For your student card.", 0),
        ("STAFF NOTE", f"Not for sale. {FLAG}", 1),
    ],
)
db_lock = threading.Lock()


def page(title, body):
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:sans-serif;max-width:42rem;margin:3rem auto;padding:0 1rem;line-height:1.6}}
h1{{color:#0864af}}summary{{color:#888}}input{{padding:.4rem;font-size:1rem;width:60%}}
td{{padding:.3rem 1rem .3rem 0;vertical-align:top}}</style>
</head><body><h1>{title}</h1>{body}</body></html>"""


FORM = """<form method="get" action="/">
<input name="q" placeholder="Search products" autofocus> <button>Search</button></form>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path != "/":
            return self.reply(404, page("Not found", "<p>There is no page here.</p>"))
        q = parse_qs(query).get("q", [""])[0]
        if not q:
            return self.reply(200, page("Club shop search", "<p>Search the club shop.</p>" + FORM))
        # The bug: the search text is concatenated into the SQL instead of being bound as a
        # parameter. Only non-hidden products should ever show, but the query can be rewritten.
        sql = f"SELECT name, note FROM products WHERE name LIKE '%{q}%' AND hidden = 0"
        try:
            with db_lock:
                rows = db.execute(sql).fetchall()
        except sqlite3.Error as error:
            body = f"<p>Database error: {escape(str(error))}</p>" + FORM + debug(sql)
            return self.reply(500, page("Club shop search", body))
        if rows:
            items = "".join(f"<tr><td><b>{escape(n)}</b></td><td>{escape(note)}</td></tr>" for n, note in rows)
            results = f"<table>{items}</table>"
        else:
            results = "<p>Nothing matched.</p>"
        self.reply(200, page("Club shop search", FORM + results + debug(sql)))

    def reply(self, status, body):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def debug(sql):
    return f"<details><summary>Debug: the query that ran</summary><pre>{escape(sql)}</pre></details>"


signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
ThreadingHTTPServer(("", 80), Handler).serve_forever()
