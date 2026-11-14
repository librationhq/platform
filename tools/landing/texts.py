"""The five landing texts, generated: the message, the banner, the log entry and (from
`carry`) the two READMEs — every count, date, sha, path, carry sentence, register
number and door heading computed from git and the record at the real run. The hand
writes only the manifest's substance paragraphs, its cites' glosses and its
decisions; a door judges those and this module's output.

The facts the sentences read are measured in `facts`; the banner's wrap and the write are `write`'s.
"""
import re
import subprocess
from pathlib import Path

from . import fmt, last_line, listing, plural, refuse, sha256, show, tree_attr
from .carry import MARKER, VERDICT_WORDS, dest, group, guard_name, readme, saves_clause
from .manifest import QUOTED, hand, heading_number

#: The ceremony's own cites, made by every landing (rule 36 checks each on main at the base).
TEMPLATE_CITES = (("exchange/STANDING_AUTHORITY.md", 143, "**36 · "),
                  ("exchange/STANDING_AUTHORITY.md", 158, "**38 · "),
                  ("exchange/RULINGS_2026-09-12.md", 262, "## 13. "))
#: The rulings the generated texts name: ruling 13's conditions and the engine's own (2026-10-14).
ENGINE_RULINGS = {13, 278, 279, 286, 287, 290}
DESCRIPTOR = re.compile(r"\b(?:as|after) (?:maker|door)s? \d+(?:'s)? round[- ]\d+\w*(?:'s)? (?:left|leaves|cut)\b"
                        r"|\blast re-cut\b|\bthe landing package's last cut\b", re.I)


# ---- sentences ---------------------------------------------------------------------------------------
def numstat_list(f) -> str:
    st = {"A": "added, ", "M": "", "D": "deleted, "}
    return "; ".join(f"`{p}` ({st[s]}+{fmt(a)}{f' −{fmt(r)}' if r else ''})".replace(", )", ")") for p, s, a, r in f["numstat"])


def commits_sentence(c, f) -> str:
    s = (f"`{c.u['branch']}` at {c.tip} is {plural(f['commits'], 'commit')} over {c.base[:9]}, "
         f"{'none' if not f['merges'] else fmt(f['merges'])} a merge")
    if c.pred:
        s += (f": {fmt(f['pred_commits'])} to the predecessor's tip {c.pred[:9]}, onto which the unit was cut, "
              f"then the unit's own {fmt(f['own_commits'])}")
    who = f["coauthors"]
    s += ". Of the unit's own commits, " + listing([f"{fmt(n)} {'carries' if n == 1 else 'carry'} a Co-Authored-By trailer naming {k}"
                                                     if k != "no Co-Authored-By" else f"{fmt(n)} {'carries' if n == 1 else 'carry'} none"
                                                     for k, n in sorted(who.items(), key=lambda x: -x[1])]) + "."
    sp = f["split"]
    parts = [f"{fmt(sp[k])} {w}" for k, w in (("A", "added"), ("M", "modified"), ("D", "deleted")) if sp[k]]
    s += (f" Over {c.mb[:9]} the unit is {plural(f['files'], 'file')} ({listing(parts)}), +{fmt(f['ins'])} −{fmt(f['del'])} "
          f"(git diff --numstat --no-renames): {numstat_list(f)}.")
    return s


def migration_phrase(f) -> str:
    new = [Path(p).name for p in (f.get("new_migrations") or [])]
    if f.get("rekey"):
        new = [Path(f["rekey"][1]).name]
    if not new:
        return "no migration"
    return ("migration " if len(new) == 1 else "migrations ") + listing(new[i][:4] for i in range(len(new)))


def numbers_sentence(c, f) -> str:
    parts = []
    if f.get("entry_heading"):
        before = listing(f"{n} ({who})" for n, who in f.get("register_landings", []))
        parts.append(f"The register entry the branch heads \"{f['entry_heading'].split(' — ')[0]}\" lands as entry "
                     f"{f['entry']}, the next number in main's register at this base (ruling 286)"
                     + (f", after the provisional entries main reads in landing order as {before}" if before else ""))
    new = [f["rekey"][1]] if f.get("rekey") else (f.get("new_migrations") or [])
    last = f.get("main_last_mig")
    parts.append((f"it adds {migration_phrase(f)} ("
                  + listing(f"`{Path(p).name}`, sha256 `{f['mig_sha'][p]}`" for p in new) + ")"
                  + (f" after main's last, {last[0][:4]} ({last[1]})" if last else "")) if new else
                 f"it adds no migration" + (f", so {last[0][:4]} ({last[1]}) stays main's last" if last else ""))
    if f.get("always") is not None:
        mv = (f" (main's {f['main_always']} and the unit's {f['always'] - f['main_always']:+d})"
              if f.get("main_always") is not None and f["main_always"] != f["always"] else
              " (main's, unmoved)" if f.get("main_always") == f["always"] else "")
        parts.append(f"the comment-stripped ENABLE ALWAYS anchor is {f['always']}{mv} and the ENABLE ROW LEVEL SECURITY "
                     f"anchor {f['rls']}, each measured over the merged corpus by the tree's own stripper")
    if f.get("bound"):
        parts.append(f"of the {f['bound']} files `tools/stranger_sources.json` binds, it touches "
                     + (listing(f"`{x}`" for x in f["bound_touched"]) if f["bound_touched"] else "none") + " (ruling 123)")
    if f.get("settings"):
        st = f["settings"]
        parts.append(f"main's `{st['file']}` holds PS-1 to PS-{st['through']}, contiguous, so the unit's next number is free")
    appended = [q for q, fr in ((x["path"], x) for x in c.m["merge"]["file"]) if fr["strategy"] == "register-append"]
    if appended:
        parts.append(f"{listing('`' + q + '`' for q in appended)} {'keeps' if len(appended) == 1 else 'keep'} every earlier "
                     "line as written: the unit only appends")
    parts.append(witness_sentence(f))
    moved = [w for w, b in (("the stranger-source contract", f["contract"]), ("the capability ledger", f["ledger"])) if b]
    still = [w for w, b in (("the stranger-source contract", f["contract"]), ("the capability ledger", f["ledger"])) if not b]
    if moved:
        parts.append(f"it changes {listing(moved)}")
    if still:
        parts.append(f"it leaves {' and '.join(still)} as main has them" if len(still) == 2 else f"it does not change {still[0]}")
    parts.append(f"it moves the sealed paths {listing(f['sealed_moved'])}" if f["sealed_moved"] else "it moves no sealed path")
    s = "; ".join(parts) + "."
    return s[0].upper() + s[1:]


def merge_sentence(c, f) -> list:
    k = f["kinds"]
    out = [(f"The merge is `git merge-tree --merge-base={c.pred[:9]} HEAD {c.tip[:9]}`, read into the index: the "
            f"predecessor landed as one commit, so its tip {c.pred[:9]} is not an ancestor of main, and the merge meets "
            f"only what main and the unit each changed after it." if c.pred else
            f"The merge is `git merge --no-ff --no-commit {c.tip[:9]}`, then quit, so no merge state is left.")
           + " The gate's commit is one commit on main."]
    s = f"On this base {plural(len(k['tip']), 'branch-side file')} {'lands' if len(k['tip']) == 1 else 'land'} at the tip's blob"
    s += f" ({listing(f'`{x}`' for x in k['tip'])})" if k["tip"] else ""
    if k["clean"]:
        s += (f"; {plural(len(k['clean']), 'file')} changed on both sides {'merges' if len(k['clean']) == 1 else 'merge'} clean, "
              f"carrying both sides' patches line for line ({listing(f'`{x}`' for x in k['clean'])})")
    if k["deleted"]:
        s += f"; {plural(len(k['deleted']), 'file')} deleted at the tip {'is' if len(k['deleted']) == 1 else 'are'} absent ({listing(f'`{x}`' for x in k['deleted'])})"
    if k["resolved"]:
        s += (f"; {plural(len(k['resolved']), 'file')} {'is' if len(k['resolved']) == 1 else 'are'} resolved by one rule "
              "each, each asserting what it keeps and drops:")
    out.append(s + ("" if k["resolved"] else "."))
    out += [f"- {p}: {f['resolved'][p]};" for p in k["resolved"]]
    if k["resolved"]:
        out[-1] = out[-1][:-1] + "."
    return out


