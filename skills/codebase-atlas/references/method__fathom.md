# Running fathom

The steps of every run, in order. CHECKOUT is the caller's checkout; MAPS is
~/.claude-work/codebase-maps/<repository-name>; FATHOM_HOME is ~/.claude-work/tools/fathom; OUT is
`<scratchpad>/fathom/<repository-name>-<YYYYMMDD-HHMM>`, which must not exist yet.

1. Record `git -C CHECKOUT status --porcelain=v2 --branch` to compare at the end.
2. Pin fathom at v3.0.0. If FATHOM_HOME is missing, run
   `git clone --depth 1 --branch v3.0.0 https://github.com/RainrainWu/fathom FATHOM_HOME`; if
   `git -C FATHOM_HOME describe --tags` prints anything else, run
   `git -C FATHOM_HOME fetch --depth 1 origin tag v3.0.0` and `git -C FATHOM_HOME checkout v3.0.0`.
   FATHOM below is
   `uv run --frozen --no-config --project FATHOM_HOME python -I FATHOM_HOME/fathom`. It needs uv
   and Python 3.15, which uv downloads. Never run it as an installed package
   (`uv run --with fathom@…`): its templates are not packaged, so publish fails.
3. Find the default branch with `git -C CHECKOUT symbolic-ref --short refs/remotes/origin/HEAD`
   (falling back to `git -C CHECKOUT remote show origin`), then run
   `git -C CHECKOUT fetch origin <branch>`. REV is `origin/<branch>`. Fetch only. If another git
   process holds the lock, wait a minute and try once more, then stop at the fetch gate.
4. Check the gates that read REV:
   - `git -C CHECKOUT ls-tree -r --name-only REV` lists no `.py`, `.go` or `.rs` file: no code to
     rate.
   - `git -C CHECKOUT cat-file -e REV:docs/atlas/README.md` succeeds: the repository keeps its own
     atlas.
5. Take the risk model from REV, never from the working tree: when
   `git -C CHECKOUT cat-file -e REV:.fathom/risk-model.json` succeeds, write
   `git -C CHECKOUT show REV:.fathom/risk-model.json` to OUT/risk-model.json and pass
   `--model OUT/risk-model.json` to every FATHOM command below. Publish reads the model from its
   `--repo`, which is MAPS, so without `--model` it would silently fall back to the defaults.
6. Rate: `FATHOM rate --repo CHECKOUT --rev REV --out OUT`. It writes OUT/data.json and
   OUT/folders.json. Keep the notes it prints for the report.
7. Read last run: MAPS/last-run/ holds data.json, judgement.json and final.json. List the modules
   whose `source_files` changed with
   `git -C CHECKOUT diff --name-only <last final.json sha> REV`, for the code-maintainer task.
   A module that is new, or whose files changed, gets a fresh read-through.
8. After the code-maintainer task, write its result to OUT/judgement.json. Drop `--judgement` from
   the commands below when there is none.
9. Publish:
   `FATHOM publish --repo MAPS OUT/data.json --judgement OUT/judgement.json --atlas atlas`. It
   writes only MAPS/atlas/, and prints "unchanged" when nothing changed.
10. Summarize:
    `FATHOM report OUT/data.json --judgement OUT/judgement.json --json-out OUT/final.json`.
    Compare each module's `scores.overall` band with last run's final.json. The bands are
    Critical 75–100, High 50–74, Moderate 25–49 and Low 0–24.
11. Replace MAPS/last-run/ with OUT's data.json, judgement.json and final.json.
12. Check before returning: the status from step 1 is unchanged, and nothing was written outside
    MAPS, OUT and FATHOM_HOME. If anything differs, say what in the report.
