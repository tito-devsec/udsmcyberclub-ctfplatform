Time to use Intercept for real. Start the machine for this section — it answers as `target`
in your attack box.

## The target

It is a "staff door". The page signs you as a **guest** and gives you a single button,
*Open the staff door*. There is no button, link, or form anywhere that makes you staff. The
only way through is to change the request on its way out.

## Walk through it

1. In the attack box, **open Burp**, then open Firefox and visit `http://target/`.
2. Turn **Proxy → Intercept** **on**.
3. Back in Firefox, click **Open the staff door**. Burp catches the request and holds it.
   You will see a body line like `role=guest`.
4. Change `guest` to `admin` so the line reads `role=admin`.
5. Press **Forward**. Turn Intercept off so the response can load.

The staff notice appears, and with it your flag.

## Where the flag is, and why it is reachable

The flag is the staff-only notice behind the door — it is shown only when a request arrives
carrying `role=admin`. We put it there because that is the thing the door is supposed to
protect: the whole point of the lab is that *the protection is the request itself*.

And that is exactly why it falls. The server decides whether you are staff by **reading the
role out of your own request** and trusting it. It never checks that word against a real
account or a session — it just believes it. Since you control every byte your browser sends,
you control that word, and Burp lets you set it to `admin`. The page showing you only a
"guest" button changed nothing: the button was never the lock, the server's trust in the
request was.

This is the beginner's version of a pattern you will see again in **Broken Access Control**
and **Authentication Failures**: a decision that should be made and enforced on the server is
instead taken from data the user can edit.

**The fix:** never trust a role, price, user id, or permission that arrives in the request.
Decide who someone is from a server-side session they cannot forge, and look up their role on
the server every time.
