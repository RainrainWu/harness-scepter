# pr-review comment template

The fixed format of every inline comment. Use the block for the comment's label, keep its emoji and
bold label as the first line, and fill only the angle-bracket parts. The emoji lets the author scan
the review by weight; never use one outside its label.

| Emoji | Label | Weight |
|---|---|---|
| 🔴 | must-fix | Blocks the merge. |
| 💡 | suggestion | A better way; the author decides. |
| ❓ | question | Asks for the author's judgment. |
| 🧹 | nit | Optional polish. |

## Layout

Comments are read by people, so lay them out for reading:
- One idea per line, with a blank line between parts.
- Two or more items, such as reasons, cases or links, go in a list, never in one sentence.
- Code, names and paths in backticks; a short code block for a proposed change of a few lines.
- Drop a part that has nothing in it; never leave a placeholder.
- No greeting, sign-off or summary: one point per comment.

## Blocks

```
🔴 **must-fix**

**When** <situation>, <what breaks>.

**Impact:** <harm>.

Would <fix> work here?

References:
- <reference link>
- <reference link>
```

```
💡 **suggestion**

<alternative> would <benefit>.

What do you think?

Reference: <reference link>
```

```
❓ **question**

I wonder whether <alternative> might suit this better than <current approach>, since:
- <reason>
- <reason>

What led you to this approach?
```

```
🧹 **nit (optional, your call):** <the small change>.
```
