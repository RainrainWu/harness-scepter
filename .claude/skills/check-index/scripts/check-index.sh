#!/usr/bin/env bash
# check-index — read the live ES index definition for one index in one env.
# Emits 5 sections as tab-separated rows for the model to render as tables.
#
# Usage: check-index.sh --env <staging|production> --idx <index-or-template-name>

set -euo pipefail

ENV=""
IDX=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --env) ENV="${2:-}"; shift 2 ;;
    --idx) IDX="${2:-}"; shift 2 ;;
    -h|--help)
      sed -n '2,6p' "$0"; exit 0 ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
done

case "$ENV" in
  staging)
    ES="https://staging2.es.vpce.eu-west-1.aws.elastic-cloud.com:443"
    AWS_ACCT="staging"; AWS_ROLE="power-access" ;;
  production)
    ES="https://ninefin-prod.es.vpce.eu-west-1.aws.elastic-cloud.com:443"
    AWS_ACCT="production"; AWS_ROLE="ddep-team-chat-retrieval" ;;
  *)
    echo "invalid --env: '${ENV}' (want staging|production)" >&2; exit 2 ;;
esac

if [[ -z "$IDX" ]]; then
  echo "missing --idx" >&2; exit 2
fi

KEY="$(
  nine aws exec -a "$AWS_ACCT" --role "$AWS_ROLE" -- \
    aws ssm get-parameter --name /chat-retrieval/elastic-mcp-api-key \
    --with-decryption --query Parameter.Value --output text 2>/dev/null \
  | sed -E 's/^(Authorization: *)?ApiKey +//'
)"

if [[ -z "$KEY" || "$KEY" == "None" ]]; then
  echo "NO KEY — refresh nine auth (SSO/VPN); SSM is the only source" >&2
  exit 3
fi

esget () {
  curl -sS --max-time 30 -X GET "$ES/$1" -H "Authorization: ApiKey $KEY"
}

PAT="${IDX}-*"
D="$(mktemp -d)"
trap 'rm -rf "$D"' EXIT

# ------------------------------------------------------------------
# 1. Index template
# ------------------------------------------------------------------
esget "_index_template/$IDX" > "$D/tmpl.json"

