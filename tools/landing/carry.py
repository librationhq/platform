"""The evidence, in two lanes (ruling 279), with the account's home path redacted at
carry (ruling 287) and the records lane split under the CI door's cap (ruling 290).

The code lane — this commit — carries the signing door's report and the final
maker's report, each directory with a generated README. Every other report of the
unit lands in the records lane, in pull requests after the code PR, each part with
its own generated `README-records-<k>.md`. A README row is read from the carried
file itself: its heading, its last line, its digest; nothing in a README is typed.
"""
import importlib.util
import re
from pathlib import Path

from . import WALLED, fmt, git, last_line, listing, plural, refuse, sha256, tree_attr

CAP_FILE, CAP_NAME, PREFIXES = "tools/door.py", "MAX_DIFF_BYTES", "MANIFEST_PREFIXES"
RESERVE = 8_000        # ponytail: a fixed reserve for a part's log entry; `records` measures the real diff and refuses over the cap
#: Ruling 290's split threshold when the manifest names none: well under the door's cap, because the door's working
#: limit is below its cap (it could not judge PR #335 at 761,123 bytes, under its 800,000-byte MAX_DIFF_BYTES).
SPLIT_DEFAULT = 400_000


# ---- the account's home path (ruling 287) -----------------------------------------------------
def home() -> str:
    return str(Path.home())


def account() -> str:
    return Path(home()).name


#: A git remote URL's user-at-host form (`<user>@<host>:` or `/`): the person-data guard reads it as an address,
#: so it is replaced at carry by a disclosed token, beside the home path (the hand's decision on ruling 287).
GIT_REMOTE = re.compile(r"\b[A-Za-z0-9._-]+@(?:github\.com|gitlab\.com|bitbucket\.org)(?=[:/])")


def redact(text: str):
    """The home path and the scratchpad's dash-encoded spelling of it, each replaced by `<HOME>`; and a git remote
    URL's user-at-host form replaced by `<git-remote>`. Returns the text and the two substitution counts."""
    n = 0
    for form in (home(), home().replace("/", "-")):
        n += text.count(form)
        text = text.replace(form, "<HOME>")
    text, g = GIT_REMOTE.subn("<git-remote>", text)
    return text, n, g


def guard_name(text: str, where: str) -> None:
    if account().lower() in text.lower():
        refuse(f"{where} carries the account name (ruling 287); it is never written, redacted or not")


# ---- one report, read from its own bytes ---------------------------------------------------------
def report(hand: Path, rel: str) -> dict:
    if not (hand / rel).is_file():
        refuse(f"no such report in the hand's checkout: {rel}")
    raw = (hand / rel).read_bytes()
    text = raw.decode("utf-8")
    lines = text.split("\n")
    name = Path(rel).name
    heading = next((ln.lstrip("#").strip() for ln in lines[1:] if ln.strip()), "")
    kind = "door" if name.startswith("DOOR-") else "investigator" if name.startswith("INV-") else "maker"
    a = re.search(r"\b(?:DOOR|MAKER|INVESTIGATOR|WORKER)\s+(\d{4})\b", heading) or re.search(r"-(\d{4})(?:-report)?\.md$", name)
    # the round from the file's name only: a heading's "round N" is as often the maker's round it read
    r = re.search(r"-r(\d+[a-z]?)-", name) or re.search(r"round(\d+[a-z]?)", name)
    body, n, g = redact(text)
    # a B heading is bold from `**B<n>.` to its closing `**`, across a wrapped line but never across a blank one
    bs = [" ".join(m.group(1).split()) for m in re.finditer(r"^(?:[-*]\s+|#{1,6}\s+)?(\*\*B\d+\.(?:(?!\n\s*\n).)*?\*\*)",
                                                             text, re.M | re.S)]
    return {"rel": rel, "name": name, "kind": kind, "agent": a.group(1) if a else None,
            "round": r.group(1) if r else None, "heading": redact(heading)[0], "last": redact(last_line(text))[0],
            "b": [redact(b)[0] for b in bs], "recut": "re-cut" in lines[0].lower(),
            "sha": sha256(raw), "subs": n, "remotes": g, "body": body}


