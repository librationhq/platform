"""The evidence, in two lanes (ruling 279), with the account's home path redacted at
carry (ruling 287) and the records lane split by the hand's size threshold (ruling 290):
each part under it, unless it is one file over it alone (over the CI door's cap, that ruling's remainder).

The code lane, this commit, holds two reports, the final maker's and the signing
door's, and a generated README in each of their directories. The unit's other
reports follow in the records lane, in pull requests after the code PR, each part with
its own generated `README-records-<k>.md`, or in joint parts (`records --joint`), each
carrying owed reports of one or more landed units under `JOINT_LIMIT`, with a generated
`README-records-joint-<n>.md` in each directory it writes. A README row is measured on the carried
file itself: its bytes, its digests, and a verdict word only where the report's last
line is exactly SAFE or REFUSED; for a save marking withheld spans (ruling 320) it also gives the count of withheld
spans and the writer's original report's sha256, read from the save's header. No README copies a report's words; none is typed.
"""
import importlib.util
import re
import unicodedata
from pathlib import Path

from . import WALLED, fmt, git, last_line, listing, plural, refuse, sha256, tree_attr
from .manifest import digest

CAP_FILE, CAP_NAME, PREFIXES = "tools/door.py", "MAX_DIFF_BYTES", "MANIFEST_PREFIXES"
RESERVE = 8_000        # ponytail: a fixed reserve for a part's log entry; `records` measures the real diff, and `size_line`
#                        refuses a part over the threshold unless it is one file alone (let through under the CI door's
#                        cap or over it, where it is ruling 290's remainder); a joint part (`records --joint`) over its
#                        limit refuses whatever its file count; a measured reserve if a part's entry ever outgrows it
#: Ruling 290's split threshold when the manifest names none: well under the door's cap, because the door's working
#: limit is below its cap (it could not judge PR #335 at 761,123 bytes, under its 800,000-byte MAX_DIFF_BYTES).
SPLIT_DEFAULT = 400_000


# ---- the account's home path (ruling 287) -----------------------------------------------------
def home() -> str:
    return str(Path.home())


def account() -> str:
    return Path(home()).name


def redact(text: str):
    """The home path and its dash-encoded spelling in the name of a session's temporary directory, each replaced by
    `<HOME>`: the single replacement ruling 287 allows, and each one disclosed. Nothing else is rewritten; a report
    holding another form the guard refuses waits, named not-carried. Returns the text and the substitution count."""
    n = 0
    for form in (home(), home().replace("/", "-")):
        n += text.count(form)
        text = text.replace(form, "<HOME>")
    return text, n


def guard_name(text: str, where: str) -> None:
    if account().lower() in text.lower():
        refuse(f"{where} carries the account name (ruling 287); it is never written, redacted or not")


# ---- one report, read from its own bytes ---------------------------------------------------------
#: A save header's own disclosure that it was re-cut ("This header was re-cut at …"), never a mention of another re-cut.
RECUT = re.compile(r"\bthis header was re-cut\b", re.I)


def door_of(name: str, heading: str) -> tuple:
    """(agent, round) as a report names itself: the agent from its heading's `DOOR|MAKER|… NNNN` or its name's
    `-NNNN.md`; the round from its name only (a heading's "round N" is as often the maker's round it read), None when
    the name carries none (its first read). The CI door's review (`DOOR-CI-<pr>-libration-door.md`) names no agent:
    the engine calls it "the CI door", its one review of that pull request."""
    a = re.search(r"\b(?:DOOR|MAKER|INVESTIGATOR|WORKER)\s+(\d{4})\b", heading) or re.search(r"-(\d{4})(?:-report)?\.md$", name)
    r = re.search(r"-r(\d+[a-z]?)-", name) or re.search(r"round(\d+[a-z]?)", name)
    if not a and re.fullmatch(r"DOOR-CI-\d+-libration-door\.md", name):
        return "the CI door", None
    return (a.group(1) if a else None), (r.group(1) if r else None)


#: A disclosed-substitution save (ruling 320): a writer's report, each withheld span replaced by one marker, under the
#: two header lines the save tool writes and an empty line. Read strictly: a line 1 or line 2 that opens either form
#: matches it whole or refuses, and the marker admits its fixed words and a number in ASCII digits only, so no text rides
#: inside one.
SAVE_OPEN = ("*Saved from the report of ", "*Under ruling ")
SAVE_HEAD = re.compile(r"\*Saved from the report of (door|maker|investigator) (\d{4}) on ([A-Za-z0-9][A-Za-z0-9 -]{0,79}); "
                       r"below the next line nothing is added or removed except by the markers it counts\.\*")
