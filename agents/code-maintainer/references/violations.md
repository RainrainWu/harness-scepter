# Violations

Breaks of what a repository has already settled. They need reasoning rather than a linter, and
they pass review because each change works on its own. Read before a review verdict, and before
adding a dependency, type, helper or module.

## How to use these tables

- The tables name kinds, not every case. A break of a settled convention counts even when no row
  describes it.
- Look for every kind before ranking anything.
- Learn the convention from the code nearest in kind to the change: modules in the same package or
  layer, and modules doing the same kind of work (other models, clients, handlers, jobs). A
  convention stated in the repository's own instructions or in your memory of it comes first; a
  change that follows it is no break, even where neighbors differ.
- Cite the precedent a finding departs from, a file and line. Without one it is a preference: drop
  it. When the nearest modules do it both ways, it is a question for the author, not a break.
- Rank each finding by its impact, never by its kind: the same row can be must-fix or should-fix.
  The last column lists what raises it. Report its reach (one function, a module, a shared or
  public interface, stored data) and whether others are likely to copy it.
- When the owner points out a break a review missed, add the convention to the repository's notes
  in memory, so the next review checks it.

## Duplicate capability

| Violation | Look at | Higher impact when |
|---|---|---|
| A new dependency doing what an installed one does | The manifest and lockfile diff; installed packages with the same purpose | It enters shared code or a public interface, or the two give different results for the same input |
| A new helper repeating an existing one | Utility modules and a search for the operation | The copy differs in edge cases such as time zones, rounding or encoding |
| A new abstraction (base, wrapper, client) beside an existing one | Sibling modules of the same kind | Others will build on it |
| A copied block instead of a call | A search for its distinctive lines | One copy gets a fix the other misses |

## A second way of doing a settled thing

| Violation | Look at | Higher impact when |
|---|---|---|
| Data modeled on a different base or mechanism than its siblings | Other models in the package | It crosses a serialization boundary or is stored |
| Input validated in another place or by another mechanism | How neighboring entry points validate | Unchecked input reaches storage or another service |
| Errors handled in another style: new error types, swallowed errors, codes where siblings raise | Neighboring handlers | Failures become invisible to callers or monitoring |
| Configuration read another way than through the repository's own path | How other modules get configuration | Defaults drift between environments |
| Logs or metrics in another form | Neighboring logging and metrics | Alerts or dashboards depend on the fields |

## Weak types

| Violation | Look at | Higher impact when |
|---|---|---|
| A closed set of values (states, kinds, modes) as bare literals | Where siblings name such sets | The value is stored, sent, or compared in several places |
| A domain concept as a primitive: an identifier, money, a duration, a timestamp | How the repository represents it elsewhere | Units, precision or time zones can mix |
| An untyped mapping across a module or service boundary | The typed structure neighbors use for the same data | Its shape is consumed elsewhere |
| A broad type where a precise one exists | The precise type's other uses | Callers have to guess what it holds |

## Misplaced responsibility

| Violation | Look at | Higher impact when |
|---|---|---|
| Code in a module that does not own its concern | Where similar code lives | The next change will look elsewhere and duplicate it |
| A dependency against the direction the layers point | The imports of neighboring modules | It creates a cycle or ties an inner layer to an outer one |
| Business logic in a transport or presentation layer (handlers, views, commands) | Where siblings keep that logic | A second entry point will need the same logic |
| A module taking on an unrelated concern | Its existing responsibilities | Unrelated callers start importing it |

## Bypassed ownership

| Violation | Look at | Higher impact when |
|---|---|---|
| Reaching into another module's internals: private members, its tables, its files | The owner's public interface | The owner changes those internals |
| Calling an external service directly where a client exists | Existing clients for that service | Retries, timeouts, authentication or metrics are skipped |
| Reading storage directly where an owning layer exists | How siblings read that data | Access checks or caching are skipped |
| Repeating a check the owner already performs | The owner's own validation | The two copies drift |

## Leaky boundaries

| Violation | Look at | Higher impact when |
|---|---|---|
| Internal types in a public interface or payload | The public schema and its consumers | Outside consumers come to depend on them |
| Configuration or the environment read deep inside logic | Where siblings read it | Tests and environments can no longer inject it |
| Framework or vendor types spreading into domain code | How neighbors isolate them | Replacing the framework or vendor would touch many modules |
| A side effect inside something named as a query | Names and behavior of siblings | Callers repeat or cache it |

## Vocabulary drift

| Violation | Look at | Higher impact when |
|---|---|---|
| A new name for an existing concept | Names in neighbors, schemas and interfaces | The name reaches a public interface or stored data |
| An existing name for a different concept | Where the name is already used | Readers or tools confuse the two |
| A naming pattern of siblings broken: files, functions, tests | Sibling names | Tools or people find the code by its name |

## Old and new side by side

| Violation | Look at | Higher impact when |
|---|---|---|
| A new pattern added while the old one stays, with no follow-up | Remaining callers of the old pattern | The old one is still what others copy |
| A deprecated interface used in new code | Deprecation markers and changelogs | Its removal is scheduled |
| A flag or compatibility shim with no removal plan | Its definition and readers | It gates behavior people rely on |
| Code the change leaves unreachable | Its remaining callers | It still looks like the way to do it |
