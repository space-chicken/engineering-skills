---
name: dictionary
description: Look up, add or update vendor-specific or company-specific ASIC/FPGA terminology (acronyms, product/family names, tool terms such as UltraScale+, SLR, DCP, ALM). Use when an unfamiliar acronym or vendor/company term appears in a prompt, document, code comment, web result or answer, when a "dictionary" hook note lists unknown acronyms, or when the user asks to search or edit the dictionary.
---

# dictionary

A global dictionary of vendor- and company-specific terms, stored as Markdown in
`data/dictionary.md`. Always use the script; never read the whole file.

Script: `python3 scripts/dictionary.py <command>` (path relative to this skill's folder)

## Lookup (fast; batch several terms in one call)

```bash
dictionary.py lookup US+ SLR DCP            # alias exact > prefix > substring, case-insensitive
dictionary.py lookup PS --scope AMD         # one vendor/company only
dictionary.py lookup "clock region" --deep  # also search descriptions
```
`US`, `US+`, `US plus`, `us-plus` are treated alike (`+` == `plus`, punctuation ignored).

A hook already injects definitions of known terms into context automatically
("dictionary - known terms in this text"); no lookup is needed for those.

## Add (automatically, no user confirmation needed)

Add a term only when ALL are true:
1. It is an acronym or a vendor-/company-specific term, NOT a general industry term
   (FIFO, LUT, CDC, PLL, DDR... are general; for those run `dictionary.py ignore TERM`).
2. Its meaning is clearly stated or unambiguous in the current context
   (document, user prompt, web page, code comment). Never guess. If unclear, skip it.
3. `lookup` shows it is not already in the same scope.

```bash
dictionary.py add -k "UltraScale+, US+, USP, US plus" -s AMD \
  -d "AMD FPGA and MPSoC architecture family on a 16 nm FinFET process; successor of UltraScale." \
  --source doc
```
- keywords: comma-separated; first one is the primary name; add common spellings/aliases.
- scope: just the vendor or company name, current name preferred (`AMD`, `Altera`, `Synopsys`, `Cadence`, `Siemens`, `Lattice`, `Microchip`, `Arm`, or a company name).
- description: English, 1-3 sentences, max 400 chars; avoid "e.g." (periods count as sentence ends).
- source: `user`, `doc`, `web`, `code` or `chat`.
- Same keyword in another scope is allowed (PS in AMD vs another vendor).
- Privacy: never web-search company-specific terms; only vendor terms may be searched.
- After adding, mention it to the user in one short line: `dictionary: added SLR [AMD]`.

## Update / remove / other

```bash
dictionary.py update SLR -s AMD -d "New description." # also --add-keywords, --remove-keywords,
                                                  # --keywords (replace), --new-scope, --source
dictionary.py remove SLR -s AMD
dictionary.py list [--scope AMD]
dictionary.py ignore FIFO LUT                          # general terms: hook stops flagging them
```
Update an entry when context clearly shows its description is wrong or incomplete,
or a new alias appears. Errors print to stderr with exit code 1 (for example a
duplicate keyword in the same scope: use `update` instead).
