#!/usr/bin/env bash
# Launches the elasticsearch-prod MCP server (Elastic Agent Builder, production).
#
# The Elastic API key is NOT stored in this repo or in ~/.claude.json — it is
# fetched at launch time from AWS SSM (production), so the secret lives only in
# Parameter Store. See ~/.claude.json -> mcpServers["elasticsearch-prod"].
#
#   SSM param : /chat-retrieval/elastic-mcp-api-key  (SecureString, production)
#   defined in: aws-ssm-parameters/terraform/ssm-classic/service-chat-retrieval.tf
set -euo pipefail

ENDPOINT="https://ninefin-prod.kb.vpce.eu-west-1.aws.elastic-cloud.com:443/api/agent_builder/mcp"
SSM_PARAM="/chat-retrieval/elastic-mcp-api-key"

# Production uses the ddep-team-chat-retrieval role (power-access is invalid on
# prod). nine sources the user's shell profile, which prints harmless init noise
# to the tty; the get-parameter value still comes back clean on stdout.
API_KEY="$(nine aws exec -a production --role ddep-team-chat-retrieval -- \
  aws ssm get-parameter --name "$SSM_PARAM" --with-decryption \
  --query "Parameter.Value" --output text)"

if [[ -z "${API_KEY}" || "${API_KEY}" == "None" ]]; then
  echo "elasticsearch-prod-mcp: failed to read ${SSM_PARAM} from SSM (production)" >&2
  exit 1
fi

exec npx -y mcp-remote "$ENDPOINT" \
  --header "Authorization:ApiKey ${API_KEY}"
