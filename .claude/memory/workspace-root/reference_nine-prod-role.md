---
name: nine-prod-role
description: "nine CLI role names differ by env — staging uses power-access, production uses ddep-team-chat-retrieval"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 6752b16b-c312-4d58-83a3-7d766da69c6d
  modified: 2026-08-14T21:07:27.794Z
---

For `nine aws exec`, the role flag value differs by environment:

- **staging** (account `422697756335`): `--role power-access`.
- **production** (account `120164740782`): `--role ddep-team-chat-retrieval` — this is Rain's preferred prod role. `power-access` is **invalid** in prod ("You have entered an invalid role in your flag").

`read-only` also resolves in prod and is enough for read-only ops, but Rain asked to standardise on `ddep-team-chat-retrieval`. Tried-and-failed prod role names: `power`, `power-access`, `read-access`, `view`, `readonly`, `ViewOnlyAccess`, `AdministratorAccess`, `admin`, `power-user`, `developer`.

This mapping is baked into the ingestion-health / check-artifacts skill reference files and the `ingestion-inspector` agent body (the agent reads `--role <role>` and substitutes by env). If a new prod role is ever needed, probe with `nine aws exec -a production --role <name> -- aws sts get-caller-identity`.
