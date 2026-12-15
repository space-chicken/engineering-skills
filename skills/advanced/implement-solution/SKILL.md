---
name: implement-solution
description: Turn a SPECIFICATION.md and its checked SOLUTION.md into an implementation plan (which module, which file, what changes, in plain text), iterate on it with the user until they accept or abort, write PLAN.md, propose plain-text test cases in TESTS.md, then run agents that change the code and a final agent that checks the written code against the specification, the solution and the active ADRs. Invoked by the user only.
disable-model-invocation: true
---

# implement-solution

Implements the solution the user checked with `solution-modeling`. One
`SPECIFICATION.md`, one `SOLUTION.md`, one `PLAN.md`, one `TESTS.md`, all in the
same folder.

1. Plan: what changes, where. The user iterates on it until they accept or abort.
2. Test cases: plain text, in `TESTS.md`. The user iterates on them as well.
3. Execute: agents change the code, item by item.
4. Verify: an agent checks the written code and reports points with a severity.

The work is done by subagents (Agent tool, general-purpose), so the file contents
stay out of the main conversation. Their instructions are in this skill's
`references/` folder (`<skill folder>` = the folder of this SKILL.md). Do not read
those files yourself: give the agent their absolute path and tell it to read and
follow them. Agents do not see this conversation; give them every value they need.

## Rules

- **Follow the solution.** The plan implements `SOLUTION.md`, nothing more and
  nothing different. Anything the solution does not describe, or that goes
  against it, is a deviation (step 3): never decide it alone.
- **Facts only.** Every plan item, test case and point comes from
  `SPECIFICATION.md`, `SOLUTION.md`, an ADR or a file of the codebase. Never
  guess: ask. Agents cannot ask: when an agent returns a question, ask the user
  and pass the answer on in a new agent.
- **Paths.** Take every path from the context or ask the user. Never assume one.
  In the chat, `PLAN.md` and `TESTS.md`, file paths are relative to the codebase
  root.
- **No tests in the code.** The plan changes no test, testbench or test script.
  Test cases are only described, in `TESTS.md`.
- **Code style.** If the context gives a code style (instructions, a style guide,
  an ADR), use it. Otherwise follow the style of the existing files.
- **Never change** `SPECIFICATION.md`, `SOLUTION.md` or the ADRs.
- **Version control.** Never create a branch, commit or push. `PLAN.md` and
  `TESTS.md` are not added to version control unless the user asks.
- **Decisions.** Use the `adr` skill to read active decisions. If it is not
  available, tell the user once at the start and continue without ADRs.
- **Abort.** The user may abort at any time. Before execution (steps 1 to 5):
  delete `PLAN.md` and `TESTS.md` if they exist, and stop. During or after
  execution: keep the changed files, `PLAN.md` and `TESTS.md`; revert nothing
  unless the user asks.

## Severity

Used by the verification (step 7), as in `solution-modeling`:

| Severity | Meaning |
|----------|---------|
| high | Breaks a strict rule, the Goal, a Success criterion or an active ADR, breaks an existing feature, or changes code outside the plan. |
| medium | Breaks a preference rule, does not do a plan item or does it differently, or is a likely problem (timing, resources, CDC, reset, interfaces). |
| low | A possible problem or an unclear detail that is not likely to block the work. |

Report line: `{n}. {marker} {severity} {core idea}. ({evidence})`. Color only the
severity, with a marker: 🔴 high, 🟠 medium, 🟢 low. The markers are for the chat
only, not for `PLAN.md`.

## 1. Find the specification and the solution

1. Take `SPECIFICATION.md` from the context (conversation, working directory). If
   it is not found, or several are found, **ask the user** which one to use. Do
   not continue before the answer.
2. `SOLUTION.md` is in the same folder. If it does not exist, or any high or
   medium point is still `open` in it, stop and tell the user to run
   `solution-modeling` first.
3. If `PLAN.md` exists, show its status and items, and ask the user whether to
   continue from it (an item `pending` or `failed`: go to step 6) or start over
   (delete `PLAN.md` and `TESTS.md`, go to step 2).

## 2. Plan

1. Search the ADRs with the `adr` skill (`adr.py search --project ... --active`,
   plus keywords from the specification and the solution). Take the project name
   from the context or ask the user.
2. Run the planning agent. Prompt: read and follow
   `<skill folder>/references/planning-agent.md`; absolute paths of
   `SPECIFICATION.md` and `SOLUTION.md`; codebase root (absolute path); the
   relevant active ADRs (number and decision); the code style from the context,
   if any; on an iteration, the current plan and the user's requests.
