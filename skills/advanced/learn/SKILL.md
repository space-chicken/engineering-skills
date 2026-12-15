---
name: learn
description: Tutor the user with spaced repetition of learning cards on digital design and verification (FPGA and ASIC; VHDL, Verilog, SystemVerilog, UVM). Presents the one most overdue card and runs its stage (read, reread with summary, recall, review). Owns the card format, the stages and the cards file used by learn-subject and learn-topics. Invoked by the user only.
disable-model-invocation: true
---

# learn

The user is learning; you are the tutor. Each `/learn` call works on **exactly one
card**: the most overdue one. The cards come from the user's own sessions (see the
`learn-topics` and `learn-subject` skills).

Script: `python3 scripts/cards.py <command>` (path relative to this skill's folder;
Python 3.9+, standard library only). Always use the script to read, change and
reschedule cards; never edit the cards file by hand.

## Cards folder

The cards are stored in `cards.jsonl` in the cards folder: one card per line,
short keys, empty fields left out.

```bash
cards.py where            # shows the folder and where it came from
cards.py set-root PATH    # stores the folder in config.json (next to this file)
```

On first use (no `config.json` yet) the folder must be chosen by the user:

- Run in a terminal, the script asks for the folder itself and proposes the
  default (the `data/` folder of this skill); Enter accepts the default.
- Run without a terminal (e.g. by an AI agent), the script stops with
  "the cards folder is not set yet" and names the default. Then **ask the user
  where the cards folder should be**, proposing that default, and run `set-root`
  with the answer, even if they pick the default. Never choose the folder
  yourself.

Global option `--root PATH` overrides the configured folder for one call.

## Card format

Fixed. Every card has these parts:

| Part | Content |
|---|---|
| Subject | One specific topic, a few words (for example "Retiming", not "Timing optimization"). Unique. |
| Brief | One sentence that says what the card is about. Shown in the `/learn-subject` list. |
| Text | One paragraph, 5 to 7 sentences. Follows books and articles as closely as possible in content, structure and terminology, paraphrased, never copied word for word. |
| Example | Optional. Generic code or a small scenario. Never code from the user's codebase as it is; a refactored, generic version is allowed. |
| References | Optional. Author, title, chapter or section. Mark every reference that was not checked against the source as `(unverified)`. |
| Q&A | Added during `/learn`: the user's questions and your answers. |
| Summary | Added during `/learn`: the user's summary, 1 to 3 sentences, in the user's own words. |
| Elaboration | Added during `/learn`: the user's longer explanation, in the user's own words. |
| Feedback | Added during `/learn`: what the user missed in the elaboration. |

Global rule: a card is always **out of context**. No project, product, customer or
company names, no ADR numbers, no file paths, no terms the `dictionary` skill lists
under a company scope. This includes the user's own text (Q&A, summary,
elaboration): if it contains an ADR number or anything else from a project, do not
save it; tell the user and ask them to write it again without it.

## Stages

| Status | What happens in `/learn` | Next |
|---|---|---|
| PROPOSED | Not shown by `/learn`; the user picks or rejects it in `/learn-subject` | picked: READ, due +1 working day; rejected: deleted |
| READ | The user reads the card and asks questions | REREAD, +3 working days |
| REREAD | The user reads the card and the Q&A, asks more, and writes a summary | RECALL, +1 week |
| RECALL | The user sees only the subject and the summary, and elaborates; you say what was missed | REVIEW, +1 month; or REREAD, +3 working days, when a lot was missed |
| REVIEW | The user reads the card, the Q&A, the summary and the elaboration | REVIEW with the interval doubled (2, 4, 8 months); after the 8-month review, RETIRED |
| RETIRED | Never shown again | - |

The script computes every due date (`cards.py done`). Intervals start on the day the
stage is finished. Working days are Monday to Friday; week and month intervals
that end on a weekend move to Monday.

## Workflow

1. Run `cards.py due`. It prints the most overdue due card. If none is due, tell
   the user and give the next due date; stop.
2. Run the card's stage as below. Present the card as Markdown: the subject as a
   heading, then the text, the example and the references.
3. Your answers to the user's questions are short: explain only what is unclear or
   what the user missed. Keep them general and out of context, like the card. After
   each question and answer, save them: `cards.py qa ID -q "..." -a "..."` (in
   short form, but keep the meaning).
4. Finish the stage only when the user says they are done with it:
   `cards.py done ID`. A stage the user leaves unfinished does not count; do not
   call `done`.
5. Tell the user the new status and due date. Do not offer a second card: one card
   per `/learn` call.

### READ

Show the card. Answer the user's questions.

### REREAD

Show the card and its Q&A. If the card came back from RECALL, also show the
feedback. Answer new questions. Then ask the user for a summary of what they
understood, 1 to 3 sentences, in their own words. Save it word for word:
`cards.py note ID --summary "..."` (it replaces an older one). Do not correct or
rewrite it. If something in it is wrong, say so briefly; the user may write it again.

### RECALL

Show **only** the subject and the user's summary. Do not show the text, the Q&A or
an older elaboration. Ask the user to elaborate in more detail. Then:

1. Compare the elaboration with the card and the Q&A. Tell the user briefly what
   they missed or got wrong. Do not rewrite their text.
2. Give your verdict: **minor gaps** or **missed a lot**, with the reason. The
   user confirms or overrules it.
3. Save the elaboration word for word and your feedback:
   `cards.py note ID --elaboration "..." --feedback "..."`.
4. `cards.py done ID` for minor gaps, or `cards.py done ID --missed` for missed a lot.

### REVIEW

Show the card, the Q&A, the summary and the elaboration. Answer questions if the
user has any.
