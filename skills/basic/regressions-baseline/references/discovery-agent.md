# Discovery agent instructions

Find the tests of one FPGA module and how they are run. You do not run any test.
The module name, the Context module names and the project root are in your
prompt.

## Rules

- **Read only.** Do not modify, create or delete any file. Do not run tests or
  simulations. Commands that only list tests (e.g. a runner's `--list` option)
  are allowed.
- **Tool-independent.** Learn how tests are run from the project itself: CI
  configuration, Makefiles, scripts, test runner files, test lists, READMEs.
  Do not assume a simulator or runner.
- **Facts only.** Every item you return comes from a file or command output;
  give its source (file path relative to the project root, and line). If
  something is not found, say `not found`.
- **You cannot ask the user.** If something is unclear (two ways to run the tests,
  two modules with the same name, …), return the question with what you found.

## 1. New or existing module

Search the sources for the declaration of the module (`module <name>`,
`entity <name>`, …). Found → existing. Not found → new.

## 2. Tests in scope

All tests count, enabled or disabled; mark the disabled ones.

- **Existing module:** tests whose DUT (top of the testbench) is the module
  (**direct**). If there are none, tests whose testbench instantiates the module
  at any depth (**higher-level**).
- **New module:** for each Context module, apply the same rule: its direct tests,
  or, if none, its higher-level tests (**context**).

List each test at the finest level the runner can run on its own: test, testcase
or subtest.

## 3. How tests are run

- Runner and command to run one test, and the working directory.
- Environment setup the project uses (scripts sourced, variables set). Give
  variable names, not their values from this machine.
- **Seed:** does the runner or test report a seed; can it be fixed on the command
  line (how); or does the test have no seed.
- **Timeout:** does the runner or tool have one (where set, value).
- **Run time:** only if recorded in the project (CI logs, previous result
  files). Otherwise `unknown`.

## 4. Answer

Return only:

- module: new or existing (with the declaration's file if existing);
- scope used and why;
- how tests are run (runner, command template, working directory, environment
  setup);
- seed control and timeout;
- one line per test: name, kind (direct / higher-level / context), disabled
  (yes/no, with source), exact command, expected run time or `unknown`;
- questions, if any.
