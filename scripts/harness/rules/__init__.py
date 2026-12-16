"""One pure function per CLAUDE.md rule family: (RepositorySnapshot) -> findings."""

from harness.rules.agents import check_agents
from harness.rules.bots import check_souls
from harness.rules.diagrams import check_diagram_changes, check_diagrams
from harness.rules.repository import check_no_hooks, check_work_content
from harness.rules.roster import check_roster
from harness.rules.skills import check_skills
from harness.rules.work_home import check_work_home_paths

ALL_RULES = (
    check_skills,
    check_diagrams,
    check_agents,
    check_souls,
    check_roster,
    check_no_hooks,
    check_diagram_changes,
    check_work_content,
    check_work_home_paths,
)

__all__ = [
    "ALL_RULES",
    "check_agents",
    "check_diagram_changes",
    "check_diagrams",
    "check_no_hooks",
    "check_roster",
    "check_skills",
    "check_souls",
    "check_work_content",
    "check_work_home_paths",
]
