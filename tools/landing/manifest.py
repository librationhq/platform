"""The per-unit manifest: its shape, and the field rule over every word the hand types.

A manifest carries only what the record cannot: which unit, which tip, what it
truly depends on (ruling 282), how each conflicted file is resolved, the basis
and its cites, the records and the hand's substance paragraphs. Every count,
date, sha, carry sentence and quotation of a door is generated from git and the
record, never typed here — `check_fields` refuses a hand-typed field that tries.
"""
import re
import tomllib
from pathlib import Path

from . import WALLED, refuse

HEX40 = re.compile(r"^[0-9a-f]{40}$")
STRATEGIES = {"register-append", "regenerate-map", "always-anchor", "line-for-line",
              "function-block", "contract", "migration-rekey", "bespoke"}
MODES = {"always-anchor": {"literal", "delta", "unmoved"}, "contract": {"clean", "lines", "rebind"}}
#: The hand's paragraphs: the first two required; `checker_moves` required when the cites name ruling 64 or 89.
SUBSTANCE = ("what_it_is", "what_it_does_not_do", "what_does_not_change", "checker_moves", "merge_note", "revert")
#: A quoted span: double quotes or backticks — verified verbatim in the tip's files or a carried report.
QUOTED = re.compile(r'"[^"\n]+"|“[^”\n]+”|`[^`\n]+`')
#: A `path:line` cite — admitted, and checked to exist. Nothing else is masked by its shape.
PATH_LINE = re.compile(r"[\w./-]*[\w-]\.(?:py|md|sql|tsx?|json|toml|ya?ml|sh|txt)(?::\d+(?:-\d+)?)\b")
RULING_REF = re.compile(r"\brulings?\s+(\d+(?:(?:,\s*|\s+and\s+)\d+)*)", re.I)
#: A ruling's heading line in a rulings file (rule 36's population).
HEADING = re.compile(r"^(?:\*\*(?:Ruling )?(\d+) — |## (\d+) · |## (\d+)\. )")
#: The words a hand-typed field may not use: rounds, re-cuts, carry facts and main's state are generated.
BANNED = [(re.compile(r"\b(rounds?|carried|main's|main|re-cuts?)\b", re.I), "says {0!r}: rounds, re-cuts, the carry and main's state are generated"),
          (re.compile(r"\bcuts?\s+(?:left|leaves)\b", re.I), "says {0!r}: a cut's descriptor is generated"),
          (re.compile(r"\b(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)\s+(?:door|cut|round)s?\b"
                      r"|\b(?:door|cut|round)s?\s+(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)\b", re.I),
           "says {0!r}: an ordinal door, cut or round is generated"),
          (re.compile(r"\brefused\b[^.;]*\bbecause\b", re.I), "says {0!r}: a refusal is quoted from its door's file, never retold")]
#: A disposition or a not-carried reason may not assert a carry: the engine generates carry facts.
CARRY_WORDS = re.compile(r"\b(carries|carried|carry|lanes?|lands?)\b", re.I)