SAVE_COUNT = re.compile(r"\*Under ruling 320, (0|[1-9]\d*) span\(s\) withheld, each replaced by one marker naming how many "
                        r"characters it replaced; the original report's sha256 is ([0-9a-f]{64})\.\*")
MARKER = re.compile(r"\[withheld under ruling 320: ([1-9][0-9]*) characters?\]")
#: Marker-shaped: the marker's opening words with a ruling's number and a count, in any case or spacing. The form written
#: with a letter for the count (a report about the marker) is not one, so a report that describes the form is carried.
MARKER_SHAPE = re.compile(r"\[\s*withheld\s+under\s+ruling\s+\d+\s*:\s*\d", re.I)


def marker_shapes(text: str) -> int:
    """How many marker-shaped strings `text` holds, read after its format characters (Unicode category Cf) are removed
    and NFKC is applied (L10), so a look-alike written with a format character (a zero-width space, say) inside its words
    or with compatibility forms (full-width brackets or digits) is shaped; `MARKER` still reads the raw text, so such a look-alike is never the
    marker's form. The save tool calls this function from the tree, so both find shapes alike."""
    # ponytail: Cf removal and NFKC only; other confusables (letters of other scripts, invisible characters outside Cf)
    # stay ordinary text. Unicode's confusable skeletons (UTS #39) are the upgrade path if one is ever carried.
    return len(MARKER_SHAPE.findall(unicodedata.normalize("NFKC", "".join(ch for ch in text if unicodedata.category(ch) != "Cf"))))


def saved_form(rel: str, lines: list) -> dict:
    """The save's header fields and its marker count, or {} for a file that opens neither form; refuses, naming the file
    only, a header not matched whole, a count of 0 or not the markers' number, and a marker-shaped string
    (`marker_shapes`) under no header or not in the marker's form (its number 0, zero-led or not in ASCII digits, its
    noun not agreeing, or a look-alike)."""
    head = lines[0].startswith(SAVE_OPEN) or len(lines) > 1 and lines[1].startswith(SAVE_OPEN)
    m1, m2 = SAVE_HEAD.fullmatch(lines[0]), len(lines) > 2 and SAVE_COUNT.fullmatch(lines[1])
    if head and not (m1 and m2 and lines[2] == ""):
        refuse(f"{rel} opens a disclosed-substitution save's header but does not match its two lines whole")
    after = "\n".join(lines[3:] if head else lines)
    shapes = marker_shapes(after)
    marks = [m for m in MARKER.finditer(after) if (m.group(1) == "1") == m.group(0).endswith("character]")]
    if shapes and not head:
        refuse(f"{rel} holds a withheld-span marker under no disclosed-substitution header (an undisclosed substitution)")
    if shapes != len(marks):
        refuse(f"{rel} holds a withheld-span marker that is not the marker's form")
    if not head:
        return {}
    k = int(m2.group(1))
    if not k or k != len(marks):
        refuse(f"{rel}'s save header counts {k} withheld span(s) and its bytes hold {len(marks)} marker(s)")
    return {"withheld": k, "orig": m2.group(2), "saved_as": m1.groups()}


