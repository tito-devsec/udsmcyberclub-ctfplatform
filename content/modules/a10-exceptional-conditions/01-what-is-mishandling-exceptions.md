Programs spend most of their time on the expected case. Security often lives in the **unexpected**
one — the empty field, the letter where a number should be, the value a thousand times too large,
the database that is briefly down. **Mishandling of Exceptional Conditions**, new to the 2025 Top
10, is the risk that an application fails to **prevent, detect, or respond to** these unusual
situations, and so slips into a state its author never intended — sometimes an insecure one.

There are three ways it goes wrong, and an app can suffer any or all:

1. It does not **prevent** the unusual situation (no input validation, no guard).
2. It does not **detect** it as it happens (no check, no caught exception).
3. It responds **poorly or not at all** afterwards (a crash, a leak, or — worst — carrying on as
   if nothing happened).

## Why it is a security problem

- **Fail-open instead of fail-closed.** This is the dangerous one. When a security check hits an
  error, what should it do? A safe system **fails closed** — on any doubt, deny. A mishandled one
  **fails open** — the `except` branch, or a skipped check, ends up *granting* access. An attacker
  who can force an error walks straight through.
- **Information leakage.** An unhandled exception often dumps a **stack trace**, file paths,
  queries, or configuration to the user — a gift to an attacker, and itself a misconfiguration (A02).
- **Denial of service.** Input that reliably crashes the app lets an attacker take it down.
- **Inconsistent state.** An operation that fails halfway — money moved but not recorded, a file
  written but not registered — can leave data in a contradictory, exploitable state.

## How to test for it

The method is to **feed the unexpected** and watch what breaks:

1. **Wrong type:** a word where a number is expected, a number where text is expected.
2. **Empty, missing, or null:** leave a field blank, drop a parameter, send a null byte.
3. **Extremes:** a huge number, a negative, a zero, an enormous string.
4. **Malformed structure:** broken JSON, an unclosed value, odd encodings.

Then read the result carefully. A stack trace is a finding. A crash is a finding. But the sharpest
question is: **did the error make the app *more* permissive?** Did a check that should have denied
you instead let you through because something threw? Sending these with **Burp Repeater** — and, at
scale, **fuzzing** tools — is how you find it.

## How to prevent it

- **Validate input early** and reject anything that is not exactly what you expect, before it
  reaches sensitive logic.
- **Handle exceptions where they occur**, specifically, not with one broad catch-all far away that
  hides the cause.
- **Fail closed.** On any error inside a security decision, **deny** — never let the error path
  grant access.
- **Show users a plain, generic error** and log the detail privately; never leak internals.
- **Keep operations atomic**, so a half-finished action cannot leave an inconsistent state.

The lab is the fail-open trap in its purest form: a vault whose access check, when it cannot read
your clearance, lets you in.
