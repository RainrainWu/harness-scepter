---
name: squash-merge-stack-resurrection
description: Because 9fin squash-merges, merging main into a stacked child branch silently resurrects code the parent's review round deleted; rebase --onto turns that into a visible conflict instead.
metadata:
  type: reference
---

9fin squash-merges PRs, so a parent branch's commits are never ancestors of `main` and a stacked
child's merge-base rewinds to the **grandparent** commit, not the parent's head.

**The hazard.** Anything the parent's review round *deleted* — a class, a module-level constant —
looks like "child added it, main never had it" from that rewound merge-base. `git merge origin/main`
resolves that to **keep** it, silently restoring exactly what the reviewer asked to remove. No
conflict marker, and no test failure if nothing references it.

**The fix.** Rebase the child's own commits onto main and drop the stale parent commit:

```
git -C <repo> rebase --onto origin/main <old-parent-head> <child-branch>
```

Every hunk that touched deleted code then fails to find its context and becomes a *visible*
delete/modify conflict. It also drops the parent's superseded commit instead of replaying it — plain
`git rebase origin/main` replays it and forces a second, pointless conflict resolution.

**How to apply:** whenever planning a conflict resolution on a branch whose base was auto-retargeted
by GitHub, run `git merge-base` first and compare it to the recorded base SHA / the old parent head.
If they differ, recommend `rebase --onto` and enumerate what the parent's review round *deleted* —
that set is the silent-resurrection list to check by hand afterwards.
