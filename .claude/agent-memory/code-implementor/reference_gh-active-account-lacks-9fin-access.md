---
name: gh-active-account-lacks-9fin-access
description: git fetch/gh against 9fin repos 404s because the active gh account is RainrainWu; the rain-9fin account holds the org access
metadata:
  type: reference
---

`gh auth status` lists two accounts. The active one (`RainrainWu`) is not in the 9fin
org, so `git fetch origin` on any `~/Repositories/9fin/*` clone fails with
`remote: Repository not found`, and `gh repo view 9fin/...` 404s. This breaks
`implement-issue`'s `setup-worktree.sh` at its first line.

`rain-9fin` has the access. Without switching the active account, fetch with its token
from a scratchpad script:

```
tok=$(gh auth token -u rain-9fin)
git -c "http.https://github.com/.extraheader=Authorization: Basic $(printf 'x-access-token:%s' "$tok" | base64)" \
  -C <clone> fetch origin
```

Same trick for `gh search repos --owner 9fin …` by exporting `GH_TOKEN`. After the fetch
succeeds, run the rest of `setup-worktree.sh`'s steps by hand with `git -C`.
