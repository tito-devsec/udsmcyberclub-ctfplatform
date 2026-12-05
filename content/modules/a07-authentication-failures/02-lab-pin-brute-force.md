Start this section's machine — it answers as `target`.

## The target

An admin password-reset page. It asks for the **4-digit reset PIN** that was supposedly sent to
the club phone. You do not have the PIN — but the page tells you plainly that there is **no limit
on tries**, and a 4-digit PIN is only 10,000 possibilities.

## Walk through it

This is a brute force: try every PIN until one works. Two ways to do it from your attack box.

**With a terminal loop** (fastest here):

```bash
for pin in $(seq -w 0 9999); do
  code=$(curl -s -o /dev/null -w "%{http_code}" --data "pin=$pin" http://target/reset)
  if [ "$code" != "401" ]; then echo "PIN is $pin"; break; fi
done
```

A wrong PIN returns `401`; the correct one returns `200`, so the loop stops on the first
non-401. Then open `http://target/reset` and submit that PIN to see the flag — or read the body
the loop received.

**With Burp Intruder:** capture the `POST /reset` request, send it to Intruder, mark the `pin`
value as the payload position, and use a numbers payload from 0000 to 9999. Start the attack and
sort the results by response length or status — the one that differs is your PIN. (Community
Edition throttles Intruder, so the loop above will usually finish first.)

Either way, one PIN resets the admin account and reveals the flag.

## Where the flag is, and why it is reachable

The flag is what you see **after the admin reset succeeds** — it stands in for the account takeover
a successful reset gives you. We put it behind the reset because that is the real prize of
beating authentication: control of the admin account.

It is reachable because of two failures working together:

- **No rate limiting and no lockout.** The page answers every guess instantly and never blocks
  you, so nothing stops a script from trying all of them.
- **A tiny keyspace.** A 4-digit PIN is only 10,000 values — a few seconds of guessing. Even a
  perfect no-limit login is in trouble when the secret is this small.

Remove either failure and the attack falls apart: a longer, random token makes exhaustion
hopeless, and rate-limiting or lockout stops the sweep after a handful of tries. Authentication
is only as strong as the number of guesses an attacker is allowed and the size of the secret
they must guess.

**The fix:** **rate-limit** reset and login attempts and **lock out** after a few failures; make
the reset token **long, random, single-use, and short-lived** (not a 4-digit PIN); and add
**multi-factor authentication** so a single guessed or stolen factor is never enough on its own.
