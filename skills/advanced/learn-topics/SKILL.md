---
name: learn-topics
description: Find one topic for a learning card in the current session and have a background agent write it as a PROPOSED card. Covers basics of digital design and verification, FPGA and ASIC (VHDL, Verilog, SystemVerilog, UVM). Use when the user calls /learn-topics, at the end of the create-specification and adr skills, and after reading or analyzing an existing HDL codebase.
---

# learn-topics

Scan the current session for **one** topic that the user could learn, and hand it to
a background agent that writes it as a PROPOSED card. The user later picks or
rejects it with `/learn-subject`. Uses the `learn` skill's script, card format and
cards file: `python3 ../learn/scripts/cards.py` and `../learn/SKILL.md` (paths
relative to this skill's folder). If the `learn` skill is not available, tell the
user and stop.

**One scan = one card, at most.** The user must not be flooded with proposals. If no
topic qualifies, propose nothing.

## 1. Pick the topic (main session)

Look at what the session worked on: specifications, ADRs, code that was read or
analyzed. Find the concepts of digital design and verification behind it (for
example clock domain crossing, reset strategy, retiming, constrained random
stimulus, functional coverage, UVM phases). Cover both FPGA and ASIC: the user
works with FPGAs and also wants to learn ASIC, so a concept from an FPGA session may
lead to its ASIC counterpart (for example clock enables in an FPGA session → clock
gating cells in ASIC).

Pick the single best topic. It must be:

- **One specific concept**, narrow enough for one paragraph. Narrow a broad topic
  to its most relevant part; leave the rest for later scans.
- **General knowledge** of the field, as found in books and articles.
- **Out of context**: explainable without anything from the session's project
  (names, file paths, ADR numbers, file contents). If it is not, drop it.
- **Free of company terms**: look up its key terms with the `dictionary` skill. If
  one is listed under a company scope (any scope that is not a public vendor of
  FPGA, ASIC or EDA products), drop the topic. When unsure, drop it.

If no topic qualifies, tell the user in one line and stop.

## 2. Hand it to a background agent

First run `cards.py where` in the main session. If the cards folder is not set
yet, follow "Cards folder" in `../learn/SKILL.md` before starting the agent: the
agent cannot ask the user.

Start a **separate agent in the background** and continue with the session. Give it
only:

- the path of `../learn/scripts/cards.py` and of `references/scan-agent.md`;
- the subject, written out of context, and one or two sentences on what it should
  cover;
- optionally a short example: code from the session refactored into a generic form,
  with all names, values and comments from the project removed.

Never give it project names, paths, ADR numbers, file contents or company terms.
Tell it to follow `references/scan-agent.md`.

When the agent finishes, tell the user its result in one line (for example
`learn: proposed card "Retiming"` or `learn: no new card, already covered`).