def by_agent(rps) -> list:
    key = lambda r: (r["agent"] or "", int(re.match(r"\d*", r["round"] or "0").group(0) or 0), r["round"] or "", r["name"])
    return sorted(rps, key=key)


#: The writer's kind, as a carried report that is not a door's is named where `door_line` says "door" (7003's B1).
WRITER = {"door": "door", "reviewer": "independent review", "investigator": "investigator", "maker": "maker"}


def door_line(c, rp, where) -> str:
    """A carried report by its opening heading (cut at 240 characters) and its last line, with its B headings quoted;
    a door's names its door, any other its writer's kind (`WRITER`)."""
    kind = WRITER.get(rp["kind"], "maker")
    who = ((f"{kind} {rp['agent']}, " if rp["agent"] else "" if kind == "door" else f"{kind}, ")
           + (f"round {rp['round']}" if rp["round"] else "its first read"))
    h = rp["heading"] if len(rp["heading"]) <= 240 else rp["heading"][:240].rsplit(" ", 1)[0] + " …"
    s = f"`{rp['name']}` ({who}), which opens \"{h}\": {rp['last']}"
    if rp["b"]:
        s += ", " + listing(f'"{b}"' for b in rp["b"])
    elif rp["last"] == "REFUSED":                 # 6459 R6, ruling 279: retold with what was measured, never refused
        s += NO_B
    return s + f" — {where}"


#: The B headings `carry.report` quotes: a bold run that begins with B and a number, then a full stop, or a dash and
#: words and then a full stop (the CI door's form).
B_HEAD = "`**B<n>.` or `**B<n> — <words>.`"
#: A carried report that ends REFUSED and holds no B heading: what the engine measured, and nothing about why.
NO_B = f", and it holds no {B_HEAD} heading for the engine to quote"


def record_facts(c, lane) -> dict:
    """What the message, the banner and the log entry count, measured once so the three cannot differ (6476 B3): the
    door reports carried (`doors`); the reports the manifest names not carried (`held`), the door reports among them
    (by name, the rule `carry.report` classes a door by) and those whose last line is REFUSED (a held report's only
    byte read, and only to test it); each carried door report that ends REFUSED with no B heading (`bare`, retold in
    the doors list and the banner, never refused: 6459 R6); and each carried report that is not a door's (an independent
    review's, an investigator's or a maker's) and ends REFUSED (`others`, B heading or not), which the message gives its
    own line after the doors list and the banner retells (7003's B1)."""
    nc = c.m["records"]["not_carried"]
    held = [Path(x["path"]).name for x in nc]
    return {"doors": by_agent(r for r in lane["code"] + lane["records"] if r["kind"] == "door"), "held": held,
            "held_doors": [n for n in held if n.startswith("DOOR-")],
            "held_refused": [Path(x["path"]).name for x in nc if (c.hand / x["path"]).is_file()
                             and last_line((c.hand / x["path"]).read_text(encoding="utf-8")) == "REFUSED"],
            "bare": [r["name"] for r in lane["code"] + lane["records"] if r["kind"] == "door" and r["last"] == "REFUSED"
                     and not r["b"]],
            "others": [r for r in lane["code"] + lane["records"] if r["kind"] != "door" and r["last"] == "REFUSED"]}


#: Whom every generated count of reports counts (doors 6571 A1, 6587 A1, 6588 A1): the reports the hand saved and the
#: manifest names, carried or not, as of the landing commit. A report written after that commit (the CI door's review
#: of this pull request, any later door) is outside every count, and the doors count says so in words; a CI door's
#: review of an earlier pull request, carried, is counted like any other carried report (door 7003's A1).
SAVED = "the hand saved and this manifest names as of this commit"
LATER = "a report written after this commit, such as the CI door's review of this pull request, is not counted"


#: The room a word has on a banner line: the wrap's 78 columns less the "> " that opens each line (`write.fill`).
ROOM = 76


def placed(ds, v) -> str:
    """A carried door report's ending as the banner gives it: a verdict word of `VERDICT_WORDS` as it is, any other
    inside quotation marks, which the wrap never alters (`write.wrap_banner`), so the banner's lines, each with its "> "
    taken off and joined by one space, hold the ending character for character. An ending the banner cannot place so
    refuses, naming its reports: one holding a straight double quotation mark (`"`), one that is empty or holds
    whitespace other than single spaces between words or an ASCII control character, and one holding a word longer than
    a banner line."""
    if v in VERDICT_WORDS:
        return v
    names = listing(f"`{r['name']}`" for r in ds if r["last"] == v)
    if '"' in v:
        refuse(f"the banner cannot quote the last line of {names} unaltered: it holds a quotation mark")
    if not v or v != " ".join(v.split()) or any(ord(ch) < 32 or ord(ch) == 127 for ch in v):
        refuse(f"the banner cannot give the last line of {names} unaltered: it is empty, or holds a control character or "
               "whitespace other than single spaces between words, which the wrap would change")
    # ponytail: each word with its quotation mark and stop measured alone; two words the wrap glues to keep a line from
    # opening with a marker can still pass ROOM, and the wrap refuses those in its own words (a pair-wise bound if needed)
    if max(len(w) for w in f'"{v}".'.split()) > ROOM:
        refuse(f"the banner cannot give the last line of {names} unaltered: it holds a word longer than a banner line")
    return f'"{v}"'


def door_count(fx, banner=False) -> str:
    """The doors count, naming its population: the door reports carried, of the door reports the hand saved and the
    manifest names as of the landing commit (carried or not; a report written after the commit is not counted, and the
    words say so). The verdicts count the carried door reports only, and say so (6588 A2). Each held report that ends
    REFUSED is named as not quoted, and where a door report is held the words say that no other ending of a held door
    report is given; each carried door report ending REFUSED with no B heading (`bare`) is named as retold, which the
    doors list and the banner do. A carried report that is not a door's is not in this count (`others`). The banner
    gives each ending as `placed` does; the message gives it as it is, and the message is not wrapped."""
    n, ds = len(fx["doors"]), fx["doors"]
    verdicts = listing(f"{fmt(sum(r['last'] == v for r in ds))} ending {placed(ds, v) if banner else v}"
                       for v in sorted({r["last"] for r in ds}))
    on = plural(n + len(fx["held_doors"]), "door report")
    s = (f"{plural(n, 'carried door report')} read it, of the {on} {SAVED} ({LATER}); of the carried, {verdicts}" if banner
         else f"{plural(n, 'door report')} carried, of the {on} {SAVED} ({LATER}); of the carried, {verdicts}")
    h, b = fx["held_refused"], fx["bare"]
    if h:
        s += f"; {listing(f'`{x}`' for x in h)}, not carried, {'ends' if len(h) == 1 else 'end'} REFUSED and {'is' if len(h) == 1 else 'are'} not quoted"
    if fx["held_doors"]:        # a held report's last line is read only to test it for REFUSED (`record_facts`)
        s += "; a held door report's ending is given only where it is REFUSED, the one test made of its last line"
    if b:
        s += f"; {listing(f'`{x}`' for x in b)} {'ends' if len(b) == 1 else 'end'} REFUSED with no {B_HEAD} heading, retold by heading and last line"
    return s


