#!/usr/bin/env python3
"""dictionary: vendor- and company-specific terminology dictionary.

Storage: a human-readable Markdown file (data/dictionary.md), one "## " section
per entry. Standard library only, Python 3.9+.

Commands:
  lookup TERM...      find entries (alias exact > prefix > substring)
  add                 add an entry
  update KEYWORD      change an entry
  remove KEYWORD      delete an entry
  list                print all entries
  ignore TERM...      add general terms to the stoplist (hook stops flagging them)
  hook                hook mode for AI agent hooks (reads hook JSON on stdin;
                      the JSON format follows Claude Code hooks)
"""
from __future__ import annotations

import sys

if sys.version_info < (3, 9):
    sys.exit("dictionary: Python 3.9+ is required")

import fcntl
import json
import os
import re
import time
from contextlib import contextmanager
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DICT_FILE = SKILL_DIR / "data" / "dictionary.md"
STOP_FILE = SKILL_DIR / "data" / "stoplist.txt"
STATE_DIR = Path.home() / ".cache" / "dictionary"

FIELDS = ("keywords", "scope", "description", "source", "updated")
MAX_SENTENCES = 3
MAX_DESC_CHARS = 400
SUBSTRING_MIN = 3            # shortest query that may match as a substring
HOOK_MAX_SCAN = 300_000      # characters of text scanned per hook event
HOOK_MAX_HITS = 15
HOOK_MAX_UNKNOWN = 8
STATE_MAX_AGE = 7 * 86400    # session state files older than this are deleted

HEADER = (
    "# dictionary\n\n"
    "Vendor- and company-specific terminology. Managed by `dictionary.py`; hand edits\n"
    "are fine if each entry keeps the `## heading` + `- field: value` format.\n\n"
)
FIELD_RE = re.compile(r"^-\s*([A-Za-z]+)\s*:\s*(.*)$")
TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:[-_.][A-Za-z0-9]+)*\+*")
ACRONYM_RE = re.compile(r"^(?=(?:[A-Z0-9]*[A-Z]){2})[A-Z][A-Z0-9]{1,7}\+?$")


class DictError(Exception):
    pass


def norm(s: str) -> str:
    """Normalize a keyword: case-insensitive, '+' == 'plus', punctuation/spaces ignored.
    'US+', 'US plus', 'us-plus' -> 'usplus'."""
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("+", "plus"))


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


# ---------------------------------------------------------------- storage

def load(strict: bool = False) -> list[dict]:
    try:
        text = DICT_FILE.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    raw, cur, last, bad = [], None, None, []
    for ln in text.splitlines():
        if ln.startswith("## "):
            cur = {"_head": ln[3:].strip()}
            raw.append(cur)
            last = None
            continue
        if cur is None:
            continue
        m = FIELD_RE.match(ln)
        if m and m.group(1).lower() in FIELDS:
            last = m.group(1).lower()
            cur[last] = m.group(2).strip()
        elif ln.strip() and last:          # continuation line of a hand-edited field
            cur[last] += " " + ln.strip()
    entries = []
    for r in raw:
        kws = [k.strip() for k in r.get("keywords", "").split(",") if k.strip()]
        if not kws or not r.get("scope") or not r.get("description"):
            bad.append(r["_head"])
            continue
        entries.append({
            "keywords": kws, "scope": clean(r["scope"]),
            "description": clean(r["description"]),
            "source": clean(r.get("source", "")), "updated": clean(r.get("updated", "")),
        })
    if strict and bad:
        raise DictError(
            f"{DICT_FILE}: malformed entries (need keywords, scope, description): "
            + "; ".join(bad) + ". Fix them before writing.")
    return entries


def render(entries: list[dict]) -> str:
    out = [HEADER]
    for e in sorted(entries, key=lambda e: (e["keywords"][0].lower(), e["scope"].lower())):
        out.append(f"## {e['keywords'][0]} ({e['scope']})\n")
        out.append(f"- keywords: {', '.join(e['keywords'])}\n")
        out.append(f"- scope: {e['scope']}\n")
        out.append(f"- description: {e['description']}\n")
        if e.get("source"):
            out.append(f"- source: {e['source']}\n")
        if e.get("updated"):
            out.append(f"- updated: {e['updated']}\n")
        out.append("\n")
    return "".join(out)


@contextmanager
def locked():
    DICT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DICT_FILE.parent / (DICT_FILE.name + ".lock"), "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        yield


