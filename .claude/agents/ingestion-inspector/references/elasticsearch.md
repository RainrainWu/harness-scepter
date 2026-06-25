# Elasticsearch — Transport Selection

## curl vs Elastic MCP

| Use case | Transport |
|---|---|
| Index/component templates, ILM policies + phase (`_ilm/explain`), aliases, settings, mappings | **curl** the data endpoint |
| Volume/partitioning/shards (`_cat/indices?bytes=b`, `_cat/shards`), tier preference | **curl** |
| Cluster health (`_cluster/*`, `_cat/nodes`, `_cat/allocation`), existence (`_resolve/index`) | **curl** |
| Search, ES\|QL (`execute_esql`/`generate_esql`), `get_document_by_id` | **Elastic MCP** |
| `index_explorer`, `list_indices`, `get_index_mapping`, product/integration docs | **Elastic MCP** (or curl for mappings) |

Rule of thumb: **config / cluster / ILM / templates / partitioning → curl; documents / queries / field exploration → MCP.**

## MCP selection

| env | MCP server |
|---|---|
| staging | `mcp__elasticsearch-staging__*` |
| production | `mcp__elasticsearch-prod__*` |

## Key constraints

- The Kibana console proxy (`/api/console/proxy`) **404s** — always hit the ES data endpoint directly.
- Pass the API key only in `Authorization: ApiKey <key>` — never echo it or write it to a file. See `aws-auth.md` for the loading pattern.
- Endpoint + account + role + key + MCP must all match the same env; never use a staging key against the prod endpoint.