def refusal_sentence(c, lane) -> str:
    """The log entry's sentence on the law list and the refusals, true of the record. The law list carries, each with
    its line, every ruling the engine's own words cite: `named_rulings` sets quotations and pasted headings aside, so a
    ruling named only inside a report's quoted heading is not listed, and the sentence says so. Then the refusals, every
    carried report that ends REFUSED named, of any kind, as the message tells it: when none does it says that plainly;
    each one holding a B heading (`B_HEAD`) is named as quoted in its writer's own words; each one holding none is named
    as retold by its heading and last line; a not-carried report ending REFUSED is named, never quoted."""
    fx = record_facts(c, lane)
    told = [r for r in fx["doors"] if r["last"] == "REFUSED"] + fx["others"]
    quoted, bare, held = [r["name"] for r in told if r["b"]], [r["name"] for r in told if not r["b"]], fx["held_refused"]
    s = ("The landing message lists, each with its line, every ruling its own words cite (one named only inside a "
         "quotation or a pasted heading is not listed)")
    if not any(r["last"] == "REFUSED" for r in lane["code"] + lane["records"]):
        s += "; no carried report ends REFUSED"
    if quoted:
        s += (f"; it quotes in its writer's own words each carried report's refusal that holds a {B_HEAD} heading, "
              + listing(f"`{n}`" for n in quoted))
    if bare:
        s += (f"; {listing(f'`{n}`' for n in bare)} {'ends' if len(bare) == 1 else 'end'} REFUSED with no {B_HEAD} heading, "
              "retold by heading and last line")
    if held:
        s += f"; {listing(f'`{n}`' for n in held)}, not carried, {'ends' if len(held) == 1 else 'end'} REFUSED and {'is' if len(held) == 1 else 'are'} not quoted"
    return s + "."


def where(c, lane, rp) -> str:
    if any(rp is x for x in lane["code"]):
        return f"carried in this commit at {dest(c, rp)}"
    k = next(i for i, part in enumerate(lane["parts"], 1) if any(rp is x for x in part))
    return f"in the records lane, part {k}"


def lane_counts(c, lane, names_=False) -> str:
    """The two lanes counted: the files this commit carries, then the records lane's reports, door and maker or
    investigator, counted against the other reports the hand saved and the manifest names as of the landing commit
    (`SAVED`), and its parts with their counts (each part's files named when `names_`)."""
    code, rec = lane["code"], lane["records"]
    dd, dr = sum(group(r) == "door" for r in rec), sum(group(r) == "reviewer" for r in rec)
    dm = len(rec) - dd - dr
    rv = lambda n: f", {fmt(n)} independent review" if n else ""      # named only when the lane has one (6332 B1)
    # the lane's kinds: an independent review counted last, after the makers, when the lane has one (6332 B1)
    kinds = f"{fmt(dd)} door" + (f", {fmt(dm)} maker or investigator and {fmt(dr)} independent review" if dr
                                 else f" and {fmt(dm)} maker or investigator")
    readmes = (1 if any(r["kind"] == "door" for r in code) else 0) + 1
    src = listing(sorted({f"`{Path(r['rel']).parent}/`" for r in code + rec if not r.get("placeholder")}))

    def part(i, p):
        rw = [r for r in p if group(r) == "reviewer"]
        mk = [r for r in p if group(r) == "maker"]
        return (f"part {i}, {plural(len(p), 'file')} ({fmt(len(p) - len(mk) - len(rw))} door"
                + rv(len(rw)) + (": " + listing(f"`{r['name']}`" for r in rw) if names_ and rw else "")
                + f", {fmt(len(mk))} maker or investigator"
                + (": " + listing(f"`{r['name']}`" for r in mk) if names_ and mk else "") + ")")
    final = next(r for r in code if r["kind"] != "door" and r["rel"] == c.m["records"]["final_maker"]["path"])
    held = record_facts(c, lane)["held"]
    return (f"This commit carries {plural(len(code) + readmes, 'file')} under rule 38 (exchange/STANDING_AUTHORITY.md:158), "
            f"ruling 279's two reports: the signing door's, `{code[0]['name']}`, the checker the Landing-Basis rests on; "
            f"the final maker's, `{final['name']}`, the claim that door read; and a generated README.md in {c.ed}/"
            + (f" and in {c.em}/" if readmes == 2 else "") + ". The records lane (ruling 279) carries "
            + (f"{plural(len(rec), 'report')}, {kinds}, of the {fmt(len(rec) + len(held))} other reports {SAVED}, in " if held
               else f"the other {plural(len(rec), 'report')} {SAVED}, {kinds}, in ")
            + 
            f"{plural(len(lane['parts']), 'pull request')} after this one, each part under the hand's {fmt(lane['limit'])}-byte "
            f"threshold under ruling 290 unless it is one file over it alone (the CI door's cap is {fmt(lane['cap'])}): "
            + "; ".join(part(i, p) for i, p in enumerate(lane["parts"], 1))
            + f". Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the "
              f"file of the same name at {src} in its checkout" + saves_clause(code + rec) + ".")


def redaction_sentence(lane) -> str:
    hit = [r for r in lane["code"] + lane["records"] if r["subs"]]
    if not hit:
        return "No carried record contains the home path of the account."
    return (f"{plural(len(hit), 'carried record')} had the account's home directory written as `<HOME>` at carry "
            f"({plural(sum(r['subs'] for r in hit), 'substitution')} in all; ruling 287, its one substitution), each "
            "saying so in a header line, its README pinning the original's sha256.")


def substitution_sentence(c, lane) -> str:
    """Beside `redaction_sentence`, over the same population at each of its sites: how many carried reports are saves
    marking withheld spans and how many spans they withhold in all, read from each save's header (`carry.report`).
    Ruling 320 is named, with its line on main, only when there is one; with none the sentence names no ruling."""
    hit = [r for r in lane["code"] + lane["records"] if r["withheld"]]
    if not hit:
        return "No carried report is a save with withheld spans."
    f320, l320 = ruling_line(c, 320)
    return (f"{plural(len(hit), 'carried report')} {'is a save' if len(hit) == 1 else 'are saves'} marking withheld "
            f"spans under ruling 320 ({f320}:{l320}), withholding {plural(sum(r['withheld'] for r in hit), 'span')} "
            "in all: as each save's header states, each span was replaced, before the hand saved the file, by a marker "
            "naming how many characters it replaced, the header giving the count and the writer's original report's "
            "sha256, which its README row repeats; the engine never compares a save with its original, and a marker in a "
            "quoted heading or last line stands where a span was withheld.")


def not_carried(c) -> str:
    nc = c.m["records"]["not_carried"]
    if not nc:
        return f"Every report {SAVED} is carried, in one lane or the other."
    return "Not carried: " + "; ".join(f"{x['path']}, {x['why']}" for x in nc) + "."