def report(hand: Path, rel: str) -> dict:
    if not (hand / rel).is_file():
        refuse(f"no such report in the hand's checkout: {rel}")
    raw = (hand / rel).read_bytes()
    text = raw.decode("utf-8")
    lines = text.split("\n")
    name = Path(rel).name
    saved = saved_form(rel, lines)
    heading = next((ln.lstrip("#").strip() for ln in lines[3 if saved else 1:] if ln.strip()), "")
    kind = ("door" if name.startswith("DOOR-") else "reviewer" if name.startswith("REVIEW-")
            else "investigator" if name.startswith("INV-") else "maker")
    # 6332 B1: a review is classed by its name AND its own words, never the name alone
    if kind == "reviewer" and not (re.search(r"\bindependent\b", heading, re.I) and re.search(r"\bbuilt none\b", heading, re.I)):
        refuse(f"{rel} is named REVIEW- but its heading does not say it is an independent review that built none of the candidate")
    agent, rnd = door_of(name, heading)
    # E1 (L6): a save's header names the writer the engine files it by: its role the kind its name gives (REC's saves
    # name door, maker and investigator for those kinds), its number the agent; the CI door's row names no agent
    if saved and (saved["saved_as"][0] != kind or saved["saved_as"][1] != agent):
        refuse(f"{rel}'s save header names a writer other than the one its file name and heading give")
    body, n = redact(text)
    # a B heading is bold from `**B<n>.`, or from `**B<n> — <words>.` (the CI door's form), to its closing `**`, across
    # a wrapped line but never across a blank one (the CI form's words before their full stop across one line break at
    # most, door 7004's A3); the bold run begins with B and a number either way
    bs = [" ".join(m.group(1).split()) for m in re.finditer(r"^(?:[-*]\s+|#{1,6}\s+)?(\*\*B\d+(?: — [^*\n]+?(?:\n[^*\n]+?)?)?\.(?:(?!\n\s*\n).)*?\*\*)",
                                                             text, re.M | re.S)]
    return {"rel": rel, "name": name, "kind": kind, "agent": agent if agent != "the CI door" else None,
            "round": rnd, "heading": redact(heading)[0], "last": redact(last_line(text))[0],
            "b": [redact(b)[0] for b in bs], "recut": bool(RECUT.search(lines[0])),
            "sha": sha256(raw), "subs": n, "body": body, "withheld": saved.get("withheld", 0), "orig": saved.get("orig"),
            "saved_as": saved.get("saved_as")}


def carried_bytes(rp: dict) -> str:
    """What lands: the hand's file with its home path redacted, under a header line saying so when the redaction made a
    substitution. A save's header and markers are the hand's bytes, carried as they are (ruling 320)."""
    if not rp["subs"]:
        return rp["body"]
    return (f"*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), "
            f"{plural(rp['subs'], 'time')}; the original's sha256 is `{rp['sha'][:16]}`, as this directory's README "
            f"records.*\n\n" + rp["body"])


#: The directories a report is filed in, by who wrote it: a door, an independent reviewer that is not a door, or a
#: maker or an investigator (whose reports are claims, filed together under makers/).
GROUPS = ("door", "reviewer", "maker")


def group(rp) -> str:
    return rp["kind"] if rp["kind"] in GROUPS else "maker"


def gdir(c, g) -> str:
    return {"door": c.ed, "reviewer": c.er, "maker": c.em}[g]


def dest(c, rp) -> str:
    return f"{gdir(c, group(rp))}/{rp['name']}"


# ---- the lanes -------------------------------------------------------------------------------------
#: The signing door's report before it exists: `dry` carries this in its place, and both `dry` and `run`
#: generate the texts once with it, so the two runs' texts can be compared byte for byte (catalogue T7/T8).
PLACEHOLDER = {"rel": "__SIGNING_DOOR__", "name": "__SIGNING_NAME__", "kind": "door", "agent": "__SIGNING_AGENT__",
               "round": "__SIGNING_ROUND__", "heading": "__SIGNING_HEADING__", "last": "SAFE", "b": [],
               "sha": "__SIGNING_SHA16__", "bytes": "__SIGNING_BYTES__", "subs": 0, "withheld": 0, "orig": None,
               "recut": False, "placeholder": True,
               "body": "*The signing door's report is carried here at run time.*\n\nSAFE\n"}


def lanes(c, placeholder=False) -> dict:
    """The code lane, as ruling 279 sets it: two reports, the final maker's and the signing door's. The signing door is
    the Landing-Basis's ruling-13 checker, so the commit carries what its basis rests on (rule 38). The records lane:
    every other report, in parts under the threshold (ruling 290); `records --joint` may carry its owed reports instead
    in joint parts (`joint_plan`), which these parts do not count."""
    r = c.m["records"]
    sd = r.get("signing_door") if not placeholder else None
    code = [report(c.hand, sd["path"]) if sd else dict(PLACEHOLDER), report(c.hand, r["final_maker"]["path"])]
    rec = [report(c.hand, x["path"]) for x in r["lane"]]
    for rp in code + rec:
        if WALLED.search(rp["rel"]):
            refuse(f"a walled path is never carried: {rp['rel']}")
    if any(rp["withheld"] for rp in code + rec):
        from .texts import ruling_line
        ruling_line(c, 320)       # rule 36: a carried save's header cites ruling 320, so main must head it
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
    for g in GROUPS:
        mine = [rp for rp in rps if group(rp) == g]
        if mine:
            n += newfile_diff(f"{gdir(c, g)}/README-records-{k}.md", readme(c, mine, g, part=k, lane={**lane, "parts": lane["parts"] + [rps]}))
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
#: E1: a README row copies no report text. Its verdict cell is the report's last line only when that line is exactly
#: one of these words; otherwise it is IN_REPORT, the engine's own phrase.
VERDICT_WORDS, IN_REPORT = ("SAFE", "REFUSED"), "see its last line"


