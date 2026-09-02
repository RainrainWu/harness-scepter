# code-implementor memory

- [search-infra-connector checks need uv-sync](reference_sic-precommit-needs-uv-sync.md) — run `make uv-sync` first in a fresh worktree or pyrefly/pytest fail to spawn
- [chat-retrieval worktree pre-commit](reference_chat-retrieval-worktree-precommit.md) — `make pre-commit` dies on CodeArtifact 401; use the primary clone's `.venv/bin/pre-commit`
- [gh active account lacks 9fin access](reference_gh-active-account-lacks-9fin-access.md) — fetches 404 under `RainrainWu`; use the `rain-9fin` token for git/gh against 9fin repos
- [tfm-aws-ecs-app@v3 autoscaling limits](reference_tfm-aws-ecs-app-v3-autoscaling-limits.md) — ignores desired_count, no enable_autoscaling toggle, no policy-ARN output; shipped fix owns step policies + SQS alarms locally against the module's target (resource_id + treat_missing_data)