#: Each named by reference, never his words reworded (ruling 241): ruling 13 by its conditions, not its sentence.
ENGINE_GLOSS = {13: "its three conditions for a landing", 278: "the landing engine", 279: "two evidence lanes",
                286: "the register's number generated at landing", 287: "the account's home directory masked at carry",
                290: "records pull requests split by size for the CI door",
                320: "a held report carried with each withheld span replaced by a marker"}


#: The records lane's basis, in the engine's own words (ruling 241 (exchange/RULINGS_2026-10-11.md:29): a ruling is cited, never quoted).
RECORDS_STATEMENT = "the code pull request takes two reports, and every other report follows in a records pull request"


def ruling_line(c, n):
    from .facts import rulings
    at = rulings(c).get(n)
    if not at:
        refuse(f"the generated texts name ruling {n}, which no rulings file on main heads (rule 36)")
    return at


def basis_value(c, f, records=False) -> str:
    if records:          # the records lane's basis: ruling 279 by number and line, in the engine's own words; ruling 13's
        file, line = ruling_line(c, 279)        # generic form; no door named, and no word of the ruling's line quoted
        f13, l13 = ruling_line(c, 13)
        date = re.search(r"RULINGS_(\d{4}-\d{2}-\d{2})", file).group(1)
        return (f"founder {date} · ruling 279 ({file}:{line}): {RECORDS_STATEMENT} · meeting ruling 13 ({f13}:{l13}) "
                "three ways: the suite green, a checker that wrote none of it signs at this pull request, and this basis in "
                "the commit")
    b = c.m["basis"]
    sd = c.lanes_all[0]                   # the code lane's first report: the signing door's (a placeholder at dry)
    f13, l13 = ruling_line(c, 13)
    cond = (f"meeting ruling 13 ({f13}:{l13}) three ways: the oracle's verdict in the gate's capture and in CI; "
            f"a checker that wrote none of it signed, door {sd['agent']}'s report, `{sd['name']}`, SAFE, in this commit; "
            "and the basis declared here")
    if b["kind"] == "unattended":
        return f"unattended · {b.get('gloss', '')} · {cond}".replace(" ·  · ", " · ")
    s = f"founder {b['date']} · ruling {b['ruling']} ({b['cite']}): {b['statement']}"      # the engine's words, bare
    if b.get("under"):
        shas = sorted({x.split(":")[0] for x in b.get("under_cites", [])})
        on = "; ".join(f"{x} on main at sha256 {sha256(show(c.clone, 'HEAD', x) or '')[:16]}…" for x in shas)
        s += f" · landed under {b['under']} ({listing(b.get('under_cites', []))}; {on})"
    return s + " · " + cond


#: One Co-Authored-By value as the Codex derivation admits it: one `<address>` span, one `@` inside it, no space, no
#: other angle bracket anywhere in the value.
ONE_ADDRESS = re.compile(r"[^<>]*<([^<>\s@]+@[^<>\s@]+)>[^<>]*")
CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")


def history_address(repo, head) -> str:
    """The Codex hand's co-author address, read from main's own ancestry at `head`: over every commit whose trailers,
    as git's parser reads them (keys compared lowercased, as evals/check_landing.py compares them), include a
    `Codex-Session` key, the address inside each Co-Authored-By value; exactly one distinct address, or a refusal.
    Replace refs are ignored (`--no-replace-objects`); a shallow clone, a graft file, an unreadable `head`, a git
    error and a value that is not one address refuse. No refusal names the value."""
    def read(*args) -> bytes:
        p = subprocess.run(["git", "--no-replace-objects", "-C", str(repo), *args], capture_output=True)
        if p.returncode:
            refuse(f"the Codex co-author is read from main's history, and `git {args[0]}` exited {p.returncode}; "
                   "0 distinct addresses read")
        return p.stdout
    if read("rev-parse", "--is-shallow-repository").strip() != b"false":
        refuse("the Codex co-author is read from main's whole history, and this clone is shallow; 0 distinct addresses read")
    if Path(repo, read("rev-parse", "--git-path", "info/grafts").decode().strip()).exists():
        refuse("the Codex co-author is read from main's history as committed, and this clone carries a graft file; "
               "0 distinct addresses read")
    if not head or subprocess.run(["git", "--no-replace-objects", "-C", str(repo), "rev-parse", "--verify", "--quiet", f"{head}^{{commit}}"],
                                  capture_output=True).returncode:
        refuse("the Codex co-author is read from main's history, and main's head is not a commit in this clone; "
               "0 distinct addresses read")
    try:
        log = read("log", "--no-show-signature", "--format=%x00%(trailers:only,unfold)", head).decode("utf-8")
    except UnicodeDecodeError:
        refuse("the Codex co-author is read from main's history, and a commit's trailers are not UTF-8; "
               "0 distinct addresses read")
    found, bad = set(), 0
    for block in log.split("\x00")[1:]:
        pairs = [(k.strip().lower(), v.strip()) for k, v in (ln.split(":", 1) for ln in block.splitlines() if ":" in ln)]
        if not any(k == "codex-session" for k, _ in pairs):
            continue
        for v in (v for k, v in pairs if k == "co-authored-by"):
            one = ONE_ADDRESS.fullmatch(v)
            if one and not CONTROL.search(v):
                found.add(one.group(1))
            else:
                bad += 1
    if bad:
        refuse(f"main's history holds {plural(bad, 'Co-Authored-By value')} on Codex-Session commits that "
               f"{'is' if bad == 1 else 'are'} not one <address>; {plural(len(found), 'distinct address', 'distinct addresses')} read beside "
               f"{'it' if bad == 1 else 'them'}")
    if len(found) != 1:
        refuse(f"main's Codex-Session commits carry {plural(len(found), 'distinct co-author address', 'distinct co-author addresses')}, not one")
    return found.pop()


def codex_address(c) -> str:
    """`history_address` of the landing's clone at main (`c.head`), read once per landing."""
    if getattr(c, "codex_addr", None) is None:
        c.codex_addr = history_address(c.clone, c.head)
    return c.codex_addr


def codex_line(c) -> str:
    """The Codex message's last line: the manifest's co-author (`Codex`, by `manifest.load`) and history's address."""
    return f"Co-Authored-By: {c.m['basis']['co_author']} <{codex_address(c)}>"


def trailers(c, f, records=False) -> str:
    if hand(c.m) == "codex":
        return f"Landing-Basis: {basis_value(c, f, records)}\nCodex-Session: {c.m['basis']['session']}\n{codex_line(c)}\n"
    addr = sorted(a.decode() for _, a in tree_attr(c.clone, "packages/spine/tests/test_fictional_register.py", "_COMMIT_TRAILER"))[0]
    return (f"Landing-Basis: {basis_value(c, f, records)}\nClaude-Session: {c.m['basis']['session']}\n"
            f"Co-Authored-By: {c.m['basis']['co_author']} <{addr}>\n")


def guarded(c, msg: str) -> str:
    """The landing message as the person-data guard reads it (`carry.guard`): a Claude manifest's whole; a Codex
    manifest's without its last line when, and only when, that line is exactly `codex_line`, the one line this pass
    wrote from history, so the address anywhere else in the message is read as every other byte is."""
    if hand(c.m) != "codex":
        return msg
    tail = "\n" + codex_line(c) + "\n"
    return msg[:-len(tail) + 1] if msg.endswith(tail) else msg


def bullets(text) -> list:
    return [ln for ln in text.strip().split("\n") if ln.strip()]


