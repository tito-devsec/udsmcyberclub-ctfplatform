You almost never write all of your application. A typical web app is a thin layer of your own
code sitting on top of a mountain of other people's: frameworks, libraries, the libraries
*those* libraries depend on, the base container image, the build tools, and scripts pulled
from CDNs at run time. Every one of those is part of your **software supply chain**, and if
any link is vulnerable, outdated, or tampered with, your application inherits the problem.
New for the 2025 Top 10, **Software Supply Chain Failures** gathers these risks together.

## Why it is dangerous

- You may have **thousands** of dependencies you never chose directly — a library you added
  pulls in dozens more (its *transitive* dependencies).
- A single widely used component with a flaw puts everyone who uses it at risk at once. When
  Log4Shell hit the Log4j logging library in 2021, countless unrelated applications were
  suddenly exploitable without their authors writing a single bad line.
- Attackers have learned to go **upstream**: take over a popular package, publish a malicious
  version, register a typo-named look-alike, or slip code into a build pipeline. Then they let
  everyone else install it for them.
- **Auto-updates** that download and apply new code without verifying its source or signature
  let an attacker who can impersonate the update server push code straight into your app.

## How to test and find it

Most of this risk is managed defensively, by knowing what you depend on:

1. **Inventory everything.** Build a Software Bill of Materials (SBOM): every component and its
   exact version, direct and transitive.
2. **Scan for known-vulnerable versions.** Tools do this for you: `npm audit`, `pip-audit`,
   **OWASP Dependency-Check**, and **Trivy** (which also scans container images). They match
   your versions against public vulnerability databases.
3. **From the outside,** an attacker looks for the version strings an app leaks — in headers,
   script filenames (`jquery-1.8.3.min.js`), or error pages — and checks whether any are known
   to be vulnerable. They also probe whether updates or plugins are **verified** before use.
4. **Check the trust in updates.** Does the app apply updates only from a signed, pinned source,
   or will it take content from wherever it is pointed?

## How to prevent it

- **Pin exact versions** and commit a **lockfile**, so builds are repeatable and nothing
  changes under you.
- **Verify integrity**: check signatures or checksums on packages, updates, and CDN scripts
  (Subresource Integrity) before trusting them.
- **Only pull from trusted sources**, and keep dependencies **current** by watching advisories.
- **Lock down the build pipeline** with least privilege, so a compromised step cannot poison
  the output.

The lab models the auto-update failure: a site that applies whatever "feed" it is pointed at,
without ever checking the feed is the real, signed one.
