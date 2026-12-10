"""One pure function per CLAUDE.md rule family: (RepositorySnapshot) -> findings."""

from .agents import check_agents
from .bots import check_souls
from .diagrams import check_diagram_changes, check_diagrams
from .repository import check_no_hooks, check_work_content
from .roster import check_roster
from .skills import check_skills

ALL_RULES = (
    check_skills,
    check_diagrams,
    check_agents,
    check_souls,
    check_roster,
    check_no_hooks,
    check_diagram_changes,
    check_work_content,
)
