# search-infra-connector — review guidance

> **Source of truth:** the `auto-review` job's `prompt:` in [`search-infra-connector/.github/workflows/claude.yml`](https://github.com/9fin/search-infra-connector/blob/main/.github/workflows/claude.yml). This file mirrors those review criteria for the read-only `pr-review` skill. If the workflow prompt changes, update this file to match.
>
> **Delivery:** the source prompt posts to GitHub (`gh pr comment`, inline comments). The `pr-review` skill is **read-only** — render this review **in chat**, keeping the checklist/verdict format below. Don't post anything.

Review a `search-infra-connector` PR against these focus areas. This is the primary frame; layer the matching `type-*.md` rubric on top for extra depth, under the shared frame in `review-rubrics.md`.

## Focus areas

**1. Code duplication and consistency**
- Check whether the changes duplicate existing utilities, helpers, or similar code — browse the repo to confirm.
- Flag conflicts or inconsistencies with other parts of the codebase.
- Check new code and files are placed in the correct directories, following the repo's existing structure (see its `CLAUDE.md`).

**2. OpenAI Agents SDK usage**
- When the PR touches code using the OpenAI Agents SDK, check it against the SDK's docs and examples for correct usage and best practices.
- Look for breaking changes / migration notes and flag any use of old patterns replaced in newer versions.
- Reference source: the SDK is `openai/openai-agents-python`. If `/tmp/openai-agents-sdk` is present locally, use it (check `/tmp/openai-agents-sdk/docs/release.md` for breaking changes); otherwise consult the SDK docs via `WebFetch`/`WebSearch`. If you can't consult it at all, say so rather than guessing.

**3. Code quality and best practices**
- Prefer simple, maintainable solutions with less code. Only add complexity when genuinely necessary.
- Follow best practices for the repo's Python version (infer from the code if unspecified — e.g. Python 3.9+ uses built-in generics `dict`/`list`, not `Dict`/`List`).
- Validate core data objects with Pydantic (v2, or the version already in the repo).
- Google-style docstrings for function definitions.
- Core logic should be well tested.
- README stays up to date with any change to developer experience.

**4. PR size and reviewability**
- Rule of thumb: PRs shouldn't exceed ~500 lines of meaningful change. Exclude auto-generated files (migrations, lockfiles, OpenAPI specs), test fixtures/snapshots, and config boilerplate from the count.
- If a PR exceeds this, flag it and suggest how to split it into smaller, independently reviewable PRs.
- Large PRs must have a thorough description explaining architectural decisions — a large diff with a thin description is a red flag.

**5. Potential bugs or issues**
- Flag edge cases not handled nor tested.
- Flag potential breaking changes to the **document ingestion schema**.

**6. Security implications**
- No logging of sensitive data; no hard-coded secrets.
- Use the minimum permissions the service requires.

**7. Performance considerations**
- Flag performance bottlenecks that could slow the ingestion pipeline or bloat storage.
- Check Elasticsearch index settings and field mappings are reasonable for the data being ingested.
- Check Elasticsearch search templates are optimised for performance.

## Output contract (reproduce in chat)

- **At the top:** a filled-in checklist with one item per focus area above — ✅ pass / ❌ fail.
- **Inline findings:** assign a severity — 🔴 Critical, 🟠 Major, 🟡 Minor, 🟢 Nitpick — and cite `file:line`.
- **At the end:** an overall verdict — **APPROVE**, **REQUEST_CHANGES**, or **NEEDS_DISCUSSION**.
- Include at least one positive observation about the PR.
- Only flag issues you're confident about. If uncertain, note the uncertainty rather than presenting it as a definitive finding.
