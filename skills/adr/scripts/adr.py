#!/usr/bin/env python3
"""Manage and search the central FPGA Architecture Decision Record repository.

Each ADR is one Markdown file named NNNN-slug.md, numbered globally across all
projects. File layout (Format-Version 1):

    # Title

    Format-Version: 1
    Superseded: none
    Date: 2026-12-11
    Project: alpha, beta
    Applies to: ...
    Vendor: ...
    Device: ...
    Tags: a, b

    Body text (context, decision, why).

    ## Considered Options      (optional)
    ## Consequences            (optional)

Standard library only. Requires Python 3.12+.
"""
from __future__ import annotations

import sys

if sys.version_info < (3, 12):
    sys.exit("adr.py requires Python 3.12 or newer")

import argparse
import datetime
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

FORMAT_VERSION = 1
SUPPORTED_FORMAT_VERSIONS = {1}

SKILL_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = SKILL_DIR / "config.json"
DEFAULT_ROOT = SKILL_DIR / "data"

FILE_RE = re.compile(r"^(\d{4,})-[A-Za-z0-9._-]+\.md$")
FIELD_RE = re.compile(r"^([A-Za-z][A-Za-z _-]*?):[ \t]*(.*)$")

# Canonical field names, in the order they are written.
FIELDS = [
    "Format-Version",
    "Superseded",
    "Date",
    "Project",
    "Applies to",
    "Vendor",
    "Device",
    "Tags",
]
REQUIRED_FIELDS = ["Format-Version", "Superseded", "Date", "Project"]
SUPERSEDED_RE = re.compile(r"^(none|\d{4,})$")  # "none" or number of the replacing ADR


def key(name: str) -> str:
    """Normalize a field name: 'Applies to' -> 'applies-to'."""
    return re.sub(r"[\s_-]+", "-", name.strip().lower())


CANONICAL = {key(f): f for f in FIELDS}


# --------------------------------------------------------------------------- #
# Repository location
# --------------------------------------------------------------------------- #
def configured_root() -> Path | None:
    if not CONFIG_FILE.exists():
        return None
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        return Path(data["adr_root"]).expanduser()
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        sys.exit(f"error: invalid {CONFIG_FILE}: {exc}")


def save_root(root: Path) -> None:
    CONFIG_FILE.write_text(json.dumps({"adr_root": str(root)}, indent=2) + "\n", encoding="utf-8")


def first_use_root() -> Path:
    """No location configured yet: ask the user (terminal) or tell the caller to ask."""
    if sys.stdin.isatty() and sys.stdout.isatty():
        print("The ADR repository location is not set yet.")
        try:
            answer = input(f"ADR repository folder [{DEFAULT_ROOT}]: ").strip()
        except EOFError:
            answer = ""
        root = Path(answer).expanduser().resolve() if answer else DEFAULT_ROOT
        save_root(root)
        print(f"ADR repository set to {root}\n")
        return root
    sys.exit(
        "error: the ADR repository location is not set yet.\n"
        "Ask the user where the central ADR repository should be "
        f"(default: {DEFAULT_ROOT}),\n"
        "then run: adr.py set-root PATH"
    )


def resolve_root(arg: str | None) -> Path:
    if arg:
        return Path(arg).expanduser().resolve()
    return configured_root() or first_use_root()


# --------------------------------------------------------------------------- #
# Parsing
# --------------------------------------------------------------------------- #
def split_list(values: list[str] | None) -> list[str]:
    """Flatten repeated and comma-separated values, dropping blanks and duplicates."""
    out: list[str] = []
    for v in values or []:
        for item in v.split(","):
            item = item.strip()
            if item and item.lower() not in (x.lower() for x in out):
                out.append(item)
    return out


@dataclass
class Adr:
    number: int
    path: Path
    title: str
    fields: dict[str, str]  # normalized key -> value
    body: str
    text: str

    def field(self, name: str) -> str:
        return self.fields.get(key(name), "")

    @property
    def is_superseded(self) -> bool:
        return self.field("Superseded").lower() not in ("", "none")

    @property
    def projects(self) -> list[str]:
        return split_list([self.field("Project")])

    @property
    def tags(self) -> list[str]:
        return split_list([self.field("Tags")])

    def as_dict(self, with_body: bool = False) -> dict:
        d = {
            "number": f"{self.number:04d}",
            "title": self.title,
            "path": str(self.path),
            "fields": {CANONICAL.get(k, k): v for k, v in self.fields.items()},
        }
        if with_body:
            d["body"] = self.body
        return d


def parse(path: Path) -> Adr:
    m = FILE_RE.match(path.name)
    assert m
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    i, title = 0, ""
    while i < len(lines):
        line = lines[i]
        i += 1
        if line.startswith("# "):
            title = line[2:].strip()
            break
        if line.strip():
            break  # no title line; treat everything as body
    while i < len(lines) and not lines[i].strip():
        i += 1
    fields: dict[str, str] = {}
    while i < len(lines) and lines[i].strip():
        fm = FIELD_RE.match(lines[i])
        if not fm:
            break
        fields[key(fm.group(1))] = fm.group(2).strip()
        i += 1
    body = "\n".join(lines[i:]).strip()
    return Adr(int(m.group(1)), path, title, fields, body, text)


