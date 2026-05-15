---
name: overview
description: Analyze the current codebase by reviewing the project structure, focusing primarily on the source code (excluding test cases). Determine the dependencies among the top two levels of modules by resolving their import relationships. Triggers only when the user execute `/overview` command explicitly.
allowed-tools: "Bash(tree *) Bash(ls *) Bash(grep *) Bash(rm overview.md) Write(overview.md) Edit(overview.md)"
metadata:
 author: Rain Wu (rain@9fin.com)
 version: 1.0.0
 category: documentation
 tags: [visualization, knowledge-base]
---

# Overview

## Instructions

Copy this checklist and check off items as you complete them:

```markdown
Task Progress:
- [ ] Step 1: Layout the Source Code Directory
- [ ] Step 2: Organize the Module Dependencies
- [ ] Step 3: Generate the Desired Markdown File
- [ ] Step 4: Verify the Generated File
```

### Step 1: Layout the Source Code Directory

Layout the source code directory with zsh commands (i.e. `tree`).

Example:

```zsh
$ tree src
```

If execution fails, common issues include:

1. Incorrect directory name, look for the right dir with `ls` command.

### Step 2: Organize the Module Dependencies

Think hard about the module dependencies upfront, group the similar modules together by the usages and layers.

### Step 3: Generate the Desired Markdown File

Generate the desired `overview.md` file, which includes:

1. A Mermaid diagram visualizing the module dependency graph.
2. A concise summary of each primary module.

Overwrite the `overview.md` file if exists, allow all code changes against the file by default.

### Step 4: Verify the Generated File

Read the markdown content of `overview.md` file and double-check it contains:

1. A Mermaid diagram visualizing the module dependency graph.
2. A concise summary of each primary module.

If failed, sort out the missing item and make it up.