def verdict(rp) -> str:
    return rp["last"] if rp["last"] in VERDICT_WORDS else IN_REPORT


#: A save's markers, said where a sentence says what a carried file holds and its population holds a save.
SAVES = ("; in a save marking withheld spans, each span its header counts was, as the header states, replaced by a "
         "marker naming how many characters it replaced before the hand saved the file, and the engine never compares a "
         "save with its original")


#: G1: the README head's clause where its rows hold a save: a save row's last two cells are read from its header, the
#: count checked against the markers in the file (`saved_form`), the writer's report's sha256 taken as the header gives it.
SAVES_HEAD = ("but a save's last two cells are read from its header: its count of spans withheld, which the engine checks "
              "equals the number of markers in the file, and the writer's report's sha256, as the header states it; ")


def saves_clause(rps) -> str:
    return SAVES if any(rp["withheld"] for rp in rps) else ""


def table(c, rps, doors: bool) -> list:
    who_col = "| file here | door | its round |" if doors else "| file here | who wrote it | round |"
    out = [who_col + " verdict | its line 1 says | bytes | sha256 (16 hex) | the hand's file's sha256, if `<HOME>` was "
           "written | spans withheld, if a save | the writer's report's sha256, if a save |", "|---" * 10 + "|"]
    for rp in rps:
        who = (f"{rp['kind']} {rp['agent']}" if rp["agent"] else rp["kind"])
        size = rp["bytes"] if rp.get("placeholder") else fmt(len(carried_bytes(rp).encode("utf-8")))
        out.append(f"| `{rp['name']}` | {who} | {rp['round'] or 'first'} | {verdict(rp)} | "
                   f"{'its save header was re-cut' if rp.get('recut') else '—'} | {size} | "
                   f"`{rp['sha'] if rp.get('placeholder') else sha256(carried_bytes(rp))[:16]}` | "
                   f"{'`' + rp['sha'][:16] + '`' if rp['subs'] else '—'} | {fmt(rp['withheld']) if rp['withheld'] else '—'} | "
                   f"{'`' + rp['orig'][:16] + '`' if rp['withheld'] else '—'} |")
    return out


