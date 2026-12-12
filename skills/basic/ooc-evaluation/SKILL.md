---
name: ooc-evaluation
description: Run out-of-context (OOC) synthesis of one FPGA module and write an OOC-<timestamp>.md report with project and module versions, target part, tool, utilization, logic-level distribution and critical paths. Use when the user asks to evaluate, size or check a module/IP/block out of context, asks for an OOC run, OOC synthesis, OOC utilization or OOC timing, or wants to know how big or how deep a module is on its own. Multi-vendor: AMD Vivado, Intel/Altera Quartus, Microchip Libero, Lattice Radiant/Diamond.
---

# ooc-evaluation

Synthesize one module out of context (without the rest of the design and without
real I/O) and report its size and logic depth in `OOC-<timestamp>.md` in the
project root.

Tool-specific commands are in one file per vendor (paths relative to this
skill's folder). The OOC agent reads only the file of the selected tool (step 3):

| Tool | File |
|------|------|
| AMD Vivado | `references/vivado.md` |
| Intel/Altera Quartus Prime | `references/quartus.md` |
| Microchip Libero SoC | `references/libero.md` |
| Lattice Radiant / Diamond | `references/lattice.md` |

## Rules

- **Facts only.** Every value in the report comes from a tool report, a version
  control command or the user. If a value cannot be obtained, write
  `Not available` and the reason. Never estimate, never fill a gap.
- **Don't guess, ask.** Anything this skill cannot find for sure (tool, part,
  module, clock, …) is asked of the user. When several candidates are found, ask
  which one, do not pick.
- **Do not touch the project.** The synthesis runs in a separate run directory
  outside the project sources. No project source, constraint, script or project
  file is modified. The only file written in the project is the report.
- **No commits.** The report is not added to version control unless the user asks.
- **Check commands before use.** Tool commands and options change between tool
  versions. The OOC agent checks every command from a `references/` file against
  the installed tool's own help and reports the differences.

## 1. Collect the context

Find, in this order, from the current context first (conversation, open files,
working directory), then from the project:

| Item | How to find it |
|------|----------------|
| Project root | `git rev-parse --show-toplevel`, or the working copy root from `svn info --show-item wc-root` |
| Project name | Project file name (`.xpr`, `.qpf`, `.prjx`, `.rdf`, `.ldf`), else the root folder name. If they differ or are unclear, ask. |
| Project version | Git: `git describe --always --dirty --tags` (append the branch from `git rev-parse --abbrev-ref HEAD`). SVN: `svnversion` at the root (an `M` suffix means local changes) and the URL from `svn info --show-item url`. |
| Module name | The top entity/module to evaluate. If the user did not name it, ask. |
| Module sources | The module's file and every file it depends on (sub-modules, packages, IP, include files). Take the list from the project's file list or build script when there is one. If the dependency list is not certain, ask. |
| Module version | Git: `git log -1 --format='%h %cs' -- <module files>` plus `dirty` if `git status --porcelain -- <module files>` is not empty. SVN: `svn info --show-item last-changed-revision <module file>` (highest over the module files) plus `modified` if `svn status <module files>` is not empty. |
| Target part | Full part number. Vivado: `.xpr` (`<Option Name="Part" Val=...>`), `synth_design -part` / `create_project -part` / `set_property PART` in build scripts. Quartus: `DEVICE` and `FAMILY` in the `.qsf`. Libero: `new_project` / `set_device` arguments in the build Tcl, or the `.prjx`. Radiant/Diamond: `device` attribute in the `.rdf`/`.ldf`, or `prj_create -dev` / `prj_project new -dev` in build scripts. If none or several are found, ask. |
| Generics/parameters | Values to use for the module's top-level generics/parameters. Defaults are used only if the user confirms. |
| Clock(s) | Clock ports and periods. Take them from the module's existing OOC constraints or from the project constraints for the clock nets driving the module. If none are found, ask: without a clock, timing paths are unconstrained and the logic-level and critical-path sections cannot be trusted. |
| Tool | See step 2. |

If the project is neither a Git nor an SVN working copy, write `Not under version
control` for the versions.

## 2. Find the OOC method

1. Look for an OOC flow that already exists in the project: scripts or Makefile
   targets mentioning `out_of_context`, `ooc`, `VIRTUAL_PIN`,
   `disable_io_insertion`, an OOC constraint file, or a per-module synthesis run.
   If one exists for this module, use it (it may be adapted to write the reports
   listed in step 3 into the run directory).
2. Otherwise identify the tool from the project files (`.xpr`/`.tcl` with
   `synth_design` → Vivado; `.qpf`/`.qsf` → Quartus; `.prjx` → Libero; `.rdf` →
   Radiant; `.ldf` → Diamond). Then find how to run it, in this order:
   1. **Session context**: the conversation, CLAUDE.md, memory and open files
      (e.g. the tool runs on another machine over ssh, or needs an environment
      script sourced first).
   2. **Local install**: `command -v vivado`, `quartus_sh`, `libero`,
      `radiantc`, `diamondc`/`pnmainc`.

   Use the version the project was made with when it is recorded and several
   are available.
3. If the tool or the method cannot be determined for sure (no project file,
   several tools, tool found neither in the session context nor installed
   locally, a vendor without a file in `references/`), **ask the user** which
   tool, version and command to use. Do not continue before the answer.
4. Tell the user in 2-4 lines what will run: tool + version and how it is run,
   module, part, clock(s), run directory.

## 3. Launch the OOC agent

Synthesis, reading the tool reports and writing the report are done by one
subagent (Agent tool, general-purpose), so the tool logs and reports stay out of
the main conversation. Do not read the vendor file or
`references/ooc-agent.md` yourself: the agent reads them.

Take the timestamp (`YYYYMMDD-HHMMSS`, local time) once, now; it names both the
run directory and the report. Give the agent a self-contained prompt (it does not
see this conversation or this skill):

- First instruction: read `<skill folder>/references/ooc-agent.md` and
  `<skill folder>/references/<vendor>.md` (absolute paths; `<skill folder>` is the
  folder of this SKILL.md) and follow them.
- Tool: exact executable, version and how to run it (as found in step 2).
- Module name, full list of source files (absolute paths, with VHDL libraries),
  generics/parameters, part, clock ports and periods.
- Project name, project version, module version (as collected in step 1).
- Run directory: `${TMPDIR:-/tmp}/ooc-<module>-<YYYYMMDD-HHMMSS>/` (outside the
  project).
- Report file: `<project root>/OOC-<YYYYMMDD-HHMMSS>.md`.

## 4. Check the agent's answer

- **Failed or question returned:** show the user the errors or the question and
  stop. Do not try to fix the design. Answer a question only with the user.
- **Report written:** check the three spot-check values the agent returned: read
  only the named lines of the named files in the run directory (`sed -n '<line>p'`),
  and compare them with the same values in the report. Do not read the whole tool
  reports. If a value differs, tell the user, do not present the report as
  correct, and ask how to proceed.

## 5. Present the result

Show the user the full report, its path, and the run directory path (it holds the
raw tool reports; tell the user it is in the temp directory and can be deleted).
Report the spot-check result, every ERROR and CRITICAL WARNING the agent
returned, every `Not available` section and every difference the agent found
between the vendor file and the tool's help. Do not delete the run directory
without asking.
