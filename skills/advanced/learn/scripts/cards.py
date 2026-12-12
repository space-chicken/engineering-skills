#!/usr/bin/env python3
"""cards: learning cards with spaced repetition (learn, learn-subject, learn-topics).

Storage: JSON Lines, cards.jsonl in the cards folder chosen by the user (proposed
default: data/ in the learn skill's folder), one card per line, short keys,
empty fields left out. Standard library only, Python 3.9+.

Stages: PROPOSED -> READ -> REREAD -> RECALL -> REVIEW (1, 2, 4, 8 months) -> RETIRED.
A RECALL with a lot missed goes back to REREAD. Rejected PROPOSED cards are deleted.
Day intervals count working days (Mon-Fri); week and month intervals are calendar
periods whose due date moves to Monday when it falls on a weekend. Every interval
starts from the day the stage is finished.

Commands:
  where                 show the cards folder and where its location came from
  set-root PATH         store the cards folder in config.json
  list                  list cards (id, status, due, subject, brief)
  show ID               print one card
  add                   add a PROPOSED card (JSON object on stdin)
  extend ID             replace text, example or references of a PROPOSED card
                        (JSON object on stdin)
  accept ID...          PROPOSED -> READ, due the next working day
  reject ID...          delete PROPOSED cards permanently
  due                   print the most overdue due card (nothing if none is due)
  qa ID                 append a question and its answer
  note ID               set the summary, elaboration or feedback
  done ID [--missed]    finish the card's current stage and reschedule it
"""
import sys

if sys.version_info < (3, 9):
    sys.exit("cards: Python 3.9+ is required")

import argparse
import calendar
import fcntl
import json
import os
import tempfile
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = SKILL_DIR / "config.json"
DEFAULT_ROOT = SKILL_DIR / "data"
CARDS_NAME = "cards.jsonl"

ACTIVE = ("READ", "REREAD", "RECALL", "REVIEW")
STATUSES = ("PROPOSED",) + ACTIVE + ("RETIRED",)
LAST_REVIEW_MONTHS = 8

# stored key -> input/output name
KEYS = {"i": "id", "s": "subject", "b": "brief", "t": "text", "x": "example",
        "r": "references", "st": "status", "d": "due", "m": "months",
        "q": "qa", "sm": "summary", "el": "elaboration", "fb": "feedback"}
CONTENT = ("subject", "brief", "text", "example", "references")


class CardError(Exception):
    pass


# ---------------------------------------------------------------- location

def configured_root():
    """The cards folder from config.json, or None when it is not set yet."""
    if not CONFIG_FILE.exists():
        return None
    try:
        p = json.loads(CONFIG_FILE.read_text(encoding="utf-8")).get("cards_root")
    except (json.JSONDecodeError, AttributeError) as ex:
        raise CardError(f"{CONFIG_FILE}: invalid config: {ex}")
    return Path(p).expanduser() if p else None


def save_root(root: Path) -> None:
    CONFIG_FILE.write_text(json.dumps({"cards_root": str(root)}, indent=2) + "\n",
                           encoding="utf-8")


def first_use_root() -> Path:
    """No folder configured yet: ask the user (terminal) or tell the caller to ask."""
    if sys.stdin.isatty() and sys.stdout.isatty():
        print("The cards folder is not set yet.")
        try:
            answer = input(f"Cards folder [{DEFAULT_ROOT}]: ").strip()
        except EOFError:
            answer = ""
        root = Path(answer).expanduser().resolve() if answer else DEFAULT_ROOT
        save_root(root)
        print(f"cards folder set to {root}\n")
        return root
    raise CardError(
        "the cards folder is not set yet.\n"
        f"Ask the user where the cards folder should be (default: {DEFAULT_ROOT}),\n"
        "then run: cards.py set-root PATH")


def resolve_root(arg):
    if arg:
        return Path(arg).expanduser().resolve()
    return configured_root() or first_use_root()


# ---------------------------------------------------------------- storage