def readme(c, rps, g: str, part=None, lane=None, joint=None) -> str:
    """A directory's README; `joint`, a joint part's dated correction (`joint_note`), makes it a joint part's."""
    doors, d = g == "door", gdir(c, g)
    what = {"door": "door", "reviewer": "independent reviewer's", "maker": "maker's and investigator's"}[g]
    intro = (f"# `{d}/`: the {what} reports on {c.u['id']}"
             + (", in a joint records part" if joint else f", records lane part {part} of {len(lane['parts'])}" if part
                else ", the code lane") + "\n\n")
    head = (f"*Generated by the landing engine (`tools/landing`, ruling 278) at landing, {c.today}, from the files "
            "themselves: each row's bytes, digests and verdict cell are measured on the carried file, never typed, "
            + (SAVES_HEAD if saves_clause(rps) else "") + "and no row copies a report's words.*\n\n")
    if part or joint:
        body = (f"**What these files are.** {plural(len(rps), 'report')} on {c.u['id']} ({c.u['title']}) that the "
                f"orchestrating hand saved at its session checkout, in the records lane (ruling 279) after the code "
                f"landing, byte for byte but for the redaction a header line discloses{saves_clause(rps)}. The door that reads this pull "
                f"request is recorded at the merge, in the hand's state file; none is named here in advance.\n\n"
                + (joint + "\n\n" if joint else ""))
    else:
        role = ("the signing door's report, the Landing-Basis's checker, so the commit holds the report its basis "
                "rests on (rule 38); the last maker's report, the claim that door read, is in its makers directory" if doors else
                "the last maker's report, the claim the signing door read; the signing door's report, which the "
                "basis rests on, is in its doors directory")
        from .texts import SAVED, record_facts
        held = record_facts(c, lane)["held"]
        body = (f"**What these files are.** {c.u['id']}: {c.u['title']}. This commit brings the code lane (ruling "
                f"279): {role}. "
                + (f"Of the {plural(len(lane['records']) + len(held), 'other report')} {SAVED}, {fmt(len(lane['records']))} "
                   f"follow in the records lane and {fmt(len(held))} named in the landing message {'is' if len(held) == 1 else 'are'} "
                   "not carried; the records lane comes in " if held else
                   f"The {plural(len(lane['records']), 'other report')} {SAVED} {'follows' if len(lane['records']) == 1 else 'follow'} "
                   "in the records lane, in ")
                + 
                f"{plural(len(lane['parts']), 'pull request')} after this one, each part with its own "
                f"`README-records-<k>.md` in the directory it writes.\n\n"
                f"**The unit's manifest.** Its digest, its signing door aside, is `{digest(c.m)}`: the dry run and the "
                "real run read a manifest with this digest, and `records` admits only a manifest that has it.\n\n")
        if doors and c.m["substance"]["checker_moves"].strip():
            from .texts import inline
            body += f"**The unit's checker moves, in the hand's words.** {inline(c.m['substance']['checker_moves'])}\n\n"
    src = listing(sorted({f"`{Path(r['rel']).parent}/`" for r in rps if not r.get("placeholder")}))
    body += (f"Each file is the hand's saved bytes but for the redaction its header line discloses, read from the file of "
             f"the same name at {src} in its checkout{saves_clause(rps)}.\n\n"
             if src else "")
    rule = ("**What a reader may conclude, and what not.** A door's report is a check by an agent that wrote none "
            "of what it read; its verdict covers what its heading says it read and is never a verdict on the "
            "landing commit, which the gate and CI judge. A maker's or an investigator's report is a claim, not a "
            "check. Every file is the hand's saved bytes, except that where its header line says so the engine wrote the "
            "account's home directory as `<HOME>`, as many times as that line gives (ruling 287, its one substitution); "
            "every other `<HOME>`, in a file with no such header or beyond that number, is the report's own text. The "
            "digest of the hand's file before that redaction stands in its own column. A verdict cell gives SAFE or REFUSED "
            f"only where the report's last line is exactly that word; otherwise it reads \"{IN_REPORT}\", and the file holds "
            "the report's own words" + (", but for a save's markers" if saves_clause(rps) else "") + ".\n")
    if saves_clause(rps):
        from .texts import ruling_line
        f320, l320 = ruling_line(c, 320)
        rule += (f"A file whose first two lines, or whose two lines after ruling 287's header line and an empty line, are "
                 f"a save's header (ruling 320, {f320}:{l320}) is the hand's save of a writer's report, each span its header "
                 "counts replaced, as the header states, by a marker naming how many characters it replaced; its row gives "
                 "that count and the writer's original report's sha256 as the header states them, and the header's first "
                 "line states that below its second line nothing is added or removed except by the markers that line "
                 "counts. The engine never compares a save with its original.\n")
    if g == "reviewer":
        rule += ("This directory holds an independent reviewer's report because its heading calls it an independent review "
                 "whose author wrote none of the candidate; such a review checks from outside the doors, and no landing's "
                 "basis rests on it.\n")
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
        readmes[f"{c.ed}/README.md"] = readme(c, doors, "door", lane=lane)
    readmes[f"{c.em}/README.md"] = readme(c, makers, "maker", lane=lane)
    wrote = put(c, w, code, readmes)
    sd = c.m["records"].get("signing_door")
    if sd and last_line((w / f"{c.ed}/{Path(sd['path']).name}").read_text(encoding="utf-8")) != "SAFE":
        refuse("the carried signing door's report does not end SAFE")
    return wrote


def records_part(c, w, lane, k: int) -> list:
    rps = lane["parts"][k - 1]
    readmes = {}
    for g in GROUPS:
        mine = [rp for rp in rps if group(rp) == g]
        if mine:
            readmes[f"{gdir(c, g)}/README-records-{k}.md"] = readme(c, mine, g, part=k, lane=lane)
    return put(c, w, rps, readmes)


# ---- the joint form: one records part carrying owed reports of several landed units ----------------
#: A joint part's limit: #355's diff, 576,097 bytes, a records part the CI door judged. `records --joint --limit` may
#: lower it, never raise it, and the door's cap bounds it as well.
JOINT_LIMIT = 576_097


