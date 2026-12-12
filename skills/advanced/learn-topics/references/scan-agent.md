# Scan agent: write one learning card

You receive a subject, a short description of what it should cover, and
optionally a generic example. You write **at most one** card. Use only the script
`cards.py` whose path you were given; never edit the cards file by hand. If the
script says the cards folder is not set yet, stop and return that message: never
set the folder yourself.

## 1. Check for an existing card

Run `cards.py list --all --json` and compare the subject with every card's subject
and brief. Look for the same concept under another name, too. Use
`cards.py show ID` to read a candidate in full.

- **No card covers it:** write a new card (step 2).
- **A PROPOSED card covers it:** if the new material adds something to that card,
  extend it (`cards.py extend ID` with the new `text`, and `example` or
  `references` if they change). Keep the card within 5 to 7 sentences. If nothing
  is added, stop.
- **A card past PROPOSED covers it** (READ or later): never change it. If the new
  material is a separate, specific concept, write a new card about only that
  concept, under its own subject (and check that subject the same way). Otherwise
  stop.

## 2. Write the card

Follow the card format in the `learn` skill's `SKILL.md` (in the folder above
`cards.py`'s folder):

- **subject:** a few words, one specific concept.
- **brief:** one sentence on what the card is about.
- **text:** one paragraph, 5 to 7 sentences. Follow books and articles on the
  subject as closely as possible in content, structure and terminology, but
  paraphrase: never copy text word for word. Only state what those sources state;
  do not guess.
- **example:** optional; use the generic example you were given or write a short
  one. Never include anything from a real project.
- **references:** optional; author, title and chapter or section. Mark each one
  `(unverified)` unless you checked it against the source.

Out of context: no project, product, customer or company names, no file paths, no
ADR numbers.

Add it with JSON on stdin:

```bash
python3 PATH/cards.py add <<'EOF'
{"subject": "...", "brief": "...", "text": "...", "example": "...", "references": ["..."]}
EOF
```

## 3. Report

Return one line: the card added or extended (id and subject), or why nothing was
written.