def inline(text) -> str:
    """A paragraph with list lines, as one paragraph: the items joined by semicolons, the list closed by a period."""
    out, in_list = "", False
    for ln in bullets(text):
        if ln.startswith("- "):
            out += ("; " if in_list else " ") + ln[2:].rstrip(" ;.")
            in_list = True
        else:
            out += ("." if in_list else "") + " " + ln
            in_list = False
    s = (out + ("." if in_list else "")).strip()
    s = s[:1].upper() + s[1:]
    return s if not s or s.endswith((".", ".\"", ".”", ".)", ".**\"")) else s + "."


def invariants(f) -> str:
    """What the landing does not move, computed: each clause stated only where the staged set bears it out."""
    no = [w for w, moved in (("sealed path", f["sealed_moved"]), ("migration", f.get("new_migrations") or f.get("rekey")),
                             ("stranger-source binding", f["contract"]), ("capability-ledger row", f["ledger"])) if not moved]
    return f"It moves {listing('no ' + w for w in no)}." if no else ""


#: A decision's id: an advisory's, a capital A or R and a number, the shape of every decision id the manifests in
#: tools/landing/manifests/ hold at this commit. An id made of a report's words would print a held report's words; a B id would print a
#: blocking finding under a head that calls each row an advisory. Both refuse, on every route.
ADVISORY_ID = re.compile(r"[AR][1-9][0-9]?")

#: A decision whose door's report is held: the engine's own clause, printed in place of any word of that report (root's
#: E8). It names "Not carried", a word the field rule refuses in a typed disposition, so no typed line can end with it.
HELD = "its report is held from the record (named under Not carried), so no words of it are quoted"


def advisories(c, lane) -> list:
    """Each decision, its advisory headings pasted from its door's report where that report is carried in a lane or
    is on main, never typed; a decision that names a file prints the door and round that file's own name gives
    (`carry.door_of`), and a typed one that differs refuses. A decision whose door's report is named under
    `[records].not_carried` prints its door, round, id or ids and disposition and the engine's own clause that the report
    is held, and no words of that report (root's E8): the held bytes are read only to test that each id heads an
    advisory there. A decision whose report is neither carried, held nor on main refuses, and so does one whose id is
    not an advisory id (`ADVISORY_ID`), before the decision's route reads its report."""
    from .carry import door_of
    carried = lane["code"] + lane["records"]
    held = [x["path"] for x in c.m["records"]["not_carried"]]
    heading_of = lambda text: next((ln.lstrip("#").strip() for ln in text.split("\n")[1:] if ln.strip()), "")
    out = []
    for d in c.m["decisions"]:
        ids = re.split(r",\s*|\s+and\s+", str(d["id"]))
        if not all(ADVISORY_ID.fullmatch(i) for i in ids):     # checked before the decision's route reads its report
            refuse(f"door {d['door']}'s round-{d['round']} decision names an id that is not an advisory id (a capital A or "
                   "R and a number from 1 to 99 with no leading zero), so it is not printed")
        hold = False
        if d.get("file"):
            on_main = show(c.clone, "HEAD", d["file"])
            in_hand = (c.hand / d["file"]).read_text(encoding="utf-8") if (c.hand / d["file"]).is_file() else None
            hold = d["file"] in held                     # a held report wins over every other source (decision F)
            text = in_hand if hold else on_main or in_hand
            if text is None:
                refuse(f"the decision names {d['file']}, which neither main nor the hand's checkout holds")
            agent, rnd = door_of(Path(d["file"]).name, heading_of(text))
            said = lambda a, r: (f"door {a}" if str(a).isdigit() else str(a)) + f"'s round {r}"
            if agent is None or (str(agent), rnd or "1") != (str(d["door"]), str(d["round"])):
                refuse(f"the decision names {d['file']}, whose own name says "
                       + (said(agent, rnd or "1") if agent else "no door") + f", not {said(d['door'], d['round'])}")
            if not hold and not on_main and not any(r["rel"] == d["file"] for r in carried):
                refuse(f"the decision names {d['file']}, which is neither carried in a lane, named as not carried, nor on "
                       "main: carry it, or name it under [records].not_carried as held")
        else:
            rp = next((r for r in carried if r["agent"] == str(d["door"]) and (r["round"] or "1") == str(d["round"])), None)
            text = rp["body"] if rp else None
            if rp is None:                               # the held route: found as the lane route finds a report
                for x in held:
                    t = (c.hand / x).read_text(encoding="utf-8")
                    agent, rnd = door_of(Path(x).name, heading_of(t))
                    if (str(agent), rnd or "1") == (str(d["door"]), str(d["round"])):
                        text, hold = t, True
                        break
            if text is None:
                refuse(f"no report of door {d['door']}'s round {d['round']} is carried in a lane or named under "
                       "[records].not_carried: carry it, or name it there as held")
        heads = []
        for i in ids:
            hit = re.search(rf"^(?:[-*]\s+)?(\*\*{re.escape(i)}\.(?:(?!\n\s*\n).)*?\*\*)", text, re.M | re.S)
            if not hit:
                refuse(f"door {d['door']}'s round-{d['round']} report holds no heading {i}")
            heads.append(" ".join(hit.group(1).split()))
        who = f"door {d['door']}'s" if isinstance(d["door"], int) else f"{d['door']}'s"
        on = ""
        if d.get("cite"):                # the ruling it rests on: its number generated from the cited line on main
            f, _, n = str(d["cite"]).partition(":")
            on = f" (ruling {heading_number(((show(c.clone, 'HEAD', f) or '').split(chr(10)) + [''] * int(n))[int(n) - 1])}, {d['cite']})"
        if hold:
            out.append(f"- {who} round-{d['round']} {listing(ids)}: {d['disposition']}{on}; {HELD}")
        else:
            out.append(f"- {who} round-{d['round']} " + listing(f'"{h}"' for h in heads) + f": {d['disposition']}{on}")
    return out


def witness_sentence(f) -> str:
    """Per module, the unit counted named: `def test_` in Python; `it(`/`test(` calls and `.each(` tables in TypeScript."""
    w = f.get("witnesses") or []
    if not w:
        return "it adds no test definition"

    def one(p, n, t, tn=0, tt=0):
        if not p.endswith((".ts", ".tsx", ".js", ".jsx")):
            return f"{fmt(n)} `def test_` in module `{p}` ({fmt(n)} of the module's {fmt(t)})"
        each = f" and {plural(tn, '`.each` table')}" if tn else ""
        return (f"{fmt(n)} `it(` or `test(` {'call' if n == 1 else 'calls'}{each} in module `{p}` (of the module's "
                f"{plural(t, 'call')} and {plural(tt, '`.each` table')})")
    return "the witnesses it adds: " + listing(one(*x) for x in w)


def law_list(c, named: set) -> list:
    """Every ruling the texts name, each with its line on main at the base: the manifest's cites first, in its order,
    then the engine's own; then rules 36 and 38."""
    rows, done = [], set()
    for x in c.m["basis"].get("cites", []):
        n = x.get("_ruling")
        place = f"{x['file']}:{x['line']}"
        if x.get("at") == "hand":
            place += ", in the hand's checkout; main's copy " + {"absent": "does not hold that file",
                                                                 "carries": "already carries that line"}.get(x.get("_main"), "holds " + str(x.get("_main")))
        rows.append(f"- {('ruling ' + str(n) + ', ') if n else ''}{x['what']} ({place});")
        done.add(n)
    for n in sorted(named - done):
        file, line = ruling_line(c, n)
        rows.append(f"- ruling {n}, {ENGINE_GLOSS.get(n, 'as its line says')} ({file}:{line});")
    rows += ["- rule 36, a ruling citable only from an artifact on main at the base (exchange/STANDING_AUTHORITY.md:143);",
             "- rule 38, the records carried (exchange/STANDING_AUTHORITY.md:158)."]
    return rows


