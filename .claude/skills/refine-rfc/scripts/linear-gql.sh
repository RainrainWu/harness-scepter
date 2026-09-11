#!/usr/bin/env bash
# Minimal Linear GraphQL caller for refine-rfc.
#
# Covers only what the Linear MCP server cannot do: reading a comment's
# reactions and resolving a comment thread. Reads the personal API key from the
# macOS keychain so it never appears in a tool call, a transcript, or a
# version-controlled file.
#
# Usage:
#   linear-gql.sh reactions <comment-id>
#   linear-gql.sh resolve   <thread-root-id> [resolving-comment-id]
#   linear-gql.sh unresolve <thread-root-id>
#
# Exit codes:
#   0  success (HTTP 2xx and no GraphQL "errors")
#   2  keychain item missing
#   3  keychain item present but empty — the failure mode that masquerades as a
#      401, because curl then sends an empty Authorization header
#   64 bad usage
#   65 malformed id
#   66 non-2xx HTTP status
#   67 HTTP 2xx carrying a GraphQL "errors" array
#
# The key is fetched in the caller, never inside the `$( )` of a curl header:
# a `return` from a function expanded there cannot fail the script, which is
# how an empty key previously produced a silent 401 with exit 0.

set -euo pipefail

API_URL="https://api.linear.app/graphql"
KEY_SERVICE="linear-api"

api_key() {
  local key
  if ! key=$(security find-generic-password -s "$KEY_SERVICE" -a "$USER" -w 2>/dev/null); then
    {
      echo "No '$KEY_SERVICE' key in the keychain for account '$USER'. Create it once with:"
      echo "  security add-generic-password -s $KEY_SERVICE -a \"\$USER\" -w"
      echo "Run that in a real terminal — an interactive prompt driven through a tool"
      echo "harness can store an empty value without erroring."
    } >&2
    return 2
  fi
  if [ -z "$key" ]; then
    {
      echo "The '$KEY_SERVICE' keychain item exists but is EMPTY, so Linear will"
      echo "answer 401 'not authenticated'. Re-set it in a real terminal:"
      echo "  security delete-generic-password -s $KEY_SERVICE -a \"\$USER\""
      echo "  security add-generic-password -s $KEY_SERVICE -a \"\$USER\" -w"
      echo "Then confirm with (prints a length, not the key):"
      echo "  security find-generic-password -s $KEY_SERVICE -a \"\$USER\" -w | wc -c"
    } >&2
    return 3
  fi
  printf '%s' "$key"
}

require_uuid() {
  if ! printf '%s' "$1" | grep -Eq '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'; then
    echo "Not a UUID: $1" >&2
    exit 65
  fi
}

post() {
  local key resp status body
  # Fetch in the caller so a missing/empty key fails the script, not a subshell.
  key=$(api_key) || exit $?

  resp=$(curl -sS -w $'\n%{http_code}' -X POST "$API_URL" \
    -H "Authorization: $key" \
    -H "Content-Type: application/json" \
    -d "$1")

  status="${resp##*$'\n'}"
  body="${resp%$'\n'*}"
  printf '%s\n' "$body"

  if [ "$status" -lt 200 ] || [ "$status" -ge 300 ]; then
    echo "Linear returned HTTP $status — treat the body above as the error." >&2
    exit 66
  fi
  if printf '%s' "$body" | grep -q '"errors"'; then
    echo "Linear returned HTTP $status with a GraphQL errors array." >&2
    exit 67
  fi
}

REACTIONS='query($id:String!){comment(id:$id){id parentId resolvedAt reactionData url}}'
RESOLVE_WITH_REPLY='mutation($id:String!,$r:String){commentResolve(id:$id,resolvingCommentId:$r){success comment{id resolvedAt}}}'
RESOLVE_BARE='mutation($id:String!){commentResolve(id:$id){success comment{id resolvedAt}}}'
UNRESOLVE='mutation($id:String!){commentUnresolve(id:$id){success comment{id resolvedAt}}}'

case "${1:-}" in
  reactions)
    cid="${2:?comment id required}"
    require_uuid "$cid"
    post "$(printf '{"query":"%s","variables":{"id":"%s"}}' "$REACTIONS" "$cid")"
    ;;
  resolve)
    root="${2:?thread root comment id required}"
    require_uuid "$root"
    if [ -n "${3:-}" ]; then
      require_uuid "$3"
      post "$(printf '{"query":"%s","variables":{"id":"%s","r":"%s"}}' "$RESOLVE_WITH_REPLY" "$root" "$3")"
    else
      post "$(printf '{"query":"%s","variables":{"id":"%s"}}' "$RESOLVE_BARE" "$root")"
    fi
    ;;
  unresolve)
    root="${2:?thread root comment id required}"
    require_uuid "$root"
    post "$(printf '{"query":"%s","variables":{"id":"%s"}}' "$UNRESOLVE" "$root")"
    ;;
  *)
    echo "usage: linear-gql.sh reactions <comment-id> | resolve <thread-root-id> [resolving-comment-id] | unresolve <thread-root-id>" >&2
    exit 64
    ;;
esac