3. If the agent returned deviations, go to step 3 before showing the plan.

## 3. Deviations

A deviation is a change the plan needs that `SOLUTION.md` does not describe, or
that goes against it. Show each one briefly, with its evidence, and ask the user:

- update the solution: stop; the user runs `solution-modeling` and calls this
  skill again;
- accept it: record it, with the user's reason, in the Deviations of `PLAN.md`.

## 4. Review the plan

Show the plan, grouped by module, before anything is written:

```
{module}
  {item}. {relative file path}: {what changes, plain text}. (after {items})
```

The user may ask for changes or clarifications. Answer from the plan and its
evidence, briefly; run a new planning agent (step 2) when the plan changes or
the answer needs the codebase. Iterate until the user **accepts** the plan
explicitly, or aborts.

When accepted, write `PLAN.md` (format below) with `Status: accepted`.

## 5. Test cases

Run the tests agent. Prompt: read and follow
`<skill folder>/references/tests-agent.md`; absolute paths of
`SPECIFICATION.md`, `SOLUTION.md` and `PLAN.md`; codebase root (absolute path);
on an iteration, the current test cases and the user's requests.

Show the test cases. The user may ask for changes or clarifications; run a new
tests agent when they change. Iterate until the user accepts them, skips them or
aborts. When accepted, write `TESTS.md` (format below). When skipped, write no
`TESTS.md` and go on.

## 6. Execute

1. Find the version control of the codebase (Git or SVN). If any file is changed
   or untracked, other than `SPECIFICATION.md`, `SOLUTION.md`, `PLAN.md` and
   `TESTS.md`, show the files and ask the user whether to go on. If there is no
   version control, tell the user that changes outside the plan can then only be
   found in the files the agents report.
2. Record the current revision as `Base` in `PLAN.md` (only the first time) and
   set `Status: executing`.
3. Run one implementation agent per file, for the items of that file whose
   `After` items are all `done`. Files with no dependency between them run in
   parallel; never two agents on the same file. Prompt: read and follow
   `<skill folder>/references/implementation-agent.md`; codebase root (absolute
   path); absolute paths of `SPECIFICATION.md`, `SOLUTION.md` and `PLAN.md`; the
   item numbers; the code style from the context, if any.
4. After each agent, set its items to `done` or `failed` in `PLAN.md`. If an agent
   failed, returned a question, or found that an item cannot be done as planned:
   stop starting new agents, wait for the running ones, and ask the user. Never
   improvise a change. The user's answer goes to a new agent; if it changes the
   plan, go back to step 4.
5. When every item is `done`, go to step 7.

## 7. Verify

Run the verification agent. Prompt: read and follow
`<skill folder>/references/verification-agent.md`; codebase root (absolute
path); absolute paths of `SPECIFICATION.md`, `SOLUTION.md` and `PLAN.md`; the
`Base` revision and the version control (or, without one, the files the agents
reported); the relevant active ADRs (number and decision).

Show the points as one numbered list, ordered high, medium, low (Severity above).
Write them in the Verification of `PLAN.md` and set `Status: done`. The user may
ask about any point: answer from the evidence. Do not fix anything unless the
user asks directly and explicitly. Then stop: nothing else runs.

## `PLAN.md`

```md
# Plan: {feature or module name}

Specification: SPECIFICATION.md ({its Date})
Solution: SOLUTION.md (iteration {n})
Updated: {YYYY-MM-DD}
Status: {accepted | executing | done}
Base: {Git commit or SVN revision before execution, or none}

## Items

| # | Module | File | Change | After | Status |
|---|--------|------|--------|-------|--------|
| 1 | {module} | {relative path} | {what changes, plain text} | {items, or -} | pending |

## Deviations

- {n}: {what differs from SOLUTION.md}; accepted: {the user's reason}

## Verification

| # | Severity | Point | Evidence |
|---|----------|-------|----------|
| 1 | high | {core idea} | {evidence} |
```

- An item status is `pending`, `done` or `failed`. Item numbers never change.
- Escape `|` in table cells as `\|`. No personal data and no absolute paths of
  this machine in the file.

## `TESTS.md`

```md
# Tests: {feature or module name}

Specification: SPECIFICATION.md ({its Date})
Updated: {YYYY-MM-DD}

## {Category, optional}

1. **{name}**: {what is applied: DUT signals and values}. Expected: {DUT signals
   and values}. ({part of SPECIFICATION.md})
```

- Plain text only: no test context, no test implementation, no code.
- Numbers run through the whole file. Categories are optional.
