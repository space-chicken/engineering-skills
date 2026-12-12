---
name: adr
description: Record, search and maintain Architecture Decision Records (ADRs) for FPGA projects in one central ADR repository. Use when an FPGA design decision is hard to reverse, would surprise a future reader, and came from a real trade-off (clocking, resets, CDC, pinout, device or vendor choice, IP lock-in, interfaces, register map, verification strategy, deliberate deviations); when the user asks why something was designed a certain way; or when the user asks to search, list, write or update ADRs.
---

# adr

Architecture Decision Records for FPGA work, multi-vendor. One central ADR
repository holds the ADRs of all projects, one ADR per file, numbered globally.

Script: `python3 scripts/adr.py <command>` (path relative to this skill's folder;
Python 3.12+, standard library only). Always use the script to search, number,
create and supersede ADRs.

## PRIVACY RULE: ADR numbers stay local

ADR numbers (e.g. `0007`, `ADR-0007`) are **for the user's use only**.

- You MAY show them and refer to them in the console/chat with the user.
- You MUST NEVER write them anywhere else: not in HDL/RTL comments, constraint
  files (XDC/SDC/QSF/PDC/LPF), scripts, documents, specs, compliance documents,
  commit messages, branch names, tags, pull/merge requests, issue trackers,
  emails, or any request to an external service.
- If a reference to the reasoning is needed outside the ADR repository, ask the
  user how they want it referenced. Do not decide yourself.

The only place ADR numbers may appear in files is inside the ADR repository itself
(file names and `Superseded:` lines).

## Repository location

```bash
adr.py where              # shows the location and where it came from
adr.py set-root PATH      # stores the location in config.json (next to this file)
```

On first use (no `config.json` yet) the location must be chosen by the user:

- Run in a terminal, the script asks for the folder itself and proposes the
  default (the `data/` folder of this skill); Enter accepts the default.
- Run without a terminal (e.g. by an AI agent), the script stops with
  "the ADR repository location is not set yet" and names the default. Then **ask
  the user where the central ADR repository should be**, proposing that default,
  and run `set-root` with the answer, even if they pick the default. Never choose
  the location yourself.

Do not create the folder yourself: `adr.py new` creates it when the first ADR is
written.

## Format

One ADR per Markdown file: `NNNN-slug.md`, global numbering across all projects.

```md
# {Short title of the decision}

Format-Version: 1
Superseded: none
Date: 2026-12-11
Project: {project name(s), comma-separated}
Applies to: {IP core, board revision, bitstream version; optional}
Vendor: {FPGA vendor(s); optional}
Device: {family / part number; optional}
Tags: {comma-separated; optional}

{1-3 sentences: what's the context, what did we decide, and why.}
```

- Required fields: `Format-Version`, `Superseded`, `Date`, `Project`. Leave out
  optional fields that do not apply. Do not add other fields.
- `Format-Version` is the version of this file format (currently `1`). It exists so
  the format can change later; never change it by hand.
- `Superseded`: `none` (default, set by `adr.py new`) or the number of the ADR
  that replaced this one (set by `adr.py supersede`).
- `Project`: every project the decision affects, comma-separated. A decision
  shared by several projects is one ADR, not one copy per project.
- That's it. An ADR can be a single paragraph. The value is in recording *that* a
  decision was made and *why*, not in filling out sections.
- Never put NDA-protected data (vendor/foundry confidential figures, unreleased
  device data) in an ADR unless the user confirms the ADR repository is allowed to
  hold it.

### Optional sections

Only when they add genuine value. Most ADRs won't need them.

- `## Considered Options`: only when the rejected alternatives are worth remembering.
- `## Consequences`: only when non-obvious downstream effects need to be called out.
- `## Evidence`: only when a measurement drove the decision (timing, utilization,
  power, link margin). Summarize the numbers; give the report's location in the
  project if the user wants it.

## Commands

