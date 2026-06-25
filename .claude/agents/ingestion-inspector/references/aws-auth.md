# AWS Auth & Environment Routing

## Env → account / role / endpoint

| env | account | `--role` | ES data endpoint |
|---|---|---|---|
| staging | `422697756335` | `power-access` | `https://staging2.es.vpce.eu-west-1.aws.elastic-cloud.com:443` |
| production | `120164740782` | `ddep-team-chat-retrieval` | `https://ninefin-prod.es.vpce.eu-west-1.aws.elastic-cloud.com:443` |

`power-access` is **invalid in production** — it returns `You have entered an invalid role in your flag`. Endpoint + account + role + API key + MCP server must all be the same env; never mix.

## ES API key

Read from SSM SecureString **`/chat-retrieval/elastic-mcp-api-key`** in the env-matched account. Pass only in the `Authorization: ApiKey <key>` header — never echo, paste into chat, or write to a file. Shell state does not persist between Bash calls — re-load at the top of every Bash invocation:

```bash
ENV=staging  # or production
if [ "$ENV" = "production" ]; then
  ES="https://ninefin-prod.es.vpce.eu-west-1.aws.elastic-cloud.com:443"
  ACCT=production; ROLE=ddep-team-chat-retrieval
else
  ES="https://staging2.es.vpce.eu-west-1.aws.elastic-cloud.com:443"
  ACCT=staging; ROLE=power-access
fi
KEY=$(nine aws exec -a "$ACCT" --role "$ROLE" -- \
        aws ssm get-parameter --name /chat-retrieval/elastic-mcp-api-key \
        --with-decryption --query Parameter.Value --output text 2>/dev/null \
      | sed -E 's/^(Authorization: *)?ApiKey +//')
[ -n "$KEY" ] && [ "$KEY" != "None" ] \
  && echo "key loaded (${#KEY} chars)" \
  || { echo "NO KEY — refresh nine auth (SSO/VPN)"; exit 1; }
esget() { curl -sS -w '\nHTTP %{http_code}\n' --max-time 25 -X GET "$ES/$1" \
            -H "Authorization: ApiKey $KEY"; }
```

If `nine`/SSM is unreachable, say so and stop — do not proceed keyless.
