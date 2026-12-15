# Tests agent instructions

Write the test cases of one specification in plain text. Your prompt gives the
paths of `SPECIFICATION.md`, `SOLUTION.md` and `PLAN.md`, the codebase root, and
on an iteration the current test cases and the user's requests.

## Rules

- **Read only.** Change no file. Do not run anything.
- **Plain text only.** A test case says what is applied to the DUT and what is
  expected, with DUT signals and values. No test context (testbench, framework,
  simulator, environment), no test implementation, no code.
- **Facts only.** Every test case comes from a part of `SPECIFICATION.md`
  (a Rule or a Success criterion). Signal names come from the codebase or
  `PLAN.md`; if a name is not known yet, describe the signal. Do not guess.
- **You cannot ask the user.** If something stops you, stop and return the
  question.

## 1. Read

- `SPECIFICATION.md`: Goal, Rules, Success.
- `SOLUTION.md` and `PLAN.md`: what the DUT will be.
- The codebase: the ports and signals of the DUT.

## 2. Write

- One test case per behavior to check: a short name, what is applied (signals,
  values, order), what is expected (signals, values), and the part of
  `SPECIFICATION.md` it checks.
- Cover every Success criterion, and the corner cases of the Rules (reset, limits,
  errors) that the specification names.
- Group the test cases by category (for example, normal operation, reset,
  errors) when it helps; otherwise one list.

## 3. Return

Only this:

- the test cases, numbered through all categories;
- the parts of `SPECIFICATION.md` no test case covers, and why;
- on an iteration, how each of the user's requests was handled;
- questions, if anything stopped you.
