#!/usr/bin/env bash
# Set up a fresh worktree for the new-implementation phase.
# Args: <repo-name> <branch-name> <ticket-prefix>
#   <repo-name>       e.g. chat-retrieval
#   <branch-name>     e.g. DOCS-960-fix-off-by-one
#   <ticket-prefix>   e.g. DOCS-960
# Emits KEY=VALUE lines on stdout: WT=<worktree-path>, DEFAULT=<default-branch>.
# All $VAR / $(...) usage is inside this file — invoking as
# `bash <this-script> arg arg arg` keeps the outer Bash call
# free of expansions and satisfies Claude Code's permission checks.

set -euo pipefail

if [ "$#" -ne 3 ]; then
  echo "usage: $0 <repo-name> <branch-name> <ticket-prefix>" >&2
  exit 2
fi

repo=$1
branch=$2
ticket_prefix=$3

repo_path="/Users/rainwu/Repositories/9fin/$repo"
wt="/Users/rainwu/Repositories/9fin/.implement-issue-worktrees/$branch"

git -C "$repo_path" fetch origin

default=$(gh repo view "9fin/$repo" --json defaultBranchRef -q .defaultBranchRef.name 2>/dev/null \
          || git -C "$repo_path" symbolic-ref --short refs/remotes/origin/HEAD | sed 's#^origin/##')

git -C "$repo_path" worktree remove --force "$wt" 2>/dev/null || true
git -C "$repo_path" worktree prune

git -C "$repo_path" branch --list "${ticket_prefix}*" --format '%(refname:short)' \
  | xargs -r -n1 git -C "$repo_path" branch -D

git -C "$repo_path" worktree add "$wt" -b "$branch" "origin/$default"

printf 'WT=%s\nDEFAULT=%s\n' "$wt" "$default"
