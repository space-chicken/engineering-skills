---
name: create-specification
description: Interview the user and write a SPECIFICATION.md for a new feature or module, covering its goal, rules and success, with its context read from the codebase, without implementation details. Checks the answers against the codebase and previous decisions and resolves every conflict with the user first. Invoked by the user only.
disable-model-invocation: true
---

# create-specification

Write a specification for a new feature or module. Engineers and AI agents both
read it. It says **why** the work is done, **what** is in and out of bounds, and
**when** it is done. It never says **how**.

## Principles

- **No implementation.** The deepest level of detail is a module name. No signals,
  ports, registers, state machines, algorithms, code, file layouts or IP
  configurations. When the user gives an implementation detail, ask whether it is a
  real constraint. If it is, state it at module level as a strict rule under Rules.
  If it is not, leave it out.
- **No implementation decisions.** Never decide anything implementation-related,
  and never write such a decision into `SPECIFICATION.md`. Implementation is left
  to whoever implements the specification.
- **Facts only.** Every statement comes from the user, the codebase or an ADR.
  Never guess: ask.
- **Paths.** Take every path (the codebase, its parts, the output folder) from the
  context: the user's messages or files the user named. If a path is not there or
  is ambiguous, ask the user. Never assume one, not even the current working
  directory.
- **Terms.** Use the `dictionary` skill for vendor- and company-specific terms.
- **Decisions.** Use the `adr` skill to read previous decisions and to record new
  ones. When `SPECIFICATION.md` refers to a decision, describe it and give its
  ADR number.
  If the `adr` skill is not available, tell the user once at the start and
  continue without it: skip the ADR search in step 2 and skip step 6.

## Categories

| Category | Source | What it holds |
|---|---|---|
| Goal | Interview | Why the feature or module is created: the need or problem and the intended outcome. No implementation. |
| Context | Analysis (step 2) | The starting point: existing modules and interfaces it touches (by name), device and toolchain, relevant previous decisions, and limits such as clock, timing, resource or power budgets, given as numbers. |
| Rules | Interview | What the implementer must, must not and should do (for example, modules it must not change). Mark each rule as **strict** (never broken) or **preference** (may give way in a trade-off; say what it gives way to). |
| Success | Interview | Acceptance criteria. Each one can be checked by a command or an observation. Together they mark the moment the work is complete. |

## Workflow

### 1. Interview

Ask about Goal, Rules and Success, one at a time, in this order. Do not ask about
Context: step 2 reads it from the codebase and the ADRs. When asking about Rules,
tell the user that they can give both guidelines to follow and restrictions or
constraints that must never be broken. Record the answers as the user gives
them: do not ask follow-up questions and do not clarify anything here. Steps 2
and 3 do that. Do not suggest answers to the user unless asked.

### 2. Analyze

Without changing anything:

- Read the parts of the codebase that the answers name or touch. Take the
  location of the codebase from the context, or ask the user. Run this analysis
  in a **separate agent** (subagent), so the file contents stay out of the main
  conversation. Give the agent the codebase path and the answers from step 1.
  Tell it to change nothing, and to return only:
  - the Context facts (see Categories) it finds, each with its file path;
  - the meaning of terms and vague words from the answers that the codebase
    explains, each with its file path;
  - the conflicts and errors it finds, each with its file path as evidence.
- Search the ADRs of the project with the `adr` skill (`adr.py search --project
  ... --active`, plus keywords from the answers). Relevant active decisions go
  into Context, described with their ADR numbers.

Show the Context facts as a list with their sources and ask the user to confirm
or correct them. A fact the codebase does not give (for example, a timing
budget) is asked from the user; never guess it.

Then report **all** possible conflicts and errors as a numbered list. Give the
evidence for each one (file path or ADR number):

- the answers contradict existing code, interfaces or modules;
- the answers contradict an active ADR;
- categories contradict each other (for example, a success criterion that breaks a
  strict rule, or a strict rule that blocks the goal);
- a success criterion that cannot be checked;
- a category that is empty or incomplete;
- a new name that clashes with an existing module.

### 3. Clarify vague terms

Go through all answers. First use what step 2 found: a term or word that the
codebase explains needs no question; show its meaning with its file path so the
user can correct it. Clarify only what is still unclear:

- Acronyms and vendor- or company-specific terms: look them up with the
  `dictionary` skill. If a term is unknown, ask the user what it means, then add
  it according to the dictionary rules. If the `dictionary` skill is not
  available, tell the user once and ask the user what each term means instead.
  You may offer possible meanings as options; the user's answer decides.
- Vague words such as "fast", "small", "robust", "low latency" or "soon": ask the
  user for a measurable value or an exact meaning.

### 4. Resolve

Ask the user about each problem until **all** of them are resolved. When an answer
changes the specification, repeat steps 2 and 3 for the changed parts. Do not
continue while any problem is open. "Keep it as it is" counts as a resolution only
when the user says so explicitly. Write the reason into the relevant category.

### 5. Write `SPECIFICATION.md`

1. Take the output folder from the context, or ask the user. If a
   `SPECIFICATION.md` already exists there, show it and ask before replacing it.
2. Show the full draft and wait for the user's approval.
3. Write the file:

```md
# {Feature or module name}

Date: {YYYY-MM-DD}

## Goal

{One paragraph.}

## Context

{One paragraph.}

## Rules

{One paragraph.}

## Success

{One paragraph.}
```

Each category is a single paragraph that summarizes it. Nothing else goes in the
file.

### 6. Record decisions

Go through the decisions made during steps 1 to 4. Offer an ADR for each one that
meets the `adr` skill's "When to offer an ADR" test, and follow that skill's
process to write it. Never write an ADR without the user's approval.

### 7. Learning topics

Use the `learn-topics` skill on this session. It proposes at most one learning card
and works in the background, so do not wait for it. If the `learn-topics` skill is
not available, skip this step.
