# Optional — file the fix as a Linear issue

Offer this **after** relaying the report, and only when all three are true:
- the report has an actionable fix;
- that fix is owned by **RTV** (Retrieval) or **AIH** (AI Hub);
- the fix lands in one of the repositories that team's template lists (table below).

For any other owner or repository, skip this step silently.

Ask with `AskUserQuestion` (`header: "Linear"`, options **Create issue** · **Skip**). Show the drafted title and description in the question so Rain approves the exact text. Create nothing without that consent.

## Team and template

| Team | `team` | `template` (Agentic Issue Template) | Repositories |
|---|---|---|---|
| RTV | `f3969775-557c-48c3-8b08-dea0bb298b7f` | `5367a0b2-b7be-42d1-8d37-16cda7c6a3ee` | search-infra-connector, chat-retrieval, aws-ssm-parameters, document-extraction |
| AIH | `709d93da-e548-4e09-9565-ef40cd409f31` | `3a50903b-8db3-4be8-82e3-65cdfa554cb5` | chat-retrieval, aws-ssm-parameters, k8s-apps, k8s-flux |

Call `mcp__linear__save_issue` with `team`, `template`, `title` and `description`. The template sets the priority, assignee and initial state. The `description` replaces the template's form body, so it must reproduce the form's sections exactly:

```markdown
#### Repository

<one repo from the team's list>

#### Type of Changes

<feature | fix | docs | style | refactor | test | build | others>

#### Prompts

<≤ 3 paragraphs, ≤ 120 words in total>

#### References

<≤ 5 links, one per line, as [label](<url>)>
```

## Writing it agent-friendly

The issue is later implemented by `/implement-issue`, so write the **Prompts** for an agent, not for a human reader:
- **Paragraph 1:** the symptom and its root cause, one sentence each, with exact names: file, resource, error.
- **Paragraph 2:** the change wanted, as an imperative outcome ("Shorten …", "Remove …"). Name constraints and non-goals; do not prescribe line-by-line code.
- **Paragraph 3 (optional):** acceptance, i.e. how to tell it worked (a check, test or metric).

**Title:** title case, ≤ 70 characters, outcome-first, with no ticket ID. For example: `Shorten the SQS Message Visibility Timeout with Transient Errors`.

**References:** pick the ≤ 5 most load-bearing links, preferring permalinks pinned to a SHA (code, failing run, PR). Use no bare URLs and no raw log dumps.

**Afterwards:** relay the new issue's identifier and URL in one line. If the report's `Memory:` line names a recurring issue, add the new ticket to that memory file's **Fix** line.
