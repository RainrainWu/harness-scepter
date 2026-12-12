# pr-review comment template

The fixed format of every inline comment. Use the block for the comment's label, keep its emoji and
bold label as the first line, and fill the angle-bracket parts in your own casual words: the
wording in each block is an example of the tone, not a script to copy. The emoji lets the author
scan the review by weight; never use one outside its label.

| Emoji | Label | Weight |
|---|---|---|
| 🔴 | concern | Something likely breaks; worth sorting out before merge. |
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
🔴 **concern**

Looks like when <situation>, <what breaks>.

That'd mean <harm>.

Maybe <fix>? Not sure if I'm missing something though.

Refs:
- <reference link>
- <reference link>
```

```
💡 **suggestion**

Could try <alternative> here, it'd <benefit>.

What do you think?

Ref: <reference link>
```

```
❓ **question**

Curious if <alternative> would fit better than <current approach> here, since:
- <reason>
- <reason>

What made you go this way?
```

```
🧹 **nit (optional, your call):** <the small change>.
```
