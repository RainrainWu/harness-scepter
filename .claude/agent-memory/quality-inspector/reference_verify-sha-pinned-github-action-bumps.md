---
name: verify-sha-pinned-github-action-bumps
description: How to verify a Renovate SHA-pin bump of a GitHub Action really matches its version comment — annotated tags need a second dereference or you report a false mismatch, and the file list answers the input-surface question without reading a changelog.
metadata:
  type: reference
---

Reviewing `uses: owner/action@<sha> # vX.Y.Z` bumps: the whole security value is that the SHA
matches the tag. Two things make the check go wrong.

**1. Annotated tags need two hops.** `gh api repos/OWNER/REPO/git/ref/tags/vX.Y.Z` returns
`.object.type == "tag"`, not `"commit"` — its `.object.sha` is the *tag object's* SHA and will
never equal the workflow pin. Comparing them naively reports a false mismatch, i.e. a false 🔴 on
the one check that matters. Dereference:

```
gh api repos/OWNER/REPO/git/tags/<tag-object-sha> --jq '.object.sha, .object.type, .tag'
```

`anthropics/claude-code-action` uses annotated tags.

**2. Input-surface risk is answerable from the file list, not the release notes.** Renovate
excerpts are mostly "Full Changelog" links. Instead:

```
gh api repos/OWNER/REPO/compare/vOLD...vNEW --jq '.files[] | "\(.status)\t\(.filename)"'
```

If the top-level `action.yml` is absent from that list, the declared inputs cannot have changed —
that closes the "renamed/removed input breaks the workflow at runtime" question outright, with no
changelog reading. Follow with `.files[] | select(...) | .patch` for any non-lockfile hit.

`gh` authenticates separately from the GitHub MCP tools and still reads private 9fin repos, so
`gh api repos/9fin/<repo>/pulls/<n>/files --jq '.[] | .patch'` is the authoritative patch — worth
doing even when a diff is pasted into the brief, since [[verify-pr-diff-size-not-title]] applies
to hand-transcribed diffs too. Quote URLs containing `?` when calling `gh api` from zsh, or
globbing eats them; prefer the path-only form with `--jq`.
