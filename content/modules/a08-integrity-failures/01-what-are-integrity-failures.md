**Integrity** means that data and code have not been **tampered with** and come from a source you
trust. **Software or Data Integrity Failures** is the category for applications that accept data or
code as genuine without actually checking that it is — they trust first and verify never.

This sounds like the Cryptographic Failures module, but it asks a different question:

- **Cryptographic Failures (A04)** is about **confidentiality** — can an attacker *read* the data?
  (A base64 cookie fails because you can read and rewrite it.)
- **Integrity Failures (A08)** is about **tamper-evidence** — can an attacker *change* the data
  without being caught? A value can be fully readable and still safe, *if* the server can detect
  any change to it. Integrity is about catching the change.

## Where integrity fails

- **Editable data the server trusts.** A role, price, or user id in a cookie, hidden field, or
  token, with **no signature** at all — change it freely.
- **A signature that is not really a signature.** The classic trap: "protecting" a value with an
  **unkeyed hash**, like `md5(role)`. A hash with no secret is no proof of origin, because the
  attacker can compute the very same hash for any value they choose. Real tamper-evidence needs a
  secret the attacker does not have.
- **Insecure deserialisation.** Turning attacker-controlled bytes back into program objects, which
  can let an attacker change fields or even run code.
- **Unverified updates and packages** — the supply-chain angle from A03: applying code whose
  signature was never checked.

## The key idea: a tag needs a secret

To prove a value was not changed, the server attaches a tag computed with a **secret key only it
knows** — a **Message Authentication Code (HMAC)**, or a digital signature. On the way back, the
server recomputes the tag with its secret and compares. An attacker who edits the value cannot
produce a matching tag, because they lack the key.

An **unkeyed** hash — `md5(value)`, `sha256(value)` with no secret — fails completely here. The
attacker edits the value *and* recomputes the hash themselves, and the forgery sails through. The
hash proved the data was not *corrupted in transit*; it proved nothing about *who wrote it*.

## How to test for it

1. **Find data the server trusts** — a cookie or token carrying a role, id, or amount.
2. **Is there a tag, and is it keyed?** If a value has a checksum, work out how it is computed. If
   it is just a hash of the data with no secret, you can forge it.
3. **Forge it.** Change the value, recompute the tag the same way (Burp's Inspector, **CyberChef**,
   or a one-line script), and send it. If the server accepts it, integrity is broken.

## How to prevent it

- **Sign trusted data with a server-only secret** (HMAC) and **verify on every receipt** — reject
  anything whose tag does not match. Never use an unkeyed hash as a signature.
- **Prefer keeping trust decisions server-side** so there is nothing to tamper with.
- **Do not deserialise untrusted data** into rich objects; use simple, typed formats and validate.
- **Verify signatures on updates and dependencies** before use.

The lab is the unkeyed-hash trap: a cookie that carries your role plus `md5(role)`, and no secret
anywhere.