def load(path) -> dict:
    p = Path(path)
    if not p.is_file():
        refuse(f"no such manifest: {path}")
    try:
        m = tomllib.loads(p.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        refuse(f"the manifest is not TOML: {e}")
    m["_path"] = str(p)
    u = m.get("unit", {})
    for k in ("id", "title", "branch", "tip", "base", "rulings"):
        if not isinstance(u.get(k), str) or not u[k]:
            refuse(f"[unit].{k} is missing")
    for k in ("tip", "base"):
        if not HEX40.match(u[k]):
            refuse(f"[unit].{k} is not 40 hex: {u[k]}")
    if u["title"][:1].isupper():
        refuse("[unit].title is the lower-case subject")
    mg = m.setdefault("merge", {})
    if mg.get("mechanics") not in ("merge", "merge-tree"):
        refuse("[merge].mechanics is neither merge nor merge-tree")
    if (mg["mechanics"] == "merge-tree") != bool(mg.get("predecessor_tip")):
        refuse("[merge].predecessor_tip is required with merge-tree, and only with it")
    if mg.get("predecessor_tip") and not HEX40.match(mg["predecessor_tip"]):
        refuse("[merge].predecessor_tip is not 40 hex")
    for f in mg.setdefault("file", []):
        if f.get("strategy") not in STRATEGIES:
            refuse(f"{f.get('path')}: no strategy of the nine: {f.get('strategy')}")
        if f["strategy"] in MODES and f.get("mode") not in MODES[f["strategy"]]:
            refuse(f"{f['path']}: {f['strategy']} needs a mode of {sorted(MODES[f['strategy']])}")
        if f["strategy"] == "bespoke" and not f.get("pinned"):
            refuse(f"{f['path']}: bespoke needs its pinned file")
    b = m.get("basis", {})
    if b.get("kind") not in ("founder", "unattended"):
        refuse("[basis].kind is neither founder nor unattended")
    need = ("date", "ruling", "cite", "quote") if b["kind"] == "founder" else ()
    for k in need + ("session", "co_author", "signers"):
        if not b.get(k):
            refuse(f"[basis].{k} is missing")
    for x in b.setdefault("cites", []):
        if not (isinstance(x.get("file"), str) and isinstance(x.get("line"), int) and x.get("opening") and x.get("what")):
            refuse(f"a [[basis.cites]] row needs file, line, opening and what: {x}")
    r = m.setdefault("records", {})
    if not isinstance(r.get("final_maker"), dict) or not r.get("globs"):
        refuse("[records] needs final_maker and globs")
    r.setdefault("lane", []), r.setdefault("not_carried", [])
    for x in r["lane"] + r["not_carried"] + [r["final_maker"]]:
        if not isinstance(x, dict) or not isinstance(x.get("path"), str):
            refuse(f"a [records] row has no path: {x}")
    s = m.setdefault("substance", {})
    for k in SUBSTANCE:
        s.setdefault(k, "")
        if not isinstance(s[k], str):
            refuse(f"[substance].{k} is not text")
    for k in ("what_it_is", "what_it_does_not_do"):
        if not s[k].strip():
            refuse(f"[substance].{k} is missing")
    m.setdefault("deps", {}), m.setdefault("decisions", [])
    for p in [x["path"] for x in r["lane"]] + [r["final_maker"]["path"]] + list(b["signers"]):
        if WALLED.search(p):
            refuse(f"a walled path in the manifest: {p}")
    return m


def norm(text: str) -> str:
    """Whitespace collapsed and leading comment markers dropped, line by line, so a
    quotation wrapped across a docstring or a `--` header still matches."""
    out = [re.sub(r"^\s*(?:#+|--+|//+|/\*+|\*+(?!\*))?\s?", "", ln) for ln in text.split("\n")]
    return " ".join(" ".join(out).split())


def rulings_at(repo, rev, git_ls, show) -> dict:
    """{ruling number: (file, line)} for every ruling a rulings file on `rev` heads (rule 36's population)."""
    found = {}
    for p in git_ls:
        if re.search(r"(^|/)RULINGS_[^/]*\.md$", p):
            for i, ln in enumerate((show(repo, rev, p) or "").split("\n"), 1):
                h = HEADING.match(ln)
                if h:
                    found.setdefault(int(next(g for g in h.groups() if g)), (p, i))
    return found


def heading_number(line: str):
    h = HEADING.match(line)
    return int(next(g for g in h.groups() if g)) if h else None


def fields(m) -> list:
    """(name, text, a carry-claim field?) for every word the hand types into the manifest."""
    out = [("[unit].title", m["unit"]["title"], False), ("[basis].gloss", m["basis"].get("gloss", ""), False)]
    out += [(f"[[basis.cites]] {x['file']}:{x['line']} what", x["what"], False) for x in m["basis"]["cites"]]
    out += [(f"[substance].{k}", m["substance"][k], False) for k in SUBSTANCE]
    out += [(f"[records].not_carried {x['path']} why", x.get("why", ""), True) for x in m["records"]["not_carried"]]
    out += [(f"[[decisions]] door {d.get('door')} {d.get('id')} disposition", d.get("disposition", ""), True)
            for d in m["decisions"]]
    return out


def check_fields(m, corpus: list, rulings: dict, exists) -> None:
    """The field rule, over every hand-typed field: each quotation verbatim in the tip's files or a carried report,
    each ruling it names on main, each `path:line` real — and outside those, no digit-run of two or more, no round,
    re-cut, carry fact or claim about main, no ordinal door, no retold refusal. A disposition or a not-carried reason
    may not assert a carry. Its ceiling: a single digit and a spelled number pass; the door's judgment is the rest."""
    for name, text, carry_field in fields(m):
        for span in QUOTED.findall(text):
            inner = span[1:-1]
            if not re.search(r"[^\W\d_]", inner):       # a bare number is verbatim somewhere in any corpus
                refuse(f"{name} quotes {span!r}, a bare number: a number is quoted with the words around it, or generated")
            want = [norm(inner), norm(inner.replace("**", ""))]
            if not any(w and w in c for w in want for c in corpus):
                refuse(f"{name} quotes {span[:80]!r}, which is not verbatim in the tip's files or a carried report")
        for ref in RULING_REF.finditer(text):
            for n in map(int, re.findall(r"\d+", ref.group(1))):
                if n not in rulings:
                    refuse(f"{name} names ruling {n}, which no rulings file on main heads (rule 36)")
        masked = QUOTED.sub(" ", text)
        for p in PATH_LINE.findall(masked):
            path, _, line = p.partition(":")
            if not exists(path, int(line.split("-")[0])):
                refuse(f"{name} cites {p}, which neither main nor the tip holds")
        masked = PATH_LINE.sub(" ", masked)
        d = re.search(r"\d{2,}", masked)
        if d:
            refuse(f"{name} states a number of two or more digits outside a quotation or a path:line cite: "
                   f"{masked[max(0, d.start() - 25):d.end() + 10]!r}; counts, dates, rulings and shas are generated or quoted")
        for rx, why in BANNED + ([(CARRY_WORDS, "says {0!r}: a disposition or a reason may not assert a carry; the engine generates carry facts")]
                                 if carry_field else []):
            w = rx.search(masked)
            if w:
                refuse(f"{name} " + why.format(w.group(0)))
