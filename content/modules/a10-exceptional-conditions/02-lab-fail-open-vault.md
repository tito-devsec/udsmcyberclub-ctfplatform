Start this section's machine — it answers as `target`.

## The target

A club vault that opens only for **clearance level 5 or higher**. Yours is level **1**. The page
tells you it reads your clearance as a number and compares it to 5 — and invites you to think about
what happens if the clearance it is given is not a number at all.

## Walk through it

1. Open `http://target/`. Check your access the normal way: `/vault?clearance=1`. Denied — 1 is
   below 5, exactly as expected.
2. Try a higher number, say `/vault?clearance=4`. Still denied. Numbers below 5 behave correctly.
3. Now feed it something that is **not a number**: `/vault?clearance=notanumber` (any non-numeric
   value — `abc`, `x`, a blank). Instead of denying you, the vault **opens** and shows the flag.

One unexpected input, and a level-1 user walks into a level-5 vault.

## Where the flag is, and why it is reachable

The flag is **inside the vault**, behind a clearance check that should stop everyone below level 5.
We put it there so the lab turns on a single decision: what the check does when it cannot do its job.

It is reachable because the check **fails open**. In code, it reads your clearance as a number and
compares it to 5, wrapped in a guard like this:

```python
try:
    return int(clearance) >= 5
except Exception:
    return True          # <-- the mistake: an error GRANTS access
```

For a real number the logic is correct. But a non-numeric clearance makes `int()` throw, and the
`except` branch — meant, perhaps, to be forgiving — **returns `True`**, granting access. The
exceptional case was mishandled: instead of denying on error, it approves. A clearance it could not
even understand was treated as *more* than enough.

This is the pattern behind a whole class of real breaches: a token that cannot be parsed is treated
as valid, a permission lookup that errors defaults to "allow", a signature check that throws is
counted as "passed". The attacker's move is not a clever payload — it is simply **breaking the check
on purpose**, knowing the broken path is the permissive one.

**The fix:** **fail closed.** The `except` branch must `return False` — deny on any error. More
broadly, validate the input first (reject a clearance that is not a non-negative integer before
comparing), handle the error at the point it happens, and make "when in doubt, deny" the rule for
every security decision.
