Start this section's machine — it answers as `target`.

## The target

A club-shop product search. Type a word, and it lists matching products. Below the results is a
**Debug** box a developer left in, showing the exact SQL query that ran — a rare and useful gift
for learning, because you can watch your input change the query.

One product is marked hidden and is never shown by a normal search: a **staff note** that holds
the flag.

## Walk through it

1. Open `http://target/` and search for something ordinary, like `sticker`. You get the normal
   products. Open the **Debug** box and read the query:

   ```sql
   SELECT name, note FROM products WHERE name LIKE '%sticker%' AND hidden = 0
   ```

   Two things stand out: your word is pasted directly inside the quotes, and `AND hidden = 0`
   keeps hidden rows out.

2. **Probe with a quote.** Search for `'` on its own. The query breaks and you get a database
   error — proof your input is reaching the SQL as structure, not just data.

3. **Rewrite the query.** Search for:

   ```
   ' OR hidden=1-- 
   ```

   (a single quote, a space, `OR hidden=1`, then `-- ` with a trailing space). Look at the Debug
   box now:

   ```sql
   SELECT name, note FROM products WHERE name LIKE '%' OR hidden=1-- %' AND hidden = 0
   ```

   Your quote closed the string early, `OR hidden=1` pulls in the hidden rows, and `-- ` comments
   out the leftover `AND hidden = 0`. The staff note appears, with the flag.

You can reach the same result with `' OR '1'='1' -- ` and other variants — try a few in Burp
Repeater and watch the Debug box each time.

## Where the flag is, and why it is reachable

The flag is inside the **hidden staff-note row** — a record the search was built to keep out of
results. We put it on a hidden row so the lab proves something specific: injection does not just
break logins, it lets you read data the query was never supposed to return.

It is reachable because your search text is **concatenated into the SQL** instead of being passed
as a parameter. Once your input can contain a `'`, you are no longer filling in a blank — you are
editing the command. The `AND hidden = 0` filter looked like protection, but a filter written
into a query you can rewrite is no protection at all: you simply commented it out.

**The fix:** use a **parameterised query**. The structure stays fixed and your word is bound
separately as data:

```python
db.execute("SELECT name, note FROM products WHERE name LIKE ? AND hidden = 0", ("%" + q + "%",))
```

Now a quote in your search is just a quote. It can never close the string or add `OR`, because
the database already knows exactly where the data goes. Keeping the `hidden = 0` rule enforced
server-side (and running the DB account with least privilege) finishes the job.
