# tool-watch classification

How to sort scan results and choose each tool's recommended action. Read this before sorting.

## Update types and categories

Classify each update against the version the caller runs. An update can be of more than one type;
sort it into the most urgent category it qualifies for, in the order act now, plan, watch, ignore.

| Update type | When | Category |
|---|---|---|
| Security | The update fixes a published vulnerability or security advisory that affects the version in use | Act now |
| End of life | The version in use has reached, or has an announced date for, the end of its support, after which it gets no more fixes | Act now when support ends within 90 days; plan otherwise |
| Major | The update changes the major version, or its release notes announce breaking changes or removals. For a tool that does not use semantic versioning, any release with breaking changes or removals counts | Plan |
| Deprecation | A deprecation that affects how the stack uses the tool | Plan |
| Pricing or license | A change to the tool's pricing or license terms | Act now when it takes effect within 90 days; plan otherwise |
| Minor | A backward-compatible release that adds features or announces deprecations | Watch |
| Patch | A backward-compatible release with fixes only | Ignore, unless it fixes a security issue (then act now) |

## From watchlist status to recommended action

The category sets the starting action: act now means upgrade now, plan means plan, watch means
watch, and ignore means ignore. tech-scout's status for the core tool can change it:

| Status | Recommended action |
|---|---|
| Keep, or Watch alternatives | The category's action |
| Evaluate replacement | Plan at most, and recommend a replace run before sizing an upgrade, so the effort goes to the right tool |
| Replace | Ignore new versions, except security fixes and end of life, which stay act now |

An act-now item that tech-scout reports as having no safe upgrade path needs a human call, so the
user gate for decisions that need a human call in SKILL.md applies.
