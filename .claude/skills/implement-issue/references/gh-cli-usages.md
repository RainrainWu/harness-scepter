# gh CLI usages

Every `gh` invocation the `/implement-issue` flow makes; flow files link here by anchor instead of inlining. Local `git` (`commit`, `push`, `worktree`, `diff`) stays inline in the flow files.

## Reads
### gh:pr-view
PR core fields. Used by `verify.md` (all three paths).
```bash
gh pr view <number> --repo 9fin/<repo> --json url,state,isDraft,body,headRefName,commits,labels,assignees
```
### gh:review-threads
Every review thread with its `isResolved` state. **GraphQL only** — REST doesn't expose thread resolution state. Used by `pr-refinement.md` § R1, `verify.md` refinement benchmark 3.
```bash
gh api graphql -f query='query { repository(owner: "9fin", name: "<repo>") {
  pullRequest(number: <number>) { reviewThreads(first: 100) { nodes { id isResolved
    comments(first: 20) { nodes { databaseId author { login } path line body } } } } } } }'
```
### gh:pr-level-reviews
Submitted PR-level review bodies (no thread state). Used by `pr-refinement.md` § R1.
```bash
gh api repos/9fin/<repo>/pulls/<number>/reviews
```
### gh:pending-reviews
Draft reviews the reviewer has not submitted, limited to those visible to the auth token; any hit is a blocker signal for the main thread. Used by `pr-refinement.md` § R1 pending-review gate.
```bash
gh api repos/9fin/<repo>/pulls/<number>/reviews --jq '[.[] | select(.state == "PENDING")]'
```
### gh:default-branch
Used by `pr-initiation.md` § Commit step 3.
```bash
gh repo view 9fin/<repo> --json defaultBranchRef -q .defaultBranchRef.name
```
### gh:comment-exists
Confirm a comment URL resolves (200 = exists). Used by `verify.md` refinement benchmark 4.
```bash
gh api repos/9fin/<repo>/issues/comments/<id>
```

## Writes
### gh:create-draft-pr
**Title: `<TICKET-ID> <Capitalised summary>`** — no Conventional Commits `<type>:` prefix, first word capitalised (prefix + lowercase live on the commit message). Body: the `🤖` initiation line + Summary + References, nothing else (`pr-initiation.md` § Commit step 5). Honour `.github/PULL_REQUEST_TEMPLATE.md` if present. Used by `pr-initiation.md` § Commit step 5.
```bash
gh pr create --repo 9fin/<repo> --draft --base <default> --head <branch> --assignee rain-9fin --title "<TICKET-ID> <Capitalised summary>" --body "<body>"
```
### gh:reply-to-thread
Target the thread's **first-comment `databaseId`** (from `gh:review-threads`), not the thread id. Used by `pr-refinement.md` § R6 step 3.
```bash
gh api repos/9fin/<repo>/pulls/<number>/comments/<first-comment-databaseId>/replies \
  -f body="Addressed by Rain's Claude agent in commit <short-sha>."
```
### gh:resolve-thread
Used by `pr-refinement.md` § R6 step 3.
```bash
gh api graphql -f query='mutation { resolveReviewThread(input: {threadId: "<thread-id>"}) { thread { isResolved } } }'
```
### gh:pr-comment
PR-level (issue-level) comment — the refinement / reconciliation summary comment. Used by `pr-refinement.md` § R6 step 4, `resolve-conflict.md` § RC6 step 3.
```bash
gh pr comment <number> --repo 9fin/<repo> --body "<body>"
```
### gh:pr-edit-body
Rewrite only the `🤖` timestamp line and its verb; preserve Summary + References, and delete any section that has crept in beyond them (`pr-initiation.md` § Commit step 5). Used by `pr-refinement.md` § R6 step 5, `resolve-conflict.md` § RC6 step 4.
```bash
gh pr edit <number> --repo 9fin/<repo> --body "<new body>"
```
