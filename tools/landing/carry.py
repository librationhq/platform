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


def redact(text: str):
    """The home path and the scratchpad's dash-encoded spelling of it, each replaced by `<HOME>`."""
    n = 0
    for form in (home(), home().replace("/", "-")):
        n += text.count(form)
        text = text.replace(form, "<HOME>")
    return text, n


def guard_name(text: str, where: str) -> None:
    if account().lower() in text.lower():
        refuse(f"{where} carries the account name (ruling 287); it is never written, redacted or not")


# ---- one report, read from its own bytes ---------------------------------------------------------
def report(hand: Path, rel: str) -> dict:
    raw = (hand / rel).read_bytes()
    text = raw.decode("utf-8")
    lines = text.split("\n")
    name = Path(rel).name
    heading = next((ln.lstrip("#").strip() for ln in lines[1:] if ln.strip()), "")
    kind = "door" if name.startswith("DOOR-") else "investigator" if name.startswith("INV-") else "maker"
    a = re.search(r"\b(?:DOOR|MAKER|INVESTIGATOR|WORKER)\s+(\d{4})\b", heading) or re.search(r"-(\d{4})(?:-report)?\.md$", name)
    # the round from the file's name only: a heading's "round N" is as often the maker's round it read
    r = re.search(r"-r(\d+[a-z]?)-", name) or re.search(r"round(\d+[a-z]?)", name)
    body, n = redact(text)
    return {"rel": rel, "name": name, "kind": kind, "agent": a.group(1) if a else None,
            "round": r.group(1) if r else None, "heading": redact(heading)[0], "last": redact(last_line(text))[0],
            "b": [redact(m.group(1))[0] for ln in lines if (m := re.match(r"^(?:[-*]\s+|#{1,6}\s+)?(\*\*B\d+\..*?\*\*)", ln))],
            "sha": sha256(raw), "subs": n, "body": body}


def carried_bytes(rp: dict) -> str:
    """What lands: the redacted text, under a header line saying so when a substitution was made."""
    if not rp["subs"]:
        return rp["body"]
    return (f"*Carried by the landing engine with the account's home path replaced by `<HOME>` (ruling 287): "
            f"{plural(rp['subs'], 'substitution')}; the original's sha256 is `{rp['sha'][:16]}`, as this "
            f"directory's README records.*\n\n" + rp["body"])


def dest(c, rp) -> str:
    return f"{c.ed if rp['kind'] == 'door' else c.em}/{rp['name']}"


# ---- the lanes -------------------------------------------------------------------------------------
#: The signing door's report before it exists: `dry` carries this in its place, and both `dry` and `run`
#: generate the texts once with it, so the two runs' texts can be compared byte for byte (catalogue T7/T8).
PLACEHOLDER = {"rel": "__SIGNING_DOOR__", "name": "__SIGNING_NAME__", "kind": "door", "agent": "__SIGNING_AGENT__",
               "round": "__SIGNING_ROUND__", "heading": "__SIGNING_HEADING__", "last": "SAFE", "b": [],
               "sha": "__SIGNING_SHA16__", "subs": 0, "placeholder": True,
               "body": "*The signing door's report is carried here at run time.*\n\nSAFE\n"}


