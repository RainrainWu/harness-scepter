"""The thresholds and fixed values CLAUDE.md sets. Change them here when CLAUDE.md changes."""

BODY_LIMIT = 65
SOUL_LIMIT = 100
SOUL_SECTIONS = ("Scope", "Peer", "Initiative", "Delivery", "Iteration")
SKILL_SECTIONS = ("Goal", "Invariants", "Contract", "Process", "Heuristics", "References")
REFERENCE_TYPES = ("Criteria", "Method", "Practice", "Communication")
AGENT_SECTIONS = ("Responsibilities", "Invariants", "Heuristics", "Memories", "Communication", "References")
GOAL_LIMIT = 3
HEURISTIC_LIMIT = 5
CONTRACT_LABELS = ("Inputs", "Scope", "Output", "User gates")
EFFORTS = frozenset({"low", "medium", "high", "xhigh", "max"})
AGENT_MODEL = "claude-opus-5-5"
AGENT_EFFORT = "high"
AGENT_MEMORY = "user"
HOME_PLACEHOLDER = "{{CLAUDE_WORK_HOME}}"
AGENT_LINK_PREFIX = f"{HOME_PLACEHOLDER}/agents/"
HOOK_DIRECTORIES = (".githooks", ".husky", ".git-hooks")

SPEC_DIALECT = "https://json-schema.org/draft/2020-12/schema"