def load(path: Path) -> list[dict]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []
    cards = []
    for n, ln in enumerate(lines, 1):
        if not ln.strip():
            continue
        try:
            raw = json.loads(ln)
        except json.JSONDecodeError as ex:
            raise CardError(f"{path}:{n}: invalid JSON: {ex}")
        cards.append({KEYS[k]: v for k, v in raw.items() if k in KEYS})
    return cards


def save(path: Path, cards: list[dict]) -> None:
    short = {v: k for k, v in KEYS.items()}
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".cards-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            for c in sorted(cards, key=lambda c: c["id"]):
                rec = {short[k]: v for k, v in c.items() if v not in (None, "", [])}
                f.write(json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n")
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


@contextmanager
def locked(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path.parent / (path.name + ".lock"), "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        yield


def find(cards: list[dict], cid: int) -> dict:
    for c in cards:
        if c["id"] == cid:
            return c
    raise CardError(f"no card with id {cid}")


# ---------------------------------------------------------------- dates

def to_monday(d: date) -> date:
    return d + timedelta(days=(7 - d.weekday()) % 7) if d.weekday() >= 5 else d


def add_workdays(d: date, n: int) -> date:
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def add_months(d: date, n: int) -> date:
    y, m = divmod(d.month - 1 + n, 12)
    y, m = d.year + y, m + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


# ---------------------------------------------------------------- output

def render(c: dict) -> str:
    out = [f"## {c['subject']}",
           f"id: {c['id']} | status: {c['status']}"
           + (f" | due: {c['due']}" if c.get("due") else "")
           + (f" | review interval: {c['months']} month(s)" if c.get("months") else ""),
           f"brief: {c['brief']}", "", c["text"]]
    if c.get("example"):
        out += ["", "Example:", "", c["example"]]
    if c.get("references"):
        out += ["", "References:"] + [f"- {r}" for r in c["references"]]
    if c.get("qa"):
        out += ["", "Q&A:"] + [f"- Q: {q}\n  A: {a}" for q, a in c["qa"]]
    for key, title in (("summary", "Summary"), ("elaboration", "Elaboration"),
                       ("feedback", "Feedback")):
        if c.get(key):
            out += ["", f"{title}:", c[key]]
    return "\n".join(out)


def emit(c: dict, as_json: bool) -> None:
    print(json.dumps(c, ensure_ascii=False, indent=2) if as_json else render(c))


# ---------------------------------------------------------------- commands

def read_content(require_all: bool) -> dict:
    try:
        data = json.loads(sys.stdin.read())
    except json.JSONDecodeError as ex:
        raise CardError(f"stdin: invalid JSON: {ex}")
    if not isinstance(data, dict):
        raise CardError("stdin: expected a JSON object")
    unknown = set(data) - set(CONTENT)
    if unknown:
        raise CardError(f"unknown fields: {', '.join(sorted(unknown))}; allowed: {', '.join(CONTENT)}")
    for k in ("subject", "brief", "text", "example"):
        if k in data and not isinstance(data[k], str):
            raise CardError(f"{k} must be a string")
    if "references" in data and not (isinstance(data["references"], list)
                                     and all(isinstance(r, str) for r in data["references"])):
        raise CardError("references must be a list of strings")
    data = {k: (v.strip() if isinstance(v, str) else [r.strip() for r in v if r.strip()])
            for k, v in data.items()}
    if require_all:
        missing = [k for k in ("subject", "brief", "text") if not data.get(k)]
        if missing:
            raise CardError(f"missing fields: {', '.join(missing)}")
    return data


def cmd_where(a):
    if a.root:
        root, src = Path(a.root).expanduser().resolve(), "--root"
    else:
        root = configured_root()
        if root is None:
            print(f"not set yet (default proposal: {DEFAULT_ROOT})")
            return
        src = "config"
    print(f"{root}  (source: {src}, exists: {root.is_dir()})")


def cmd_set_root(a):
    root = Path(a.path).expanduser().resolve()
    save_root(root)
    print(f"cards folder set to {root}")


def cmd_list(a, path):
    cards = load(path)
    if a.status:
        cards = [c for c in cards if c["status"] in a.status]
    elif not a.all:
        cards = [c for c in cards if c["status"] != "RETIRED"]
    if a.json:
        keep = ("id", "status", "due", "subject", "brief")
        print(json.dumps([{k: c[k] for k in keep if k in c} for c in cards],
                         ensure_ascii=False, indent=2))
        return
    for c in cards:
        print(f"{c['id']:>4}  {c['status']:<8}  {c.get('due', '-'):<10}  {c['subject']} - {c['brief']}")


def cmd_show(a, path):
    emit(find(load(path), a.id), a.json)


def cmd_add(a, path):
    data = read_content(require_all=True)
    with locked(path):
        cards = load(path)
        for c in cards:
            if c["subject"].casefold() == data["subject"].casefold():
                raise CardError(f"subject already exists: card {c['id']} ({c['status']})")
        card = {"id": max((c["id"] for c in cards), default=0) + 1, **data, "status": "PROPOSED"}
        cards.append(card)
        save(path, cards)
    print(f"added card {card['id']}: {card['subject']}")


def cmd_extend(a, path):
    data = read_content(require_all=False)
    if "subject" in data:
        raise CardError("extend cannot change the subject")
    with locked(path):
        cards = load(path)
        c = find(cards, a.id)
        if c["status"] != "PROPOSED":
            raise CardError(f"card {a.id} is {c['status']}; only PROPOSED cards can be extended")
        c.update(data)
        save(path, cards)
    print(f"extended card {a.id}: {c['subject']}")


def cmd_accept(a, path):
    with locked(path):
        cards = load(path)
        sel = [find(cards, i) for i in a.ids]
        bad = [c["id"] for c in sel if c["status"] != "PROPOSED"]
        if bad:
            raise CardError(f"not PROPOSED: {', '.join(map(str, bad))}")
        due = add_workdays(a.today, 1).isoformat()
        for c in sel:
            c["status"], c["due"] = "READ", due
        save(path, cards)
    for c in sel:
        print(f"accepted card {c['id']}: {c['subject']} (READ, due {due})")


def cmd_reject(a, path):
    with locked(path):
        cards = load(path)
        sel = [find(cards, i) for i in a.ids]
        bad = [c["id"] for c in sel if c["status"] != "PROPOSED"]
        if bad:
            raise CardError(f"not PROPOSED: {', '.join(map(str, bad))}")
        ids = {c["id"] for c in sel}
        save(path, [c for c in cards if c["id"] not in ids])
    for c in sel:
        print(f"deleted card {c['id']}: {c['subject']}")


def cmd_due(a, path):
    today = a.today.isoformat()
    cards = load(path)
    due = sorted((c for c in cards if c["status"] in ACTIVE and c["due"] <= today),
                 key=lambda c: (c["due"], c["id"]))
    if not due:
        nxt = min((c["due"] for c in cards if c["status"] in ACTIVE), default=None)
        print(f"no card is due; next due date: {nxt or 'none'}", file=sys.stderr)
        return
    emit(due[0], a.json)
    if not a.json:
        print(f"\n({len(due) - 1} more card(s) due)")


def cmd_qa(a, path):
    if not a.question.strip() or not a.answer.strip():
        raise CardError("question and answer must not be empty")
    with locked(path):
        cards = load(path)
        c = find(cards, a.id)
        c.setdefault("qa", []).append([a.question.strip(), a.answer.strip()])
        save(path, cards)
    print(f"card {a.id}: Q&A added ({len(c['qa'])} in total)")


def cmd_note(a, path):
    fields = {k: v.strip() for k, v in (("summary", a.summary), ("elaboration", a.elaboration),
                                        ("feedback", a.feedback)) if v is not None}
    if not fields or not all(fields.values()):
        raise CardError("give a non-empty --summary, --elaboration or --feedback")
    with locked(path):
        cards = load(path)
        c = find(cards, a.id)
        c.update(fields)
        save(path, cards)
    print(f"card {a.id}: set {', '.join(fields)}")


def cmd_done(a, path):
    t = a.today
    with locked(path):
        cards = load(path)
        c = find(cards, a.id)
        st = c["status"]
        if st not in ACTIVE:
            raise CardError(f"card {a.id} is {st}; only {', '.join(ACTIVE)} cards can be done")
        if a.missed and st != "RECALL":
            raise CardError("--missed applies only to RECALL")
        if st == "READ":
            c["status"], c["due"] = "REREAD", add_workdays(t, 3)
        elif st == "REREAD":
            if not c.get("summary"):
                raise CardError("REREAD needs the user's summary first (note --summary)")
            c["status"], c["due"] = "RECALL", to_monday(t + timedelta(weeks=1))
        elif st == "RECALL":
            if not c.get("elaboration") or not c.get("feedback"):
                raise CardError("RECALL needs the elaboration and the feedback first (note)")
            if a.missed:
                c["status"], c["due"] = "REREAD", add_workdays(t, 3)
            else:
                c["status"], c["months"] = "REVIEW", 1
                c["due"] = to_monday(add_months(t, 1))
        elif c["months"] >= LAST_REVIEW_MONTHS:
            c["status"], c["due"], c["months"] = "RETIRED", None, None
        else:
            c["months"] *= 2
            c["due"] = to_monday(add_months(t, c["months"]))
        if isinstance(c.get("due"), date):
            c["due"] = c["due"].isoformat()
        save(path, cards)
    print(f"card {a.id}: {st} done -> {c['status']}" + (f", due {c['due']}" if c.get("due") else ""))


# ---------------------------------------------------------------- main

def main(argv=None):
    p = argparse.ArgumentParser(prog="cards.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--today", type=date.fromisoformat, default=date.today(),
                   help="treat this date (YYYY-MM-DD) as today; for testing")
    p.add_argument("--root", help="cards folder for one call (overrides config.json)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("where").set_defaults(fn=cmd_where, no_file=True)
    s = sub.add_parser("set-root")
    s.add_argument("path")
    s.set_defaults(fn=cmd_set_root, no_file=True)
    s = sub.add_parser("list")
    s.add_argument("--status", nargs="+", choices=STATUSES)
    s.add_argument("--all", action="store_true", help="include RETIRED cards")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_list)
    s = sub.add_parser("show")
    s.add_argument("id", type=int)
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_show)
    sub.add_parser("add").set_defaults(fn=cmd_add)
    s = sub.add_parser("extend")
    s.add_argument("id", type=int)
    s.set_defaults(fn=cmd_extend)
    for name, fn in (("accept", cmd_accept), ("reject", cmd_reject)):
        s = sub.add_parser(name)
        s.add_argument("ids", type=int, nargs="+")
        s.set_defaults(fn=fn)
    s = sub.add_parser("due")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_due)
    s = sub.add_parser("qa")
    s.add_argument("id", type=int)
    s.add_argument("--question", "-q", required=True)
    s.add_argument("--answer", "-a", required=True)
    s.set_defaults(fn=cmd_qa)
    s = sub.add_parser("note")
    s.add_argument("id", type=int)
    s.add_argument("--summary")
    s.add_argument("--elaboration")
    s.add_argument("--feedback")
    s.set_defaults(fn=cmd_note)
    s = sub.add_parser("done")
    s.add_argument("id", type=int)
    s.add_argument("--missed", action="store_true",
                   help="RECALL only: the user missed a lot; go back to REREAD")
    s.set_defaults(fn=cmd_done)

    a = p.parse_args(argv)
    try:
        if getattr(a, "no_file", False):
            a.fn(a)
        else:
            a.fn(a, resolve_root(a.root) / CARDS_NAME)
    except CardError as ex:
        print(f"error: {ex}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
