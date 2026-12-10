# pr-review comment template

The fixed format of every inline comment. Use the block for the comment's label, keep its emoji and
bold label as the first characters, and fill only the angle-bracket parts. The emoji lets the author
scan the review by weight; never use one outside its label.

| Emoji | Label | Weight |
|---|---|---|
| 🔴 | must-fix | Blocks the merge. |
| 💡 | suggestion | A better way; the author decides. |
| ❓ | question | Asks for the author's judgment. |
| 🧹 | nit | Optional polish. |

```
🔴 **must-fix:** When <situation>, <what breaks>, which <harm>. Would <fix> work here?
- <reference link>
- <reference link>
```

```
💡 **suggestion:** <alternative> would <benefit>. What do you think?
- <reference link>
```

```
❓ **question:** I wonder whether <alternative> might suit this better than <current approach>,
since <reason>. What led you to this approach?
```

```
🧹 **nit (optional, your call):** <the small change>.
```

- Drop a reference line that has no link; never leave a placeholder.
- No heading, greeting, sign-off or summary in an inline comment: one point, in the block above.
