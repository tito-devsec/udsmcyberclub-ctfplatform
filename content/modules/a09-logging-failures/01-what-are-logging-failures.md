Every other module in this path is about *stopping* an attack. This one is about **noticing** it.
**Security Logging & Alerting Failures** is the risk that an application cannot tell when it is
being attacked, or cannot respond, because it does not record the right events, does not watch
the records, or does not raise the alarm. On its own it rarely lets an attacker in — but it is
what turns a small break-in into a months-long, undetected breach.

Think of it as the difference between a shop with cameras that someone watches, and a shop with no
cameras at all. The lock on the door is the other nine modules; this module is whether anyone ever
finds out the lock was picked.

## Where logging and alerting fail

- **Auditable events are not logged.** Logins, *failed* logins, password resets, access-control
  denials, high-value actions — if these are not recorded, there is no trail to follow. A common
  mistake is logging successes but not failures, which hides exactly the brute-force attempts you
  most want to see.
- **Logs are unclear or thin.** Messages with no timestamp, no source IP, no user — you cannot
  reconstruct what happened.
- **Logs are not protected.** If an attacker can edit or delete them, the trail can be erased.
- **Nobody is watching.** Logs are written but never reviewed, and there are no **alerts**, so an
  attack scrolls past unseen. Even a penetration test or a scanner hammering the site triggers
  nothing.
- **Logs live only on the one server** and are never centralised or backed up, so they are lost
  with the machine.

## How to test for it

- **As a defender**, do something that *should* be noticed — a burst of failed logins, a request to
  `/admin`, a scan — and check: did it get logged with enough detail? Did anyone or anything get
  alerted? If the answer is no, that is the finding.
- **As an investigator**, the skill is **reading logs to reconstruct an attack**: separating normal
  traffic from an intruder's, spotting the one IP that probed a dozen paths and then succeeded,
  and following what they did next. That is the core of this module's lab.

Your attack box terminal is the tool: `grep`, `sort`, `uniq -c`, and `awk` turn a wall of log lines
into the story of who did what. In a real operations centre, a **SIEM** (log-analysis platform)
does this at scale and fires alerts automatically.

## How to prevent it

- **Log the events that matter** — logins and failures, resets, access denials, high-value actions —
  with enough context (who, when, from where) to investigate.
- **Protect log integrity** and **centralise** logs off the machine that produced them.
- **Monitor and alert.** Set thresholds (many failed logins, access to sensitive endpoints) that
  raise a timely alarm, and make sure someone or something actually receives it.
- **Test your detection**: a pentest or scan should light up your alerts. If it does not, fix the
  monitoring, not just the bug.

The lab puts you in the investigator's seat: the club was raided, nobody noticed, and the whole
story is sitting in an access log waiting to be read.
