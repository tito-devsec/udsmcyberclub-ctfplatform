Start this section's machine — it answers as `target`. This lab is a detective exercise: you will
read, not break.

## The target

The club site was raided overnight and nobody noticed — there was no alerting, and nobody reviews
the logs. The home page admits as much and points you to the raw access log at `/logs`. Everything
the attacker did is sitting there in plain sight.

## Walk through it

1. Open `http://target/logs`. You see an ordinary web access log: an IP, a timestamp, the request,
   and the status code, one line per request.
2. Most lines are normal daytime traffic — people loading `/`, `/shop`, `/about`, all `200`. Read
   past those and look for what does **not** fit. One IP, **10.10.14.9**, shows up in the small
   hours doing something very different:

   ```
   10.10.14.9 ... "GET /admin HTTP/1.1" 404
   10.10.14.9 ... "GET /backup HTTP/1.1" 404
   10.10.14.9 ... "GET /.git/config HTTP/1.1" 404
   10.10.14.9 ... "GET /admin/export HTTP/1.1" 401
   10.10.14.9 ... "GET /admin/export?token=XXXXXXXX HTTP/1.1" 200
   ```

   That is the shape of an attack: a burst of probing for hidden paths (all `404`), a blocked try at
   `/admin/export` (`401`), and then — the line that should have set off every alarm — the **same
   export with a `token`, returning `200`.** The attacker found a working token and succeeded.

3. The club never watched for any of this. You can, though: replay the one successful request. Copy
   the token from that `200` line and request it yourself:

   ```bash
   curl 'http://target/admin/export?token=XXXXXXXX'
   ```

   (or paste the full URL into Firefox). The member-data export comes back — and with it, the flag
   the attacker walked away with.

To find the odd IP quickly on a larger log, the attack-box terminal is your friend:

```bash
curl -s http://target/logs | grep -oE '([0-9]+\.){3}[0-9]+' | sort | uniq -c | sort -rn
```

The address with an unusual count, at an unusual hour, is where to look first.

## Where the flag is, and why it is reachable

The flag is the **member-data export the intruder stole** — the response to that one `200` request.
We put it there because the point of this module is detection: the flag is the thing a watchful
team would have seen being taken, and the thing you recover by reading the trail they left.

Here is the twist that makes this A09 and not another access-control lab: the break-in itself is
already over. The logging *worked* — every step was recorded. What **failed** was **alerting and
monitoring**: a dozen `404` probes, a `401`, and a sensitive export returning `200` at 2 a.m. is a
textbook attack signature, and **nothing and nobody reacted**. The data was reachable because the
attack was invisible to the defenders, not because the log was missing. Good logs with no eyes on
them are a diary of your own breach, written after the fact.

**The fix:** monitor the logs and **alert** on exactly these signals — a spike of 404s from one
source, repeated `401`/`403` on admin endpoints, any success on a sensitive export — so a human is
told while the attack is happening, not weeks later. Centralise logs off the box, protect them from
tampering, and test that a scan or pentest actually trips your alerts.