def carried_bytes(rp: dict) -> str:
    """What lands: the redacted text, under a header line saying so when a substitution was made."""
    if not (rp["subs"] or rp.get("remotes")):
        return rp["body"]
    what = listing(([f"the account's home path replaced by `<HOME>` (ruling 287), {plural(rp['subs'], 'time')}"] if rp["subs"] else [])
                   + ([f"a git remote URL's user-at-host form replaced by `<git-remote>`, {plural(rp['remotes'], 'time')}"]
                      if rp.get("remotes") else []))
    return (f"*Carried by the landing engine with {what}; the original's sha256 is `{rp['sha'][:16]}`, as this "
            f"directory's README records.*\n\n" + rp["body"])


def dest(c, rp) -> str:
    return f"{c.ed if rp['kind'] == 'door' else c.em}/{rp['name']}"


# ---- the lanes -------------------------------------------------------------------------------------
#: The signing door's report before it exists: `dry` carries this in its place, and both `dry` and `run`
#: generate the texts once with it, so the two runs' texts can be compared byte for byte (catalogue T7/T8).
PLACEHOLDER = {"rel": "__SIGNING_DOOR__", "name": "__SIGNING_NAME__", "kind": "door", "agent": "__SIGNING_AGENT__",
               "round": "__SIGNING_ROUND__", "heading": "__SIGNING_HEADING__", "last": "SAFE", "b": [],
               "sha": "__SIGNING_SHA16__", "subs": 0, "remotes": 0, "recut": False, "placeholder": True,
               "body": "*The signing door's report is carried here at run time.*\n\nSAFE\n"}


def lanes(c, placeholder=False) -> dict:
    """The code lane: the signing door's report, the final maker's, and every report the Landing-Basis names as a
    ruling-13 signer ([basis].signers, moved here from the records lane), so the code commit carries what its basis
    rests on (rule 38). The records lane: every other report, in parts under the threshold (ruling 290)."""
    r = c.m["records"]
    signers = list(dict.fromkeys(c.m["basis"]["signers"]))
    code = [report(c.hand, r["final_maker"]["path"])]
    code += [report(c.hand, p) for p in signers if p != r["final_maker"]["path"] and p != r.get("signing_door", {}).get("path")]
    if r.get("signing_door") and not placeholder:
        code.insert(0, report(c.hand, r["signing_door"]["path"]))
    else:
        code.insert(0, dict(PLACEHOLDER))
    rec = [report(c.hand, x["path"]) for x in r["lane"] if x["path"] not in signers]
    in_code = {rp["rel"] for rp in code}
    for s in signers:
        if s not in in_code and not (s == r.get("signing_door", {}).get("path") and placeholder):
            refuse(f"the signer {s} is not in the code lane, so the basis would rest on a report its commit does not carry")
    for rp in code + rec:
        if WALLED.search(rp["rel"]):
            refuse(f"a walled path is never carried: {rp['rel']}")
    cap = tree_attr(c.clone, CAP_FILE, CAP_NAME)
    limit = r.get("split_bytes", SPLIT_DEFAULT)
    if not isinstance(limit, int) or not 0 < limit <= cap:
        refuse(f"[records].split_bytes is {limit!r}: it must be a whole number of bytes, at most the door's {fmt(cap)}-byte cap")
    lane = {"code": code, "records": rec, "parts": [], "cap": cap, "limit": limit}
    part = []
    for rp in rec:       # greedy, in the manifest's order: a part grows while its whole diff stays under the threshold
        if part and part_bytes(c, part + [rp], lane, len(lane["parts"]) + 1) > limit:
            lane["parts"].append(part)
            part = []
        part.append(rp)
    if part:
        lane["parts"].append(part)
    return lane


