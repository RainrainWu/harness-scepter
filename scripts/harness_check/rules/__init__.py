"""One pure function per CLAUDE.md rule family: (RepositorySnapshot) -> findings."""

from harness_check.rules.agents import check_agents
from harness_check.rules.bots import check_souls
from harness_check.rules.diagrams import check_diagram_changes, check_diagrams
from harness_check.rules.repository import check_no_hooks, check_work_content
from harness_check.rules.roster import check_roster
from harness_check.rules.skills import check_skills
from harness_check.rules.work_home import check_work_home_paths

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
