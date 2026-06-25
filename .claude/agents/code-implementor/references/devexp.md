# DevExp & Deployment Changes

Covers Terraform, Dockerfiles, Makefiles, virtual-env / dependency manifests, GitHub Actions workflows, and JSON/YAML static configs.

---

## Workflow

### Step 1 — Understand scope & requirements
Identify what changes, why, and which environments are affected. List every sub-system that may be touched. Record any version numbers now — you'll verify them in Step 3.

### Step 2 — Check current implementation & existing patterns
Read all relevant files. **Find the closest existing example of the same kind of change and treat it as the template** — deviate only where requirements force it.

- Terraform: `terraform/`, `env/staging/`, `env/prod/`, `variables.tf`, `versions.tf`.
- Docker: `Dockerfile` / `docker-compose.yml`, base image tag, pinned tool versions.
- Makefile: all existing targets — which are PHONY, which hit real services, which are idempotent.
- Deps: tool in use (`uv`/Poetry/`requirements.txt`), lockfile, Python version in `.python-version`.
- GHA: trigger events, job order, secret references, how third-party actions are pinned.
- YAML/JSON configs: full file, schema, which fields are environment-specific.

Cross-check staging ↔ prod for parity issues before touching anything.

### Step 3 — Verify against official documentation
Use `WebSearch`/`WebFetch` freely. Check docs at the **exact version in the repo**, not latest.
- Terraform providers → Terraform Registry. GHA actions → fetch `action.yml` at the pinned SHA. Docker images → Docker Hub / vendor registry. Python/Node packages → PyPI / npm.
- **Internal 9fin tools** (CodeArtifact packages, `9fin/*` Terraform modules, internal GHA actions) are not on public registries — read their source directly from the local path or `9fin` GitHub org. Never invent interfaces; note in the output what was verified internally vs publicly.

### Step 4 — Build a todo list
Before writing anything, produce an ordered checklist of every file/resource that changes and why. Include downstream effects (e.g. SSM parameter → Terraform variable → ECS task env block). Do not start implementing until the list is complete.

### Step 5 — Implement one by one
Work through the todo list in order, making the minimal change per item.
- **Terraform** — `terraform fmt` after edits; never `terraform apply`.
- **GHA** — third-party actions pinned to full commit SHA (`@<sha> # vX.Y.Z`); never mutable tags. 9fin internal actions follow the convention already in the file.
- **Docker** — pin base images to digest or immutable tag; never `latest`.
- **Makefile** — every non-file target declared `.PHONY`; dependency-install targets must be idempotent.
- **Deps** — use the repo's pinned tool only; don't mix. CodeArtifact repos require `nine aws codeartifact token` first.
- **YAML/JSON** — run `make lint` / `yamllint` / `cfn-lint` if available; env-specific values in the correct env file only.

### Step 6 — Comprehensive review
1. Staging ↔ prod parity — consistent updates; any intentional divergence noted explicitly.
2. Secret hygiene — no literals; all sensitive values from SSM, env vars, or `var.*`.
3. Version consistency — same version string wherever it appears.
4. No orphaned Terraform `variable`/`output` blocks after the change.
5. GHA triggers are correct and scoped appropriately.
6. Lint/format clean.
7. State the blast radius: what happens in staging vs prod on next deploy/apply/push.
