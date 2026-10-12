---
name: bash-tool-environment-traps
description: Four silent failures when driving local tooling through the Bash tool — cwd resets between calls (pre-commit reports a false green), zsh noclobber blocks overwriting redirects (a reused scratchpad script name runs the stale one), git rebase caches the gpg -S flag, and `grep` is a shell function that skips .env files
metadata:
  type: reference
---

All four fail *quietly*: the command exits 0 or keeps going, so the output looks like success.

**cwd resets to the session's primary directory between Bash calls.** `pre-commit` has no
`-C`/`--dir`, so a bare `pre-commit run --files <path>` loads the *wrong* repo's
`.pre-commit-config.yaml` and reports every hook `(no files to check)Skipped`, exit 0. Before
trusting a run: at least one hook must say `Passed`, and the hook names must belong to the repo
you edited. Invoke it from a scratchpad script that `cd`s to the literal worktree path — the
shell-safety classifiers inspect the outer command, not the script body.

**`noclobber` is set in Rain's zsh**, so `> existing_file` fails with `file exists` while the
remaining commands in the same Bash call still run — a truncate-then-act sequence prints
plausible output having never truncated. Use `>|`, `rm -f` then recreate, or `cp /dev/null`.
Creating a new file by redirection is unaffected; `set -euo pipefail` in a scratchpad script
catches it. Worst form: the scratchpad persists across sessions and holds old `edit_*.py`
scripts, so `cat > edit_x.py <<EOF … ; python3 edit_x.py` runs the **stale** script against the
worktree (observed 2026-10-06: it re-applied a past round's edits to a conftest). Write
scratchpad scripts with the Write tool, or use a task-unique filename, and `ls` the scratchpad first.

**`commit.gpgsign = true` in `~/.gitconfig` makes `git rebase` cache `-S`** into
`<git-dir>/worktrees/<wt>/rebase-merge/gpg_sign_opt`; the replay then hangs on pinentry and dies
`gpg: signing failed: Timeout`. `-c commit.gpgsign=false` on `--continue` is ignored —
`read_populate_opts` re-reads the state file. Pass it on the **initial** `git rebase`, or `rm -f`
that state file mid-rebase. Unsigned matches most branch history here; `E` on `origin/main`
(signed, key unavailable locally) is normal and not something to fix.

**`grep` is a shell function, not `/usr/bin/grep`**, and `grep -r` silently skips dotfiles like
`.staging.env` and `tests/test.env` (observed 2026-09-28: a rename sweep matched every `.tf` hit
but none of the env files). For a stale-reference sweep call `/usr/bin/grep -rnI` explicitly.
