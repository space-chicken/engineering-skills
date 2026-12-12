# Advanced skills

Skills that build on basic skills (see `../basic`) to carry out larger tasks.
The basic skills each one uses are listed under its dependencies.

## Create specification

An AI skill, started only by the user, that writes a specification for a new
feature or module. It interviews the user about the goal, context,
hard constraints, guidelines, success criteria and escalation
conditions, but never the implementation. It then clarifies vague terms and checks
the answers against the codebase and previous ADRs. It reports every conflict and
asks the user about each one until all are resolved. The result is a
`SPECIFICATION.md` with one paragraph per category. New decisions are offered as
ADRs.

### Dependencies

- [`adr`](../basic/README.md#adr) skill (optional: without it, previous decisions are not checked and new ones are not recorded)
- [`dictionary`](../basic/README.md#dictionary) skill (optional: without it, the user is asked what each term means)
