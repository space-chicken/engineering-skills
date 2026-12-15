---
name: run-regression
description: Create or update REGRESSIONS.md, the regression record of one FPGA module described by a SPECIFICATION.md. The first time, finds the tests closest to the module (unit, else subsystem, else system), runs them once and records PASS/FAIL/HANG and the time per test; later, runs the same tests as the file describes, appends a new run section and reports success if no test status changed. After each run, a coverage agent lists the cases of the specification that no test covers. Tool-independent. Use when the user or another agent asks for a regression baseline, to rerun the regressions of a module, or to check a change of a module against its previous test results.
---

# run-regression

Keeps `REGRESSIONS.md`, next to `SPECIFICATION.md`: how the tests of one module
are run, the tests, the cases the tests miss, and one section per run. One
`SPECIFICATION.md`, one `REGRESSIONS.md`: every run is appended to the same file.

- `REGRESSIONS.md` does not exist → **Baseline**: find the tests, confirm them with
  the user, run them once, write the file.
- `REGRESSIONS.md` exists → **Rerun**: run the tests the way the file describes,
  append a run section, report whether any status changed.
- After either → **Coverage**: list the cases the tests miss.

The work is done by subagents (Agent tool, general-purpose), so the test output
stays out of the main conversation. Their instructions are in this skill's
`references/` folder. Do not read those files yourself: give the agent their
absolute path (`<skill folder>` = the folder of this SKILL.md) and tell it to
read and follow them. Agents do not see this conversation; give them every value
they need.

## Rules

- **Tool-independent.** How tests are run comes from the project (CI config,
  Makefiles, scripts, test runners). Nothing is assumed about a simulator.
- **Facts only.** Statuses, messages, seeds and times are copied from the test
  output. Messages are copied word for word; nobody debugs, analyses or explains
  a failure.
- **Don't guess, ask.** Anything not found for sure is asked of the user. Agents
  cannot ask: when an agent returns a question, ask the user and pass the answer
  on in a new agent.
- **Do not touch the project.** Tests run with their logs in a temporary run
  directory, `${TMPDIR:-/tmp}/regressions-<module>-<YYYYMMDD-HHMMSS>/`. The only
  file written in the project is `REGRESSIONS.md`. Do not fix tests or the design.
- **No commits.** `REGRESSIONS.md` is not added to version control unless the user
  asks.
- **Long runs need the user.** Before any test runs, show the expected run time.
  If it may take hours, or is unknown for many tests, ask the user to reduce the
  list.

## Statuses

| Status | Meaning |
|--------|---------|
| PASS | The test passed. |
| FAIL | The test failed (including build/compile errors), as reported by the tool or runner. |
| HANG | The tool or runner reported a timeout, or the test was stopped at the time limit the user gave. |
| MISSING | Rerun only: the test no longer exists in the project. |

## 1. Find the specification

1. Take `SPECIFICATION.md` from the context (conversation, the requesting agent,
   working directory). If it is not found, or several are found, **ask the user**
   which one to use, or which module to test. Do not continue before the answer.
2. Read it. Take the module name (its title) and the module names in its
   Context section.
3. `REGRESSIONS.md` is in the same folder as `SPECIFICATION.md`. If it exists,
   go to **Rerun**, else **Baseline**.

**Project version** (used by both): Git: `git describe --always --dirty --tags`
+ branch; SVN: `svnversion` + URL; else `Not under version control`.

## Baseline

### B1. Find the tests (discovery agent)

Prompt: read and follow `<skill folder>/references/discovery-agent.md`; module
name; Context module names; project root (absolute path).

### B2. Confirm the list with the user

Show a summary from the agent's answer:

- module: new or existing; level used (unit, subsystem or system tests; for a new
  module, per Context module) and why;
- how tests are run (runner, command, working directory);
- one line per test: name, level, `disabled` if it is disabled in the project,
  expected run time or `unknown`;
- seed: can it be fixed (yes/no/no seed); timeout: the tool's or runner's, or none;
- total expected run time.

Then:

- If there is no tool or runner timeout, ask the user for a time limit per test.
- If the run may take hours, or many run times are unknown, ask the user to
  reduce the list.
- Wait until the user confirms the final list. Disabled tests are run only if the
  user keeps them in the list.

### B3. Run the tests (run agent)

Take the timestamp (`YYYYMMDD-HHMMSS`, local time) now. Prompt: read and follow
`<skill folder>/references/run-agent.md`; mode `baseline`; the confirmed list
with each test's level, module tested and command; how tests are run (from B1);
seed control; the time limit if the user gave one; module name; project version;
run directory; absolute path of `REGRESSIONS.md`; path of `SPECIFICATION.md`
relative to it.

Then go to **Check and present**.

## Rerun

### R1. Prepare

1. Read only the top of `REGRESSIONS.md`, up to `## Coverage`: "How the tests
   are run" and the test list. Do not read the run sections.
2. **Run label:** a brief description of the change since the last run, taken
   from the context (what the user or the requesting agent says was changed).
   If the context gives none, the label is the timestamp `YYYY-MM-DD HH:MM`.
   Do not make one up from the diff.
3. Show the user: run label, number of tests, expected run time (from the times
   of the last run section; read only that section). If it may take hours, ask
   the user to reduce the list. Wait for confirmation.

### R2. Rerun (run agent)

Prompt: read and follow `<skill folder>/references/run-agent.md`; mode `rerun`;
absolute path of `REGRESSIONS.md`; the run label; the tests to run (all, or the
user's reduced list); module name and Context module names; project version;
run directory.

### R3. New tests

If the agent returns new tests (found in the project, at the level in use, not in
the file), show them to the user. Run and add only the ones the user approves,
with a new run agent in mode `add`, the same run label, and the approved tests.

## Check and present

1. If the agent failed or returned a question, show it to the user and stop (or
   continue with the answer in a new agent).
2. **Spot-check** the two log lines the agent returned (file and line number in
   the run directory): read only those lines (`sed -n '<line>p' <file>`) and
   compare them with the statuses in the new run section. If one differs, tell
   the user and do not present the results as correct.
3. Show the user:
   - path of `REGRESSIONS.md` and the run directory (temporary logs; can be
     deleted, do not delete without asking);
   - **Rerun:** `SUCCESS` if no test changed status since the previous run,
     else `CHANGED` with every changed test (name, previous status, new status,
     message); a MISSING test counts as changed;
   - counts per status for this run;
   - one line per test: name, status, time;
   - every test that is not PASS: name, status, message.

Then go to **Coverage**.

## Coverage

### C1. Analyze (coverage agent)

Prompt: read and follow `<skill folder>/references/coverage-agent.md`; absolute
path of `SPECIFICATION.md`; absolute path of `REGRESSIONS.md`; project root
(absolute path).

### C2. Present

If the agent failed or returned a question, show it to the user. Else show the
missing cases it returned, and what changed since the previous coverage (new
missing cases, cases now covered). Tests are not written or changed: that is up
to the user.
