# Violations

What to look for in a change, by category. Read before a review verdict, and before adding a
dependency, type, helper or module.

## How to use these tables

- Judge whether the change does what the task asks for every input (read the plan, then the diff,
  then the code around it), and whether an operator could tell it works or why it failed.
- The tables name kinds, not every case: a break that no row describes still counts.
- Look through every table before ranking anything.
- Every finding names its evidence, a file and line. For Consistency, learn the convention from the
  code nearest in kind to the change: modules in the same package or layer, and modules doing the
  same kind of work. A convention stated in the repository's own instructions or in your memory of
  it comes first. Cite the precedent the change departs from, or drop the finding as a preference;
  when the nearest modules are split, it is a question for the author, not a break.
- Severity follows the impact in the case at hand, never the row alone: the column says when a row
  is must-fix and when should-fix. Report each finding's reach (one function, a module, a shared or
  public interface, stored data) and whether others are likely to copy it.
- An exception means the row does not apply; say which exception you relied on. A blank cell means
  the row has none.
- When the owner points out a break a review missed, add the convention to the repository's notes
  in memory, so the next review checks it.

## Consistency

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| An extra package doing what an installed one already does | The manifest and lockfile diff; installed packages with the same purpose | Must-fix when the two treat the same data differently or the new one enters a public interface; should-fix otherwise | The installed one lacks a needed capability, or is being replaced and the change says so |
| A break of the design style of the codebase or of neighboring modules | Modules in the same package or layer, and modules doing the same kind of work, including the libraries they use for the same job | Must-fix when it crosses a serialization boundary or reaches stored data; should-fix otherwise | The nearest modules are split (ask instead); the change follows a stated convention |
| Code outside the module or class that owns its concern | Where similar code lives; the imports of neighboring modules; whether the code-owners file routes new paths to the right reviewers | Must-fix when it creates an import cycle or inverts the layers; should-fix otherwise | A temporary placement with a recorded follow-up |

## Security

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| A leaked secret, such as a key, password or token, in code, logs, tests or output | The diff, test fixtures, log statements and configuration | Must-fix, always; report it as exposed so it is rotated | A value that is clearly fake and marked as such in a test |
| An obvious hole in authorization: a path without a check, a check on the wrong subject, or trust in an identity the client supplies | Every new or changed entry point, and the checks its siblings run | Must-fix, always | An entry point public by design, as the ticket or the code states |

## Function

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| A requirement not fully implemented | The ticket or plan against the diff | Must-fix | Scope the ticket or plan explicitly defers |
| Cases not all covered, error branches included | Empty, missing, duplicate, very large and malformed inputs; deleted or inactive records; time zones and date boundaries; assumed keys and formats; races on shared state, idempotent retries, ordering, locks and transactions; the failure path of every call | Must-fix when an uncovered case corrupts data or fails silently; should-fix when it fails loudly | A case the callers provably cannot produce |
| Similar or shared logic not extracted into a module or abstraction | A search for the repeated logic; helpers in neighboring modules | Must-fix when the copies already differ; should-fix otherwise | Code that is alike by coincidence and will diverge |
| An unintended negative effect on existing behavior | Callers of the changed code; public interfaces, stored data, message formats, configuration and environment variables (which arrive as strings); old and new versions running side by side | Must-fix | A behavior change the ticket asks for, with its callers updated |
| The change's own errors not raised correctly, or raised without information | Its raise sites and error paths | Must-fix when a failure is swallowed or misreported; should-fix when only the message lacks context | Errors the repository deliberately converts at one boundary |

## Practice

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| A departure from the language's best practices | The language's idioms and the repository's linter configuration; query counts, unbounded loops or loads, and missing pagination on hot paths | Must-fix when it causes a correctness or resource bug; should-fix otherwise | A deliberate departure the code explains |
| A structure unfit for the development that follows | The next changes the ticket, plan or roadmap names; how siblings allow extension | Should-fix | Generality no known next change needs |
| A misleading name, or a trick that works by accident | Names against what the code does; the same concept named differently across the code; shortcuts that rely on side effects | Must-fix when the name hides a side effect or the wrong unit; should-fix otherwise |  |
| A value or object not defined with the most fitting and strict type available | Free-form strings, numbers and dictionaries standing for a closed set, a unit, an identifier or a record | Must-fix when the loose type lets an invalid value reach storage or another service; should-fix otherwise |  |
| A missing or wrong type annotation | Signatures and public interfaces in the diff | Must-fix when wrong; should-fix when missing | Code the repository leaves untyped by convention |

## Verification

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| A piece of logic or a branch without a test | New branches against the tests in the diff | Must-fix for new behavior and fixes; should-fix for trivial paths | Code with no logic: wiring and declarations |
| A similar test resource built again instead of reused | Fixtures, factories and helpers in the test tree | Should-fix | Reusing it would need changes that break its other users |
| A redundant test with little return, such as a true-negative path | What each test can catch that no other test does | Should-fix: remove it | A negative path that guards a past bug |

## Interface

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| Data not validated at the outermost boundary, as strictly as possible | Entry points: handlers, consumers, readers of files and of external responses; injection into queries, shell, templates and prompts; allowlists rather than denylists | Must-fix when unvalidated data reaches storage or another service; should-fix otherwise | Data from an internal source the repository already validates |
| Interaction with an external system not routed through its single entry module | Existing clients for that system | Must-fix when retries, timeouts, authentication or metrics are skipped; should-fix otherwise | No entry module exists yet and the change creates it |
| A wrong function call or argument, or a call to something about to be deprecated | The callee's source at the version the repository pins; deprecation notices | Must-fix when wrong; should-fix when about to be deprecated | A deprecated call with no replacement yet |
| An internal or third-party model exposed across an external interface without wrapping | Responses, messages and public signatures that return storage models or a vendor's types directly | Must-fix when it exposes stored fields that should stay internal, or ties a public contract to a storage or vendor schema; should-fix otherwise |  |

## Utility

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| A hot spot on a functional path without an appropriate log | Entry points, external calls, state changes and error paths | Must-fix when a failure there would go unseen; should-fix otherwise | A path already covered by tracing or metrics |
| A useful metric not tracked, or computed wrongly | The metrics siblings emit, and the alerts and dashboards that read them | Must-fix when wrong; should-fix when missing |  |
| A deployment flow wired incorrectly, or counterintuitive and easy to get wrong | Deployment and workflow definitions, and their counterparts in other environments; data migrations: reversible or safely forward-only, ordered with the code that needs them, tested on realistic data, and safe to run twice | Must-fix when it would deploy wrongly; should-fix when it is only easy to get wrong |  |