if [[ "$(jq '.index_templates | length' "$D/tmpl.json")" -eq 0 ]]; then
  echo "=== 1. Template ==="
  echo "EMPTY"
  echo ""
  echo "=== 1b. Resolve (empty-template fallback) ==="
  esget "_resolve/index/${IDX}*" \
    | jq -r '{indices:(.indices|length), aliases:(.aliases|length),
              first:(.indices[0].name // "null"), alias0:(.aliases[0].name // "null")}
             | to_entries[] | "\(.key)\t\(.value)"'
  exit 0
fi

echo "=== 1. Template ==="
jq -r '.index_templates[0] as $t
  | $t.index_template
  | "name\t\($t.name // "-")",
    "patterns\t\(.index_patterns | join(","))",
    "priority\t\(.priority // "-")",
    "dynamic\t\(.template.mappings.dynamic // "true")",
    "inline_fields\t\((.template.mappings.properties // {}) | length)",
    "lifecycle\t\(.template.settings.index.lifecycle.name // "none")",
    "parse_origination_date\t\(.template.settings.index.lifecycle.parse_origination_date // "false")",
    "alias\t\((.template.aliases // {}) | keys | if length > 0 then .[0] else "—" end)",
    "composed_of\t\((.composed_of // []) | tojson)"
' "$D/tmpl.json"

COMPOSED="$(jq -c '.index_templates[0].index_template.composed_of // []' "$D/tmpl.json")"
LCY="$(jq -r '.index_templates[0].index_template.template.settings.index.lifecycle.name // ""' "$D/tmpl.json")"

# ------------------------------------------------------------------
# 2. Component templates (only if composed_of non-empty)
# ------------------------------------------------------------------
echo ""
echo "=== 2. Components ==="
if [[ "$COMPOSED" == "[]" ]]; then
  echo "INLINE"
else
  esget "_component_template/*" | jq -r --argjson want "$COMPOSED" '
    (.component_templates | map({(.name): .component_template}) | add) as $m
    | $want | to_entries[]
    | .value as $n
    | ($m[$n]) as $c
    | (($c.template.mappings.properties // {}) | length) as $fields
    | "\((.key)+1)\t\($n)\tv\($c.version // "-")\t\($fields)\t\(($fields == 0) and (($c.template.settings // {}) | length) > 0)"'
fi

# ------------------------------------------------------------------
# 3a. ILM policy phases
# ------------------------------------------------------------------
echo ""
echo "=== 3a. ILM policy ==="
if [[ -z "$LCY" ]]; then
  echo "NONE"
else
  esget "_ilm/policy/$LCY" | jq -r --arg LCY "$LCY" '
    .[$LCY].policy.phases
    | to_entries[]
    | .key as $phase
    | .value as $body
    | ($body.actions // {}) as $acts
    | ($acts | to_entries | map("\(.key)=\((.value | tojson) | gsub("\""; ""))") | join(",")) as $act_str
    | "\($phase)\t\($body.min_age // "-")\t\(if $act_str == "" then "-" else $act_str end)"'
fi

# ------------------------------------------------------------------
# 3b. Phase / tier distribution (fetch phases, tiers, and cat once)
# ------------------------------------------------------------------
esget "${PAT}/_ilm/explain" \
  | jq '[.indices | to_entries[] | {index:.key, managed:.value.managed, phase:(.value.phase // null)}]' \
  > "$D/phases.json"
esget "${PAT}/_settings/index.routing.allocation.include._tier_preference?flat_settings=true" \
  | jq '[to_entries[] | {index:.key, tier:(.value.settings["index.routing.allocation.include._tier_preference"] // "unset")}]' \
  > "$D/tiers.json"
esget "_cat/indices/${PAT}?h=index,docs.count,store.size,pri,rep&bytes=b&format=json&s=index" \
  > "$D/cat.json"

echo ""
echo "=== 3b. Phase/tier distribution ==="
jq -nr --slurpfile p "$D/phases.json" --slurpfile t "$D/tiers.json" --slurpfile v "$D/cat.json" '
  ($p[0] | map({(.index): .}) | add) as $ph
  | ($t[0] | map({(.index): .tier}) | add) as $tr
  | ($v[0] | map({index:.index, docs:(."docs.count"|tonumber), bytes:(."store.size"|tonumber)})) as $rows
  | ($rows | map(.bytes) | add) as $total
  | ($total // 0) as $tot
  | $rows
  | map(. + {bucket: (if ($ph[.index].managed // false)
                      then ($ph[.index].phase // "unknown")
                      else ("tier:" + ($tr[.index] // "unset")) end)})
  | group_by(.bucket)
  | map({bucket:.[0].bucket, indices:length, docs:(map(.docs)|add),
         gb:((map(.bytes)|add)/1073741824*100|round/100),
         pct:(if $tot > 0 then ((map(.bytes)|add)/$tot*1000|round/10) else 0 end)})
  | sort_by(-.gb)
  | .[] | "\(.bucket)\t\(.indices)\t\(.docs)\t\(.gb)\t\(.pct)"'

# ------------------------------------------------------------------
# 4. Partition summary
# ------------------------------------------------------------------
echo ""
echo "=== 4. Partition summary ==="
jq -r '
  (sort_by(.index)) as $ix
  | "count\t\($ix|length)",
    "first\t\($ix[0].index)",
    "last\t\($ix[-1].index)",
    "primary_shards\t\([$ix[].pri|tonumber]|add)",
    "total_shards\t\([$ix[]|(.pri|tonumber)*(1+(.rep|tonumber))]|add)",
    "total_docs\t\([$ix[]|(."docs.count"|tonumber)]|add)",
    ($ix[] | select((."docs.count"|tonumber)==0) | "proxy\t\(.index)")
' "$D/cat.json"

# ------------------------------------------------------------------
# 5. Volume by year
# ------------------------------------------------------------------
echo ""
echo "=== 5. Volume by year ==="
jq -r '
  . as $ix
  | (map(."store.size" | tonumber) | add) as $total
  | ($total // 0) as $tot
  | map(. + {
      year: ((.index | match("(20\\d{2}|19\\d{2})") | .captures[0].string) // "unknown")
    })
  | group_by(.year)
  | map({
      year: .[0].year,
      partitions: length,
      docs: (map(."docs.count" | tonumber) | add),
      gb: ((map(."store.size" | tonumber) | add) / 1073741824 * 100 | round / 100),
      pct: (if $tot > 0 then ((map(."store.size" | tonumber) | add) / $tot * 1000 | round / 10) else 0 end)
    })
  | sort_by(.year)
  | .[] | "\(.year)\t\(.partitions)\t\(.docs)\t\(.gb)\t\(.pct)"
' "$D/cat.json"