def save(entries: list[dict]) -> None:
    import tempfile
    fd, tmp = tempfile.mkstemp(dir=DICT_FILE.parent, prefix=".dictionary-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(render(entries))
        os.chmod(tmp, 0o644)
        os.replace(tmp, DICT_FILE)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


# ---------------------------------------------------------------- validation

def parse_keywords(s: str) -> list[str]:
    kws, seen = [], set()
    for k in (clean(x) for x in s.split(",")):
        if not k:
            continue
        if not norm(k):
            raise DictError(f"keyword {k!r} has no letters or digits")
        if norm(k) not in seen:
            seen.add(norm(k))
            kws.append(k)
    if not kws:
        raise DictError("at least one keyword is required")
    return kws


def check_scope(s: str) -> str:
    s = clean(s)
    if not s or "," in s or "(" in s or ")" in s:
        raise DictError("scope must be a plain vendor/company name, e.g. AMD")
    return s


def check_desc(d: str) -> str:
    d = clean(d)
    if not d:
        raise DictError("description is required")
    if len(d) > MAX_DESC_CHARS:
        raise DictError(f"description is {len(d)} chars; max {MAX_DESC_CHARS}")
    n = len(re.findall(r"[.!?](?=\s|$)", d)) + (0 if re.search(r"[.!?]$", d) else 1)
    if n > MAX_SENTENCES:
        raise DictError(f"description has {n} sentences; max {MAX_SENTENCES} "
                         "(avoid abbreviations like 'e.g.' that end in a period)")
    return d


def conflicts(entries, kws, scope, skip=None):
    want = {norm(k) for k in kws}
    for e in entries:
        if e is skip or e["scope"].lower() != scope.lower():
            continue
        hit = want & {norm(k) for k in e["keywords"]}
        if hit:
            return e
    return None


def find_entry(entries, keyword, scope):
    q = norm(keyword)
    cands = [e for e in entries if q in {norm(k) for k in e["keywords"]}
             and (scope is None or e["scope"].lower() == scope.lower())]
    if not cands:
        raise DictError(f"no entry with keyword {keyword!r}"
                         + (f" in scope {scope!r}" if scope else ""))
    if len(cands) > 1:
        raise DictError(f"{keyword!r} exists in several scopes ("
                         + ", ".join(e["scope"] for e in cands) + "); pass --scope")
    return cands[0]


# ---------------------------------------------------------------- search

def fmt(e: dict) -> str:
    aka = e["keywords"][1:]
    return (f"{e['keywords'][0]} [{e['scope']}]"
            + (f" (aka {', '.join(aka)})" if aka else "") + f": {e['description']}")


def search(entries, query, scope=None, deep=False, limit=10):
    q = norm(query)
    if not q:
        return []
    ranked = []
    for e in entries:
        if scope and e["scope"].lower() != scope.lower():
            continue
        best = None
        for k in e["keywords"]:
            nk = norm(k)
            r = (0 if nk == q else 1 if nk.startswith(q)
                 else 2 if len(q) >= SUBSTRING_MIN and q in nk else None)
            if r is not None and (best is None or r < best):
                best = r
        if best is None and deep and len(q) >= SUBSTRING_MIN and q in norm(e["description"]):
            best = 3
        if best is not None:
            ranked.append((best, e["keywords"][0].lower(), e))
    ranked.sort(key=lambda t: (t[0], t[1]))
    names = ("exact", "prefix", "substring", "description")
    return [(names[r], e) for r, _, e in ranked[:limit]]


# ---------------------------------------------------------------- hook

def load_stoplist() -> set[str]:
    try:
        lines = STOP_FILE.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return set()
    return {norm(l) for l in (x.split("#", 1)[0].strip() for x in lines) if l}


def collect_strings(obj, out, budget):
    """Gather string values from a tool response (skips path/url fields)."""
    if budget[0] <= 0:
        return
    if isinstance(obj, str):
        out.append(obj[: budget[0]])
        budget[0] -= len(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k not in ("filePath", "file_path", "path", "url", "type"):
                collect_strings(v, out, budget)
    elif isinstance(obj, list):
        for v in obj:
            collect_strings(v, out, budget)


def scan(text: str, entries: list[dict], stop: set[str]):
    """Return (matched entries, unknown acronym candidates) found in text."""
    index: dict[str, list[dict]] = {}
    maxn = 1
    for e in entries:
        for k in e["keywords"]:
            index.setdefault(norm(k), []).append(e)
            maxn = max(maxn, len(TOKEN_RE.findall(k)))
    toks = TOKEN_RE.findall(text)
    hits, unknown = {}, {}
    for i, t in enumerate(toks):
        matched = False
        for n in range(1, maxn + 1):
            if i + n > len(toks):
                break
            raw = " ".join(toks[i:i + n])
            key = norm(raw)
            # guard against plain English words ("us", "ps"): need a capital,
            # digit or '+' in the text, unless the keyword is long (>=5 chars)
            plausible = len(key) >= 5 or re.search(r"[A-Z0-9+]", raw)
            if not plausible:
                continue
            found = index.get(key)
            if not found and n == 1 and len(t) >= 3 and t.endswith("s") and t[:-1].isupper():
                found = index.get(norm(t[:-1]))      # plural: SLRs, DCPs
            if found:
                matched = True
                for e in found:
                    hits[(norm(e["keywords"][0]), e["scope"].lower())] = e
        if not matched:
            cand = t[:-1] if t.endswith("s") else t          # GTYs -> GTY
            if ACRONYM_RE.match(cand) and norm(cand) not in stop:
                unknown.setdefault(cand, None)
    return list(hits.values()), list(unknown)


def state_path(session_id: str) -> Path:
    return STATE_DIR / (re.sub(r"[^A-Za-z0-9_-]", "_", session_id or "nosession") + ".json")


def cleanup_state():
    now = time.time()
    for p in STATE_DIR.glob("*.json"):
        try:
            if now - p.stat().st_mtime > STATE_MAX_AGE:
                p.unlink()
        except OSError:
            pass


def run_hook(data: dict) -> str | None:
    if data.get("agent_id"):                      # main session only
        return None
    event = data.get("hook_event_name", "")
    if event == "UserPromptSubmit":
        text = data.get("prompt", "")
    elif event == "PostToolUse":
        ti = data.get("tool_input") or {}
        if isinstance(ti, dict) and ti.get("file_path"):
            try:
                if Path(ti["file_path"]).resolve() == DICT_FILE.resolve():
                    return None                   # reading the dictionary itself
            except OSError:
                pass
        parts = []
        collect_strings(data.get("tool_response"), parts, [HOOK_MAX_SCAN])
        text = "\n".join(parts)
    else:
        return None
    text = text[:HOOK_MAX_SCAN]
    if not text.strip():
        return None

    entries = load()
    hits, unknown = scan(text, entries, load_stoplist())

    STATE_DIR.mkdir(parents=True, exist_ok=True)
    if event == "UserPromptSubmit":
        cleanup_state()
    sp = state_path(data.get("session_id", ""))
    try:
        state = json.loads(sp.read_text())
    except (OSError, ValueError):
        state = {"hits": [], "unknown": []}
    seen_h, seen_u = set(state["hits"]), set(state["unknown"])

    new_hits = [e for e in hits if f"{norm(e['keywords'][0])}|{e['scope'].lower()}" not in seen_h]
    new_hits = new_hits[:HOOK_MAX_HITS]
    new_unk = [u for u in unknown if u not in seen_u][:HOOK_MAX_UNKNOWN]
    if not new_hits and not new_unk:
        return None
    state["hits"] += [f"{norm(e['keywords'][0])}|{e['scope'].lower()}" for e in new_hits]
    state["unknown"] += new_unk
    sp.write_text(json.dumps(state))

    msg = []
    if new_hits:
        msg.append("dictionary - known terms in this text:")
        msg += [f"- {fmt(e)}" for e in new_hits]
    if new_unk:
        msg.append(
            "dictionary - acronyms not in the dictionary: " + ", ".join(new_unk) + ". "
            "If one is vendor/company-specific (not a general industry term) and its meaning "
            "is clearly stated in this context, add it (dictionary skill). If it is a general "
            f"term, run: python3 {Path(__file__)} ignore TERM. Otherwise ignore this note.")
    return json.dumps({"hookSpecificOutput": {
        "hookEventName": event, "additionalContext": "\n".join(msg)}})


# ---------------------------------------------------------------- commands

def today() -> str:
    from datetime import date
    return date.today().isoformat()


def cmd_lookup(a):
    entries = load()
    out = []
    for term in a.terms:
        res = search(entries, term, a.scope, a.deep, a.limit)
        if a.json:
            out.append({"query": term, "results": [dict(e, match=m) for m, e in res]})
        elif not res:
            print(f"[{term}] not found")
        else:
            for m, e in res:
                print(f"[{term}] {fmt(e)}" + ("" if m == "exact" else f"  ({m} match)"))
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))


