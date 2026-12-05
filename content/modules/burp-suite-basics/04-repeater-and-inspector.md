Intercept is perfect for changing one request as it leaves. But most testing is not one
change — it is *try a value, read the answer, try another value, read the answer*, a dozen
times. Doing that through the browser with Intercept would be slow and clumsy. **Repeater**
is built for exactly this.

## Sending a request to Repeater

Find a request you care about — in **Proxy → HTTP history**, or a request you are holding in
Intercept. **Right-click it** and choose **Send to Repeater**. Then click the **Repeater**
tab.

Repeater shows the request on the left. You can edit any part of it, then press **Send**, and
the server's response appears on the right. Edit again, send again — the request stays put
between sends, so you can change one value at a time and watch how the answer changes. Nothing
touches the browser; you are talking straight to the server.

This loop — **edit, send, read** — is the core of manual web testing:

- Change `id=42` to `id=1` and send. Did a different person's data come back?
- Change `item=sticker` to `item=staff-pass` and send. Did the shop sell it anyway?
- Add a quote `'` to a search term and send. Did the database throw an error?

Each of those is one keystroke and one click in Repeater, and each is a test from a different
module later in this path.

## Inspector and Decoder: reading hidden values

Sites often hide data in plain sight by **encoding** it. The most common is **base64**, which
turns `user=guest` into `dXNlcj1ndWVzdA==`. That is not a secret — it is just a reversible
re-spelling, and Burp reverses it in a click.

- The **Inspector** panel (on the side of the Repeater and Proxy views) breaks a request into
  its parts — query parameters, cookies, headers — and will decode a value for you when you
  click it.
- **Decoder** (a tab in some Burp layouts, or the Inspector's decode action) takes any string
  and decodes or encodes it as base64, URL encoding, hex, and more.

The move you will use again and again:

1. Copy a suspicious value — a cookie, a token — from a request.
2. Decode it (base64, usually). Now you can read what it says, e.g. `user=guest`.
3. Change it — `user=admin`.
4. Encode it back the same way.
5. Drop the new value into the request in Repeater and send.

Remember the lesson hiding inside that trick: **encoding is not encryption.** If a site keeps
something important in a base64 cookie, it has protected nothing — and the Cryptographic
Failures module will make you prove it.

## A note on Intruder

**Intruder** automates a request across a whole list of values — every PIN from 0000 to 9999,
say. The idea is the same as Repeater, but hundreds of times over, and it marks which answers
came back different. Community Edition throttles Intruder to a crawl, so for big runs you will
often script a short loop in the attack box terminal instead. You will meet a brute-force job
like this in the Authentication Failures module.

Now put it to work. The two labs that follow are small on purpose: one for Intercept, one for
Repeater. Capture both flags and the rest of the path will feel familiar.
