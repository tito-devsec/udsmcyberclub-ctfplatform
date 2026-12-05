The single most useful thing Burp does is **pause a request in mid-air** so you can change it
before the server ever sees it. This is **Intercept**.

## Turning Intercept on and off

Go to **Proxy → Intercept**. There is a button that reads either **Intercept is on** or
**Intercept is off**. Click it to toggle.

- **Intercept off** (the normal state): traffic flows straight through, and everything is
  still recorded in HTTP history. Browse the site freely like this.
- **Intercept on**: the next request your browser makes is caught and held. Burp shows you
  the raw request and waits. Nothing continues until you decide.

When a request is held, you have three choices:

- **Forward** — send it on, exactly as shown, or after you have edited it.
- **Drop** — throw it away; the server never receives it.
- Toggle Intercept back off — let this and all following requests through.

## Editing a held request

While a request is held, the big panel shows it as plain text, and **you can click into that
text and change it**. Change a form value, a header, a path — anything. When you press
**Forward**, Burp sends your edited version. The server cannot tell the difference between a
request you crafted and one a browser made; to the server, bytes are bytes.

A held POST looks like this, and every part of it is yours to edit:

```
POST /door HTTP/1.1
Host: target
Content-Type: application/x-www-form-urlencoded
Content-Length: 10

role=guest
```

Change `role=guest` to `role=admin`, press **Forward**, and the server receives `role=admin`.
(If you change the length of the body, Burp fixes the `Content-Length` header for you.)

## HTTP history: the recording

**Proxy → HTTP history** lists every request and response, whether or not Intercept was on.
Click any row and you see the full request on one side and the full response on the other.
This is where you *read* traffic — spot a cookie, notice a hidden field, see which endpoint a
button really calls. Intercept is for changing one request on its way out; HTTP history is
for studying what already happened.

A normal workflow in this path:

1. Browse the target with Intercept **off** and watch HTTP history fill up.
2. Find the interesting request (a login, a purchase, a page that shows a secret).
3. Either turn Intercept **on** and repeat the action to edit it live, **or** — more often —
   send that request to **Repeater**, which the next section covers.

In the lab at the end of this module you will catch a request with Intercept and change one
word to walk through a door the page never opened for you.
