"""One pure function per CLAUDE.md rule family: (RepositorySnapshot) -> findings."""

from harness.entities.rules.agents import check_agents
from harness.entities.rules.bots import check_souls
from harness.entities.rules.diagrams import check_diagram_changes, check_diagrams
from harness.entities.rules.layers import check_layers
from harness.entities.rules.repository import check_no_hooks, check_work_content
from harness.entities.rules.roster import check_roster
from harness.entities.rules.skills import check_skills
from harness.entities.rules.work_home import check_work_home_paths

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
    check_layers,
)
