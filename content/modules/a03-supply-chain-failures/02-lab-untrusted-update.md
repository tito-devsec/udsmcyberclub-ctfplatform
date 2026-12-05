Start this section's machine — it answers as `target`.

## The target

A club website, version 1.0, that updates itself from a **feed**. The home page explains that
it reads whatever feed name it is given in the request and applies it, and that updates are
only ever supposed to come from the signed `official` feed.

To keep the lab self-contained and offline, both the real feed and a rogue one are served by
the same machine. In the real world the rogue feed would live on an attacker's own server —
the vulnerability is the same either way: the updater does not check **where the update comes
from or whether it is signed.**

## Walk through it

1. Open `http://target/` and read how updating works.
2. Apply the official update the normal way: visit `/update?feed=official`. It reports version
   1.0, signed — nothing malicious, no flag. This is the safe path.
3. Now point the updater somewhere it should refuse: `/update?feed=rogue`.
4. The updater fetches the rogue feed, sees a "newer" version, and **applies it without
   checking the signature**. The rogue build's content — including the flag — is shown.

## Where the flag is, and why it is reachable

The flag lives in the **rogue feed's content**. We put it there to stand in for whatever an
attacker would deliver through a poisoned update: in a real compromise this would be malicious
code running on the server. Reaching the rogue content *is* the compromise, so that is where
the proof belongs.

It is reachable because the updater decides what to apply from the **feed named in the
request** and never verifies two things it must: that the feed is the genuine, pinned source,
and that its contents carry a valid signature from the club. Because neither check happens,
"an update" and "an attacker's content" are indistinguishable to the app — it trusts both
equally. That is the essence of a supply-chain failure: **untrusted code or content is treated
as trusted** because nothing proved it was safe.

In a real attack the rogue feed would not be a URL you type; it would be a dependency the
attacker had taken over, a typo-named package, or a spoofed update server. The lab shortens
all of that to one visible step so you can see the trust decision fail.

**The fix:** pin the update source so it cannot be redirected, and **verify a signature** on
the update before applying it — accept it only if it was signed by a key you trust. Apply the
same rule to libraries and CDN scripts: pin versions, and check signatures or Subresource
Integrity hashes before use.