def load_all(root: Path) -> list[Adr]:
    if not root.is_dir():
        return []
    adrs = [parse(p) for p in root.iterdir() if p.is_file() and FILE_RE.match(p.name)]
    return sorted(adrs, key=lambda a: a.number)


def find(root: Path, number: int) -> Adr:
    for adr in load_all(root):
        if adr.number == number:
            return adr
    sys.exit(f"error: ADR {number:04d} not found in {root}")


# --------------------------------------------------------------------------- #
# Output helpers
# --------------------------------------------------------------------------- #
def print_list(adrs: list[Adr], as_json: bool, with_body: bool) -> None:
    if as_json:
        print(json.dumps([a.as_dict(with_body) for a in adrs], indent=2, ensure_ascii=False))
        return
    if not adrs:
        print("no matching ADRs")
        return
    for a in adrs:
        sup = a.field("Superseded")
        mark = f"  [superseded by {sup}]" if a.is_superseded else ""
        project = ", ".join(a.projects) or "?"
        print(f"{a.number:04d}{mark}  {a.title}  ({project})  {a.path}")


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug[:60].rstrip("-") or "adr"


# --------------------------------------------------------------------------- #
# Commands
# --------------------------------------------------------------------------- #
FILTERS = {  # CLI dest -> field name
    "vendor": "Vendor",
    "device": "Device",
    "applies_to": "Applies to",
    "format_version": "Format-Version",
}


def cmd_search(args: argparse.Namespace) -> None:
    root = resolve_root(args.root)
    flags = 0 if args.case_sensitive else re.IGNORECASE
    try:
        regex = re.compile(args.regex, flags | re.MULTILINE) if args.regex else None
    except re.error as exc:
        sys.exit(f"error: bad --regex: {exc}")

    def contains(hay: str, needle: str) -> bool:
        return needle in hay if args.case_sensitive else needle.lower() in hay.lower()

    out = []
    for a in load_all(root):
        if not all(contains(a.text, t) for t in args.terms):
            continue
        if regex and not regex.search(a.text):
            continue
        if any(
            getattr(args, dest) and not contains(a.field(name), getattr(args, dest))
            for dest, name in FILTERS.items()
        ):
            continue
        if args.project and not all(
            any(p.lower() == want.lower() for p in a.projects) for want in args.project
        ):
            continue
        if args.tag and not all(
            any(t.lower() == want.lower() for t in a.tags) for want in args.tag
        ):
            continue
        if args.active and a.is_superseded:
            continue
        if args.superseded and not a.is_superseded:
            continue
        out.append(a)
    print_list(out, args.json, args.with_body)


def cmd_show(args: argparse.Namespace) -> None:
    adr = find(resolve_root(args.root), args.number)
    if args.json:
        print(json.dumps(adr.as_dict(with_body=True), indent=2, ensure_ascii=False))
    else:
        print(f"== {adr.path}\n")
        print(adr.text)


def next_number(root: Path) -> int:
    adrs = load_all(root)
    return (adrs[-1].number + 1) if adrs else 1


def cmd_next(args: argparse.Namespace) -> None:
    print(f"{next_number(resolve_root(args.root)):04d}")


def cmd_new(args: argparse.Namespace) -> None:
    root = resolve_root(args.root)
    body = sys.stdin.read() if args.body == "-" else args.body
    if not body or not body.strip():
        sys.exit("error: --body is empty")
    values = {
        "Format-Version": str(FORMAT_VERSION),
        "Superseded": "none",
        "Date": args.date or datetime.date.today().isoformat(),
        "Project": ", ".join(split_list(args.project)),
        "Applies to": args.applies_to or "",
        "Vendor": args.vendor or "",
        "Device": args.device or "",
        "Tags": ", ".join(split_list(args.tag)),
    }
    header = "\n".join(f"{f}: {values[f]}" for f in FIELDS if values[f])
    slug = args.slug or slugify(args.title)
    root.mkdir(parents=True, exist_ok=True)  # created lazily, on first ADR
    for _ in range(100):  # O_EXCL guards against two writers taking the same number
        num = next_number(root)
        path = root / f"{num:04d}-{slug}.md"
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        except FileExistsError:
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(f"# {args.title}\n\n{header}\n\n{body.strip()}\n")
        print(f"{num:04d} {path}")
        return
    sys.exit("error: could not allocate an ADR number")


def set_field(adr: Adr, name: str, value: str) -> None:
    """Set one header field in place, keeping the rest of the file untouched."""
    lines = adr.text.splitlines(keepends=True)
    want = key(name)
    for idx, line in enumerate(lines):
        fm = FIELD_RE.match(line.rstrip("\n"))
        if fm and key(fm.group(1)) == want:
            lines[idx] = f"{CANONICAL.get(want, name)}: {value}\n"
            adr.path.write_text("".join(lines), encoding="utf-8")
            return
    sys.exit(f"error: {adr.path} has no '{name}' field")


