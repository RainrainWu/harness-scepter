# gh CLI usages

Central reference for every `gh` CLI invocation the `/implement-issue` flow makes. `pr-initiation.md`, `pr-refinement.md`, and `verify.md` link here by anchor rather than inlining commands, so the flow files stay short.

Local `git` operations (`commit`, `push`, `worktree`, `diff`) are **not** in this file — they are inline in the flow files because they are local git, not `gh`.

## Reads

### gh:pr-view
Read a PR's core fields (URL, state, draft flag, body, head ref, commits, labels).
```bash
gh pr view <number> --repo 9fin/<repo> --json url,state,isDraft,body,headRefName,commits,labels
```
Used by: `verify.md` (both paths).

### gh:review-threads
Read every review thread with its `isResolved` state. **GraphQL only** — REST doesn't expose thread resolution state.
```bash
gh api graphql -f query='
query {
  repository(owner: "9fin", name: "<repo>") {
    pullRequest(number: <number>) {
      reviewThreads(first: 100) {
        nodes {
          id
          isResolved
          comments(first: 20) { nodes { databaseId author { login } path line body } }
        }
      }
    }
  }
}'
```
Used by: `pr-refinement.md` § R1, `verify.md` refinement benchmark 3.

### gh:pr-level-reviews
Read submitted PR-level review bodies (no thread state).
```bash
gh api repos/9fin/<repo>/pulls/<number>/reviews
```
Used by: `pr-refinement.md` § R1.

### gh:pending-reviews
Detect draft reviews the reviewer has not yet submitted. Only surfaces pending reviews visible to the auth token; any hit is a blocker signal for the main thread.
```bash
gh api repos/9fin/<repo>/pulls/<number>/reviews --jq '[.[] | select(.state == "PENDING")]'
```
Used by: `pr-refinement.md` § R1 pending-review gate.

### gh:default-branch
Look up the repo's default branch name.
```bash
gh repo view 9fin/<repo> --json defaultBranchRef -q .defaultBranchRef.name
```
Used by: `pr-initiation.md` § Commit step 3.

### gh:comment-exists
Confirm a comment URL resolves (200 = exists). Used to verify the refinement summary comment landed.
```bash
gh api repos/9fin/<repo>/issues/comments/<id>
```
Used by: `verify.md` refinement benchmark 4.

## Writes

### gh:create-draft-pr
Open the initial draft PR. **Title: `<TICKET-ID> <Capitalised summary>` — no Conventional Commits `<type>:` prefix, first word of the summary capitalised** (that prefix + lowercase live on the commit message, not the PR title). Body must open with `> 🤖 This PR was initiated by Rain's Claude agent at <timestamp>.` + **Summary** (≤3 intent bullets) + **References**. Honour `.github/PULL_REQUEST_TEMPLATE.md` if present.
```bash
gh pr create --repo 9fin/<repo> --draft --base <default> --head <branch> --assignee rain-9fin --title "<TICKET-ID> <Capitalised summary>" --body "<body>"
```
Used by: `pr-initiation.md` § Commit step 5.

### gh:reply-to-thread
Reply to a review thread. Target the thread's **first-comment `databaseId`** (from `gh:review-threads`), not the thread id.
```bash
gh api repos/9fin/<repo>/pulls/<number>/comments/<first-comment-databaseId>/replies \
  -f body="Addressed by Rain's Claude agent in commit <short-sha>."
```
Used by: `pr-refinement.md` § R6 step 3.

### gh:resolve-thread
Mark a review thread resolved via GraphQL mutation.
```bash
gh api graphql -f query='mutation { resolveReviewThread(input: {threadId: "<thread-id>"}) { thread { isResolved } } }'
```
Used by: `pr-refinement.md` § R6 step 3.

### gh:pr-comment
Post a PR-level (issue-level) comment — used for the refinement summary comment.
```bash
gh pr comment <number> --repo 9fin/<repo> --body "<body>"
```
Used by: `pr-refinement.md` § R6 step 4.

### gh:pr-edit-body
Update the PR description. Preserve the rest of the body (Summary, References); only rewrite the `🤖` timestamp line and the verb (`initiated` → `refined`).
```bash
gh pr edit <number> --repo 9fin/<repo> --body "<new body>"
```
Used by: `pr-refinement.md` § R6 step 5.