def lanes(c, placeholder=False) -> dict:
    r = c.m["records"]
    code = [report(c.hand, r["final_maker"]["path"])]
    if r.get("signing_door") and not placeholder:
        code.insert(0, report(c.hand, r["signing_door"]["path"]))
    else:
        code.insert(0, dict(PLACEHOLDER))
    rec = [report(c.hand, x["path"]) for x in r["lane"]]
    for rp in code + rec:
        if WALLED.search(rp["rel"]) or "/" in rp["name"]:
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
def table(c, rps, doors: bool) -> list:
    cell = lambda s: (s or "—").replace("|", "\\|")
    head = ("| file here | door | its round | what it read, its own heading | last line | sha256 (16 hex) | original sha256, if redacted |"
            if doors else "| file here | who wrote it | round | its own heading | last line | sha256 (16 hex) | original sha256, if redacted |")
    out = [head, "|---" * 7 + "|"]
    for rp in rps:
        who = (f"{rp['kind']} {rp['agent']}" if rp["agent"] else rp["kind"])
        out.append(f"| `{rp['name']}` | {cell(who)} | {cell(rp['round'] or 'first')} | {cell(rp['heading'][:200])} | "
                   f"{cell(rp['last'][:120])} | `{rp['sha'] if rp.get('placeholder') else sha256(carried_bytes(rp))[:16]}` | "
                   f"{'`' + rp['sha'][:16] + '`' if rp['subs'] else '—'} |")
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
                f"orchestrating hand saved at its session checkout, carried here in the records lane (ruling 279) "
                f"after the code landing, byte for byte but for the redaction a header line discloses.\n\n")
    else:
        body = (f"**What these files are.** {c.u['id']}: {c.u['title']}. This commit carries the code lane (ruling "
                f"279): {'the signing door' if doors else 'the final maker'}'s report. The unit's other "
                f"{plural(len(lane['records']), 'report')} land in the records lane, in "
                f"{plural(len(lane['parts']), 'pull request')} after this one, each part with its own "
                f"`README-records-<k>.md` in the directory it writes.\n\n")
    src = listing(sorted({f"`{Path(r['rel']).parent}/`" for r in rps if not r.get("placeholder")}))
    body += (f"Each file is the hand's saved bytes, read from the file of the same name at {src} in its checkout.\n\n"
             if src else "")
    rule = ("**What a reader may conclude, and what not.** A door's report is a check, made by an agent that built "
            "none of what it judged; its verdict covers what its heading says it read and is never a verdict on the "
            "landing commit, which the gate and CI judge. A maker's or an investigator's report is a claim, not a "
            "check. Every file is the hand's saved bytes, the account's home path replaced by `<HOME>` where a "
            "header line says so (ruling 287); the original's digest stands in the last column.\n")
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
    spec = importlib.util.spec_from_file_location("pii_of_the_tree", w / "packages/spine/pii.py")
    pii = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pii)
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
    """The PR's diff against ruling 290's threshold, the size measured by the CI door's own rule (`diff_bytes`).
    A records part over it with more than one file is a failed split; one file over it alone is ruling 290's
    remainder. The code PR over it refuses, naming its carried reports and their bytes, which can move to the
    records lane, and what the unit's own change weighs without them."""
    limit, cap = lane["limit"], lane["cap"]
    head = (f"its diff, measured as the CI door measures it, is {fmt(size)} bytes, against the {fmt(limit)}-byte split "
            f"threshold (ruling 290; the door's cap is {fmt(cap)})")
    if size <= limit:
        return head + ", under it"
    if code is not None:
        carried = sorted(((newfile_diff(rp["name"], carried_bytes(rp)), rp["name"]) for rp in code), reverse=True)
        moved = sum(n for n, _ in carried)
        refuse(f"the code PR's diff is {fmt(size)} bytes, over the {fmt(limit)}-byte split threshold (measured as the CI door "
               f"measures it; its cap is {fmt(cap)}): move to the records lane " + listing(f"{name} ({fmt(n)} bytes)" for n, name in carried)
               + f"; without them the unit's own change and the two text edits weigh about {fmt(size - moved)} bytes"
               + (", so the unit itself must be split" if size - moved > limit else ""))
    if files > 1:
        refuse(f"this part's diff is {fmt(size)} bytes, over the {fmt(limit)}-byte split threshold, with {files} files: the split failed")
    return (head + ", over it with one file alone: ruling 290's remainder — ruling 28 applies, the oracle green and two "
            "checkers that built none of it signed, the could-not-judge recorded, never written as an approval")
