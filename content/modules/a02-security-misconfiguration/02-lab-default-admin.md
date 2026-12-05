Start this section's machine — it answers as `target`.

## The target

**PortalAdmin 1.0**, the club's admin panel, asking for a username and password. You have no
account. But the panel was deployed in a hurry and never hardened.

## Walk through it

1. Open `http://target/`. Before you even reach the form, look at the page: a yellow **debug
   banner** is printed at the top. Debug mode was left switched on, and it prints the build's
   first-run details, including the line:

   ```
   first-run default login: admin / admin  (change this!)
   ```

2. That is two misconfigurations shaking hands. Debug mode is on in production (so the banner
   shows at all), and the default password was never changed (so the banner's advice is still
   true).
3. Sign in with **admin / admin**.

The panel opens and shows the flag.

## Where the flag is, and why it is reachable

The flag is inside the **admin panel** — the thing a login is supposed to protect. We put it
there because the whole value of an admin account is the access it grants, so that is the
honest prize for getting in.

It is reachable because of settings, not code. The login logic is fine: it checks a username
and password. The problem is **what those credentials are** and **what the site reveals**:

- The vendor ships every copy with `admin`/`admin` and tells the operator to change it on first
  run. This copy never did, so a published, well-known password still works.
- Debug mode was left on, so the application prints internal build details to every visitor —
  handing over the default login directly. Even without the banner, the defaults would have
  worked; the banner just removes the guessing.

Neither flaw is a vulnerability in the normal sense — nobody wrote buggy code. They are
decisions left at their insecure defaults. That is exactly what makes misconfiguration so
widespread: doing nothing is often the insecure choice.

**The fix:** force a new password on first run (and refuse to start on the default); ship with
debug mode **off** in production and log detail privately while showing users a plain error;
and remove or lock down anything that leaks version and configuration information.
