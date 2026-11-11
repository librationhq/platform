"""The per-unit manifest: its shape, and the field rule over every word the hand types.

A manifest carries only what the record cannot: which unit, which tip, what it
truly depends on (ruling 282), how each conflicted file is resolved, the basis
and its cites, the records and the hand's substance paragraphs. Every count,
date, sha, carry sentence and quotation of a door is generated from git and the
record, never typed here — `check_fields` refuses a hand-typed field that tries.
"""
import json
import posixpath
import re
import tomllib
from pathlib import Path

from . import REGISTER, WALLED, refuse, sha256

HEX40 = re.compile(r"^[0-9a-f]{40}$")
#: The shapes a typed id, a trailer's co-author and a session reach the texts in (door 5146's round-3 B1).
UNIT_ID = re.compile(r"^[A-Z0-9]+(?:-[A-Z0-9]+)*$")
CO_AUTHOR = re.compile(r"^[A-Z][A-Za-z]*(?: [A-Z][A-Za-z]*)* \d+(?:\.\d+)*$")
SESSION = re.compile(r"^https://claude\.ai/code/session_[A-Za-z0-9_]+$")
#: The hand that lands a manifest, `[basis].hand`: `claude` (also when absent, with SESSION and CO_AUTHOR above) or
#: `codex`, whose session is a Codex thread identifier, `codex://threads/<lowercase uuid>` or the bare uuid, matched
#: whole (`fullmatch`), and whose co-author is exactly `Codex`. A Codex trailer's address is never typed: the texts
#: read it from main's history (`texts.codex_address`).
HANDS = ("claude", "codex")
CODEX_SESSION = re.compile(r"(?:codex://threads/)?[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
CODEX_CO_AUTHOR = "Codex"
STRATEGIES = {"register-append", "regenerate-map", "always-anchor", "line-for-line",
              "function-block", "contract", "migration-rekey", "bespoke"}
MODES = {"always-anchor": {"literal", "delta", "unmoved"}, "contract": {"clean", "lines", "rebind"}}
#: The hand's paragraphs: the first two required; `checker_moves` required when the cites name ruling 64 or 89.
SUBSTANCE = ("what_it_is", "what_it_does_not_do", "what_does_not_change", "checker_moves", "merge_note", "revert")
#: A quoted span: double quotes or backticks — verified verbatim in the tip's files or a carried report.
QUOTED = re.compile(r'"[^"\n]+"|“[^”\n]+”|`[^`\n]+`')
DOUBLE_QUOTED = re.compile(r'"[^"\n]+"|“[^”\n]+”')
#: A sha's shape: 7 to 40 hex characters with a digit among them, standing alone (door 5146's round-2 A2). Shas are
#: generated, or quoted in double quotes from the record; a backticked sha is still a typed one.
SHA_SHAPE = re.compile(r"(?<![\w-])(?=[0-9a-fA-F]*\d)[0-9a-fA-F]{7,40}(?![\w-])")
#: A `path:line` cite — admitted, and checked to exist. Nothing else is masked by its shape.
PATH_LINE = re.compile(r"[\w./-]*[\w-]\.(?:py|md|sql|tsx?|json|toml|ya?ml|sh|txt)(?::\d+(?:-\d+)?)\b")
RULING_REF = re.compile(r"\brulings?\s+(\d+(?:(?:,\s*|\s+and\s+)\d+)*)", re.I)
#: A ruling's heading line in a rulings file (rule 36's population).
HEADING = re.compile(r"^(?:\*\*(?:Ruling )?(\d+) — |## (\d+) · |## (\d+)\. |\*\*(\d+)\. )")
#: The words a hand-typed field may not use: rounds, re-cuts, carry facts and main's state are generated.
BANNED = [(re.compile(r"\b(rounds?|carried|main's|main|re-cuts?)\b", re.I), "says {0!r}: rounds, re-cuts, the carry and main's state are generated"),
          (re.compile(r"\bcuts?\s+(?:left|leaves)\b", re.I), "says {0!r}: a cut's descriptor is generated"),
          (re.compile(r"\b(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)\s+(?:door|cut|round)s?\b"
                      r"|\b(?:door|cut|round)s?\s+(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)\b", re.I),
           "says {0!r}: an ordinal door, cut or round is generated"),
          (re.compile(r"\brefused\b[^.;]*\bbecause\b", re.I), "says {0!r}: a refusal is quoted from its door's file, never retold")]
#: A disposition or a not-carried reason may not assert a carry: the engine generates carry facts.
CARRY_WORDS = re.compile(r"\b(carries|carried|carry|lanes?|lands?)\b", re.I)


def engine_keys(v, at="") -> None:
    """6405 A1: a key that begins `_` is the engine's own, set only after the TOML is read (`digest` names them); a
    typed one, in a table, an array of tables or an inline table, refuses."""
    if isinstance(v, dict):
        for k, x in v.items():
            where = f"{at}.{k}" if at else k
            if k.startswith("_"):
                refuse(f"the manifest types {where}: a key that begins with _ is the engine's own, set only after the "
                       "TOML is read, and never typed")
            engine_keys(x, where)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            engine_keys(x, f"{at}[{i}]")


def load(path, text=None) -> dict:
    """The manifest at `path`, or, given `text`, those bytes read as the manifest at `path` (the committed copy
    `checks.bound` compares)."""
    p = Path(path)
    if text is None and not p.is_file():
        refuse(f"no such manifest: {path}")
    try:
        m = tomllib.loads(p.read_text(encoding="utf-8") if text is None else text)
    except tomllib.TOMLDecodeError as e:
        refuse(f"the manifest is not TOML: {e}")
    engine_keys(m)
    m["_path"] = str(p)
    u = m.get("unit", {})
    for k in ("id", "title", "branch", "tip", "base", "rulings"):
        if not isinstance(u.get(k), str) or not u[k]:
            refuse(f"[unit].{k} is missing")
    if not UNIT_ID.match(u["id"]):
        refuse(f"[unit].id is not capitals, digits and hyphens: {u['id']!r} (the register and the evidence directory read it)")
    for k in ("tip", "base"):        # `tip = "self"`: the manifest sits in the unit's own tree; the hand passes --tip
        if not HEX40.match(u[k]) and not (k == "tip" and u[k] == "self"):
            refuse(f"[unit].{k} is not 40 hex: {u[k]}")
    if u["title"][:1].isupper():
        refuse("[unit].title is the lower-case subject")
    if re.search(r"[\x00-\x1f\x7f]", u["title"]):        # 6456 A2: the only typed field before the README's digest line
        refuse("[unit].title holds a control character (a newline, a tab or another): the code lane's README "
               "interpolates it before the manifest-digest line that records reads, so it is one line of printable text")
    if "evidence_dir" in u:          # 6404 A3: the typed route no landing honoured is gone
        refuse("[unit].evidence_dir is never typed: a code landing's evidence directory is generated (<id>-<date>), "
               "and records finds the code lane's directory on main by the final maker's report")
    mg = m.setdefault("merge", {})
    if mg.get("mechanics") not in ("merge", "merge-tree"):
        refuse("[merge].mechanics is neither merge nor merge-tree")
    if (mg["mechanics"] == "merge-tree") != bool(mg.get("predecessor_tip")):
        refuse("[merge].predecessor_tip is required with merge-tree, and only with it")
    if mg.get("predecessor_tip") and not HEX40.match(mg["predecessor_tip"]):
        refuse("[merge].predecessor_tip is not 40 hex")
    for f in mg.setdefault("file", []):
        p = f.get("path")              # 6343 A4: one spelling per file, so the register's law is met where it lives
        if not isinstance(p, str) or not p or p.startswith("/") or p != posixpath.normpath(p) or ".." in p.split("/"):
            refuse(f"{p!r}: a [[merge.file]] path is not a normal path from the tree's root (no ./, .., leading, "
                   "doubled or trailing slash)")
        if p.casefold() == REGISTER.casefold() and p != REGISTER:
            refuse(f"{p} names the register in another spelling: it is named exactly {REGISTER}, by register-append")
        if any(not isinstance(j, str) or j.strip() for j in f.get("joins", [])):     # bytes written into a merged file
            refuse(f"{f.get('path')}: an always-anchor join admits whitespace only, never typed text")
        if f.get("strategy") not in STRATEGIES:
            refuse(f"{f.get('path')}: no strategy of the nine: {f.get('strategy')}")
        if f.get("path") == REGISTER and f["strategy"] != "register-append":      # 6333 B1: one place every route passes
            refuse(f"{REGISTER} is resolved only by register-append, which holds its append-only law; never by {f['strategy']}")
        if f["strategy"] in MODES and f.get("mode") not in MODES[f["strategy"]]:
            refuse(f"{f['path']}: {f['strategy']} needs a mode of {sorted(MODES[f['strategy']])}")
        if f["strategy"] == "bespoke" and not f.get("pinned"):
            refuse(f"{f['path']}: bespoke needs its pinned file")
    b = m.get("basis", {})
    if b.get("kind") not in ("founder", "unattended"):
        refuse("[basis].kind is neither founder nor unattended")
    if "quote" in b:            # ruling 241 (exchange/RULINGS_2026-10-11.md:29): a ruling is cited, never its text typed
        refuse("[basis].quote is retired: a founder basis names its ruling by number and file:line, and says what it "
               "decides in the engine's own words as [basis].statement, never the ruling's text (ruling 241)")
    h = b.get("hand", "claude")
    if not isinstance(h, str) or h not in HANDS:
        refuse(f"[basis].hand is neither claude nor codex: {h!r}")
    need = ("date", "ruling", "cite", "statement") if b["kind"] == "founder" else ()
    for k in need + ("session", "co_author"):
        if not b.get(k):
            refuse(f"[basis].{k} is missing")
    if h == "codex":
        if b["co_author"] != CODEX_CO_AUTHOR:
            refuse(f"[basis].co_author of a Codex manifest is not Codex: {b['co_author']!r}")
        if not isinstance(b["session"], str) or not CODEX_SESSION.fullmatch(b["session"]):
            refuse("[basis].session of a Codex manifest is not a Codex thread identifier (codex://threads/<lowercase "
                   f"uuid>, or the bare uuid): {b['session']!r}")
    else:
        if not CO_AUTHOR.match(b["co_author"]):
            refuse(f"[basis].co_author is not a name and a version, as the trailer admits: {b['co_author']!r}")
        if not SESSION.match(b["session"]):
            refuse(f"[basis].session is not a session URL: {b['session']!r}")
    if "signers" in b:          # ruling 279's letter: the signing door is ruling 13's checker, and the code lane two reports
        refuse("[basis].signers is retired: the signing door is the basis's checker, and the code lane holds two "
               "reports, the final maker's and the signing door's (ruling 279)")
    for x in b.setdefault("cites", []):
        if not (isinstance(x.get("file"), str) and isinstance(x.get("line"), int) and x.get("opening") and x.get("what")):
            refuse(f"a [[basis.cites]] row needs file, line, opening and what: {x}")
    r = m.setdefault("records", {})
    if not isinstance(r.get("final_maker"), dict) or not r.get("globs"):
        refuse("[records] needs final_maker and globs")
    r.setdefault("lane", []), r.setdefault("not_carried", [])
    if r["final_maker"].get("sha256") == "at-dry" and u["tip"] != "self":     # saved after the manifest's own commit
        refuse('the final maker\'s sha256 "at-dry" is admitted only for a manifest whose [unit].tip is "self"')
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
    for p in [x["path"] for x in r["lane"] + r["not_carried"]] + [r["final_maker"]["path"]]:
        if WALLED.search(p):
            refuse(f"a walled path in the manifest: {p}")
    return m


def hand(m) -> str:
    """The hand that lands the manifest: `[basis].hand`, `claude` when absent (`load` admits only HANDS)."""
    return m["basis"].get("hand", "claude")


def digest(m) -> str:
    """The hand's manifest as typed: the keys the engine sets after the TOML is read — `_path` (`load`), `[unit]._tip`
    (the driver, from `--tip`), and each `[[basis.cites]]` row's `_main` and `_ruling` (`checks.cites`) — dropped at
    every depth, so a stamp written after the checks ran equals one read before them (`load` refuses a typed `_` key,
    so none dropped is the hand's); and `[records].signing_door` dropped, since it is named only after the dry run.
    The code lane's README carries it, and `records` compares it."""
    typed = lambda v: ({k: typed(x) for k, x in v.items() if not k.startswith("_")} if isinstance(v, dict)
                       else [typed(x) for x in v] if isinstance(v, list) else v)
    keep = json.loads(json.dumps(typed(m), sort_keys=True, default=str))
    keep.get("records", {}).pop("signing_door", None)
    return sha256(json.dumps(keep, sort_keys=True))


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


#: The ruling numbers rule 36 reads in a field, masked from the field rule only after it has read them.
RULING_NUMBERS = re.compile(r"\d+")


def fields(m) -> list:
    """(name, text, a carry-claim field?, what rule 36 has read there) for every word the hand types into the manifest:
    the unit's title, rulings and ruling tag; the basis's gloss, statement, delegation it lands under and co-author; the
    cites' words; the substance; the not-carried reasons; the dispositions. The unit's id, the session and the
    co-author have shapes (`load`); a decision's door and round are read from the named file's own name
    (`texts.advisories`); the basis's date, ruling and cite, and a decision's cite, are checked against the cited line
    itself (`checks.cites`), and the basis's statement is read here like every typed word; the paths and pins against
    the files."""
    u, b = m["unit"], m["basis"]
    out = [("[unit].title", u["title"], False, None), ("[unit].rulings", u["rulings"], False, RULING_NUMBERS),
           ("[unit].ruling_tag", u.get("ruling_tag", ""), False, RULING_REF),
           ("[basis].gloss", b.get("gloss", ""), False, None), ("[basis].statement", b.get("statement", ""), False, None),
           ("[basis].under", b.get("under", ""), False, RULING_REF),
           ("[basis].co_author", b.get("co_author", ""), False, None)]
    out += [(f"[[basis.cites]] {x['file']}:{x['line']} what", x["what"], False, None) for x in b["cites"]]
    out += [(f"[substance].{k}", m["substance"][k], False, None) for k in SUBSTANCE]
    out += [(f"[records].not_carried {x['path']} why", x.get("why", ""), True, None) for x in m["records"]["not_carried"]]
    out += [(f"[[decisions]] door {d.get('door')} {d.get('id')} disposition", d.get("disposition", ""), True, None)
            for d in m["decisions"]]
    return out


def check_fields(m, corpus: list, rulings: dict, exists) -> None:
    """The field rule, over every hand-typed field: each quotation verbatim in the tip's files or a carried report,
    each ruling it names on main, each `path:line` real — and outside those, no digit-run of two or more, no sha's
    shape outside a double-quoted span, no round, re-cut, carry fact or claim about main, no ordinal door, no retold
    refusal. A disposition or a not-carried reason may not assert a carry. In the unit's rulings and ruling tag and
    the basis's delegation, the ruling numbers are masked once rule 36 has read them, and every other word is read.
    Its ceiling: a single digit, a spelled number and a hex run under seven pass; the door's judgment is the rest."""
    for name, text, carry_field, read in fields(m):
        if read is RULING_NUMBERS:
            for n in map(int, RULING_NUMBERS.findall(text)):
                if n not in rulings:
                    refuse(f"{name} names ruling {n}, which no rulings file on main heads (rule 36)")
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
        sha = SHA_SHAPE.search(DOUBLE_QUOTED.sub(" ", text))
        if sha:
            refuse(f"{name} carries {sha.group(0)!r}, a sha's shape: a sha is generated, or quoted in double quotes from the record")
        masked = QUOTED.sub(" ", text)
        if read is not None:                # rule 36 has read these numbers; the words around them are read below
            masked = read.sub(" ", masked)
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