def named_rulings(texts_: list, lane) -> set:
    """The rulings the engine's own words name (quotations and pasted headings set aside)."""
    from .manifest import QUOTED, RULING_REF
    out = set()
    for t in texts_:
        own = QUOTED.sub(" ", unquoted(t, lane))
        for ref in RULING_REF.finditer(own):
            out.update(int(n) for n in re.findall(r"\d+", ref.group(1)))
    return out


# ---- the five texts --------------------------------------------------------------------------------
def message(c, f, lane, law=None) -> str:
    u, s = c.u, c.m["substance"]
    fx = record_facts(c, lane)
    doors = fx["doors"]
    out = [f"land: {u['title']} — {u['id']} (rulings {u['rulings']})", "",
           f"{u['id']} lands as a merged state. " + "\n".join(bullets(s["what_it_is"])), "",
           "What it does not do, in the hand's words:", *bullets(s["what_it_does_not_do"]), ""]
    if s["checker_moves"].strip():
        out += ["The checker moves, in the hand's words:", *bullets(s["checker_moves"]), ""]
    out += [f"What changes. {commits_sentence(c, f)} This landing's base is main at {f['head'][:9]}.", "",
            *merge_sentence(c, f)]
    if s["merge_note"].strip():
        out += ["", "The merge, in the hand's words:", *bullets(s["merge_note"])]
    out += ["", f"The numbers. {numbers_sentence(c, f)}", "",
            "The law the unit is built to, each ruling with its line, on main at this landing's base unless its row says "
            "otherwise "
            "(rule 36, exchange/STANDING_AUTHORITY.md:143):", *(law or ["__LAW__"]), "",
            f"The doors. {door_count(fx)}. Each carried door report, by its opening heading (cut at 240 characters) and "
            f"its last line, with any {B_HEAD} heading it holds, a home path in any of them written `<HOME>`:",
            *[f"- {door_line(c, r, where(c, lane, r))};" for r in doors], "",
            *([f"Each carried report that is not a door's and ends REFUSED, by its writer's kind, its opening heading "
               f"(cut at 240 characters) and its last line, with any {B_HEAD} heading it holds, a home path in any of "
               "them written `<HOME>`:",
               *[f"- {door_line(c, r, where(c, lane, r))};" for r in fx["others"]], ""] if fx["others"] else []),
            f"The records. {lane_counts(c, lane, names_=True)} {redaction_sentence(lane)} {substitution_sentence(c, lane)} "
            f"{not_carried(c)} The commit carries the "
            f"{plural(f['files'], 'branch-side path')}, these {plural(len(lane['code']) + carried_readmes(lane), 'record')}, fix_plan.md and "
            f"session/HANDOFF_LOG.md. A maker's or an investigator's report is a claim, not a check.", ""]
    if c.m["decisions"]:
        adv = advisories(c, lane)
        h = sum(a.endswith(HELD) for a in adv)
        k = len(adv) - h
        if not h:
            head = "The advisories the manifest decides, each in its door's own heading (the rest stand in those reports):"
        else:                            # root's E8: which rows quote their door's heading and which name an id only
            head = "The advisories the manifest decides: " + "; ".join(
                ([f"{plural(k, 'row')} {'quotes its' if k == 1 else 'quote their'} door's own heading, the rest of that "
                  "door's advisories standing in its report"] if k else [])
                + [f"{plural(h, 'row')} {'names its id' if h == 1 else 'name their ids'} only, "
                   f"{'its' if h == 1 else 'each'} door's report being held from the record"]) + ":"
        out += [head, *adv, ""]
    rev = " ".join(bullets(s["revert"]))
    out += [" ".join(x for x in ("What does not change.", " ".join(bullets(s["what_does_not_change"])), invariants(f)) if x), "",
            "The oracle's verdict is not this message's.", "",
            f"Reversal: Open a reviewed reversal PR for {u['id']}, reversing the coupled {listing(change_classes(c, f))} changes together."
            + (f" Scope, in the hand's words: {rev.rstrip('.')}." if rev else "")
            + (" Keep necessary migration effects in the same PR; migration files are immutable, so correct applied effects "
               "with an appropriate forward migration." if f.get("new_migrations") or f.get("rekey") else "")
            + (f" Preserve the historical register entry {f['entry']} and its landing note."
               if f.get("entry_heading") else " This landing adds no register entry; retain existing register history.")
            + " Preserve the carried reports and their README records, all fix_plan.md banner history and "
              "session/HANDOFF_LOG.md session-log history. Append a dated reversal account pointing back to the original landing"
            + (" and its register entry" if f.get("entry_heading") else "")
            + ", recording its scope, its reason, its authority and the independent review behind it. Correct records-only "
              "parts by dated "
              "correction or supersession, retaining their original reports and log history.", "",
            trailers(c, f).rstrip("\n")]
    return "\n".join(out) + "\n"


#: A test's path: a changed one is a checker move, an added one the unit's own witness (6332 A1).
TEST_PATH = re.compile(r"(^|/)tests?/|(^|/)test_[^/]*\.py$|\.test\.[jt]sx?$")


def change_classes(c, f) -> list:
    """The classes of change the unit has, measured: functional always; product when it changes a path under
    packages/, web/ or db/ that is not a test; checker when it changes evals/, a workflow or an existing test, or its
    checker moves name one (anything but empty or "none")."""
    # ponytail: three product roots and a test-path shape; a classification the tree declares if it grows new roots
    moves = c.m["substance"]["checker_moves"].strip()
    product = any(p.startswith(("packages/", "web/", "db/")) and not TEST_PATH.search(p) for p, *_ in f["numstat"])
    checker = (any(p.startswith(("evals/", ".github/workflows/")) or (TEST_PATH.search(p) and st != "A")
                   for p, st, *_ in f["numstat"]) or bool(moves) and not re.match(r"^\W*none\b", moves, re.I))
    return ["functional"] + (["product"] if product else []) + (["checker"] if checker else [])


def carried_readmes(lane) -> int:
    return (1 if any(r["kind"] == "door" for r in lane["code"]) else 0) + 1


