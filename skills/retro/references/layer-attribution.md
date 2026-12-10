# retro layer attribution

How to decide which layer a problem belongs to. Read this before attributing patterns to layers.

## Layers

- Tool: a check that decides the matter without judgment, such as a lint rule, a type, a test, a
  CI gate, or a check in harness-scepter's scripts/check.py.
- SOUL: scope, decision rights, escalation conditions and routing.
- Skill: the task contract and its gates.
- Agent: the domain principles in an agent's references.
- Memory: wrong or stale facts.
- Tool permissions: what the bot or an agent may run.
- The owner's own process: how and when the owner answers, reviews and approves.

## Choosing the layer

First ask whether a tool could catch the problem. If one could, propose the tool, in the repository
where the problem happens, instead of a written rule: rules, skills and prompts hold only what no
tool can decide. Otherwise, fix the problem in the lowest layer that fully explains it. From lowest
to highest: memory, agent, skill, SOUL. Tool permissions and the owner's process are never changed
by a proposal; findings there become feedback for the owner.

## Examples

- Tool: the same review comment recurs across pull requests → a lint rule or test in that
  repository, so it is caught before review.
- Tool: proposals keep breaking a CLAUDE.md rule that a script could decide → a check in
  harness-scepter's scripts/check.py.
- SOUL: events of one kind keep reaching the wrong skill → the routing in the SOUL.
- Skill: a skill keeps running without an input it needs, because no gate stops it → the skill's
  gates.
- Agent: reviews keep missing the same kind of bug → the agent's review reference.
- Memory: reports keep naming a team that was renamed → a stale fact in memory.
- Tool permissions: a run fails because a tool is not allowed → feedback for the owner.
- The owner's process: approvals keep arriving after the deadline they gate → feedback for the
  owner.
