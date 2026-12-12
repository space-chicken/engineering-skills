---
name: learn-subject
description: Show the PROPOSED learning cards and let the user pick the ones to learn. Picked cards are scheduled for the next working day; the others are deleted permanently. Invoked by the user only.
disable-model-invocation: true
---

# learn-subject

Let the user choose which PROPOSED cards to learn. Uses the `learn` skill's script
and cards file: `python3 ../learn/scripts/cards.py <command>` (path relative to
this skill's folder). If the `learn` skill is not available, tell the user and stop.
If the script says the cards folder is not set yet, follow "Cards folder" in
`../learn/SKILL.md`.

## Workflow

1. Run `cards.py list --status PROPOSED`. If there are none, tell the user and stop.
2. Show a numbered list, one card per line: the subject in bold, then its brief.

   ```
   1. **Retiming**: Moving registers across combinational logic to balance path delays.
   2. **Gray code counters**: ...
   ```

3. Ask the user which cards they want to learn (numbers, "all" or "none"). Say that
   the cards not chosen are deleted permanently.
4. Restate the result before changing anything: the cards to learn and the cards to
   delete, by subject. Wait for the user's confirmation.
5. Run `cards.py accept ID...` for the chosen cards and `cards.py reject ID...`
   for the others. Tell the user the due date of the accepted cards.

Do not show the full text of a card unless the user asks for it.
