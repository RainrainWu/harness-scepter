#!/usr/bin/env bash
# Set up a worktree that tracks an existing origin/<branch> for the refinement phase.
# Args: <repo-name> <branch-name>
#   <repo-name>    e.g. chat-retrieval
#   <branch-name>  e.g. DOCS-960-fix-off-by-one (must exist on origin)
# Emits KEY=VALUE on stdout: WT=<worktree-path>.
# All $VAR usage is inside this file — the outer Bash call stays expansion-free.

set -euo pipefail

if [ "$#" -ne 2 ]; then
  echo "usage: $0 <repo-name> <branch-name>" >&2
  exit 2
fi

repo=$1
branch=$2

repo_path="/Users/rainwu/Repositories/9fin/$repo"
wt="/Users/rainwu/Repositories/9fin/.implement-issue-worktrees/$branch"

git -C "$repo_path" fetch origin
git -C "$repo_path" worktree remove --force "$wt" 2>/dev/null || true
git -C "$repo_path" worktree prune
git -C "$repo_path" worktree add "$wt" -B "$branch" "origin/$branch"

printf 'WT=%s\n' "$wt"