def cmd_supersede(args: argparse.Namespace) -> None:
    root = resolve_root(args.root)
    old, new = find(root, args.old), find(root, args.new)
    if old.number == new.number:
        sys.exit("error: an ADR cannot supersede itself")
    set_field(old, "Superseded", f"{new.number:04d}")
    print(f"{old.number:04d} marked: Superseded: {new.number:04d}")


def cmd_check(args: argparse.Namespace) -> None:
    root = resolve_root(args.root)
    problems = 0
    numbers: dict[int, Path] = {}
    adrs = load_all(root)
    all_numbers = {x.number for x in adrs}
    for a in adrs:
        issues = []
        if a.number in numbers:
            issues.append(f"duplicate number (also {numbers[a.number].name})")
        numbers[a.number] = a.path
        if not a.title:
            issues.append("missing '# Title' line")
        for f in REQUIRED_FIELDS:
            if not a.field(f):
                issues.append(f"missing field '{f}'")
        ver = a.field("Format-Version")
        if ver and (not ver.isdigit() or int(ver) not in SUPPORTED_FORMAT_VERSIONS):
            issues.append(f"unsupported Format-Version '{ver}'")
        sup = a.field("Superseded")
        if sup and not SUPERSEDED_RE.match(sup):
            issues.append(f"unexpected Superseded '{sup}' (expected 'none' or an ADR number)")
        elif sup.isdigit():
            if int(sup) == a.number:
                issues.append("superseded by itself")
            elif int(sup) not in all_numbers:
                issues.append(f"superseded by missing ADR {sup}")
        unknown = [k for k in a.fields if k not in CANONICAL]
        if unknown:
            issues.append(f"unknown fields: {', '.join(unknown)}")
        if not a.body:
            issues.append("empty body")
        for issue in issues:
            print(f"{a.path.name}: {issue}")
        problems += len(issues)
    print(f"{len(numbers)} ADRs checked, {problems} problem(s)")
    sys.exit(1 if problems else 0)


def cmd_where(args: argparse.Namespace) -> None:
    if args.root:
        root, src = Path(args.root).expanduser().resolve(), "--root"
    elif (root := configured_root()) is not None:
        src = "config"
    else:
        print(f"not set yet (default proposal: {DEFAULT_ROOT})")
        return
    print(f"{root}  (source: {src}, exists: {root.is_dir()})")


def cmd_set_root(args: argparse.Namespace) -> None:
    root = Path(args.path).expanduser().resolve()
    save_root(root)
    print(f"ADR repository set to {root}")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--root", help="ADR repository folder (overrides config.json)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="search ADRs by text, regex and fields")
    s.add_argument("terms", nargs="*", help="words that must all appear (title, fields or body)")
    s.add_argument("--regex", help="regular expression to match in the whole file")
    s.add_argument("--case-sensitive", action="store_true")
    s.add_argument("--project", action="append",
                   help="exact project name; repeat to require several")
    s.add_argument("--vendor")
    s.add_argument("--device")
    s.add_argument("--applies-to")
    s.add_argument("--format-version")
    s.add_argument("--tag", action="append", help="exact tag; repeat to require several")
    s.add_argument("--active", action="store_true", help="hide superseded ADRs")
    s.add_argument("--superseded", action="store_true", help="show only superseded ADRs")
    s.add_argument("--json", action="store_true")
    s.add_argument("--with-body", action="store_true", help="include body in --json output")
    s.set_defaults(func=cmd_search)

    s = sub.add_parser("show", help="print one ADR")
    s.add_argument("number", type=int)
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_show)

    s = sub.add_parser("next", help="print the next free ADR number")
    s.set_defaults(func=cmd_next)

    s = sub.add_parser("new", help="create a new ADR file")
    s.add_argument("--title", required=True)
    s.add_argument("--project", action="append", required=True,
                   help="project name; repeat or use commas for several")
    s.add_argument("--body", required=True, help="body text, or '-' to read stdin")
    s.add_argument("--date", help="YYYY-MM-DD (default: today)")
    s.add_argument("--applies-to")
    s.add_argument("--vendor")
    s.add_argument("--device")
    s.add_argument("--tag", action="append", help="tag; repeat or use commas for several")
    s.add_argument("--slug", help="file name slug (default: from title)")
    s.set_defaults(func=cmd_new)

    s = sub.add_parser("supersede", help="mark OLD as superseded by NEW")
    s.add_argument("old", type=int)
    s.add_argument("new", type=int)
    s.set_defaults(func=cmd_supersede)

    s = sub.add_parser("check", help="validate all ADR files")
    s.set_defaults(func=cmd_check)

    s = sub.add_parser("where", help="print the ADR repository location")
    s.set_defaults(func=cmd_where)

    s = sub.add_parser("set-root", help="store the ADR repository location in config.json")
    s.add_argument("path")
    s.set_defaults(func=cmd_set_root)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
