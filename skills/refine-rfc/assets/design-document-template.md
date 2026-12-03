# refine-rfc design document template

The layout of an RFC drafted from an RFC request, following the team's Linear design document
template (default name: "Agentic Design Document Template"). Keep these headings in this order. The
request's checked sections decide what each heading covers, as references/rfc-requests.md maps them;
leave out content for a section the request did not check, and write "none" under a heading left
empty. Keep every part tracing back to the design spec.

Title: <the RFC Title>
Decision requested: <the decision, who makes it, and by when>
Design spec: <link>

# Summary
<How the current system behaves, the pain point, and the expected outcome once the design rolls
out. Includes the scope (what the proposal covers and leaves out) when Scope is checked.>

# High-level Architecture Design
<The recommended design at the level the audience needs, ideally with a diagram. Includes the
constraints it lives with when Technical Limitations is checked.>

# Decision Highlights
## <one heading per key decision>
<Its context, the options, the trade-offs or pros and cons of each, the recommendation, and whether
it blocks the RFC.>

# Milestones
<The breakdown into manageable phases, with an expected timeline only where the request gives one.>

# RACI Matrix
| Role | People |
| -- | -- |
| Responsible | |
| Accountable | |
| Consult | |
| Inform | |

Leave the People column blank: never name, @-mention or assign anyone.

# Related scope
<Topics mentioned but not asked for, one line each: what, why it relates, what including it adds.
Write "none" when there are none.>

# References
<Links, pinned to a commit or a version where they point at code. Present when References is
checked.>
