# Changelog

All notable changes, grouped by skill. Versions follow
[Semantic Versioning](https://semver.org/) and are set by git tags `vX.Y.Z`.

## Unreleased

### Added

- `solution-modeling`: new skill. Checks the user's plain-text solution for a
  `SPECIFICATION.md` against the specification, ADRs and the codebase, reports
  each problem with a severity, and iterates until no high or medium problem is
  left. Keeps the result in `SOLUTION.md`.
- `implement-solution`: new skill. Plans the implementation of a checked
  `SOLUTION.md` with the user (`PLAN.md`), proposes plain-text test cases
  (`TESTS.md`), runs agents that change the code, and checks the written code
  against the specification, the solution and ADRs.

### Changed

- `create-specification`: the interview asks only for Goal, Rules and Success.
  Context is read from the codebase and ADRs, and the user confirms it.
  Hard constraints and Guidelines are merged into Rules, each marked strict or
  preference. Escalation is removed.
- `create-specification`: the interview asks no follow-up questions. Clarifying
  vague terms now comes after the analysis, so the codebase can explain terms
  first. New rule: never decide anything implementation-related.
- `create-specification`: `SPECIFICATION.md` gives the ADR number of each decision
  it refers to.

- `learn`, `learn-topics`: cards and the user's saved text stay free of ADR
  numbers, now that the `adr` privacy rule is removed.

- `run-regression`: renamed from `regressions-baseline`.
- `run-regression`: the baseline runs once; UNSTABLE and SEED-DEPENDENT are
  removed. Tests are taken from the closest level only (unit, else subsystem,
  else system). Each run appends its own section with the time per test; a rerun
  reports SUCCESS if no test status changed. A new coverage agent lists the
  specification cases no test covers, in the Coverage section of
  `REGRESSIONS.md`.

### Removed

- `adr`: the privacy rule that kept ADR numbers out of every file outside the ADR
  repository.

## v0.1.0 - 2026-12-13

First tagged version.

### Added

- `dictionary`: vendor- and company-specific terminology lookup.
- `adr`: Architecture Decision Records in one central repository.
- `handoff`: session handoff notes.
- `ooc-evaluation`: out-of-context synthesis report for AMD Vivado,
  Intel/Altera Quartus, Microchip Libero, Lattice Radiant/Diamond.
- `regressions-baseline`: per-module regression record in `REGRESSIONS.md`.
- `create-specification`: interview-driven `SPECIFICATION.md`.
- `learn`, `learn-subject`, `learn-topics`: spaced-repetition learning cards.

### Removed

- `repo`: `.gitignore`; skills do not keep data in this repository.
