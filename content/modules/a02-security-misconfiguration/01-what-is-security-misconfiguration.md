Most software is secure *enough* only if it is set up correctly, and a great deal of it is
not. **Security Misconfiguration** is the broad category for systems that are insecure not
because of a coding bug, but because of how they were **configured** — or never configured.
The code may be perfect; the settings give it away.

## What it looks like

- **Default accounts and passwords** left in place: `admin`/`admin`, `root`/`root`, a vendor's
  documented first-run login that nobody changed.
- **Debug or development mode left on** in production, which turns every error into a detailed
  page: stack traces, file paths, configuration values, sometimes credentials.
- **Verbose error messages** that hand an attacker a map of the inside of the system.
- **Unnecessary features enabled** — sample apps, admin consoles, test endpoints, extra ports,
  directory listing that shows every file in a folder.
- **Missing hardening and security headers** — no HTTPS redirect, missing `Content-Security-Policy`,
  permissive CORS, old TLS.
- **Out-of-date defaults** carried forward through upgrades because "it worked before".

Each one is a setting someone could have changed and did not.

## How to test for it

1. **Try the defaults.** For any admin panel or device, try the vendor's documented default
   credentials first. They are published, and they work more often than you would believe.
2. **Make it error on purpose.** Send bad input — a letter where a number goes, a missing field,
   a broken value — and read what comes back. A verbose stack trace or a debug page is a finding
   in itself, and often leaks more.
3. **Look for what should not be exposed.** Request `/admin`, `/.git/config`, `/backup`,
   `/server-status`, `/debug`. Tools like **dirb** or **gobuster** (in your attack box) and
   **Burp**'s content discovery automate this guessing.
4. **Read the headers.** In Burp's response view, check for missing security headers, debug
   banners, and version strings that reveal exactly what software is running.

## How to prevent it

- **Harden by default and remove what you do not use** — no sample apps, no default accounts,
  no spare features or ports.
- **Turn debug off in production** and show users a plain, generic error while logging the
  detail privately.
- **Automate configuration** so every environment is built the same, hardened way, instead of
  by hand.
- **Set security headers** and keep the whole stack — OS, server, framework, libraries — current.

The lab is the two most classic misconfigurations at once: a default password that was never
changed, and a debug mode that cheerfully tells you what it is.
