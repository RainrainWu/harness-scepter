# Violations

Type: Criteria

What to look for in a change, by category. Read before a review verdict, and before adding a
dependency, type, helper or module.

## How to use these tables

- Judge whether the change does what the task asks for every input (plan, then diff, then the code
  around it), and whether an operator could tell it works or why it failed.
- Go through every table before ranking; a break no row names still counts.
- Cite a file and line for every finding. For Consistency, also cite the precedent: a convention
  stated in the repository's instructions or your memory first, else the nearest modules (same
  package or layer, same kind of work). No precedent: drop it as preference. Nearest modules split:
  ask the author.
- Severity follows the case's impact, as the column says. Report reach (function, module, shared
  interface, stored data) and whether others will copy it.
- Name the exception you relied on; a blank cell means none.
- When the owner points out a missed break, record the convention in the repository's notes in
  memory.

## Readiness

Return a readiness for every change the task gives: one, or each pull request of a stack with its
own diff and scope.
- Attribute each finding and question to the change whose diff introduced the line; one that spans
  several goes on the lowest change it involves.
- Send back: three or more must-fix findings in its own diff.
- Approve: no must-fix, should-fix or question, and every check passed: yours, and the continuous
  integration results the task gives for its head.
- Close read: everything else.
- After its base: above a change that is sent back; its findings still count, but its readiness
  waits for the base, because fixing the base will move it.
- With it, return its must-fix count and their categories.

## Consistency

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| An extra package doing what an installed one already does | The manifest and lockfile diff; installed packages with the same purpose | Must-fix when the two treat the same data differently or the new one enters a public interface; should-fix otherwise | The installed one lacks a needed capability, or is being replaced and the change says so |
| A break of the design style of the codebase or of neighboring modules | Modules in the same package or layer, and modules doing the same kind of work, including the libraries they use for the same job | Must-fix when it crosses a serialization boundary or reaches stored data; should-fix otherwise | The nearest modules are split (ask instead); the change follows a stated convention |
| Code outside the module or class that owns its concern | Where similar code lives; the imports of neighboring modules; the dependency direction between layers, and reaches into another component's storage or internals; whether the code-owners file routes new paths to the right reviewers | Must-fix when it creates an import cycle or inverts the layers; should-fix otherwise | A temporary placement with a recorded follow-up |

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
| The change's own errors not raised correctly, or raised without information | Its raise sites and error paths: failures classified (transient or permanent, the caller's or ours) and handled where they can be acted on, the original cause kept, and no catch so broad it hides real errors | Must-fix when a failure is swallowed or misreported; should-fix when only the message lacks context | Errors the repository deliberately converts at one boundary |

## Practice

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| A departure from the language's best practices | The language's idioms and the repository's linter configuration; query counts, unbounded loops or loads, and missing pagination on hot paths | Must-fix when it causes a correctness or resource bug; should-fix otherwise | A deliberate departure the code explains |
| A structure unfit for the development that follows | Extensions reasonably foreseeable from the domain, even with no ticket or TODO naming them; how siblings allow extension; modules, classes and functions doing more than one thing or mixing levels of abstraction | Should-fix, only when the finding names a concrete extension and what leaving no room costs later, such as a public interface change or a data migration; otherwise do not report it |  |
| A misleading name, or a trick that works by accident | Names against what the code does, in the domain's words and without abbreviations; the same concept named differently across the code; shortcuts that rely on side effects | Must-fix when the name hides a side effect or the wrong unit; should-fix otherwise |  |
| A value or object not defined with the most fitting and strict type available | Free-form strings, numbers and dictionaries standing for a closed set, a unit, an identifier or a record; boolean flags, callables passed around and loose option dictionaries; a constraint checked at each call site instead of in the model, or a variant without its own type and required fields | Must-fix when the loose type lets an invalid value reach storage or another service; should-fix otherwise |  |
| A missing or wrong type annotation | Signatures and public interfaces in the diff, and untyped functions the change edits; a wholly untyped file is a separate ticket | Must-fix when wrong; should-fix when missing, in the functions the change edits included |  |

## Verification

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| A piece of logic or a branch without a test | New branches against the tests in the diff | Must-fix for new behavior and fixes; should-fix for trivial paths | Code with no logic: wiring and declarations |
| A similar test resource built again instead of reused | Fixtures, factories and helpers in the test tree | Should-fix: make the shared resource flexible enough to customize, instead of building another |  |
| A redundant test with little return, such as a true-negative path | What each test can catch that no other test does | Should-fix: remove it | A negative path that guards a past bug |

## Interface

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| Data not validated at the outermost boundary, as strictly as possible | Entry points: handlers, consumers, readers of files and of external responses; injection into queries, shell, templates and prompts; allowlists rather than denylists | Must-fix when unvalidated data reaches storage or another service; should-fix otherwise | Data from an internal source the repository already validates |
| Interaction with an external system not routed through its single entry module | Existing clients for that system; a timeout on every external call, because a missing one hangs silently | Must-fix when retries, timeouts, authentication or metrics are skipped; should-fix otherwise |  |
| A wrong function call or argument, or a call to something about to be deprecated | The callee's source at the version the repository pins, never memory, and signatures or payload shapes that exist nowhere in it; deprecation notices | Must-fix when wrong; should-fix when about to be deprecated | A deprecated call with no replacement yet |
| An internal or third-party model exposed across an external interface without wrapping | Responses, messages and public signatures that return storage models or a vendor's types directly | Must-fix when it exposes stored fields that should stay internal, or ties a public contract to a storage or vendor schema; should-fix otherwise |  |

## Utility

| Description | Where to look | Severity | Exceptions |
|---|---|---|---|
| A hot spot on a functional path without an appropriate log | Entry points, external calls, state changes and error paths; structured events with named fields rather than values interpolated into the message | Must-fix when a failure there would go unseen; should-fix otherwise | A path already covered by tracing or metrics |
| A useful metric not tracked, or computed wrongly | The metrics siblings emit, and the alerts and dashboards that read them | Must-fix when wrong; should-fix when missing |  |
| A deployment flow wired incorrectly, or counterintuitive and easy to get wrong | Deployment and workflow definitions, and their counterparts in other environments; data migrations: reversible or safely forward-only, ordered with the code that needs them, tested on realistic data, and safe to run twice | Must-fix when it would deploy wrongly; should-fix when it is only easy to get wrong |  |
