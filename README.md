# engineering-skills
AI tools for FPGA development

AI agent skills (`SKILL.md` format) for FPGA engineering work: terminology,
design decisions, session handoffs, specifications, out-of-context
evaluation of modules and regression baselines.

## Skills

| Skill | Level | What it does |
|-------|-------|--------------|
| [`dictionary`](skills/basic/README.md#dictionary) | basic | Keeps a dictionary of vendor- and company-specific terms (acronyms, product and family names, tool terms) and gives their definitions to the AI agent. |
| [`adr`](skills/basic/README.md#adr) | basic | Records, searches and supersedes Architecture Decision Records for FPGA projects in one central repository. |
| [`handoff`](skills/basic/README.md#handoff) | basic | Writes a handoff note so a new AI session can continue unfinished work, and picks it up again. |
| [`ooc-evaluation`](skills/basic/README.md#ooc-evaluation) | basic | Synthesizes one module out of context (AMD Vivado, Intel/Altera Quartus, Microchip Libero, Lattice Radiant/Diamond) and writes an `OOC-<timestamp>.md` report: versions, part, tool, utilization, logic levels, critical paths. |
| [`regressions-baseline`](skills/basic/README.md#regressions-baseline) | basic | Finds the tests of a module from its `SPECIFICATION.md`, runs them twice and records PASS/FAIL/HANG/UNSTABLE/SEED-DEPENDENT per test in `REGRESSIONS.md`; later runs append results per change. Tool-independent. |
| [`create-specification`](skills/advanced/README.md#create-specification) | advanced | Interviews the user and writes a `SPECIFICATION.md` for a new feature or module, checked against the codebase and previous ADRs. Started by the user only. |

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
│   └── regressions-baseline/  SKILL.md, references/ (agent instructions)
└── advanced/
    └── create-specification/  SKILL.md
```

## Requirements

- Python 3.12+ for the `adr` and `dictionary` scripts (standard library only).
  `dictionary.py` uses `fcntl`, so it runs on Linux and macOS, not on Windows.
- `ooc-evaluation`: the project's FPGA vendor tool installed locally, and Git or
  SVN for the project and module versions.

## License

[MIT](LICENSE)
