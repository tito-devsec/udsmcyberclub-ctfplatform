**Injection** happens when untrusted input is sent to an *interpreter* — a database, the
operating-system shell, an LDAP directory — mixed into a command, and the interpreter runs part
of your input **as code** instead of treating it as data. It has been near the top of the Top 10
for two decades because the pattern is everywhere: a program builds a command out of text, and
some of that text came from a stranger.

## The root cause, in one picture

A login builds an SQL query by gluing your input into a string:

```python
query = "SELECT * FROM users WHERE name = '" + username + "' AND password = '" + password + "'"
```

Type an ordinary name and it works. But type a name containing a quote — `'` — and your input
escapes out of the "data" slot and into the query's **structure**. Now `username = admin' --`
turns the query into one that logs in as admin and comments out the password check. You did not
break into anything; you **rewrote the command** the server was going to run.

The same flaw appears when a program builds a shell command (`ping ` + address) — add `; whoami`
and the shell runs your second command too. SQL, OS commands, NoSQL, LDAP, ORM filters: the
interpreter changes, the concept is identical.

## How to test for it

1. **Probe with a quote.** Put a single `'` into a field or parameter and send it. A database
   error, a 500 page, or a change in behaviour is a strong sign your input reached the SQL.
2. **Change the logic.** Try classic payloads: `' OR '1'='1' -- ` to make a condition always
   true, or `' OR 1=1 -- ` in a search to return everything. Comments (`--`) cut off the rest of
   the original query.
3. **Pull more data.** With a working injection you can read rows the app never meant to show —
   hidden records, other tables — using `OR` conditions or `UNION SELECT`.
4. **For command injection,** try separators: `;`, `|`, `&&`, backticks, to tack your own command
   onto the app's.

**Burp Repeater** is ideal: send the request once, then edit the parameter and resend, watching
each response. For heavy SQL injection work, **sqlmap** (in your attack box) automates the
detection and extraction — but learn it by hand first, as you will in the lab.

## How to prevent it

- **Use parameterised queries (prepared statements).** The query structure is fixed and your
  input is passed separately as data, so a quote is just a quote and can never become code.
  This is the real fix; everything else is secondary.
- **Validate and allowlist input** where you can (a quantity is digits, a username is letters).
- **Avoid shelling out.** If you must run a command, pass arguments as a list, never by building
  a string the shell will parse.
- **Least privilege for the database** account, so even a successful injection is limited.

The lab is hands-on SQL injection: a product search that pastes your text straight into its
query, and a Debug box that shows you the query changing as you type.
