# Business Logic Changes

Covers user-facing features, internal ad-hoc functions, data processing, service integrations, logging, metrics, and traces. Catch-all for anything not classified as `devexp` or `test-cases`.

---

## Workflow

### Step 1 — Understand scope & requirements
Identify what changes, why, and who is affected (end users, internal tooling, downstream services). Clarify edge cases and error conditions upfront. Note every external service or interface touched — you'll verify their APIs in Step 3.

### Step 2 — Check current implementation & patterns
Read the existing code before writing anything. **Find the closest existing implementation of the same kind and treat it as the template.**

- Architectural layer ownership — which layer/module owns this responsibility in this repo (handler, use case, service, gateway, repository, …).
- How similar features or data flows are structured end-to-end.
- Existing service clients, SDK wrappers, or gateway classes for any external service involved.
- Shared domain models, DTOs, validators, and error types already in use.
- Dependency injection wiring — how existing components are constructed and wired, including in tests.
- Logging, error handling, and Sentry reporting conventions for this layer.

### Step 3 — Verify service interfaces and API usage
For every external service or library the change integrates with, verify the interface at the **exact version in the repo** — don't rely on training-data knowledge.
- Use `WebSearch`/`WebFetch` freely.
- For 9fin internal services (shared libraries, internal APIs, platform services), read the source or the internal docs directly from the `9fin` GitHub org or local path — never invent method signatures or payload shapes.
- Confirm request/response schemas, authentication patterns, pagination, error codes, and any rate-limit or retry requirements.
- Note in the output what was verified publicly vs internally.

### Step 4 — Build a todo list
Before writing anything, produce an ordered checklist of every file and component that changes and why. Include downstream effects (e.g. new gateway method → new use-case call → new handler field → new DTO field). Do not start implementing until the list is complete.

### Step 5 — Implement one by one
Work through the todo list in order.
- **Layer discipline** — place code in the layer the repo already uses for this kind of responsibility. Don't put business logic in handlers or direct SDK calls in domain code.
- **Reuse first** — prefer extending an existing client, model, or utility over creating a parallel one.
- **Error handling** — catch at sensible boundaries only; propagate with enough context to diagnose. Use the repo's established error types and Sentry conventions.
- **Type safety** — full type hints on public interfaces (Python) or explicit TypeScript types (no `any`). Match the depth the repo already uses.
- **No hardcoded values** — credentials, endpoints, feature flags, and environment-specific config come from environment variables, SSM, or the repo's config layer.
- **Observability** — logging, metrics, and traces follow the repo's established conventions (log levels, structured fields, metric names, span attributes). Reuse existing logger instances, metric clients, and tracer setup; don't create parallel ones. Sensitive data (PII, credentials) must never appear in log fields or span attributes.
- **No dead code** — no commented-out blocks, unused imports, or TODO stubs left in the final diff.

### Step 6 — Comprehensive review
1. The change sits in the correct architectural layer for this repo.
2. No business logic leaked into infrastructure/handler layers; no direct SDK calls from domain code.
3. All external service interfaces match the verified docs/source — method names, payload shapes, auth.
4. Error paths are handled and logged at the right boundaries.
5. No hardcoded secrets, endpoints, or environment-specific literals.
6. Type annotations complete on public interfaces.
7. Logging, metrics, and traces use the repo's established conventions — correct log levels, structured fields, no PII in emitted data.
8. The change is covered by tests (or a test-cases change is explicitly flagged as a follow-up).
