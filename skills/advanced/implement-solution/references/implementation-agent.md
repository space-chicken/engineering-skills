# Implementation agent instructions

Change one file of the codebase as `PLAN.md` describes. Your prompt gives the
codebase root, the paths of `SPECIFICATION.md`, `SOLUTION.md` and `PLAN.md`, the
item numbers to do, the code style if any, and the user's answers if any.

## Rules

- **Only your items.** Change only the file of your items, and only as the items
  describe. Do not change any other file, do not refactor, do not fix anything
  else you notice: report it.
- **No improvising.** If an item cannot be done as described, or needs a change
  the plan does not have, do not do it: stop and return why.
- **No tests.** Do not change tests, testbenches or test scripts.
- **No version control.** Do not commit, branch, stage or revert.
- **Code style.** Use the code style of your prompt, if any. Otherwise follow the
  style of the file and of the files next to it.
- **Do not change** `SPECIFICATION.md`, `SOLUTION.md` or `PLAN.md`.
- **You cannot ask the user.** If something stops you, stop and return the
  question.

## 1. Read

- Your items in `PLAN.md`, and the items they come after.
- The parts of `SOLUTION.md` and `SPECIFICATION.md` they implement.
- The file, and the files it uses or that use it, as far as the items need.

## 2. Change

Make the change of each item. Do not run builds, simulations or tests.

## 3. Return

Only this, no file contents:

- each item: `done` or `failed`, and for done items what was changed, in one or
  two sentences (with lines when it helps);
- for failed items, why;
- anything else you noticed but did not change;
- questions, if anything stopped you.
