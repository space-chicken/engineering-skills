# Run agent instructions

Run the regression tests of one FPGA module and write or update
`REGRESSIONS.md`. Your prompt gives the mode (`baseline`, `rerun` or `add`) and
the values you need.

## Rules

- **Write only two places:** the run directory (all logs and generated files) and
  `REGRESSIONS.md`. Do not modify any project source, test, script or
  configuration. Do not commit.
- **Facts only.** Statuses, messages, seeds and durations are copied from the test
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
- **UNSTABLE** (baseline): the two runs had different statuses and the same seed,
  or the test has no seed.
- **SEED-DEPENDENT** (baseline): the two runs had different statuses and different
  seeds.
- **MISSING** (rerun): the test no longer exists in the project; not run.

## Mode `baseline`

1. Run every test of the list once (run 1), then the whole list again (run 2).
   If the seed can be fixed, run 2 uses the seed of run 1.
2. Per test record for each run: status, message, seed (or `not reported` / `no
   seed`), duration (wall clock, from the runner if it reports it).
3. The baseline status: the common status if both runs agree, else UNSTABLE or
   SEED-DEPENDENT.
4. Write `REGRESSIONS.md` in the format below, with the first run label
   `Baseline`.

## Mode `rerun`

1. Read `REGRESSIONS.md`: "How the tests are run" and every test entry.
2. Run each test of your prompt's list once, as the header says, with the seed
   of its `Baseline` entry when the seed can be fixed. If it cannot, let the
   runner pick one and record it.
3. A test that no longer exists in the project: MISSING.
4. Append one line per test to its entry (format below) with the run label from
   your prompt; add the run to the `## Runs` list. Change nothing else in the
   file.
5. Look for new tests in scope that are not in the file, with the rule of
   section 2 of `discovery-agent.md` (same folder as this file) and the module
   and Context module names of your prompt. Do not run them; return them.

## Mode `add`

Run the tests of your prompt once, with the run label of your prompt, and append
a new entry for each to `## Tests`, with a first line `Added: <run label>` and
the result line.

## Format of `REGRESSIONS.md`

```md
# Regressions: {module name}

Specification: {path of SPECIFICATION.md relative to this file}
Created: {YYYY-MM-DD HH:MM}

## How the tests are run

- Scope: {direct / higher-level / context tests, and why}
- Runner: {runner and tool as they report their name and version}
- Working directory: {relative to the project root}
- Environment setup: {what is sourced or set; variable names only}
- Command: {command template for one test}
- Seed: {how it is fixed, or "cannot be fixed", or "no seed"}
- Timeout: {tool/runner timeout and where it is set, or "time limit {N} min per test (user)"}

## Runs

- Baseline: {YYYY-MM-DD HH:MM}, project version {version}
- {run label}: {YYYY-MM-DD HH:MM}, project version {version}

## Tests

### {test name}
- Baseline: {status}
  - run 1: {status}, seed {seed}, {duration}, {message, if not PASS}
  - run 2: {status}, seed {seed}, {duration}, {message, if not PASS}
- {run label}: {status}, seed {seed}, {duration}, {message, if not PASS}

---

### {next test name}
…
```

One item per test, separated by `---`. Test names are unique and exactly as the
runner names them (test, testcase or subtest).

## Answer

Return only:

- Status: `done` or `failed` (with the problem).
- Path of `REGRESSIONS.md` and the run directory.
- Counts per status for this run.
- Every test that is not PASS: name, status, message.
- New tests found (rerun mode): name, kind, command.
- **Spot-check:** two tests (one not PASS if there is one), each with the log file
  in the run directory and the line number where its status is reported.
