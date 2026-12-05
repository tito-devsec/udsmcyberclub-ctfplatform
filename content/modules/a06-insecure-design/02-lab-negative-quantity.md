Start this section's machine — it answers as `target`.

## The target

A club shop. You have **10 coins**. It sells a sticker for 5 coins and the flag for 1000 coins —
far out of your reach by any normal shopping. The order form lets you choose an item and a
**quantity**.

## Walk through it

The total is *price × quantity*, and the shop never decided that a quantity has to be positive.
So make the total work *for* you:

1. Open `http://target/`. Note your balance of 10 coins and the 1000-coin flag you cannot afford.
2. Order the **sticker** with a quantity of **-1000**. (Use the form, or Burp Repeater on the
   `POST /order` request, with `quantity=-1000`.)
   - The total is 5 × (-1000) = **-5000**. Instead of charging you, the shop *adds* 5000 coins
     to your balance. You now have far more than 1000.
3. Order the **flag** with quantity **1**. You can now afford it, and the shop hands over the
   flag.

Every line of code did exactly what it says. You did not break anything — you used the checkout
in a way its designer never pictured.

## Where the flag is, and why it is reachable

The flag is the **1000-coin item** — deliberately priced so you can never buy it by shopping
normally. We priced it out of reach so the only way through is to defeat the *design* of the
checkout, not to find a coding slip.

It is reachable because the checkout has a **missing abuse-case control**: nobody decided what a
negative quantity should mean, so `total = price × quantity` quietly turns a purchase into a
payout. There is no bug to point at — the multiplication is correct, the balance maths is
correct, the "can you afford it?" check is correct. What is absent is a **rule** that a quantity
must be at least 1, and an **invariant** that a purchase must never increase your balance. Those
are design decisions, and they were never made.

This is why insecure design is its own category. A reviewer reading this code line by line sees
nothing wrong, because nothing is wrong with the lines — the wrong is in what the lines were
never asked to do.

**The fix:** design the control in. Reject any quantity below 1 before doing arithmetic; enforce
the invariant that a purchase can only ever reduce a balance; and, more generally, threat-model
the checkout up front — list the abuse cases (negative, zero, huge, repeated, out-of-order) and
give each one a rule the server enforces.