```bash
adr.py search clock reset                     # all words must appear (case-insensitive)
adr.py search --regex 'CDC|synchroni[sz]er'    # regular expression over the whole file
adr.py search --project foo --vendor amd --active   # project/tag: exact; other fields: substring; hide superseded
adr.py search --project foo --project bar      # ADRs that affect both projects
adr.py search --superseded                     # only superseded ADRs
adr.py search --tag pinout --tag ddr4          # exact tags; repeat to require several
adr.py search transceiver --json --with-body   # machine-readable output
adr.py show 7                                  # print one ADR (--json available)
adr.py next                                    # next free number
adr.py new --title "..." --project foo --project bar --body "..." \
           [--applies-to ...] [--vendor ...] [--device ...] [--tag ...]   # --project/--tag: repeat or use commas
adr.py new --title "..." --project foo --body -   # body from stdin (multi-line, sections)
adr.py supersede 7 12                          # set "Superseded: 0012" in 0007
adr.py check                                   # validate all files (fields, versions, links)
```

Global option `--root PATH` overrides the configured location for one call.

## Writing an ADR

1. Search first (`adr.py search ...`) for an existing ADR on the same topic.
2. Show the user the proposed title, fields and text, and wait for approval.
3. Create it with `adr.py new`. Add optional sections by editing the created file.
4. Run `adr.py check`.
5. If the `learn-topics` skill is available, use it on this session. It proposes at
   most one learning card in the background; do not wait for it. If it is not
   available, skip this step.

## When a decision changes

The design files (HDL, constraints, IP configurations, build scripts) say *what*
the design does and remain the source of truth for it. An ADR adds *why*.

When the design moves on from an ADR, **keep the old ADR**: boards and bitstreams
built on the old decision may still be in the field and supported.

1. Write a new ADR for the new decision. In its `## Considered Options`, describe
   the old approach ("we did this, and dropped it, because..."). Mention the old ADR
   number only inside the ADR repository.
2. Run `adr.py supersede OLD NEW`.

Never delete an ADR unless the user asks to.

## Safety-critical projects

Some projects follow safety standards (e.g. DO-254, IEC 61508, ISO 26262). ADRs
are an engineering aid and **do not replace** the documents those standards
require (requirements, design data, traceability, change records). Never tell the
user that an ADR satisfies a compliance obligation.

## When to offer an ADR

All three of these must be true:

1. **Hard to reverse**: the cost of changing your mind later is meaningful
   (PCB respin, re-qualification, driver/firmware changes, re-certification).
2. **Surprising without context**: a future reader will look at the HDL or the
   constraints and wonder "why on earth did they do it this way?"
3. **The result of a real trade-off**: there were genuine alternatives and one was
   picked for specific reasons.

If a decision is easy to reverse, skip it. If it's not surprising, nobody will
wonder why. If there was no real alternative, there's nothing to record. Offer the
ADR to the user; do not write one without approval.

### What qualifies (FPGA)

- **Architecture shape.** Clock domains and clocking scheme; reset strategy
  (sync/async, polarity, global vs. local); CDC approach; on-chip interconnect
  (AXI4 / AXI4-Stream / Avalon / Wishbone / custom); soft vs. hard processor.
- **Interfaces between blocks and to the outside.** Streaming vs. memory-mapped;
  register map ownership; hardware/software split (what is in fabric vs. firmware).
- **Choices that carry lock-in.** Vendor and device family; hard IP (PCIe,
  transceivers, memory controllers, PLL/MMCM/IOPLL); vendor-specific IP cores and
  primitives instead of portable HDL; toolchain and build flow; HLS vs. HDL.
  Not every IP core: only the ones that would take months to swap out.
- **Boundary and scope decisions.** What the FPGA does not do; which block owns
  which resource. The explicit no-s are as valuable as the yes-s.
- **Deliberate deviations from the obvious path.** Hand-instantiated primitives,
  manual placement or floorplanning, multicycle or false paths, async reset where
  sync is the norm, keep/dont_touch attributes, code that differs per vendor.
  These stop the next engineer from "fixing" something that was deliberate.
- **Pinout and board constraints.** Bank/I/O standard choices, clock-capable pin
  usage, transceiver quad assignment, power-sequencing assumptions.
- **Constraints not visible in the design files.** Customer or interface
  timing/latency budgets, power or thermal limits, export control, safety
  standards, supply-chain or long-term availability limits on the part.
- **Verification strategy.** Formal vs. simulation, UVM/cocotb/VUnit/OSVVM choice,
  hardware-in-the-loop, what is verified only on hardware and why.
- **Rejected alternatives when the rejection is non-obvious.** If another device,
  vendor or interface was considered and dropped for subtle reasons, record it;
  otherwise someone will suggest it again in six months.