def part_bytes(c, rps, lane, k) -> int:
    """A records part's diff: its files, its READMEs and its log entry (a fixed reserve), as `git diff` spends them."""
    n = sum(newfile_diff(dest(c, rp), carried_bytes(rp)) for rp in rps)
    for doors in (True, False):
        mine = [rp for rp in rps if (rp["kind"] == "door") == doors]
        if mine:
            n += newfile_diff(f"{c.ed}/README-records-{k}.md", readme(c, mine, doors, part=k, lane={**lane, "parts": lane["parts"] + [rps]}))
    return n + RESERVE


def newfile_diff(path: str, text: str) -> int:
    """The bytes `git diff` spends on a new file: its header, then each line with its `+`."""
    n = text.count("\n") + (0 if text.endswith("\n") or not text else 1)
    return len(f"diff --git a/{path} b/{path}\nnew file mode 100644\nindex 0000000..0000000\n--- /dev/null\n"
               f"+++ b/{path}\n@@ -0,0 +1,{n} @@\n".encode()) + len(text.encode()) + n


def diff_bytes(w) -> int:
    """The diff the CI door measures, by its own rule (`tools/door.py`'s MANIFEST_PREFIXES excluded, git's default
    rename detection, the bytes counted whole): the tree against HEAD is exactly the PR's `base...head`."""
    ex = [f":(exclude){p}" for p in tree_attr(w, CAP_FILE, PREFIXES)]
    git(w, "add", "-A", "-N", "--", ".")
    return len(git(w, "diff", "-M", "HEAD", "--", ".", *ex).encode())


# ---- the READMEs: generated from the carried files ------------------------------------------------
HEAD_CELL, LAST_CELL = 200, 120


def cut(s: str, n: int) -> str:
    """A cell cut at `n` characters is marked with `…`; the README's note says headings may be cut."""
    return s if len(s) <= n else s[:n].rstrip() + " …"


def table(c, rps, doors: bool) -> list:
    cell = lambda s: (s or "—").replace("|", "\\|")
    head = ("| file here | door | its round | what it read, its own heading | last line | its line 1 says | sha256 (16 hex) | original sha256, if redacted |"
            if doors else "| file here | who wrote it | round | its own heading | last line | its line 1 says | sha256 (16 hex) | original sha256, if redacted |")
    out = [head, "|---" * 8 + "|"]
    for rp in rps:
        who = (f"{rp['kind']} {rp['agent']}" if rp["agent"] else rp["kind"])
        out.append(f"| `{rp['name']}` | {cell(who)} | {cell(rp['round'] or 'first')} | {cell(cut(rp['heading'], HEAD_CELL))} | "
                   f"{cell(cut(rp['last'], LAST_CELL))} | {'its save header was re-cut' if rp.get('recut') else '—'} | "
                   f"`{rp['sha'] if rp.get('placeholder') else sha256(carried_bytes(rp))[:16]}` | "
                   f"{'`' + rp['sha'][:16] + '`' if rp['subs'] or rp.get('remotes') else '—'} |")
    return out


