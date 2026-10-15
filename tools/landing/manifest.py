"""The per-unit manifest: its shape, and the one check on the hand's own words.

A manifest carries only what the record cannot: which unit, which tip, what it
truly depends on (ruling 282), how each conflicted file is resolved, the basis
and its cites, the records and the hand's three substance paragraphs. Every
count, date, sha, carry sentence and quotation of a door is generated from git
and the record, never typed here — `check_substance` refuses a substance
paragraph that tries.
"""
import re
import tomllib
from pathlib import Path

from . import WALLED, refuse

HEX40 = re.compile(r"^[0-9a-f]{40}$")
STRATEGIES = {"register-append", "regenerate-map", "always-anchor", "line-for-line",
              "function-block", "contract", "migration-rekey", "bespoke"}
MODES = {"always-anchor": {"literal", "delta", "unmoved"}, "contract": {"clean", "lines", "rebind"}}
SUBSTANCE = ("what_it_is", "what_it_does_not_do", "what_does_not_change")
#: A quoted span: the unit's own words, verified verbatim against its files.
QUOTED = re.compile(r'"[^"\n]+"|“[^”\n]+”|`[^`\n]+`')
#: A path, or a path:line cite — admitted, and checked to exist.
PATHLIKE = re.compile(r"[\w.-]*/[\w./-]*[\w-]|[\w-]+\.(?:py|md|sql|tsx?|json|toml|ya?ml|sh)\b(?::\d+(?:-\d+)?)?")
RULING_REF = re.compile(r"\brulings?\s+(\d+(?:(?:,\s*|\s+and\s+)\d+)*)", re.I)
#: What a substance paragraph may not state: counts, dates, shas, rounds, carry
#: facts or main's state (catalogue §6: G9/B9; the brief's §3).
BANNED_WORDS = re.compile(r"\b(round|rounds|carried|main's|main)\b", re.I)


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
    for k in ("id", "title", "evidence_dir", "branch", "tip", "base", "rulings"):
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
    r = m.setdefault("records", {})
    if not isinstance(r.get("final_maker"), dict) or not r.get("globs"):
        refuse("[records] needs final_maker and globs")
    r.setdefault("lane", []), r.setdefault("not_carried", [])
    s = m.get("substance", {})
    for k in SUBSTANCE:
        if not isinstance(s.get(k), str) or (k != "what_does_not_change" and not s[k].strip()):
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


def rulings_on(repo, rev, git_ls, show) -> set:
    """Every ruling number a rulings file on `rev` heads (rule 36's population)."""
    nums = set()
    for p in git_ls:
        if re.search(r"(^|/)RULINGS_[^/]*\.md$", p):
            for m in re.finditer(r"^(?:\*\*(?:Ruling )?|## )(\d+)\b", show(repo, rev, p) or "", re.M):
                nums.add(int(m.group(1)))
    return nums


def check_substance(m, corpus: list, rulings: set, exists) -> None:
    """The hand's paragraphs: every quotation verbatim in the unit's own files, every
    ruling it names on main, every path it cites real — and no count, date, sha,
    round, carry fact or claim about main, which are the engine's to generate."""
    texts = [m["substance"][k] for k in SUBSTANCE] + [d.get("disposition", "") for d in m["decisions"]]
    for name, text in zip(SUBSTANCE + ("decision",) * len(m["decisions"]), texts):
        for span in QUOTED.findall(text):
            inner = span[1:-1]
            want = [norm(inner), norm(inner.replace("**", ""))]
            if name != "decision" and not any(w and w in c for w in want for c in corpus):
                refuse(f"[substance].{name} quotes {span[:80]!r}, which is not verbatim in the unit's files")
        masked = QUOTED.sub(" ", text)
        for ref in RULING_REF.finditer(masked):
            for n in map(int, re.findall(r"\d+", ref.group(1))):
                if n not in rulings:
                    refuse(f"[{name}] names ruling {n}, which no rulings file on main heads (rule 36)")
        masked = RULING_REF.sub(" ", masked)
        for p in PATHLIKE.findall(masked):
            path, _, line = p.partition(":")
            if "." in path.rsplit("/", 1)[-1] and not exists(path, int(line.split("-")[0]) if line else 0):
                refuse(f"[{name}] cites {p}, which neither main nor the tip holds")
        masked = PATHLIKE.sub(" ", masked)
        if name == "decision":
            continue
        if re.search(r"\d{3,}", masked):
            refuse(f"[substance].{name} states a number of three or more digits outside a quotation: "
                   f"{re.search(r'.{0,30}\d{3,}.{0,10}', masked).group(0)!r}; counts, dates and shas are generated")
        w = BANNED_WORDS.search(masked)
        if w:
            refuse(f"[substance].{name} says {w.group(0)!r}: rounds, the carry and main's state are generated")
