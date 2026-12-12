# engineering-skills
AI tools for FPGA development

## Requirements

- Python 3.12+

## Dictionary

An AI skill that keeps a dictionary of vendor-specific and company-specific
terminology: acronyms, product and family names, and tool terms. When such a term
appears in a prompt, document, code comment or web result, its definition is given
to the AI agent automatically. New terms are added when their meaning is clear from context.

### Dependencies

None

## ADR

An AI skill that records Architecture Decision Records (ADRs) for FPGA projects:
short notes on *why* a design decision was made, when that decision is hard to
reverse, would surprise a future reader, and came from a real trade-off. ADRs of
all projects live in one central repository, one file per decision, numbered
globally. A script creates, searches, supersedes and checks them; superseded ADRs
are kept, because older boards and bitstreams may still be in the field.

### Dependencies

None

## Handoff

An AI skill that carries unfinished work from one AI session to the next. Before a
session is cleared or ended, it writes a dated handoff document to the OS temporary
directory: the user's instructions and decisions, the state of the work, next
steps, open questions and suggested skills. Only verified facts go in; other
artifacts (specs, ADRs, commits) are referenced, not copied, and sensitive data is
redacted. A new session reads the document, checks it against the current state of
the project, and confirms the next step with the user before continuing.

### Dependencies

None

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

- `adr` skill (optional: without it, previous decisions are not checked and new ones are not recorded)
- `dictionary` skill (optional: without it, the user is asked what each term means)
