# Aspect levels

The level each aspect gets from the read-through. 0 is the most severe. A level sets the module's
band for that aspect, and fathom's static score places the module inside the band. When the evidence
splits between two levels, take the more severe one.

| Aspect | 0 (Critical, 75–100) | 1 (High, 50–74) | 2 (Moderate, 25–49) | 3 (Low, 0–24) |
|---|---|---|---|---|
| Business Impact | Root-level dependencies that can change how the whole service behaves, or critical logic with hard-to-reverse side effects | A path on the main utility that all traffic goes through | Integration and arrangement around the core utility | Logic that does not directly affect the core utility |
| Side Effects | Harm that destroys customer trust (payments, access control), or irreversible deletion of stored data | Foundation-level changes to resources that take a long time to roll back or recreate and leave the service unavailable | Calls to upstream or downstream systems, where a wrong effect spreads and needs one-off fixes | Every effect stays inside the service; a fix and a restart cost nothing painful |
| Entropy | Code shaped as one long unorganized procedure rather than reusable blocks | Blurred boundaries between utilities, and data whose path is hard to trace | Long functions, unclear names, or unhandled edge cases and data growth | Well structured, with a consistent design, so a new change finds its place easily |
| Unverified | Only trivial tests, or code that can hardly be tested | Unit tests cover the core happy paths and CI gates merges on them | Tests cover the main branches and common errors | Tests follow the framework's practice, in layered suites reaching wider scope, such as end-to-end |