def banner_text(c, f, lane) -> str:
    """The banner: the unit in the hand's words, the numbers, the merged state, the doors counted against the door
    reports the hand saved and the manifest names (`door_count`), each carried report that ends REFUSED retold, a door's
    or any other's (`others`), and the two lanes counted. It names a file only to retell a carried report ending
    REFUSED or to say a held report is not carried, never the signing door's report, so it is the same bytes at `dry`
    and at `run` (its wrap enters the PACKAGE digest). A door report's last line that `placed` quotes refuses unless the
    banner's quotation marks, read as the wrap reads them, pair as written around it."""
    u, s = c.u, c.m["substance"]
    tag = f"{u['id']}, {u['ruling_tag']}" if u.get("ruling_tag") else u["id"]
    fx = record_facts(c, lane)
    doors, held = fx["doors"], fx["held"]
    refused = [r for r in doors if r["last"] == "REFUSED"] + fx["others"]
    k = f["kinds"]
    t = [f"**⟢ {c.today} · {u['title'].upper()} ({tag}).**",
         "WHAT IT IS, IN THE HAND'S WORDS.", inline(s["what_it_is"]),
         "WHAT IT DOES NOT DO, IN THE HAND'S WORDS.", inline(s["what_it_does_not_do"])]
    if s["checker_moves"].strip():
        t += ["THE CHECKER MOVES, IN THE HAND'S WORDS.", inline(s["checker_moves"])]
    t += ["THE NUMBERS.", f"The branch `{u['branch']}` at `{c.tip[:9]}` is {plural(f.get('own_commits', f['commits']), 'commit')} "
          f"over `{c.mb[:9]}`: {plural(f['files'], 'file')}, +{fmt(f['ins'])} −{fmt(f['del'])}.", numbers_sentence(c, f),
          "A MERGED STATE.", f"This landing is main at its base merged with `{u['branch']}` at `{c.tip[:9]}`: "
          f"{plural(len(k['tip']), 'file')} at the tip's blob, {plural(len(k['clean']), 'clean merge')} carrying both sides' "
          f"patches, and {plural(len(k['resolved']), 'resolved file')}"
          + (": " + "; ".join(f"`{p}`, {f['resolved'][p]}" for p in k["resolved"]) if k["resolved"] else "") + "."]
    if s["merge_note"].strip():
        t += ["THE MERGE, IN THE HAND'S WORDS.", inline(s["merge_note"])]
    t += ["THE DOORS."]
    at = len(" ".join(" ".join(x for x in t if x).split())) + 1     # where the doors count opens, read as the wrap reads it
    t += [f"{door_count(fx, banner=True)}."]
    quoted = []
    for r in refused:
        if r is next(iter(fx["others"]), None):
            t.append("THE OTHER CARRIED REPORTS THAT END REFUSED.")
        kind = WRITER.get(r["kind"], "maker").capitalize()
        who = (f"{(kind + ' ' + r['agent'] + ', ') if r['agent'] else '' if kind == 'Door' else kind + ', '}"
               f"{('round ' + r['round']) if r['round'] else 'its first read'}, `{r['name']}`")
        if r["b"]:
            t.append(f"{who}, REFUSED: " + ", ".join(f'"{b}"' for b in r["b"]) + ".")
            quoted += r["b"]
        else:                                     # 6459 R6: its heading and its last line, as door_line quotes them
            h = r["heading"] if len(r["heading"]) <= 240 else r["heading"][:240].rsplit(" ", 1)[0] + " …"
            t.append(f"{who}, which opens \"{h}\": REFUSED{NO_B}.")
            quoted.append(r["heading"])           # G3: decided over the uncut heading, so a cut inside a marker keeps the clause
    if any(MARKER.search(q) for q in quoted):     # E4c: the message's closing clause, once, where a quotation holds one
        t.append("A marker in a quoted heading stands where a span was withheld.")
    t += [f"The signing door's report, the basis's checker, and the final maker's are carried in "
          f"this commit under `{c.ed}/` and `{c.em}/`; the records lane carries "
          + (f"{plural(len(lane['records']), 'report')} of the {fmt(len(lane['records']) + len(held))} other reports {SAVED}"
             if held else f"the other {plural(len(lane['records']), 'report')} {SAVED}")
          + f" in {plural(len(lane['parts']), 'pull request')} after this one (ruling 279)"
          + (f", and {listing(f'`{x}`' for x in held)} {'is' if len(held) == 1 else 'are'} not carried." if held else "."),
          "WHAT DOES NOT CHANGE, IN THE HAND'S WORDS" + (", THEN AS MEASURED." if invariants(f) else "."),
          inline(s["what_does_not_change"]), invariants(f)]
    out = " ".join(x for x in t if x)
    flat = " ".join(tidy(out).split())
    spans = {(m.start(), m.end()) for m in QUOTED.finditer(flat)}
    for v in sorted({r["last"] for r in doors} - set(VERDICT_WORDS)):   # the doors count's own quotation, in its order
        at = flat.find(f' ending "{v}"', at) + 8                            # its opening mark; 7 if the count lacks it
        if at < 8 or (at, at + len(v) + 2) not in spans:
            names = listing(f"`{r['name']}`" for r in doors if r["last"] == v)
            refuse(f"the banner cannot quote the last line of {names} unaltered: a quotation mark or a backtick before it "
                   "in the banner stands unpaired")
        at += len(v) + 2
    return out


def entry(c, f, lane) -> str:
    u, b = c.u, c.m["basis"]
    short = f"ruling {b['ruling']}" if b["kind"] == "founder" else "unattended"
    head = (f"## {c.today} — product landing: {u['title']} ({u['id']}, {short}; "
            + (f"register entry {f['entry']}, " if f.get("entry_heading") else "") + f"{migration_phrase(f)})")
    summary = (f"{u['id']} lands as a merged state: main at this landing's base merged with `{u['branch']}` at "
               f"`{c.tip[:9]}` ({plural(f['commits'], 'commit')} over `{c.base[:9]}`; {plural(f['files'], 'file')}, "
               f"+{fmt(f['ins'])} −{fmt(f['del'])} over `{c.mb[:9]}`). {inline(c.m['substance']['what_it_is'])}"
               + (f" The checker moves, in the hand's words: {inline(c.m['substance']['checker_moves'])}"
                  if c.m["substance"]["checker_moves"].strip() else ""))
    held = record_facts(c, lane)["held"]
    nc = (f"Not carried: {listing(f'`{x}`' for x in held)}, {'each ' if len(held) > 1 else ''}named in the landing message with "
          "the hand's reason. " if held else "")
    basis = (f"Its basis: {basis_value(c, f)}. {lane_counts(c, lane)} {redaction_sentence(lane)} "
             f"{substitution_sentence(c, lane)} {nc}{refusal_sentence(c, lane)}")
    return f"\n{head}\n\n{summary}\n\n{basis}\n"


def unquoted(text, lane) -> str:
    """The engine's own words: the text with every verbatim heading and refusal of a report taken out."""
    for r in lane["code"] + lane["records"]:
        for x in sorted([r["heading"], r["heading"][:240].rsplit(" ", 1)[0], *r["b"]], key=len, reverse=True):
            if x:
                text = text.replace(x, "")
    return re.sub(r'"\*\*[A-Z]\d+\..*?\*\*"', "", text)


def tidy(text: str) -> str:
    """A double space between words, left by an empty paragraph, collapsed (lines and indentation untouched)."""
    return re.sub(r"(?<=\S) {2,}(?=\S)", " ", text)


def generate(c, f, lane) -> dict:
    c.lanes_all = lane["code"] + lane["records"]      # a REFUSED report with no B heading is retold (door_line, NO_B)
    doors = [r for r in lane["code"] if r["kind"] == "door"]
    makers = [r for r in lane["code"] if r["kind"] != "door"]
    out = {"land-msg.txt": message(c, f, lane), "banner.txt": tidy(banner_text(c, f, lane)), "log-entry.txt": tidy(entry(c, f, lane)),
           "README-doors.md": readme(c, doors, "door", lane=lane), "README-makers.md": readme(c, makers, "maker", lane=lane)}
    for k, part in enumerate(lane["parts"], 1):       # the records lane's READMEs, read by the door with the rest
        for g in ("door", "reviewer", "maker"):
            mine = [r for r in part if group(r) == g]
            if mine:
                out[f"README-records-{k}-{g}s.md"] = readme(c, mine, g, part=k, lane=lane)
    named = named_rulings(list(out.values()), lane)
    out["land-msg.txt"] = tidy(out["land-msg.txt"].replace("__LAW__", "\n".join(law_list(c, named))))
    listed = {int(n) for n in re.findall(r"^- ruling (\d+),", out["land-msg.txt"], re.M)}
    if named - listed:
        refuse(f"the texts name rulings {sorted(named - listed)} that the law list does not carry with a line")
    for name, text in out.items():
        own = unquoted(text, lane)
        if DESCRIPTOR.search(own):
            refuse(f"{name} carries a round descriptor: {DESCRIPTOR.search(own).group(0)!r}")
        guard_name(text, name)
    if "\n" in out["banner.txt"] or out["log-entry.txt"].count("\n") != 6:
        refuse("the banner is not one paragraph, or the entry is not six lines")
    return out


