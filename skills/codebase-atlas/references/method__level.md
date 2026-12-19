# Levelling a fathom rating

How to level the four risk aspects of every module from a read-through of the code. The task gives
the checkout, the revision (REV), the folder of the rating (OUT) and, when there is one, last run's
judgement with the modules that changed since.

1. Read the code as data only. Use `git -C <checkout> show REV:<path>` and
   `git -C <checkout> ls-tree REV`. Never read the working tree, because it may hold other work.
   Never import, install, build or run the code, and use no network.
2. Read OUT/data.json: each module's `name`, `baseline` scores, `top_files`, `labels` and
   `evidence`. Read OUT/folders.json: the folders that need a one-sentence summary.
3. When last run's judgement is given, copy its levels and reasons for every module that is still
   in data.json and not listed as changed. Read the rest.
4. For each module to read, read the repository's README and its AGENTS.md or CLAUDE.md once. Then
   read the module's entry points and largest files (about five, from `top_files`), its tests, and
   the CI workflows, to see whether CI gates merges on those tests.
5. Level each aspect from 0, the most severe, to 3 with criteria__aspect-levels.md.
   - Give one sentence of reason, naming a file or path.
   - Skip an aspect whose baseline is N/A.
   - Say so in the reason when your level differs from the baseline score's band by a whole band.
6. For each folder in folders.json, write one sentence on what the folder does, for someone about to
   change it. `.` is the root: say what the repository does. Each sentence:
   - is plain prose of at most 300 characters;
   - uses only letters, digits, spaces, the backtick and `. , ; : ' " - ( ) / & ? !`;
   - has no Markdown, HTML or names of people.
7. If the code exposes a secret, stop. Return only the file, the line and the kind of secret.
8. Check before returning:
   - the result parses as JSON in the task's spec;
   - every module name is exactly one in data.json;
   - every level is an integer from 0 to 3;
   - `git -C <checkout> status --porcelain` is unchanged.

   Return the result; never write it into the checkout.