def cmd_add(a):
    kws, scope, desc = parse_keywords(a.keywords), check_scope(a.scope), check_desc(a.description)
    with locked():
        entries = load(strict=True)
        other = conflicts(entries, kws, scope)
        if other:
            raise DictError(f"keyword already exists in scope {scope}: {fmt(other)} "
                             "-> use 'update' instead")
        e = {"keywords": kws, "scope": scope, "description": desc,
             "source": clean(a.source or ""), "updated": today()}
        entries.append(e)
        save(entries)
    print(f"added: {fmt(e)}")


def cmd_update(a):
    with locked():
        entries = load(strict=True)
        e = find_entry(entries, a.keyword, a.scope)
        new = dict(e)
        if a.keywords:
            new["keywords"] = parse_keywords(a.keywords)
        if a.add_keywords:
            new["keywords"] = parse_keywords(", ".join(new["keywords"]) + "," + a.add_keywords)
        if a.remove_keywords:
            drop = {norm(k) for k in a.remove_keywords.split(",")}
            new["keywords"] = [k for k in new["keywords"] if norm(k) not in drop]
            if not new["keywords"]:
                raise DictError("cannot remove all keywords")
        if a.new_scope:
            new["scope"] = check_scope(a.new_scope)
        if a.description:
            new["description"] = check_desc(a.description)
        if a.source:
            new["source"] = clean(a.source)
        other = conflicts(entries, new["keywords"], new["scope"], skip=e)
        if other:
            raise DictError(f"conflicts with existing entry: {fmt(other)}")
        new["updated"] = today()
        entries[entries.index(e)] = new
        save(entries)
    print(f"updated: {fmt(new)}")


