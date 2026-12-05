Start this section's machine — it answers as `target`.

## The target

A club portal that signs you in as **guest** and stores your role in an `auth` cookie — but this
time the cookie has a **checksum** attached, so it looks tamper-proof. The cookie is of the form:

```
auth=<role>.<tag>
```

for example `auth=guest.<something>`. An admin panel at `/panel` holds the flag.

## Walk through it

1. Open `http://target/`. Read the `auth` cookie it sets. You will see your role, a dot, and a
   32-character hex tag — for `guest`, the tag is `084e0343a0486ff05530df6c705c8bb4`.
2. Work out how the tag is made. 32 hex characters is the length of an **MD5** hash. Test the
   obvious guess — is the tag simply `md5(role)`?

   ```bash
   echo -n guest | md5sum
   # 084e0343a0486ff05530df6c705c8bb4  -> matches the tag exactly
   ```

   It matches. So the "integrity" tag is just `md5` of the role, with **no secret key**.

3. Since nothing secret goes into the tag, you can compute a valid tag for **any** role yourself.
   Forge an admin cookie:

   ```bash
   echo -n admin | md5sum
   # 21232f297a57a5a743894a0e4a801fc3
   ```

   giving `auth=admin.21232f297a57a5a743894a0e4a801fc3`.

4. Send it to the admin panel — in Burp's Repeater, replace the `auth` cookie on a request to
   `/panel`; or from the box:

   ```bash
   curl -H 'Cookie: auth=admin.21232f297a57a5a743894a0e4a801fc3' http://target/panel
   ```

The server checks the tag, finds it valid, reads your role as **admin**, and shows the flag.

## Where the flag is, and why it is reachable

The flag is in the **admin panel**, released only when the server reads your role as admin. We
placed it behind a role check with a checksum so the lab proves a sharper point than A04 did: even
*with* a tag, the data was forgeable.

It is reachable because the tag is an **unkeyed hash**. A checksum is only tamper-evident if the
attacker cannot recompute it — which requires a **secret the server alone knows**. Here the tag is
`md5(role)` with no secret, so you compute the correct tag for `admin` exactly the way the server
does. The checksum caught accidental corruption, but it proved nothing about *who* set the value,
which is the whole point of an integrity check.

Compare this with the Cryptographic Failures lab: there the cookie had no protection at all and you
simply read and rewrote it. Here the developer *added* protection — and still failed, because they
used a hash where they needed a **keyed** signature. "I hashed it" is not "I signed it."

**The fix:** tag trusted data with an **HMAC** (or a digital signature) using a secret key the
server never reveals, and verify that tag on every request — reject anything that does not match.
Better still, keep the role in a server-side session and look it up, so there is no client-side
value to forge in the first place.
