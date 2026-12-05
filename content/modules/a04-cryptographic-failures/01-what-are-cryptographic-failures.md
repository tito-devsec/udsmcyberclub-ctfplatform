Some data needs protecting: passwords, tokens, personal details, anything private. **Cryptographic
Failures** is the category for when that protection is missing, weak, or only pretending to be
there. The name was chosen carefully — the failure is usually not a broken mathematical cipher,
but a developer using crypto wrongly, or not at all, where it was needed.

## The common failures

- **No encryption in transit.** Sensitive data sent over plain HTTP can be read by anyone on the
  network path. Everything should travel over TLS (HTTPS).
- **Encoding mistaken for encryption.** This is the big one for beginners. **Base64** turns
  `user=guest` into `dXNlcj1ndWVzdA==`. It *looks* scrambled, but it is a reversible re-spelling
  anyone can undo in a second. Base64, URL-encoding, and hex are **encodings**, not ciphers.
  They provide **zero** confidentiality.
- **Weak or unsalted password hashing.** Storing passwords as MD5 or SHA-1, or without a salt,
  lets an attacker who steals the database crack them quickly with lookup tables.
- **Predictable or unprotected tokens.** Session ids, reset tokens, or "secure" cookies that are
  guessable, sequential, or carry editable data with no integrity.
- **Hard-coded keys and secrets** sitting in the source code or the page.
- **Home-made crypto.** Rolling your own cipher or XOR scheme instead of a vetted library.

## How to test for it

1. **Inspect every cookie and token.** Copy it into Burp's **Inspector/Decoder** or **CyberChef**
   and try base64, URL, and hex decoding. If it decodes into something readable like `user=guest`,
   the site is relying on encoding, and you can rewrite it.
2. **Change what you decoded and send it back.** If flipping `guest` to `admin` and re-encoding
   gets you in, there was no real protection and no integrity check.
3. **Watch the protocol.** Is anything sensitive sent over `http://`? Are secure cookies missing
   the `Secure` and `HttpOnly` flags?
4. **Look at how passwords are stored**, if you can see it — MD5/SHA-1 and missing salts are
   findings on their own.

**Burp's Decoder/Inspector** and **CyberChef** (both in your attack box) are the tools of this
module: paste a value, peel off the encoding, read what is inside.

## How to prevent it

- **Encrypt in transit** with TLS everywhere, and encrypt sensitive data **at rest** with a
  strong, modern algorithm (for example AES-GCM).
- **Never keep trust decisions in client-side data.** If a role or user id must ride in a token,
  it has to be **encrypted and integrity-protected** (signed) with a server-only key — and even
  then, prefer looking the value up server-side.
- **Hash passwords** with a slow, salted algorithm built for it: **bcrypt**, **scrypt**, or
  **Argon2** — never plain MD5/SHA-1.
- **Use vetted libraries**, keep keys in a secret manager, and never invent your own crypto.

The lab is the classic "encoding is not encryption": a login cookie that is only base64.
