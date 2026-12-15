---
name: solution-modeling
description: Ask the user for a plain-text overview of how to implement the changes of a SPECIFICATION.md, check it against the specification, active ADRs and the codebase, and report every problem briefly with a severity (low, medium, high), without suggesting fixes. Iterates on revised overviews until no high or medium problem is left, and keeps the result in SOLUTION.md next to SPECIFICATION.md; if the user cancels, SOLUTION.md is deleted. Invoked by the user only.
disable-model-invocation: true
---

# solution-modeling

Checks the user's idea of **how** to implement a specification before any code is
written. The user describes the solution; this skill finds what is missing,
unclear, in violation of the specification or an ADR, or what would break an
existing feature, and gives each problem a severity. One `SPECIFICATION.md`, one
`SOLUTION.md`, in the same folder: every iteration updates the same file.

The codebase is read by a subagent (Agent tool, general-purpose), so the file
contents stay out of the main conversation. Its instructions are in
`<skill folder>/references/analysis-agent.md` (`<skill folder>` = the folder of
this SKILL.md). Do not read that file yourself: give the agent its absolute path
and tell it to read and follow it. The agent does not see this conversation;
give it every value it needs.

## Rules

- **The solution is the user's.** Never suggest a fix, an alternative or an
  implementation, unless the user asks for it directly and explicitly. Report
  problems only.
- **Brief.** Each point is one or two sentences: the core idea and its evidence.
- **Facts only.** Every point has evidence: a part of `SPECIFICATION.md`, an ADR
  number, a file path of the codebase, or the user's own words. Never guess: ask.
- **Paths.** Take every path from the context or ask the user. Never assume one.
- **Write only `SOLUTION.md`.** Never change `SPECIFICATION.md`, the codebase or
  the ADRs. `SOLUTION.md` is not added to version control unless the user asks.
- **Decisions.** Use the `adr` skill to read active decisions. If it is not
  available, tell the user once at the start and check without ADRs.

## Severity

Every point has one severity:

| Severity | Meaning |
|----------|---------|
| high | Breaks a strict rule, the Goal, a Success criterion or an active ADR, or breaks an existing feature of the codebase. |
| medium | Breaks a preference rule, leaves a part of the specification unaddressed or unclear, or is a likely problem (timing, resources, CDC, reset, interfaces, verification). |
| low | A possible problem or an unclear detail that is not likely to block the work. |

Points are not grouped into categories: one list, ordered high, medium, low.

## 1. Find the specification

1. Take `SPECIFICATION.md` from the context (conversation, working directory). If
   it is not found, or several are found, **ask the user** which one to use. Do
   not continue before the answer.
2. Read it.
3. `SOLUTION.md` is in the same folder. If it exists, show its open points and
   ask the user whether to continue with it (revise the solution) or start over.

## 2. Ask for the solution

Ask the user to describe, in plain text and without code, how they want to
implement the changes of the specification: a global overview. When continuing,
ask for the revised overview or the changes to it.

- If the user skips or the answer is empty, stop: write nothing, report nothing.
- If the user gives code anyway, analyze it with the text.
- Record the answer as the user gives it. Do not ask follow-up questions here:
  unclear parts become points in step 4.

## 3. Analyze

1. Search the ADRs with the `adr` skill (`adr.py search --project ... --active`,
   plus keywords from the specification and the solution). Take the project name
   from the context or ask the user.
2. Run the analysis agent. Prompt: read and follow
   `<skill folder>/references/analysis-agent.md`; absolute path of
   `SPECIFICATION.md`; codebase root (absolute path); the solution text (all
   revisions, in order); the relevant active ADRs (number and decision); on a
   revision, the previous points with their numbers.
3. If the agent failed or returned a question, ask the user and pass the answer
   on in a new agent.

## 4. Report

Show the points as one numbered list, ordered by severity:

`{n}. {marker} {severity} {core idea}. ({evidence})`

Color only the severity, with a marker: 🔴 high, 🟠 medium, 🟢 low. Nothing
else in the report is colored. The markers are for the chat only, not for
`SOLUTION.md`.

On a revision, also say which previous points are fixed and which are new. Then
write `SOLUTION.md` (step 5).

The user may ask about any point: answer from the evidence, briefly. Run a new
analysis agent if the answer needs the codebase. Do not suggest a fix unless
asked directly and explicitly.

A point is closed when a revised solution fixes it, or when the user explicitly
accepts it (for example, "keep it as it is"); write the user's reason next to an
accepted point. The analysis is never the one to drop a point.

## 5. Write `SOLUTION.md`

Create it, or update it in place:

```md
# Solution: {feature or module name}

Specification: SPECIFICATION.md ({its Date})
Updated: {YYYY-MM-DD}
Iteration: {n}

## Solution

{The user's overview, as given.}

### Revision {n}

{The user's changes, as given. One subsection per revision.}

## Points

| # | Severity | Point | Evidence | Status |
|---|----------|-------|----------|--------|
| 1 | high | {core idea} | {evidence} | open |

## Iterations

- {n}: {YYYY-MM-DD}, open high {x}, medium {y}, low {z}; fixed {numbers}; new {numbers}
```

- Point numbers never change and are never reused. A status is `open`, `fixed`
  (in iteration {n}) or `accepted: {the user's reason}`.
- Escape `|` in table cells as `\|`. No personal data and no absolute paths of
  this machine in the file.

## 6. Iterate

While any high or medium point is open, ask the user for a revised solution and
go back to step 2. When none is left, tell the user the solution is ready and
list the open low points.

The user may cancel at any time. Then delete `SOLUTION.md` and stop. If a session
ends without a cancel, the file stays and the next call continues from it
(step 1).
