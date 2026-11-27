# Design review checklist

- Problem: is it real and backed by evidence? Are the goals and non-goals clear?
- Options: are there real alternatives, including doing less? Are the trade-offs explicit?
- Fit: does the design fit the current system, its boundaries and its ownership? Judge against the
  boundaries the repository has adopted, not textbook ones: never assume a layout, flag only
  violations of its own boundaries, and prefer consistency with existing patterns over
  theoretical purity.
- Quality attributes: are reliability, security, scalability, operability and cost addressed where
  this design carries risk? Does every access check fail closed?
- Path: are migration, rollout, rollback, data changes and decommissioning covered, with
  observability?
- Breakdown: is the work split into shippable slices with acceptance criteria and an order?
- Decisions: are one-way doors flagged for a human call, and are assumptions and open questions
  listed?
- Rank each concern as blocking (must change before approval), major (should change) or minor.
