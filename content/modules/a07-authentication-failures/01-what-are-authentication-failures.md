**Authentication** is how an application proves you are who you claim to be — the login, the
password reset, the session that keeps you logged in. **Authentication Failures** is the category
for all the ways that proof can be fooled: weak passwords, logins with no brake on guessing,
flimsy "forgot password" flows, and sessions that can be stolen or predicted.

## Where authentication breaks

- **Weak, default, or breached passwords.** `admin`, `Password1`, or a password already leaked in
  a past breach. Attackers try lists of these first (**credential stuffing** and **password
  spraying**).
- **No limit on guessing.** If the login or a reset accepts unlimited attempts with no delay and
  no lockout, an attacker can simply try every possibility — especially deadly against short
  numeric codes.
- **Weak credential recovery.** "Security questions" whose answers are public, or reset **codes**
  that are short, predictable, or never expire.
- **Poor session management.** Session ids that are guessable or sequential, sent over HTTP,
  never expiring, or not invalidated at logout.
- **No multi-factor authentication**, so a single leaked password is the whole defence.

## How to test for it

1. **Try the obvious passwords.** Default and common ones (`admin`/`admin`, `admin`/`password`)
   are a real-world win far too often.
2. **Count the attempts.** Send several wrong logins or reset codes. Are you ever slowed,
   blocked, or locked out? If not, the door is open to automation.
3. **Attack the reset flow.** How long is the reset code? Is it random? Does it expire? A 4-digit
   PIN with no rate limit is only 10,000 possibilities — trivial to exhaust.
4. **Look at the session.** Is the session id long and random, or short and guessable? Does it
   change on login and vanish on logout?

The tool for the guessing attacks is automation. **Burp Intruder** sweeps a request across a list
of values and flags the one response that differs; Community Edition throttles it, so for large
ranges a short loop in the attack-box terminal is faster:

```bash
for pin in $(seq -w 0 9999); do
  curl -s -o /dev/null -w "%{http_code} $pin\n" \
    --data "pin=$pin" http://target/reset | grep -v '^401'
done
```

(**hydra**, also in the box, is the dedicated login brute-forcer.)

## How to prevent it

- **Rate-limit and lock out** after a few failures, and add delays — this alone kills brute force.
- **Require strong passwords** and check them against breach lists; block known-weak ones.
- **Add multi-factor authentication** so a password alone is not enough.
- **Make reset tokens long, random, single-use, and short-lived**, and never use guessable
  "knowledge" questions.
- **Manage sessions properly:** long random ids, rotate on login, expire on logout and after
  inactivity, always over HTTPS.

The lab is the clearest version: an admin reset guarded by a 4-digit PIN with no rate limit at
all, waiting to be brute-forced.