def joint_note(u, rows, on) -> str:
    """The dated correction a joint part generates for unit `u` (a dict of its Ctx `c`, `lane` and the count its
    code lane's README on main gave, `landed`): which landed count it supersedes, and where this unit's lane stands."""
    c, lane = u["c"], u["lane"]
    before = sum(dest(c, rp) in on for rp in lane["records"])
    k = sum(1 for d in on for g in GROUPS if re.fullmatch(rf"{re.escape(gdir(c, g))}/README-records-\d+\.md", d))
    return (f"**A dated correction, {c.today}.** The code lane's README.md for {c.u['id']} on main gives its records lane "
            f"as {u['landed']} after the code landing" + (f", and {plural(k, 'README-records-<k>.md file')} on main name "
                                                         "parts of that count" if k else "")
            + f"; from {c.today} that count, wherever the code landing's texts give it, no longer counts every records pull "
            f"request of {c.u['id']}: this pull request is a joint part, and no count of the unit's own records-lane parts "
            f"includes it. Of its {plural(len(lane['records']), 'records-lane report')}, {fmt(before)} stood on main before "
            f"this part, {fmt(len(rows))} {'rides' if len(rows) == 1 else 'ride'} in it and "
            f"{fmt(len(lane['records']) - before - len(rows))} remain for a later part.")


def joint_readmes(part, on) -> list:
    """[(unit, its rows, {README path: text}, its dated correction)] for a joint part `part` ([(unit, report)]), units in
    their order: one `README-records-joint-<n>.md` in each directory the part writes, n one more than that directory holds
    on main."""
    out = []
    for u in [u for i, (u, _) in enumerate(part) if not any(u is x for x, _ in part[:i])]:
        c, rows = u["c"], [rp for x, rp in part if x is u]
        rd, note = {}, joint_note(u, rows, on)
        for g in GROUPS:
            mine = [rp for rp in rows if group(rp) == g]
            if mine:
                n = 1 + sum(d.startswith(f"{gdir(c, g)}/README-records-joint-") for d in on)
                rd[f"{gdir(c, g)}/README-records-joint-{n}.md"] = readme(c, mine, g, lane=u["lane"], joint=note)
        out.append((u, rows, rd, note))
    return out


def joint_bytes(part, on) -> int:
    """A joint part's diff, as `part_bytes` measures a part: its files, its READMEs and the log entry's reserve."""
    return (sum(newfile_diff(dest(u["c"], rp), carried_bytes(rp)) for u, rp in part) + RESERVE
            + sum(newfile_diff(p, t) for _, _, rd, _ in joint_readmes(part, on) for p, t in rd.items()))


def joint_plan(units, limit, on) -> list:
    """The joint part, deterministic: units in the order named, each one's owed reports (its lane rows whose `dest` is
    not in `on`, main's paths) in lane order, greedy under `limit` (the part closes at the first report that would take
    its diff over). A unit's owed reports stop before the first of them whose own part of the lane (`lanes`) holds a
    report over `limit` alone: that part is left whole to the one-manifest form or, if a joint part began that part,
    to a joint call whose limit admits it, and the joint part takes none of it.
    Sets each unit's `owed` and `stop` (the index in `owed` where its candidates end)."""
    cand = []
    for u in units:
        c, lane = u["c"], u["lane"]
        big = [p for p in lane["parts"] if any(joint_bytes([(u, rp)], on) > limit for rp in p)]
        u["owed"] = [rp for rp in lane["records"] if dest(c, rp) not in on]
        u["stop"] = next((i for i, rp in enumerate(u["owed"]) if any(rp is x for p in big for x in p)), len(u["owed"]))
        cand += [(u, rp) for rp in u["owed"][:u["stop"]]]
    part = []
    # ponytail: the part closes at the first report that would take it over (the lanes' own greedy) and fills no later
    # gap; first-fit over the rest packs tighter if the part count ever matters. Each step regenerates the part's READMEs
    # to size it, quadratic in its reports; keep each README's size per unit if a part ever holds hundreds.
    for x in cand:
        if part and joint_bytes(part + [x], on) > limit:
            break
        part.append(x)
    return part


def size_line(size: int, lane: dict, files: int, code=None) -> str:
    """The PR's diff against the hand's threshold under ruling 290, the size measured by the CI door's own rule
    (`diff_bytes`) after every write the PR makes. A records part over it with more than one file is a failed split;
    one file over it alone is let through, and is ruling 290's remainder only over the CI door's cap (door 7003's A5).
    The code PR over it refuses, naming the reports it carries and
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
    if size <= cap:                       # over the hand's threshold, under the cap: not ruling 290's remainder
        return head + ", over it with one file alone, which no split makes smaller, and within that cap"
    return (head + ", over it with one file alone: ruling 290's remainder — it may merge on a green oracle once two "
            "checkers who wrote none of it sign, with the CI door's inability to judge it recorded and never counted as an approval")
