Most of this path is about bugs — a check written wrong, input handled carelessly. **Insecure
Design** is different and, once you see it, unforgettable: the code can be written **perfectly**
and the application is still insecure, because a needed security control was **never designed in
the first place**. The flaw is in the plan, not the typing.

## Design flaw vs implementation bug

- An **implementation bug** is a mistake in otherwise-sound intentions: you meant to check the
  password, but a typo let it through. A careful code review or a patch fixes it.
- A **design flaw** is a missing intention: nobody ever decided that passwords should be
  rate-limited, that a quantity must be positive, or that a voucher is single-use. There is no
  line of code to fix, because the control was never conceived. A perfect implementation of an
  insecure design is still insecure.

OWASP separates the two because they have different causes and different cures. You cannot patch
your way out of a missing control; you have to **design it in**.

## What it looks like

- **Business-logic abuse.** The feature works exactly as written, but the real world has cases
  the designer never pictured: a **negative** quantity that pays *you*, a discount applied
  endlessly, a bank transfer of a negative amount, an order confirmed before payment.
- **No limits on automation.** Nothing stops a script from trying a million passwords, claiming a
  thousand free coupons, or booking every seat — because "a person wouldn't do that" was the
  unspoken, wrong assumption.
- **Skippable or reorderable steps.** A checkout that trusts you to visit "pay" before
  "confirm", with nothing enforcing the order.
- **Race conditions.** Two requests sent at once both pass a "do you have enough balance?" check
  before either deducts it.

## How to test for it

There is no single payload. You test insecure design by **thinking in abuse cases** — asking,
for every feature, "how could someone use this in a way the designer did not intend?"

1. **Push values to extremes.** What if this number is **negative**, zero, enormous, or a
   fraction? What does the total, the balance, or the limit become?
2. **Repeat what should happen once.** Claim the one-time bonus twice. Apply the single-use code
   again. Submit the form ten times.
3. **Skip or reorder steps.** Go straight to the final step. Leave a required one out.
4. **Do it fast and in parallel.** Fire the same request many times at once and watch for a race.

**Burp Repeater** (and Intruder) make this easy: take the request and replay it with a negative
value, or many times over, and watch what the application lets you get away with.

## How to prevent it

- **Threat-model during design.** Before building a feature, list how it could be abused and
  design a control for each — this is where insecure design is actually fixed.
- **Enforce invariants.** State the rules that must always hold ("a purchase never increases your
  balance", "quantity ≥ 1", "a voucher is used at most once") and enforce them server-side.
- **Limit and rate-limit** sensitive actions, and use well-known secure design patterns rather
  than inventing flows.

The lab is a pure design flaw: a shop whose checkout never decided what a negative quantity means.
