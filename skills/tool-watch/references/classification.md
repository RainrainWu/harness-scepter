# tool-watch classification

How to sort scan results and choose each tool's recommended action. Read this before sorting.

## Update types

Classify each update against the version the caller runs.
- Security: the update fixes a published vulnerability or security advisory that affects the version
  in use.
- End of life: the version in use has reached, or has an announced date for, the end of its support,
  after which it gets no more fixes.
- Major: the update changes the major version, or its release notes announce breaking changes or
  removals. For a tool that does not use semantic versioning, any release with breaking changes or
  removals counts as major.
- Minor: a backward-compatible release that adds features or announces deprecations.
- Patch: a backward-compatible release with fixes only.

An update can be of more than one type; sort it into the most urgent category it qualifies for.

## Categories

- Act now: security updates, and end of life when support ends within 90 days.
- Plan: major versions and breaking changes, including deprecations that affect how the stack uses
  the tool, and end-of-life dates more than 90 days away.
- Watch: other updates worth tracking, such as minor releases.
- Ignore: patch updates.

Patch-level updates are ignored unless they fix a security issue. A patch that fixes a security
issue is a security update and goes under act now.

## From radar ring to recommended action

The category sets the starting action: act now means upgrade now, plan means plan, watch means
watch, and ignore means ignore. tech-scout's radar ring for the target version can only lower it:
- Adopt: keep the category's action.
- Trial: plan at most; size the upgrade before committing to it.
- Assess: watch at most.
- Hold: ignore the new version for now.

An act-now item whose ring is anything other than adopt needs action but has no safe upgrade path,
so the user gate for decisions that need a human call in SKILL.md applies.
