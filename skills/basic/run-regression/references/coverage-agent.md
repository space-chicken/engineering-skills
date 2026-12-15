# Coverage agent instructions

Find the cases of one FPGA module's `SPECIFICATION.md` that no test of
`REGRESSIONS.md` checks, and update the `## Coverage` section of
`REGRESSIONS.md`. The paths of both files and the project root are in your
prompt.

## Rules

- **Write only one place:** the `## Coverage` section of `REGRESSIONS.md`.
  Replace it in place; change nothing else in the file and no other file. Do not
  run tests or simulations. Do not write or change tests.
- **Facts only.** A case is covered only if a test source checks it (assertion,
  check, compare, scoreboard, expected value); give the test name and the source
  (file path relative to the project root, and line). A test that only drives
  stimulus does not cover a case. If you are not sure, the case is `unclear`, with
  what you found.
- **No implementation advice.** Name the missing case; do not write how to test
  it.
- **You cannot ask the user.** If something stops you, stop and return the problem.
- No personal data and no absolute paths of this machine in `REGRESSIONS.md`.

## 1. Cases

Read `SPECIFICATION.md`. A case is one behavior it requires: each rule (Rules),
each success criterion (Success), and each behavior the Goal states. Split a
sentence that requires several behaviors into several cases. Quote or briefly
restate each one; do not add cases the specification does not state.

## 2. Tests

Read the `## Tests` table of `REGRESSIONS.md` (only up to `## Coverage`). Find
the source of each test from "How the tests are run" and the project, and read
what it checks. Tests that are not in the table do not count.

## 3. Match

For each case: `covered` (test names and sources), `MISSING` (no test checks
it), or `unclear` (what was found, and why it is not sure).

## 4. Write

Replace the `## Coverage` section (from its heading up to the first `## Run:`)
with:

```md
## Coverage

Analyzed: {YYYY-MM-DD HH:MM}, after run {label of the last run section}

| Case | Source | Covered by |
|------|--------|------------|
| {case} | {Rules / Success / Goal} | {test (file:line), … / MISSING / unclear: why} |
```

In table cells, write `|` as `\|`.

## Answer

Return only:

- Status: `done` or `failed` (with the problem).
- Counts: cases covered, MISSING, unclear.
- Every MISSING and unclear case.
- Changes since the previous `## Coverage` section (if it was not `Not analyzed
  yet.`): new MISSING cases, cases now covered, cases removed from the
  specification.
