# Artifacts Mode — Command Reference

## S3 configuration by environment

| env | bucket | AWS role |
|---|---|---|
| staging | `elasticsearch-ingestion-staging` | `power-access` |
| production | `elasticsearch-ingestion-prod` | `ddep-team-chat-retrieval` |

## Key structure

Objects are stored flat under `type_agnostic/primary/`:

```
type_agnostic/primary/{document_uuid}.gzip
```

`document_type` and `document_sub_type` are **not** in the key path — they are stored as S3 object
tags via `put_object_tagging` (see `search-infra-connector/src/externals/s3.py`). Tag keys:
`document_type`, `document_sub_type`. Ignore other tags (`company_id`, `timestamp`).

If `TagSet` is empty, count the object under `(untagged)/(untagged)`.

## Step 1: Count total objects

```bash
nine aws exec -a {env} --role {role} -- \
  aws s3api list-objects-v2 \
  --bucket {bucket} \
  --prefix "type_agnostic/primary/" \
  --query 'length(Contents[])' \
  --output text
```

The AWS CLI auto-paginates `list-objects-v2` and applies the JMESPath to the aggregated result,
so this yields the **true total** across all pages.

If `length(Contents[])` returns `None` (bucket empty or prefix not found), total = 0 — stop and
report that.

## Step 2: Enumerate all tags (single nine exec call)

Run everything inside one `nine aws exec -- bash -c` invocation so credentials are set once for
all serial `get-object-tagging` calls. Paginate through **all** keys, fetch their tags, extract
`document_type` and `document_sub_type` with jq, then aggregate counts with sort + uniq.

```bash
nine aws exec -a {env} --role {role} -- bash -c '
  BUCKET="{bucket}"

  # Collect ALL keys via full pagination (no --max-items cap)
  KEYS=$(aws s3api list-objects-v2 \
    --bucket "$BUCKET" \
    --prefix "type_agnostic/primary/" \
    --query "Contents[].Key" \
    --output text | tr "\t" "\n")

  # For each key: fetch tags as JSON, emit one "doc_type\tdoc_sub_type" line
  # Do NOT download or parse the object content — tags only
  for key in $KEYS; do
    aws s3api get-object-tagging \
      --bucket "$BUCKET" \
      --key "$key" \
      --output json 2>/dev/null
  done | jq -r "
    (((.TagSet // []) | map(select(.Key==\"document_type\")) | first | .Value) // \"(untagged)\") +
    \"\t\" +
    (((.TagSet // []) | map(select(.Key==\"document_sub_type\")) | first | .Value) // \"(untagged)\")
  " | sort | uniq -c | sort -rn
'
```

**How this works:**
- `list-objects-v2` auto-paginates; all keys are collected before tagging begins.
- `get-object-tagging` reads S3 object tags only — the object content is never downloaded or parsed.
- Tags absent → `first` returns `null` → `// "(untagged)"` kicks in.
- Failed tag reads are suppressed by `2>/dev/null` and produce no output line (excluded from counts).
- Final output: `count\tdoc_type\tdoc_sub_type` per combination, sorted by count descending.

**Expected output sample:**
```
    180 article   company-news
    142 transcript   earnings-call
     95 article   market-analysis
      3 (untagged)   (untagged)
```

## Counting failed tag reads

To know how many objects had tag-read errors (vs. were simply untagged), compare the sum of counts
from Step 2 against the total object count from Step 1:

```bash
# Sum of all counts from Step 2 = successful tag reads
# Total objects (Step 1) - successful reads = failures
```

Report failures as: "N tag reads failed (excluded from percentages)."

## Output format

```
## S3 Artifacts — `type_agnostic/primary/` ({env})
Bucket: `{bucket}`
Scanned: {ISO timestamp}
Total objects: **{total:,}**
Breakdown based on all **{total:,}** objects (full enumeration).

### By document_type × document_sub_type

| document_type | document_sub_type | count | % of sample |
|:---|:---|---:|---:|
| article | company-news | 180 | 43.4% |
| transcript | earnings-call | 142 | 34.3% |
| … | … | … | … |
| (untagged) | (untagged) | 3 | 0.7% |
| **Total** | | **415** | **100%** |

### By document_type (summary)

| document_type | count | % of sample |
|:---|---:|---:|
| article | 275 | 66.3% |
| transcript | 142 | 34.3% |
| … | … | … |
| **Total** | **415** | **100%** |
```

Rules:
- Sort both tables by count descending.
- Always reports full enumeration (no sampling).
- If more than 15 `document_type × document_sub_type` combinations exist, show top 15 then one
  "… N more combinations" row with their combined count and percentage.
- Keep the report under 35 lines.