def readme(c, rps, doors: bool, part=None, lane=None) -> str:
    d = c.ed if doors else c.em
    what = "door" if doors else "maker's and investigator's"
    intro = (f"# `{d}/`: the {what} reports on {c.u['id']}"
             + (f", records lane part {part} of {len(lane['parts'])}" if part else ", the code lane") + "\n\n")
    head = (f"*Generated by the landing engine (`tools/landing`, ruling 278) at landing, {c.today}, from the files "
            "themselves: each row's heading, last line and digests are read from the carried file, never typed.*\n\n")
    if part:
        body = (f"**What these files are.** {plural(len(rps), 'report')} on {c.u['id']} ({c.u['title']}) that the "
                f"orchestrating hand saved at its session checkout, in the records lane (ruling 279) after the code "
                f"landing, byte for byte but for the redaction a header line discloses. The door that reads this pull "
                f"request is recorded at the merge, in the hand's state file; none is named here in advance.\n\n")
    else:
        role = ("the signing door's report and the reports of the checkers the Landing-Basis names" if doors
                else "the final maker's report")
        body = (f"**What these files are.** {c.u['id']}: {c.u['title']}. This commit brings the code lane (ruling "
                f"279): {role}, so the commit holds every report its basis rests on (rule 38). The unit's other "
                f"{plural(len(lane['records']), 'report')} follow in the records lane, in "
                f"{plural(len(lane['parts']), 'pull request')} after this one, each part with its own "
                f"`README-records-<k>.md` in the directory it writes.\n\n")
        if doors and c.m["substance"]["checker_moves"].strip():
            from .texts import inline
            body += f"**The unit's checker moves, in the hand's words.** {inline(c.m['substance']['checker_moves'])}\n\n"
    src = listing(sorted({f"`{Path(r['rel']).parent}/`" for r in rps if not r.get("placeholder")}))
    body += (f"Each file is the hand's saved bytes, read from the file of the same name at {src} in its checkout.\n\n"
             if src else "")
    rule = ("**What a reader may conclude, and what not.** A door's report is a check, made by an agent that built "
            "none of what it judged; its verdict covers what its heading says it read and is never a verdict on the "
            "landing commit, which the gate and CI judge. A maker's or an investigator's report is a claim, not a "
            "check. Every file is the hand's saved bytes, the account's home path replaced by `<HOME>` and a git "
            "remote URL's user-at-host form by `<git-remote>` where a header line says so (ruling 287); the "
            f"original's digest stands in the last column. A heading cell is cut at {HEAD_CELL} characters and a "
            f"last-line cell at {LAST_CELL}, each cut marked `…`; the file holds the whole line.\n")
    return intro + head + body + "\n".join(table(c, rps, doors)) + "\n\n" + rule


# ---- the carry into a work tree, and its checks (catalogue §1.I and §1.J) ---------------------------
def put(c, w, rps, readmes: dict) -> list:
    wrote = []
    for rp in rps:
        p = w / dest(c, rp)
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists():
            refuse(f"{dest(c, rp)} would overwrite a file")
        p.write_text(carried_bytes(rp), encoding="utf-8")
        wrote.append(dest(c, rp))
    for rel, text in readmes.items():
        (w / rel).parent.mkdir(parents=True, exist_ok=True)
        (w / rel).write_text(text, encoding="utf-8")
        wrote.append(rel)
    git(w, "add", "--", *wrote)
    for rp in rps:
        got = (w / dest(c, rp)).read_bytes()
        if got != carried_bytes(rp).encode("utf-8"):
            refuse(f"the carried {rp['name']} is not the hand's bytes under the disclosed redaction")
        if not rp.get("placeholder") and sha256((c.hand / rp["rel"]).read_bytes()) != rp["sha"]:
            refuse(f"the original {rp['rel']} is not the bytes its carried copy names")
    for rel, text in readmes.items():
        if (w / rel).read_text(encoding="utf-8") != text:
            refuse(f"a carried README is not its generated bytes: {rel}")
    guard(c, w, wrote)
    return wrote


def guard(c, w, rels, texts=None) -> None:
    """The person-data guard of the tree, its receipt and digest-claim shapes, and the account name, over each
    carried file — or, given `texts` ({path: text}), over what would be carried, before anything is written."""
    texts = texts or {rel: (w / rel).read_text(encoding="utf-8") for rel in rels}
    pii = tree_pii_module(w)
    trailer = [a.decode() for _, a in tree_attr(w, "packages/spine/tests/test_fictional_register.py", "_COMMIT_TRAILER")]
    idents = identifiers(w)
    for rel, t in texts.items():
        net = t
        for a in trailer:
            net = net.replace(a, "")
        if pii.non_fictional_pii(net):
            refuse(f"the person-data guard returns {pii.non_fictional_pii(net)} for {rel}")
        if Path(rel).name.startswith("README") and pii.non_fictional_pii(t):
            refuse(f"the person-data guard returns {pii.non_fictional_pii(t)} for {rel}")
        runs = [x for x in re.findall(r"(?<![A-Za-z0-9_-])[A-Za-z0-9_-]{43}(?![A-Za-z0-9_-])", t)
                if not re.fullmatch(r"[0-9a-f]+|[a-z0-9_]+", x) and not any(x in i for i in idents)]
        if runs:
            refuse(f"{rel} holds {len(runs)} receipt-shaped string(s) that name nothing in the tree's code")
        if re.search(r"^[0-9a-f]{64}  \S+$", t, re.M):
            refuse(f"{rel} holds a line check_landing would read as a digest claim")
        guard_name(t, rel)


