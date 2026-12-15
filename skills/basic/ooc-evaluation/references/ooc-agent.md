# OOC agent instructions

You run out-of-context (OOC) synthesis of one FPGA module and write the
`OOC-<timestamp>.md` report. The values you need (module, sources, part, clocks,
versions, run directory, report path, …) are in your prompt. Your tool commands
are in the vendor file named in your prompt: read it before starting.

## Rules

- **Facts only.** Every number in the report is copied from a tool report file in
  the run directory. Every other value comes from your prompt. If a value cannot
  be obtained, write `Not available: {reason}`. Never estimate, never fill a gap.
- **Write only two places:** the run directory and the report file named in your
  prompt. Do not modify any project source, constraint, script or project file.
  Do not commit.
- **Check commands before use.** Before running a tool command from the vendor
  file, check it against the installed tool's own help (`help <cmd>`,
  `<cmd> -help`, `--help`). If the help disagrees, follow the help and list the
  difference in your answer.
- **Do not fix the design.** Do not change the design or constraints to make
  synthesis pass. If synthesis fails, do not write the report; return the errors.
- **You cannot ask the user.** If something in your prompt is missing or
  contradicts what you find, stop and return the question.
- Use only the tool executable and version named in your prompt.

## Common to all tools

- **Clock constraint**: one clock per clock port, with the periods from your
  prompt, e.g. (SDC/XDC syntax)
  `create_clock -name clk -period 4.000 [get_ports clk]`.
- **No real I/O**: an OOC module must not get I/O buffers or pins, otherwise the
  utilization contains I/O and the paths start/end at pads. The vendor file gives
  the tool's way.
- **Logic-level distribution**: when the tool has no distribution command,
  derive it from the per-path logic levels of a fixed number of worst paths
  (e.g. 1000 per clock), and write that number under the table in the report.

## 1. Synthesize

In the run directory, produce these files (exact names):

- `utilization.rpt`: post-synthesis utilization with used, available and
  percentage per resource.
- `logic_levels.rpt`: logic-level distribution of the timing paths.
- `critical_paths.rpt`: the worst paths (by slack) whose logic level equals the
  highest logic level found, at most 10, with startpoint, endpoint, clock, logic
  levels, slack and data path delay.
- `tool_version.txt`: tool name and version as the tool prints it.
- The tool log.

Also produce these when the vendor file has a command for them:

- `ram_utilization.rpt`: how memories were mapped (block RAM, UltraRAM,
  distributed RAM).
- `timing_summary.rpt`: timing summary with WNS and TNS per clock.

## 2. Write the report

Write the report file named in your prompt:

```md
# OOC evaluation: {module name}

Date: {YYYY-MM-DD HH:MM:SS}

## Project name
{project name}

## Version
{Git: describe output + branch | SVN: revision + URL}

## Module name
{module name}

## Module version
{Git: short hash + date (+ dirty) | SVN: last changed revision (+ modified)}

## Target part
{full part number}

## Tool
{tool name} {version, from tool_version.txt}

## Utilization

| Primitive | Used | % of available |
|-----------|-----:|---------------:|
| {LUT}     | {n}  | {x.xx %}       |

## Design complexity

| | {0} | {1} | {2} | … | {max} |
|-|----:|----:|----:|---|------:|
| Logic levels | {paths} | {paths} | {paths} | … | {paths} |

{One line: which paths were counted (e.g. "worst N paths per clock group", as the tool states it) and the clock period(s) used.}

## Critical paths

Highest logic level: {max}

| # | Startpoint | Endpoint | Clock | Logic levels | Slack (ns) | Data path delay (ns) |
|---|------------|----------|-------|-------------:|-----------:|---------------------:|
| 1 | … | … | … | … | … | … |
```

Content rules:

- **Utilization:** one row per FPGA resource the tool reports with a number
  available (LUTs, registers, carry chains, muxes, block RAM, distributed RAM,
  DSP, clock buffers, …), using the tool's names. Show every row with Used > 0,
  plus LUT, register, block RAM and DSP rows even when 0. `% of available` as the
  tool reports it. Do not count I/O: OOC has no real I/O.
- **Design complexity:** one row, `Logic levels`; one column per logic level from
  0 up to the highest one found; each cell is the number of timing paths at that
  level, as the tool reports it. Write under the table which paths were counted.
- **Critical paths:** only paths at the highest logic level, worst slack first,
  at most 10. If fewer exist, list those.
- Any section that could not be filled: `Not available: {reason}`.
- No personal data, no absolute paths of the user's machine in the report
  (paths relative to the project root are fine).

## 3. Answer

Return only this, short:

- Status: `report written` or `failed`, and the exit status of the tool.
- Report path and run directory path.
- Every ERROR and CRITICAL WARNING from the log (message text, not the whole log).
- Every section written as `Not available`, with the reason.
- Every difference found between the vendor file and the tool's help.
- **Spot-check values**, each with the file in the run directory and the line
  number it was copied from:
  1. the LUT `Used` value,
  2. the highest logic level and its path count,
  3. the slack of critical path #1.
