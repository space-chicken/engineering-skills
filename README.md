# engineering-skills
AI tools for FPGA development

AI agent skills (`SKILL.md` format) for FPGA engineering work: terminology,
design decisions, session handoffs, specifications, solution reviews, implementation plans, out-of-context
evaluation of modules, regression baselines and spaced-repetition learning.

## Skills

| Skill | Level | What it does |
|-------|-------|--------------|
| [`dictionary`](skills/basic/README.md#dictionary) | basic | Keeps a dictionary of vendor- and company-specific terms (acronyms, product and family names, tool terms) and gives their definitions to the AI agent. |
| [`adr`](skills/basic/README.md#adr) | basic | Records, searches and supersedes Architecture Decision Records for FPGA projects in one central repository. |
| [`handoff`](skills/basic/README.md#handoff) | basic | Writes a handoff note so a new AI session can continue unfinished work, and picks it up again. |
| [`ooc-evaluation`](skills/basic/README.md#ooc-evaluation) | basic | Synthesizes one module out of context (AMD Vivado, Intel/Altera Quartus, Microchip Libero, Lattice Radiant/Diamond) and writes an `OOC-<timestamp>.md` report: versions, part, tool, utilization, logic levels, critical paths. |
| [`run-regression`](skills/basic/README.md#run-regression) | basic | Finds the tests closest to a module from its `SPECIFICATION.md` (unit, else subsystem, else system), runs them and records PASS/FAIL/HANG and the time per test in `REGRESSIONS.md`; later runs append a section and report whether any status changed. Lists the specification cases no test covers. Tool-independent. |
| [`create-specification`](skills/advanced/README.md#create-specification) | advanced | Interviews the user and writes a `SPECIFICATION.md` for a new feature or module, checked against the codebase and previous ADRs. Started by the user only. |
| [`solution-modeling`](skills/advanced/README.md#solution-modeling) | advanced | Asks the user for a plain-text overview of how to implement a `SPECIFICATION.md`, checks it against the specification, ADRs and the codebase, and reports each problem briefly with a severity (low, medium, high), without suggesting fixes. Iterates until no high or medium problem is left; keeps the result in `SOLUTION.md`. Started by the user only. |
| [`implement-solution`](skills/advanced/README.md#implement-solution) | advanced | Plans the implementation of a checked `SOLUTION.md` (module, file, what changes, in plain text) and iterates on it with the user; writes `PLAN.md` and plain-text test cases in `TESTS.md`, runs agents that change the code, then checks the written code against the specification, the solution and ADRs. Started by the user only. |
| [`learn`](skills/advanced/README.md#learn) | advanced | Tutors the user with spaced repetition: one due learning card per call (read, reread and summarize, recall, review at 1-8 months). Started by the user only. |
| [`learn-subject`](skills/advanced/README.md#learn-subject) | advanced | Lists proposed learning cards; the user picks the ones to learn, the rest are deleted. Started by the user only. |
| [`learn-topics`](skills/advanced/README.md#learn-topics) | advanced | Finds one digital design or verification topic (FPGA and ASIC) in the session and proposes it as a learning card, in the background. |

- [Basic skills](skills/basic/README.md) are standalone: each one can be used
  alone or by other skills.
- [Advanced skills](skills/advanced/README.md) build on basic skills to carry out
  larger tasks; their READMEs list the basic skills they depend on.

## Repository layout

```
skills/
├── basic/
│   ├── adr/                   SKILL.md, scripts/adr.py
│   ├── dictionary/            SKILL.md, scripts/dictionary.py, data/
│   ├── handoff/               SKILL.md
│   ├── ooc-evaluation/        SKILL.md, references/ (one file per vendor, agent instructions)
│   └── run-regression/        SKILL.md, references/ (agent instructions)
└── advanced/
    ├── create-specification/  SKILL.md
    ├── solution-modeling/     SKILL.md, references/ (agent instructions)
    ├── implement-solution/    SKILL.md, references/ (agent instructions)
    ├── learn/                 SKILL.md, scripts/cards.py
    ├── learn-subject/         SKILL.md
    └── learn-topics/          SKILL.md, references/ (agent instructions)
```

## Requirements

- Python 3.9+ for the `adr`, `dictionary` and `learn` scripts (standard library
  only). `dictionary.py` and `cards.py` use `fcntl`, so they run on Linux and
  macOS, not on Windows.
- `ooc-evaluation`: the project's FPGA vendor tool that AI can reach. Git or SVN
  is optional: without it, the report says `Not under version control` for the
  project and module versions.

## License

[MIT](LICENSE)
