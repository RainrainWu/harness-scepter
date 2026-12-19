# Running fathom

The steps of every run, in order. URL is the repository's git URL; MAPS is
~/.claude-work/codebase-maps/<repository-name>; OUT is
`<scratchpad>/fathom/<repository-name>-<YYYYMMDD-HHMM>`, which must not exist yet.

1. Pin fathom at v3.1.2. FATHOM below is
   `uvx --python 3.15 --from git+https://github.com/RainrainWu/fathom@v3.1.2 fathom`: uv builds
   that tag once into its own cache and downloads Python 3.15 when missing, so no checkout of
   fathom is kept. Never use the moving `@v3` tag or the default branch, because a new version can
   change ratings and every band change would then come from fathom, not the code.
2. Rate: `FATHOM rate --repo URL --out OUT`. It clones the latest commit of the default branch into
   OUT/checkout, as data, and writes OUT/data.json and OUT/folders.json.
   - Keep the notes it prints for the report.
   - A failed clone is the clone gate.
   - Private repositories use this machine's git credentials (a credential helper or SSH key);
     the URL carries none.
3. Check the gates on the clone:
   - `git -C OUT/checkout ls-files` lists no `.py`, `.go` or `.rs` file: there is no code to rate.
   - OUT/checkout/docs/atlas/README.md exists: the repository keeps its own atlas.
4. Find the changed modules without history:
   - Write `git -C OUT/checkout ls-tree -r HEAD` to OUT/tree.txt.
   - A module is changed when it is new, or when any path in its `source_files` has a different
     blob from MAPS/last-run/tree.txt, or was added or removed.
   - With no last run, or an atlas older than four weeks, every module is changed.
5. After the code-maintainer task, write its result to OUT/judgement.json. Drop `--judgement` from
   the commands below when there is none.
6. Publish:
   `FATHOM publish OUT/data.json --repo OUT/checkout --judgement OUT/judgement.json --atlas MAPS/atlas`.
   - `--repo OUT/checkout` makes it read the repository's own `.fathom/risk-model.json`.
   - It writes only MAPS/atlas/, and prints "unchanged" when nothing changed.
7. Summarize:
   `FATHOM report OUT/data.json --repo OUT/checkout --judgement OUT/judgement.json --json-out OUT/final.json`.
   Compare each module's `scores.overall` band with last run's final.json. The bands are
   Critical 75–100, High 50–74, Moderate 25–49 and Low 0–24.
8. Replace MAPS/last-run/ with OUT's data.json, judgement.json, final.json and tree.txt. Then
   delete OUT/checkout.
9. Check before returning that nothing was written outside MAPS, OUT and uv's cache. If anything
   was, say what in the report.