def cmd_remove(a):
    with locked():
        entries = load(strict=True)
        e = find_entry(entries, a.keyword, a.scope)
        entries.remove(e)
        save(entries)
    print(f"removed: {fmt(e)}")


def cmd_list(a):
    entries = load()
    for e in sorted(entries, key=lambda e: (e["keywords"][0].lower(), e["scope"].lower())):
        if not a.scope or e["scope"].lower() == a.scope.lower():
            print(fmt(e))
    print(f"({len(entries)} entries in {DICT_FILE})", file=sys.stderr)


def cmd_ignore(a):
    STOP_FILE.parent.mkdir(parents=True, exist_ok=True)
    stop = load_stoplist()
    new = [t for t in (clean(x) for x in a.terms) if t and norm(t) not in stop]
    if new:
        with locked(), open(STOP_FILE, "a", encoding="utf-8") as f:
            f.write("".join(t + "\n" for t in new))
    print("ignored: " + (", ".join(new) if new else "(already in stoplist)"))


def hook_main() -> int:
    try:                                      # a hook must never break the session
        out = run_hook(json.load(sys.stdin))
        if out:
            print(out)
    except Exception as ex:                   # noqa: BLE001
        print(f"dictionary hook error: {ex}", file=sys.stderr)
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["hook"]:                  # fast path: no argparse import
        return hook_main()
    import argparse
    p = argparse.ArgumentParser(prog="dictionary.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("lookup", help="find terms (several at once is fine)")
    s.add_argument("terms", nargs="+")
    s.add_argument("--scope")
    s.add_argument("--deep", action="store_true", help="also search descriptions")
    s.add_argument("--limit", type=int, default=10)
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_lookup)

    s = sub.add_parser("add", help="add an entry")
    s.add_argument("--keywords", "-k", required=True, help='comma-separated, first is primary: "UltraScale+, US+, USP"')
    s.add_argument("--scope", "-s", required=True, help="vendor or company name, e.g. AMD")
    s.add_argument("--description", "-d", required=True, help="1-3 sentences, English")
    s.add_argument("--source", help="where it came from: user, doc, web, code, chat")
    s.set_defaults(fn=cmd_add)

    s = sub.add_parser("update", help="change an entry found by one of its keywords")
    s.add_argument("keyword")
    s.add_argument("--scope", "-s", help="needed when the keyword exists in several scopes")
    s.add_argument("--keywords", help="replace all keywords")
    s.add_argument("--add-keywords")
    s.add_argument("--remove-keywords")
    s.add_argument("--new-scope")
    s.add_argument("--description", "-d")
    s.add_argument("--source")
    s.set_defaults(fn=cmd_update)

    s = sub.add_parser("remove", help="delete an entry")
    s.add_argument("keyword")
    s.add_argument("--scope", "-s")
    s.set_defaults(fn=cmd_remove)

    s = sub.add_parser("list", help="print entries")
    s.add_argument("--scope")
    s.set_defaults(fn=cmd_list)

    s = sub.add_parser("ignore", help="add general terms to the stoplist")
    s.add_argument("terms", nargs="+")
    s.set_defaults(fn=cmd_ignore)

    sub.add_parser("hook", help="hook mode for AI agent hooks (JSON on stdin)").set_defaults(fn=None)

    a = p.parse_args(argv)
    try:
        a.fn(a)
    except DictError as ex:
        print(f"error: {ex}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
