Every website you visit is a conversation. Your browser sends a **request** ("give me the
shop page", "log me in with this password"), and the server sends a **response** back. The
browser hides that conversation and shows you only the finished page. For security testing,
the conversation is exactly what you want to see — and change.

**Burp Suite** is a tool that sits in the middle of that conversation. Your browser sends
its requests to Burp, Burp passes them on to the website, and the website's responses come
back through Burp to your browser. Nothing about the page looks different, but now every
request and response passes across your desk on the way, where you can read it, pause it,
edit it, or send it again. A tool that sits in the middle of web traffic like this is
called a **proxy**.

## Why a proxy changes everything

A web page can hide things from *you*, the person looking at the screen, but it cannot hide
them from the request. Consider a "Buy" button. The page may show you a friendly button,
but when you click it the browser sends a plain request like:

```
POST /buy HTTP/1.1
Host: target
Content-Type: application/x-www-form-urlencoded

item=sticker&price=5
```

The server reads that request and acts on it. If you can see and change the request before
it leaves, you are no longer limited to what the page *offered*. Maybe you change `price=5`
to `price=1`. Maybe you change `item=sticker` to `item=staff-pass`. The page never gave you
those choices — but the server will answer the request all the same, because the server
trusts what arrives, not what the page displayed.

That single idea — **the client cannot be trusted, because the user controls every byte it
sends** — is behind a large share of the OWASP Top 10. Burp is how you put that idea to work.

## What Burp is made of

Burp Suite comes in a free **Community Edition**, which is the one in your attack box, and a
paid Professional edition. Community has everything this path needs. Inside Burp are several
tools; you will live in these four:

- **Proxy** — the heart of it. It records every request and response, and can pause ("intercept")
  a request so you can edit it before it continues.
- **Repeater** — takes one request and lets you send it over and over, changing it each time,
  without touching the browser. This is where most manual testing happens.
- **Target** — a tidy map of the site: every page and endpoint Burp has seen.
- **Inspector / Decoder** — small helpers that decode and re-encode values (base64, URL
  encoding, and so on), which you will need the moment a site hides data in a cookie.

There is also **Intruder**, for sending hundreds of automated requests (useful for guessing
PINs or passwords). Community Edition deliberately slows Intruder down, so for large jobs
you will often use a short terminal loop instead — but the idea is the same.

The next sections open Burp in your attack box, watch real traffic flow through it, and then
turn you loose on two machines.
