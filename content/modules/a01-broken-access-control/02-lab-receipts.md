Start the machine for this section. In your attack box it answers as `target`; you can use
the box's Firefox, or Burp's Repeater to change the number quickly.

## The target

The club's receipt page. You are signed in as **guest**, and the page opens on *your* receipt
at `/receipt?id=42`. A short note on it says it is receipt number 42. Nothing on the page
links anywhere else.

## Walk through it

1. Open `http://target/`. You land on `/receipt?id=42` — your own.
2. Notice the identifier in the URL: `?id=42`. That number is the only thing choosing whose
   receipt you see.
3. Change it. Try `?id=1`, `?id=2`, `?id=3`. (In Burp, send the request to **Repeater** and
   edit the `id` value, or just edit the address bar in Firefox.)
4. Receipt **number 1** belongs to the club president, and its private note carries the flag.

That is IDOR in one move: the only thing standing between you and someone else's data was a
number you were free to change.

## Where the flag is, and why it is reachable

The flag is the president's **private receipt note** — receipt number 1. We put it there
because a receipt is exactly the kind of record that should be visible to its owner and no one
else, so it is the honest place to prove the access check is missing.

It is reachable because the server looks up **whatever receipt number the request asks for and
returns it**, without ever checking that the signed-in guest owns that receipt. The page
politely starts you on your own id, but that is a suggestion, not a lock — the server will
serve id 1 to a guest just as happily as id 42. Identity was checked (you are a logged-in
guest); **ownership was not** (is this *your* receipt?). That gap is the whole bug.

Notice how little you needed: no Burp trickery, no payload — just the willingness to change a
number. That is why IDOR is so common and so damaging. One endpoint that trusts an id from
the request can leak every record behind it, one number at a time.

**The fix:** on every request for a receipt, the server must confirm the record belongs to the
logged-in user before returning it (`WHERE id = ? AND owner = <session user>`), and deny
otherwise. Using identifiers an attacker cannot guess helps, but it is not a substitute for the
ownership check — the check is what actually protects the data.
