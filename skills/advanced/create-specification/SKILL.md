---
name: create-specification
description: Interview the user and write a SPECIFICATION.md for a new feature or module, covering its goal, context, rules, success and escalation, without implementation details. Checks the answers against the codebase and previous decisions and resolves every conflict with the user first. Invoked by the user only.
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
  real constraint. If it is, state it at module level under Hard constraints.
  If it is not, leave it out.
- **Facts only.** Every statement comes from the user, the codebase or an ADR.
  Never guess: ask.
- **Paths.** Take every path (the codebase, its parts, the output folder) from the
  context: the user's messages or files the user named. If a path is not there or
  is ambiguous, ask the user. Never assume one, not even the current working
  directory.
- **Terms.** Use the `dictionary` skill for vendor- and company-specific terms.
- **Decisions.** Use the `adr` skill to read previous decisions and to record new
  ones. ADR numbers may be shown in the chat but **never** written into
  `SPECIFICATION.md` (see the ADR privacy rule). Describe the decision instead.
  If the `adr` skill is not available, tell the user once at the start and
  continue without it: skip the ADR search in step 3 and skip step 6.

## Categories

| Category | What it holds |
|---|---|
| Goal | Why the feature or module is created: the need or problem and the intended outcome. No implementation. |
| Context | The starting point: existing modules and interfaces it touches (by name), device and toolchain, relevant previous decisions, and external limits such as clock, timing, resource or power budgets, given as numbers. |
| Hard constraints | Must and must-not rules that are never broken, including what the implementer may and may not do (for example, modules it must not change). |
| Guidelines | Preferences that may give way in a trade-off. Say what they give way to. |
| Success | Acceptance criteria. Each one can be checked by a command or an observation. Together they mark the moment the work is complete. |
| Escalation | When the implementer must stop and ask instead of continuing: a blocker, a hard constraint that cannot be met, a success criterion that cannot be reached, or a newly found conflict. |

## Workflow

### 1. Interview

Ask about the categories one at a time, in the order of the table. Ask follow-up
questions until each category is clear. Do not suggest answers to the user unless
asked.

### 2. Clarify vague terms

Go through all answers:

- Acronyms and vendor- or company-specific terms: look them up with the
  `dictionary` skill. If a term is unknown, ask the user what it means, then add
  it according to the dictionary rules. If the `dictionary` skill is not
  available, tell the user once and ask the user what each term means instead.
  You may offer possible meanings as options; the user's answer decides.
- Vague words such as "fast", "small", "robust", "low latency" or "soon": ask the
  user for a measurable value or an exact meaning.

### 3. Analyze

Without changing anything:

- Read the parts of the codebase that the answers name or touch. Take the
  location of the codebase from the context, or ask the user. Run this analysis
  in a **separate agent** (subagent), so the file contents stay out of the main
  conversation. Give the agent the codebase path and the answers from steps 1
  and 2. Tell it to change nothing, and to return only the conflicts and errors
  it finds, each with its file path as evidence.
- Search the ADRs of the project with the `adr` skill (`adr.py search --project
  ... --active`, plus keywords from the answers).

Then report **all** possible conflicts and errors as a numbered list. Give the
evidence for each one (file path, ADR number in the chat only):

- the answers contradict existing code, interfaces or modules;
- the answers contradict an active ADR;
- categories contradict each other (for example, a success criterion that breaks a
  hard constraint, or a hard constraint that blocks the goal);
- a success criterion that cannot be checked;
- a category that is empty or incomplete;
- a new name that clashes with an existing module;
- a term that is still unclear.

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

## Hard constraints

{One paragraph.}

## Guidelines

{One paragraph.}

## Success

{One paragraph.}

## Escalation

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