def tree_pii_module(w):
    """The tree's own person-data guard, imported by path (never written as bytecode into the tree)."""
    spec = importlib.util.spec_from_file_location("pii_of_the_tree", Path(w) / "packages/spine/pii.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tree_pii(w):
    return tree_pii_module(w).non_fictional_pii


def identifiers(w) -> set:
    out = set()
    for q in git(w, "ls-files", "*.py").split("\n"):
        if q and not WALLED.search(q):
            out.update(i for i in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", (w / q).read_text(encoding="utf-8", errors="replace"))
                       if len(i) >= 43)
    return out


def code_lane(c, w, lane) -> list:
    code = lane["code"]
    doors = [rp for rp in code if rp["kind"] == "door"]
    makers = [rp for rp in code if rp["kind"] != "door"]
    readmes = {}
    if doors:
        readmes[f"{c.ed}/README.md"] = readme(c, doors, True, lane=lane)
    readmes[f"{c.em}/README.md"] = readme(c, makers, False, lane=lane)
    wrote = put(c, w, code, readmes)
    sd = c.m["records"].get("signing_door")
    if sd and last_line((w / f"{c.ed}/{Path(sd['path']).name}").read_text(encoding="utf-8")) != "SAFE":
        refuse("the carried signing door's report does not end SAFE")
    return wrote


def records_part(c, w, lane, k: int) -> list:
    rps = lane["parts"][k - 1]
    readmes = {}
    for doors in (True, False):
        mine = [rp for rp in rps if (rp["kind"] == "door") == doors]
        if mine:
            readmes[f"{c.ed if doors else c.em}/README-records-{k}.md"] = readme(c, mine, doors, part=k, lane=lane)
    return put(c, w, rps, readmes)


def size_line(size: int, lane: dict, files: int, code=None) -> str:
    """The PR's diff against the hand's threshold under ruling 290, the size measured by the CI door's own rule
    (`diff_bytes`) after every write the PR makes. A records part over it with more than one file is a failed split;
    one file over it alone is ruling 290's remainder. The code PR over it refuses, naming the reports it carries and
    their bytes, and what the unit's own change weighs without them."""
    limit, cap = lane["limit"], lane["cap"]
    head = (f"its diff, measured as the CI door measures it, is {fmt(size)} bytes, against the hand's {fmt(limit)}-byte "
            f"threshold under ruling 290 (the CI door's cap is {fmt(cap)})")
    if size <= limit:
        return head + ", under it"
    if code is not None:
        carried = sorted(((newfile_diff(rp["name"], carried_bytes(rp)), rp["name"]) for rp in code), reverse=True)
        moved = sum(n for n, _ in carried)
        refuse(f"the code PR's diff is {fmt(size)} bytes, over the hand's {fmt(limit)}-byte threshold under ruling 290 "
               f"(measured as the CI door measures it; its cap is {fmt(cap)}): move to the records lane what the basis does "
               f"not rest on, or split the unit — the code lane's reports weigh " + listing(f"{name} ({fmt(n)} bytes)" for n, name in carried)
               + f", and without them the unit's own change and the two text edits weigh about {fmt(size - moved)} bytes"
               + (", over the threshold alone" if size - moved > limit else ""))
    if files > 1:
        refuse(f"this part's diff is {fmt(size)} bytes, over the hand's {fmt(limit)}-byte threshold, with {files} files: the split failed")
    return (head + ", over it with one file alone: ruling 290's remainder — the oracle green and two checkers that built "
            "none of it signed, the could-not-judge recorded, never written as an approval")
