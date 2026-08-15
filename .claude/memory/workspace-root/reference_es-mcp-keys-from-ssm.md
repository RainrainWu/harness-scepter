---
name: es-mcp-keys-from-ssm
description: "elasticsearch-staging/prod MCP servers fetch their Elastic API key from SSM at launch via wrapper scripts, not plaintext in ~/.claude.json"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 0c314914-93e6-4c21-8518-b1c4217153ec
---

The `elasticsearch-staging` and `elasticsearch-prod` MCP servers in `~/.claude.json` no longer hold a plaintext `Authorization: ApiKey …` header. Each `command` is a wrapper that fetches the key from SSM at launch and execs `npx mcp-remote <endpoint> --header "Authorization:ApiKey $KEY"`.

- Wrappers: `claude-workspace/.claude/bin/elasticsearch-{staging,prod}-mcp.sh` (git-tracked; the `~/.claude.json` wiring is not).
- SSM param (same name both accounts): `/chat-retrieval/elastic-mcp-api-key` (SecureString), defined in `aws-ssm-parameters/terraform/ssm-classic/service-chat-retrieval.tf`.
- Fetch uses `nine aws exec` with the per-env role — staging=`power-access`, production=`ddep-team-chat-retrieval` (see [[nine-prod-role]]).
- Requires a valid `nine` session + `nine`/`npx` on PATH at launch; on SSM failure the script exits non-zero and the server shows disconnected (doesn't block Claude startup).

SSM is the source of truth — when migrated, the live SSM keys differed from the old hardcoded ones (they'd rotated), so the servers now use the SSM keys. Related: [[es-live-reads]].