# ---- the records lane's texts (ruling 279): one log entry, then one message, per part ------------
def records_entry(c, lane, k: int) -> str:
    u, part = c.u, lane["parts"][k - 1]
    n, dirs = len(lane["parts"]), sorted({dest(c, r).rsplit("/", 1)[0] for r in part})
    head = f"## {c.today} — records landing: {u['title']}, the records lane, part {k} of {n} ({u['id']}, ruling 279)"
    ent = (f"\n{head}\n\n{plural(len(part), 'report')} on {u['id']}, after its code landing, in "
           f"{listing(d + '/' for d in dirs)}, and a generated README-records-{k}.md in each of them; "
           f"{redaction_sentence({'code': [], 'records': part})} {substitution_sentence(c, {'code': [], 'records': part})}"
           f"\n\nIts basis: {basis_value(c, {}, records=True)}.\n")
    guard_name(ent, "the records entry")
    return tidy(ent)


def records_message(c, lane, k: int, capline: str) -> str:
    u, part = c.u, lane["parts"][k - 1]
    c.lanes_all = lane["code"] + lane["records"]
    n = len(lane["parts"])
    names_ = [f"- {dest(c, r)} ({r['kind']}{' ' + r['agent'] if r['agent'] else ''}"
              + (f", round {r['round']}" if r["round"] else "") + f", last line {r['last'][:60]!r})" for r in part]
    dirs = sorted({dest(c, r).rsplit("/", 1)[0] for r in part})
    f279, l279 = ruling_line(c, 279)
    f290, l290 = ruling_line(c, 290)
    msg = "\n".join([f"records: {u['title']} — {u['id']}, the records lane, part {k} of {n} (rulings 279 290; rule 38)", "",
                     f"Part {k} of {n} of {u['id']}'s records lane (ruling 279, {f279}:{l279}): {plural(len(part), 'report')} "
                     f"the hand saved for this unit, carried under rule 38 (exchange/STANDING_AUTHORITY.md:158) once the code "
                     f"landing had brought the reports its basis rests on. Each directory written here gets its own "
                     f"README-records-{k}.md, generated: {listing(d + '/' for d in dirs)}. The files:", *names_, "",
                     f"{redaction_sentence({'code': [], 'records': part})} {substitution_sentence(c, {'code': [], 'records': part})} "
                     f"Under ruling 290 ({f290}:{l290}), {capline}. "
                     "The door that reads this pull request is recorded at the merge, in the hand's state file.", "",
                     f"Correction: to correct part {k}, append a dated correction or a superseding record that points back to this "
                     "records landing, names the reports it touches, and records its scope, its reason, its authority and the "
                     "independent review behind it. Keep the original reports, their README records and the session-log history "
                     "in session/HANDOFF_LOG.md, the evidence that is no longer current included.", "",
                     trailers(c, {}, records=True).rstrip("\n")]) + "\n"
    if DESCRIPTOR.search(msg):
        refuse("the records message carries a round descriptor")
    guard_name(msg, "the records message")
    return tidy(msg)


# ---- a joint records part's texts (`records --joint`): one log entry and one message for the part ----------------
def joint_units(part) -> list:
    return [u for i, (u, _) in enumerate(part) if not any(u is x for x, _ in part[:i])]


def joint_entry(part, readmes) -> str:
    """The six-line log entry of a joint part (`carry.joint_plan`), with the redaction, substitution and basis sentences
    a part's entry uses."""
    c0, us, rps = part[0][0]["c"], joint_units(part), [rp for _, rp in part]
    lane = {"code": [], "records": rps}
    head = (f"## {c0.today} — records landing: a joint records part, {plural(len(part), 'report')} of "
            f"{plural(len(us), 'unit')} after their code landings ({listing(u['c'].u['id'] for u in us)}, ruling 279)")
    ent = (f"\n{head}\n\n" + listing(f"{plural(len(rows), 'report')} on {u['c'].u['id']}" for u, rows, _, _ in readmes)
           + "; each directory written gets its own generated README: " + listing(p for _, _, rd, _ in readmes for p in rd)
           + f"; this part is none of the numbered parts of any one unit's records lane, so from {c0.today} the count of records "
           "pull requests each unit's code landing gave no longer counts every one, as each README here says. "
           f"{redaction_sentence(lane)} {substitution_sentence(c0, lane)}\n\nIts basis: {basis_value(c0, {}, records=True)}.\n")
    guard_name(ent, "the records entry")
    return tidy(ent)


def joint_message(part, readmes, capline: str) -> str:
    """The message of a joint part: every unit and report it carries, each unit's dated correction, and the
    trailers of the first unit whose reports it carries (its manifest's session and co-author)."""
    c0, us, rps = part[0][0]["c"], joint_units(part), [rp for _, rp in part]
    lane = {"code": [], "records": rps}
    f279, l279 = ruling_line(c0, 279)
    f290, l290 = ruling_line(c0, 290)
    files = [f"- {dest(u['c'], r)} ({r['kind']}{' ' + r['agent'] if r['agent'] else ''}"
             + (f", round {r['round']}" if r["round"] else "") + f", last line {r['last'][:60]!r})" for u, r in part]
    # ponytail: the first carried unit's trailers stand for the part; a trailer per unit if a reader ever needs each
    msg = "\n".join([f"records: a joint records part — {plural(len(part), 'report')} of {listing(u['c'].u['id'] for u in us)} "
                     "(rulings 279 290; rule 38)", "",
                     f"A joint records part (ruling 279, {f279}:{l279}): {plural(len(part), 'report')} the hand saved for "
                     f"{plural(len(us), 'unit')}, carried under rule 38 (exchange/STANDING_AUTHORITY.md:158) once each unit's "
                     "code landing had brought the reports its basis rests on; it is none of the numbered parts of any one unit's "
                     "records lane. "
                     "Each directory written here gets its own generated README: "
                     + listing(p for _, _, rd, _ in readmes for p in rd) + ". The files:", *files, "",
                     " ".join(note.replace("**", "") for _, _, _, note in readmes), "",
                     f"{redaction_sentence(lane)} {substitution_sentence(c0, lane)} Under ruling 290 ({f290}:{l290}), "
                     f"{capline}. The door that reads this pull request is recorded at the merge, in the hand's state file.", "",
                     "Correction: to correct this joint part, append a dated correction or a superseding record that points "
                     "back to this records landing, names the reports it touches, and records its scope, its reason, its "
                     "authority and the independent review behind it. Keep the original reports, their README records and the "
                     "session-log history in session/HANDOFF_LOG.md, the evidence that is no longer current included.", "",
                     trailers(c0, {}, records=True).rstrip("\n")]) + "\n"
    if DESCRIPTOR.search(msg):
        refuse("the records message carries a round descriptor")
    guard_name(msg, "the records message")
    return tidy(msg)
