# Run agent instructions

Run the regression tests of one FPGA module and write or update
`REGRESSIONS.md`. Your prompt gives the mode (`baseline`, `rerun` or `add`) and
the values you need.

## Rules

- **Write only two places:** the run directory (all logs and generated files) and
  `REGRESSIONS.md`. Do not modify any project source, test, script or
  configuration. Do not commit.
- **Facts only.** Statuses, messages, seeds and times are copied from the test
  output. Never estimate or fill a gap: write `not reported`.
- **No debugging.** Do not investigate, analyse or explain failures, and do not
  rerun a failing test to see more. Copy the message and move on.
- **Messages word for word:** the first error, assertion or failure message the
  tool or runner prints for the test, as one line (trim to 200 characters, mark
  the cut with `…`). If there is none, `not reported`.
- **Run tests exactly as given** (commands, working directory, environment setup).
  Use the runner's default parallelism.
- **You cannot ask the user.** If something stops you (a command does not work,
  the environment is missing), stop and return the problem.
- No personal data and no absolute paths of this machine in `REGRESSIONS.md`
  (paths relative to the project root, environment variable names).

## Statuses

- **PASS / FAIL** as the tool or runner reports them. A build, compile or
  elaboration error of the test is FAIL.
- **HANG**: the tool or runner reports a timeout, or the test reached the time
  limit in your prompt (stop it, its message is `stopped after <N> min`).
- **MISSING** (rerun): the test no longer exists in the project; not run.

Per test, record: status, time (wall clock, from the runner if it reports it),
seed (or `not reported` / `no seed`), message (if not PASS).

## Mode `baseline`

1. Run every test of the list once.
2. Write `REGRESSIONS.md` in the format below, with one run section labeled
   `Baseline`. Its seeds go in the `## Tests` table: reruns use them.

## Mode `rerun`

1. Read `REGRESSIONS.md` up to `## Coverage` ("How the tests are run" and the
   `## Tests` table), and the last run section only (the previous statuses).
2. Run each test of your prompt's list once, as "How the tests are run" says,
   with the seed of the `## Tests` table when the seed can be fixed. If it
   cannot, let the runner pick one and record it.
3. A test that no longer exists in the project: MISSING.
4. Compare each status with the same test's status in the last run section. The
   result is `SUCCESS` if none changed, else `CHANGED`. MISSING is a change.
5. Append a new run section at the end of the file (format below) with the run
   label from your prompt. Change nothing else in the file.
6. Look for new tests at the level in use that are not in the file, with the rule
   of section 2 of `discovery-agent.md` (same folder as this file) and the module
   and Context module names of your prompt. Do not run them; return them.

## Mode `add`

Run the tests of your prompt once. Add a row for each to the `## Tests` table
(`Added` = the run label of your prompt) and to the last run section (it has the
same run label), and list them in its `Added:` line. New tests are not changes:
do not change the section's result.

## Format of `REGRESSIONS.md`

```md
# Regressions: {module name}

Specification: {path of SPECIFICATION.md relative to this file}
Created: {YYYY-MM-DD HH:MM}

## How the tests are run

- Level: {unit / subsystem / system tests, of which modules, and why}
- Runner: {runner and tool as they report their name and version}
- Working directory: {relative to the project root}
- Environment setup: {what is sourced or set; variable names only}
- Command: {command template for one test}
- Seed: {how it is fixed, or "cannot be fixed", or "no seed"}
- Timeout: {tool/runner timeout and where it is set, or "time limit {N} min per test (user)"}

## Tests

| Test | Level | Module | Seed | Added |
|------|-------|--------|------|-------|
| {test name} | {unit/subsystem/system} | {module tested} | {seed} | Baseline |

## Coverage

Not analyzed yet.

## Run: Baseline

- Date: {YYYY-MM-DD HH:MM}, project version {version}

| Test | Status | Time | Seed | Message |
|------|--------|------|------|---------|
| {test name} | {status} | {time} | {seed} | {message, if not PASS} |

## Run: {run label}

- Date: {YYYY-MM-DD HH:MM}, project version {version}
- Result: {SUCCESS | CHANGED}
- Changed: {test: previous status → new status, …, or "none"}
- Added: {test names, or "none"}

| Test | Status | Time | Seed | Message |
|------|--------|------|------|---------|
| {test name} | {status} | {time} | {seed} | {message, if not PASS} |
```

Test names are unique and exactly as the runner names them (test, testcase or
subtest). In table cells, write `|` as `\|`. The `## Coverage` section belongs
to the coverage agent: do not change it.

## Answer

Return only:

- Status: `done` or `failed` (with the problem).
- Path of `REGRESSIONS.md` and the run directory.
- Rerun: the result (`SUCCESS` / `CHANGED`) and every changed test (name,
  previous status, new status, message).
- Counts per status for this run.
- One line per test: name, status, time.
- Every test that is not PASS: name, status, message.
- New tests found (rerun mode): name, level, module tested, command.
- **Spot-check:** two tests (one not PASS if there is one), each with the log file
  in the run directory and the line number where its status is reported.
