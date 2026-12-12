# Basic skills

Standalone skills. Each one can be used alone or by other skills.

## Dictionary

An AI skill that keeps a dictionary of vendor-specific and company-specific
terminology: acronyms, product and family names, and tool terms. When such a term
appears in a prompt, document, code comment or web result, its definition is given
to the AI agent automatically. New terms are added when their meaning is clear from context.

## ADR

An AI skill that records Architecture Decision Records (ADRs) for FPGA projects:
short notes on *why* a design decision was made, when that decision is hard to
reverse, would surprise a future reader, and came from a real trade-off. ADRs of
all projects live in one central repository, one file per decision, numbered
globally. A script creates, searches, supersedes and checks them; superseded ADRs
are kept, because older boards and bitstreams may still be in the field.

## Handoff

An AI skill that carries unfinished work from one AI session to the next. Before a
session is cleared or ended, it writes a dated handoff document to the OS temporary
directory: the user's instructions and decisions, the state of the work, next
steps, open questions and suggested skills. Only verified facts go in; other
artifacts (specs, ADRs, commits) are referenced, not copied, and sensitive data is
redacted. A new session reads the document, checks it against the current state of
the project, and confirms the next step with the user before continuing.

## OOC evaluation

An AI skill that synthesizes one FPGA module out of context (OOC) and reports its
size and logic depth. It finds the tool and OOC method from the project (AMD
Vivado, Intel/Altera Quartus, Microchip Libero, Lattice Radiant/Diamond) and asks
the user when they cannot be determined. A separate AI agent runs the synthesis in
a temporary run directory, without changing the project, and writes the report;
the main session checks a few of its values against the tool reports. The result is an
`OOC-<timestamp>.md` report in the project root: project and module versions
(Git or SVN), target part, tool, utilization, logic-level distribution and the
critical paths at the highest logic level.

## Regressions baseline

An AI skill that keeps `REGRESSIONS.md`, the regression record of one module
described by a `SPECIFICATION.md`. The first time, a separate AI agent finds the
tests of the module (its own tests, else higher-level tests that contain it; for
a new module, the tests of the modules it touches) and the user confirms the
list. Another agent runs them twice and writes the file: how the tests are run,
then one entry per test with PASS, FAIL, HANG, UNSTABLE (status changed with the
same seed) or SEED-DEPENDENT (status changed with different seeds), the tool's
message and the seed. Later runs execute each test once and append a result
labeled with the change being checked. Tool-independent: how tests are run is
taken from the project.
