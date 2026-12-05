**Access control** is the part of an application that decides *who may do what*: who can read
this receipt, edit that profile, or reach the admin page. When those decisions are missing,
weak, or made in the wrong place, you have **Broken Access Control** — and it sits at number
one on the OWASP Top 10 because it is both extremely common and directly damaging. A single
missing check can expose every user's data.

First, two words that are easy to confuse:

- **Authentication** is *proving who you are* — logging in. ("You are guest.")
- **Authorisation** (access control) is *what you are allowed to do* once you are known.
  ("Guest may read their own receipt, but not the president's.")

Broken Access Control is a failure of the second one. You are correctly logged in as
yourself; the application simply fails to stop you from acting outside your permissions.

## The common shapes it takes

- **Insecure Direct Object Reference (IDOR).** The app shows an item by an identifier in the
  request — `?id=42`, `/invoice/42` — and never checks that the item belongs to you. Change
  the number and you see someone else's. This is the most common form by far.
- **Force browsing.** A page or action is hidden from your menu but not actually protected.
  Typing `/admin` or `/admin/export` straight into the address bar reaches it anyway.
- **Missing function-level checks.** The app hides the *Delete user* button from non-admins,
  but the `POST /admin/delete` endpoint behind it never re-checks your role, so anyone who
  sends that request runs it.
- **Parameter / metadata tampering.** A role, user id, or `isAdmin=false` travels in a form
  field, cookie, or token that the user can edit — exactly the staff-door trick from the Burp
  module.

## How to test for it

Think like someone who ignores the interface entirely:

1. **Change every identifier.** Wherever you see `id=`, an order number, a username, or a
   filename in a URL or request, change it to another value — a neighbour's, a lower number,
   `1`, `0`. Does data that is not yours come back?
2. **Visit what is not linked.** Try `/admin`, `/admin/users`, `/export`, `/backup` directly.
   Hidden is not protected.
3. **Replay privileged actions as a nobody.** Capture an admin's `POST`/`PUT`/`DELETE` request
   and send it from a low-privilege session. Is it still carried out?
4. **Tamper with role data.** If a role or id rides in a field, cookie, or token, change it.

**Burp** is the natural tool here: send a request to **Repeater** and walk the identifier up
and down, or use **Intruder** to sweep a whole range of ids at once and watch which ones
return `200` with real data.

## How to prevent it

- **Deny by default.** Everything is forbidden unless a rule explicitly allows it.
- **Enforce on the server, every time.** Never rely on a hidden button or a disabled field;
  the check must run on the server for every request, not once at login.
- **Check ownership, not just identity.** "Is this receipt *this* user's?" — not merely "is
  someone logged in?"
- **Prefer references the user cannot guess or walk**, and keep access decisions in one shared,
  well-tested place rather than sprinkled through the code.

In the lab you will do the classic move — change a number in a URL and read a document that
was never meant for you.
