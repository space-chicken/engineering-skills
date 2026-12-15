# Advanced skills

Skills that build on basic skills (see `../basic`) to carry out larger tasks.
The basic skills each one uses are listed under its dependencies.

## Create specification

An AI skill, started only by the user, that writes a specification for a new
feature or module. It interviews the user about the goal, rules (strict or
preference) and success criteria, but never the implementation, and asks no
follow-up questions during the interview. It then reads the context from the
codebase and previous ADRs, checks the answers against them, and clarifies the
vague terms that the codebase does not explain. It reports every conflict and
asks the user about each one until all are resolved. The result is a
`SPECIFICATION.md` with one paragraph per category. New decisions are offered as
ADRs. At the end, it starts `learn-topics` to propose a learning card.

### Dependencies

- [`adr`](../basic/README.md#adr) skill (optional: without it, previous decisions are not checked and new ones are not recorded)
- [`dictionary`](../basic/README.md#dictionary) skill (optional: without it, the user is asked what each term means)
- [`learn-topics`](#learn-topics) skill (optional: without it, no learning card is proposed)

## Solution modeling

An AI skill, started only by the user, that checks how the user wants to
implement a `SPECIFICATION.md` before any code is written. The user describes the
solution in plain text; the skill checks it against the specification, the active
ADRs and the codebase, and reports every problem in one brief list, each with a
severity (low, medium, high): parts of the specification the solution misses,
unclear parts, violations, existing features it would break, and possible
problems. It never suggests a fix unless the user asks for one. The user can ask
about each point and revise the solution until no high or medium point is left.
The result is kept in `SOLUTION.md`, next to `SPECIFICATION.md`; if the user
cancels, the file is deleted. If the user skips the question, the skill stops
and writes nothing.

### Dependencies

- [`create-specification`](#create-specification) skill (its `SPECIFICATION.md`)
- [`adr`](../basic/README.md#adr) skill (optional: without it, previous decisions are not checked)

## Implement solution

An AI skill, started only by the user, that implements a `SOLUTION.md` checked by
`solution-modeling`. It first shows the plan: which module and which file
(relative path) change, and what changes, in plain text. The user asks for
changes or clarifications until they accept or abort it; anything the solution
does not describe is shown as a deviation for the user to accept or fix in the
solution. The accepted plan goes to `PLAN.md`. It then proposes test cases in
plain text (DUT signals and values, optionally by category, no test code) for
`TESTS.md`. Agents then change the code, file by file, without committing; the
skill stops and asks if an item cannot be done as planned. Finally, an agent
checks the written code against the specification, the solution, the plan and
the active ADRs, and reports each problem with a severity. Aborting before the
code is changed deletes `PLAN.md` and `TESTS.md`.

### Dependencies

- [`solution-modeling`](#solution-modeling) skill (its `SOLUTION.md`, with no open high or medium point)
- [`create-specification`](#create-specification) skill (its `SPECIFICATION.md`)
- [`adr`](../basic/README.md#adr) skill (optional: without it, previous decisions are not checked)

## Learn

An AI skill, started only by the user, that tutors the user with spaced repetition.
Each call presents the one most overdue learning card and runs its stage: read
it and ask questions; read it again and write a 1-3 sentence summary; recall it
from the summary alone and get told what was missed; then review it at 1, 2, 4
and 8 months before it retires. Day intervals count working days only. It owns the
card format and the cards file (`cards.jsonl`, one card per line, in a folder
the user chooses on first use) and a script that schedules the cards.

### Dependencies

- None

## Learn subject

An AI skill, started only by the user, that lists the proposed learning cards
(subject and one sentence each) and asks which ones to learn. Chosen cards are
scheduled for the next working day; the others are deleted permanently.

### Dependencies

- [`learn`](#learn) skill (its script and cards file)

## Learn topics

An AI skill that finds one topic of digital design or verification (FPGA and
ASIC) in the current session and has a background AI agent write it as a proposed
learning card: one paragraph, close to books and articles, with optional generic
examples and references. At most one card per scan; topics that need project
context or company terms are dropped, and an existing card is extended instead of
duplicated. Started by the user, by `create-specification` and `adr` at their
end, or by the AI agent after reading a codebase.

### Dependencies

- [`learn`](#learn) skill (its script, card format and cards file)
- [`dictionary`](../basic/README.md#dictionary) skill (optional: without it, company terms are not checked)
