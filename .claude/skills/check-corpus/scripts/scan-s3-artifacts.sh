#!/usr/bin/env bash
# scan-s3-artifacts — count objects under type_agnostic/primary/ in the ingestion bucket
# and break down a SAMPLE of them by document_type / document_sub_type from S3 object tags.
# The total is exact (from the listing); the breakdown is estimated from the sample.
# Emits 3 sections as tab-separated rows for the caller to turn into JSON section blocks.
#
# Usage: scan-s3-artifacts.sh --env <staging|production> [--sample <1000|10000|100000|all>]
#        [--progress-file <path>]   progress every 1000 tagged objects, to stderr and this file
#        --sample defaults to 10000. Sampling is systematic (every k-th key), not first-N.

set -euo pipefail

ENV=""
SAMPLE="10000"
PREFIX="type_agnostic/primary/"
PROGRESS_FILE=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --env)    ENV="${2:-}"; shift 2 ;;
    --sample) SAMPLE="${2:-10000}"; shift 2 ;;
    --prefix) PREFIX="${2:-}"; shift 2 ;;
    --progress-file) PROGRESS_FILE="${2:-}"; shift 2 ;;
    -h|--help)
      sed -n '2,9p' "$0"; exit 0 ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
done

# Progress every STEP tagged objects, so a long sample is observable while it runs.
STEP=1000

case "$ENV" in
  staging)
    BUCKET="elasticsearch-ingestion-staging"; AWS_ACCT="staging"; AWS_ROLE="power-access" ;;
  production)
    BUCKET="elasticsearch-ingestion-prod"; AWS_ACCT="production"; AWS_ROLE="ddep-team-chat-retrieval" ;;
  *)
    echo "invalid --env: '${ENV}' (want staging|production)" >&2; exit 2 ;;
esac

if [[ "$SAMPLE" != "all" && ! "$SAMPLE" =~ ^[0-9]+$ ]]; then
  echo "invalid --sample: '${SAMPLE}' (want a positive integer or all)" >&2; exit 2
fi

echo "0. Scope"
printf 'env\t%s\n' "$ENV"
printf 'bucket\t%s\n' "$BUCKET"
printf 'prefix\t%s\n' "$PREFIX"
printf 'sample_requested\t%s\n' "$SAMPLE"
printf 'sampling\tsystematic (every k-th key in listing order)\n'
printf 'scanned_at\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"

D="$(mktemp -d)"
trap 'rm -rf "$D"' EXIT

# --- list, sample, tag ---------------------------------------------------------
# ONE nine exec for the whole read so credentials are acquired once.
# Listing is cheap and exact; get-object-tagging runs only over the sampled keys.
# Tags only — object content is never downloaded.
nine aws exec -a "$AWS_ACCT" --role "$AWS_ROLE" -- bash -c '
  set -uo pipefail
  B="$1"; P="$2"; N="$3"; PF="$4"; STEP="$5"
  T="$(mktemp -d)"
  trap "rm -rf $T" EXIT

  note () {
    printf "progress\t%s\n" "$1" >&2
    [ -n "$PF" ] && printf "%s\ts3\t%s\n" "$(date -u +%H:%M:%S)" "$1" >> "$PF"
    return 0
  }

  note "listing $P"
  aws s3api list-objects-v2 --bucket "$B" --prefix "$P" \
      --query "Contents[].Key" --output text 2>/dev/null \
    | tr "\t" "\n" | sed "/^$/d" | sed "/^None$/d" > "$T/keys"

  TOTAL=$(wc -l < "$T/keys" | tr -d " ")
  printf "TOTAL\t%s\n" "$TOTAL"
  note "listed $TOTAL objects"

  if [ "$TOTAL" -eq 0 ]; then
    printf "SAMPLED\t0\n"; exit 0
  fi

  if [ "$N" = "all" ] || [ "$N" -ge "$TOTAL" ]; then
    cp "$T/keys" "$T/sample"
  else
    STEP=$(( TOTAL / N ))
    [ "$STEP" -lt 1 ] && STEP=1
    awk -v s="$STEP" "NR % s == 1 || s == 1" "$T/keys" | head -n "$N" > "$T/sample"
  fi

  SAMPLED=$(wc -l < "$T/sample" | tr -d " ")
  printf "SAMPLED\t%s\n" "$SAMPLED"
  note "tagging $SAMPLED of $TOTAL objects"

  if [ "$SAMPLED" -gt 50000 ]; then
    printf "warning\tlarge scan: %s get-object-tagging calls\n" "$SAMPLED" >&2
  fi

  I=0
  while read -r key; do
    [ -z "$key" ] && continue
    aws s3api get-object-tagging --bucket "$B" --key "$key" --output json 2>/dev/null
    I=$(( I + 1 ))
    [ $(( I % STEP )) -eq 0 ] && note "tagged $I/$SAMPLED"
  done < "$T/sample" \
  | jq -r "(((.TagSet // []) | map(select(.Key==\"document_type\"))     | first | .Value) // \"(untagged)\")
           + \"\t\" +
           (((.TagSet // []) | map(select(.Key==\"document_sub_type\")) | first | .Value) // \"(untagged)\")" \
  | sort | uniq -c | sort -rn \
  | sed -E "s/^ *([0-9]+) /ROW\t\1\t/"
  note "tagged $SAMPLED/$SAMPLED — done"
' _ "$BUCKET" "$PREFIX" "$SAMPLE" "$PROGRESS_FILE" "$STEP" > "$D/out" || true

TOTAL="$(grep -m1 '^TOTAL' "$D/out" | cut -f2 || echo 0)"
SAMPLED="$(grep -m1 '^SAMPLED' "$D/out" | cut -f2 || echo 0)"
: "${TOTAL:=0}" "${SAMPLED:=0}"

echo
echo "1. Totals"
printf 'total_objects\t%s\n' "$TOTAL"
printf 'sampled\t%s\n' "$SAMPLED"
if [[ "$TOTAL" -gt 0 ]]; then
  printf 'sample_pct\t%s\n' "$(awk -v s="$SAMPLED" -v t="$TOTAL" 'BEGIN{printf "%.1f", s*100/t}')"
else
  printf 'sample_pct\t0.0\n'
fi

echo
echo "2. Tag breakdown (of sample)"
if [[ "$TOTAL" == "0" ]]; then
  echo "EMPTY — no objects under ${PREFIX}"
  exit 0
fi

TAGGED=0
while IFS=$'\t' read -r _marker cnt dtype dsub; do
  [[ -z "${cnt:-}" ]] && continue
  printf '%s\t%s\t%s\n' "$cnt" "$dtype" "$dsub"
  TAGGED=$(( TAGGED + cnt ))
done < <(grep '^ROW' "$D/out" || true)

echo
echo "3. Reconciliation"
printf 'tag_reads_ok\t%s\n' "$TAGGED"
printf 'tag_reads_failed\t%s\n' "$(( SAMPLED - TAGGED ))"
