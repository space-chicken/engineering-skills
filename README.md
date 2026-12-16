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

## Workflow

This toolbox, designed primarily for Anthropic Claude Code (but adaptable to other AI agents), contains a set of skills that help standardize the design workflow and achieve more deterministic results. The core philosophy behind these skills is critical thinking, metacognition and intentionality, while leveraging the advantages of AI.

The design flow is divided into three main steps:

1. 📝 **Planning**. Every task starts with a specification that defines the future work. The `create-specification` skill interviews you about:
	- Goal: Why are you designing this module or changing an existing one? What do you want to achieve? A global view of the task, in plain text, without implementation details.
	- Rules: What guidelines and constraints should the AI respect while implementing this task? Each rule is either strict (never broken) or a preference (may give way in a trade-off). Rules set boundaries and provide hints to the AI.
	- Success: What results do you expect? Be clear and give specific numbers if you can. This tells the AI when to stop.

Once you complete the interview, the agent reads the current codebase, clarifies ambiguous terms and reports every conflict and error it finds. You will have to review and resolve each of them. On success, the skill writes a `SPECIFICATION.md` file that contains all the information you provided, in condensed form. This file is very important and is reused by the other skills.

2. 🧩 **Modeling**. The `solution-modeling` skill reads the `SPECIFICATION.md` file and asks you to describe your solution in plain text. No code is required at this point. The agent then analyzes your solution against the specification, the previous decisions (ADRs) and the current code, and reports potential problems sorted by severity (high, medium, low). It never suggests a fix unless you explicitly ask for one, but you can ask about each point. You will have to revise your solution until every high and medium problem is fixed, or explicitly accepted. The result is the `SOLUTION.md` file: a solution ready to implement, in plain text. With this approach, you stay in control of the changes: you know exactly what was changed and why.

3. 🛠️ **Implementing**. The `implement-solution` skill reads both the `SPECIFICATION.md` and the `SOLUTION.md` files (no high or medium problem may be left open) and shows you a detailed plan of work: which module and which file change, and what changes. You will have to review it. Feel free to ask questions and challenge the agent. When you're happy with the result, it writes the `PLAN.md` file and proposes test cases. This step is totally optional and you can skip it. If you accept the test cases, it writes `TESTS.md`, a plain-text description of the test cases required to test the implemented functionality. Then the agent starts the implementation, in parallel when possible. In the final phase, it launches a subagent that analyzes the written code and compares it against the `SPECIFICATION.md`, `SOLUTION.md` and `PLAN.md` files and the ADRs, to make sure all rules are respected and nothing was changed outside the plan. It reports the problems it finds with their severity, but does not fix them.

If the `TESTS.md` file was created, use it to make sure that your tests cover as much as possible.

💡 A couple of tips. Use the `ooc-evaluation` skill to analyze the footprint of your module. When you modify existing code, running this skill before and after lets you compare the two reports and see the difference in resource utilization. Another useful skill is `run-regression`. It finds the tests closest to your module and runs them. The first run records a baseline; when you run it again after your changes, it shows whether any test status changed, so you see whether your changes break existing functionality covered by these tests. It also lists the cases of the specification that no test covers.

Have fun :)

## License

[MIT](LICENSE)
