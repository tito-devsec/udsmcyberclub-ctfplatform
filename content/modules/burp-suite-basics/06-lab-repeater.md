Now Repeater. Start this section's machine — again it answers as `target`.

## The target

A club shop with exactly one button: *Buy a club sticker*. That is all a visitor is ever
shown. But the shop's code knows about a second item, a **staff pass**, that no button offers.

## Walk through it

1. Open Burp, then Firefox, and visit `http://target/`.
2. With Intercept **off**, click **Buy a club sticker** once. This makes a real purchase
   request, which is now sitting in **Proxy → HTTP history**.
3. In HTTP history, find the `POST /buy` request. **Right-click → Send to Repeater.**
4. Go to the **Repeater** tab. In the request body you will see `item=sticker`.
5. Change it to `item=staff-pass` and press **Send**.
6. Read the response on the right. The staff pass is "sold", and the flag comes with it.

You never reloaded the page or touched the browser again — you talked straight to the server
and asked for something it never offered you.

## Where the flag is, and why it is reachable

The flag is the reward for buying the **staff pass** — an item the shop will sell but never
advertises. We placed it on the hidden item precisely to make the point: *hidden is not the
same as protected.*

The bug is that the server sells any item it recognises, and it decides what you may buy from
the **`item` value in your request** rather than from the button it actually showed you. The
developer assumed that because no page offers the staff pass, nobody can buy it — an
assumption that only holds if the client is honest. With Repeater you simply named the item
yourself, and the server, trusting the request, completed the sale.

This is the same lesson as the Intercept lab, seen from the Repeater angle, and it is the
engine behind much of **Broken Access Control** and **Insecure Design**: functionality that
is hidden from the interface is still fully exposed on the server. Attackers do not use your
buttons.

**The fix:** the server must enforce what each user is actually allowed to do — check that
the item is on sale, that *this* user may buy it, and that they can afford it — on its own
side, every time, no matter what the request asks for.

That is Burp's core loop learned: **read the real request, change it, send it again.** You
will use it in almost every module from here on.
