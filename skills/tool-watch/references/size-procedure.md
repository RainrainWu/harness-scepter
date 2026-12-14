# tool-watch size procedure

How to size a draft upgrade of one tool to a target version. Read this before starting size mode,
and send these steps to tech-scout in one task, together with the tool, its current version from the
caller, and the target version.

## 1. Confirm the repository and branch

- Confirm the working directory is inside a git repository (`git rev-parse --is-inside-work-tree`);
  if it is not, the user gate in SKILL.md applies.
- Record the current branch (`git branch --show-current`). If it is the default branch, create a
  working branch for the draft and record its name. Never commit on the default branch or push,
  because size mode works in the caller's own checkout and the draft stays local.

## 2. Apply the upgrade

- Move every pin together: base image, language version constraint, manifest, lockfile and
  continuous integration configuration. Add a minimum-version floor so the resolver cannot fall
  back silently.
- Confirm the resolved version actually changed in the lockfile, the installed version or the
  image. A pinned transitive dependency, a cached layer or an unchanged lockfile makes the upgrade
  a silent no-op.
- Install, build, and run the project's tests.

## 3. Collect what broke, grouped by category

- Installation: dependency conflicts or resolution failures.
- Build: compile, packaging or image errors.
- Tests: failing tests.

For each break, record the file, the error and its cause.

## 4. Estimate effort

Base the estimate on, and show:
- the files touched, by the upgrade itself and by the fixes it needs;
- the categories of breakage found in step 3;
- the unknowns: anything that could not be installed, built, tested or explained.

Give the estimate as small (under a day), medium (up to a week) or large (longer), together with
what it is based on.
