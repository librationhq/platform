"""The five landing texts, generated: the message, the banner, the log entry and (from
`carry`) the two READMEs — every count, date, sha, path, carry sentence, register
number and door heading computed from git and the record at the real run. The hand
writes only the manifest's substance paragraphs, its cites' glosses and its
decisions; a door judges those and this module's output.

The facts the sentences read are measured in `facts`; the banner's wrap and the write are `write`'s.
"""
import re
from pathlib import Path

from . import fmt, listing, plural, refuse, sha256, show, tree_attr
from .carry import dest, guard_name, readme

#: The ceremony's own cites, made by every landing (rule 36 checks each on main at the base).
TEMPLATE_CITES = (("exchange/STANDING_AUTHORITY.md", 143, "**36 · "),
                  ("exchange/STANDING_AUTHORITY.md", 158, "**38 · "),
                  ("exchange/RULINGS_2026-09-12.md", 262, "## 13. "))
#: The rulings the generated texts name: ruling 13's conditions and the engine's own (2026-10-14).
ENGINE_RULINGS = {13, 278, 279, 282, 286, 287, 290}
DESCRIPTOR = re.compile(r"\b(?:as|after) (?:maker|door)s? \d+(?:'s)? round[- ]\d+\w*(?:'s)? (?:left|leaves|cut)\b"
                        r"|\blast re-cut\b|\bthe landing package's last cut\b", re.I)


# ---- sentences ---------------------------------------------------------------------------------------
def numstat_list(f) -> str:
    st = {"A": "added, ", "M": "", "D": "deleted, "}
    return "; ".join(f"{p} ({st[s]}+{fmt(a)}{f' −{fmt(r)}' if r else ''})".replace(", )", ")") for p, s, a, r in f["numstat"])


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


def migration_phrase(f, words=False) -> str:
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
    moved = [w for w, b in (("the stranger-source contract", f["contract"]), ("the capability ledger", f["ledger"])) if b]
    still = [w for w, b in (("the stranger-source contract", f["contract"]), ("the capability ledger", f["ledger"])) if not b]
    if moved:
        parts.append(f"it changes {listing(moved)}")
    if still:
        parts.append(f"it changes neither {' nor '.join(still)}" if len(still) == 2 else f"it does not change {still[0]}")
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
    s += f" ({listing(k['tip'])})" if k["tip"] else ""
    if k["clean"]:
        s += (f"; {plural(len(k['clean']), 'file')} changed on both sides {'merges' if len(k['clean']) == 1 else 'merge'} clean, "
              f"carrying both sides' patches line for line ({listing(k['clean'])})")
    if k["deleted"]:
        s += f"; {plural(len(k['deleted']), 'file')} deleted at the tip {'is' if len(k['deleted']) == 1 else 'are'} absent ({listing(k['deleted'])})"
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


def door_line(c, rp, where) -> str:
    who = (f"door {rp['agent']}, " if rp["agent"] else "") + (f"round {rp['round']}" if rp["round"] else "its first read")
    h = rp["heading"] if len(rp["heading"]) <= 240 else rp["heading"][:240].rsplit(" ", 1)[0] + " …"
    s = f"`{rp['name']}` ({who}), which opens \"{h}\": {rp['last']}"
    if rp["b"]:
        s += ", " + listing(f'"{b}"' for b in rp["b"])
    elif rp["last"] == "REFUSED":
        s += " (its file holds no **B** heading)"
    return s + f" — {where}"


def where(c, lane, rp) -> str:
    if any(rp is x for x in lane["code"]):
        return f"carried in this commit at {dest(c, rp)}"
    k = next(i for i, part in enumerate(lane["parts"], 1) if any(rp is x for x in part))
    return f"in the records lane, part {k}"


def lane_counts(c, lane, names_=False) -> str:
    code, rec = lane["code"], lane["records"]
    dd, dm = sum(r["kind"] == "door" for r in rec), sum(r["kind"] != "door" for r in rec)
    src = listing(sorted({f"`{Path(r['rel']).parent}/`" for r in code + rec if not r.get("placeholder")}))
    def part(i, p):
        mk = [r for r in p if r["kind"] != "door"]
        return (f"part {i}, {plural(len(p), 'file')} ({fmt(len(p) - len(mk))} door, {fmt(len(mk))} maker or investigator"
                + (": " + listing(f"`{r['name']}`" for r in mk) if names_ and mk else "") + ")")
    return (f"This commit carries {plural(len(code) + 2, 'file')} under rule 38 (exchange/STANDING_AUTHORITY.md:158): "
            f"the signing door's report, `{code[0]['name']}`, and the final maker's, `{code[1]['name']}`, each with a "
            f"generated README.md, in {c.ed}/ and in {c.em}/ (2 under each). The records lane (ruling 279) carries the "
            f"unit's other {plural(len(rec), 'report')}, {fmt(dd)} door and {fmt(dm)} maker or investigator, in "
            f"{plural(len(lane['parts']), 'pull request')} after this one, each split under the {fmt(lane['limit'])}-byte "
            f"threshold (ruling 290; the CI door's cap is {fmt(lane['cap'])}): " + "; ".join(part(i, p) for i, p in enumerate(lane["parts"], 1))
            + f". Each carried file is the hand's saved bytes, read from the file of the same name at {src} in its checkout.")


def redaction_sentence(lane) -> str:
    hit = [r for r in lane["code"] + lane["records"] if r["subs"]]
    if not hit:
        return "No carried record holds the account's home path."
    return (f"{plural(len(hit), 'carried record')} had the account's home path replaced by `<HOME>` at carry "
            f"({plural(sum(r['subs'] for r in hit), 'substitution')} in all; ruling 287), each saying so in a header "
            "line, its README pinning the original's sha256.")


def not_carried(c) -> str:
    nc = c.m["records"]["not_carried"]
    if not nc:
        return "Every report the hand saved for this unit is carried, in one lane or the other."
    return "Not carried: " + "; ".join(f"{x['path']}, {x['why']}" for x in nc) + "."


def basis_value(c, f, records=False) -> str:
    b = c.m["records"].get("basis") if records else c.m["basis"]
    b = b or c.m["basis"]
    sig = [x for x in c.lanes_all if x["rel"] in c.m["basis"]["signers"]]
    signers = listing(f"door {x['agent']}'s {('round ' + x['round']) if x['round'] else 'first read'}, `{x['name']}`," for x in sig)
    cond = (f"on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's "
            f"capture and in CI, {plural(len(sig), 'checker')} that built none of it signed ({signers} each SAFE), "
            "and the basis declared here")
    if b["kind"] == "unattended":
        return f"unattended · {b.get('gloss', '')} · {cond}".replace(" ·  · ", " · ")
    s = f"founder {b['date']} · ruling {b['ruling']} ({b['cite']} — \"{b['quote']}\"" + (f": {b['gloss']}" if b.get("gloss") else "") + ")"
    if b.get("under"):
        shas = sorted({x.split(":")[0] for x in b.get("under_cites", [])})
        on = "; ".join(f"{x} on main at sha256 {sha256(show(c.clone, 'HEAD', x) or '')[:16]}…" for x in shas)
        s += f" · landed under {b['under']} ({listing(b.get('under_cites', []))}; {on})"
    return s + " · " + cond


def trailers(c, f, records=False) -> str:
    addr = sorted(a.decode() for _, a in tree_attr(c.clone, "packages/spine/tests/test_fictional_register.py", "_COMMIT_TRAILER"))[0]
    return (f"Landing-Basis: {basis_value(c, f, records)}\nClaude-Session: {c.m['basis']['session']}\n"
            f"Co-Authored-By: {c.m['basis']['co_author']} <{addr}>\n")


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


def advisories(c, lane) -> list:
    """Each decision, its advisory headings pasted from the door's own file, never typed."""
    out = []
    for d in c.m["decisions"]:
        if d.get("file"):
            text = show(c.clone, "HEAD", d["file"]) or (c.hand / d["file"]).read_text(encoding="utf-8")
        else:
            rp = next((r for r in lane["code"] + lane["records"] if r["agent"] == str(d["door"])
                       and (r["round"] or "1") == str(d["round"])), None)
            if rp is None:
                refuse(f"no report of door {d['door']}'s round {d['round']} in either lane: name its file in the decision")
            text = rp["body"]
        heads = []
        for i in re.split(r",\s*|\s+and\s+", str(d["id"])):
            hit = re.search(rf"^(?:[-*]\s+)?(\*\*{re.escape(i)}\..*?\*\*)", text, re.M)
            if not hit:
                refuse(f"door {d['door']}'s round-{d['round']} report holds no heading {i}")
            heads.append(hit.group(1))
        who = f"door {d['door']}'s" if isinstance(d["door"], int) else f"{d['door']}'s"
        out.append(f"- {who} round-{d['round']} " + listing(f'"{h}"' for h in heads) + f": {d['disposition']}")
    return out


# ---- the five texts --------------------------------------------------------------------------------
def message(c, f, lane) -> str:
    u, s = c.u, c.m["substance"]
    doors = by_agent(r for r in lane["code"] + lane["records"] if r["kind"] == "door")
    verdicts = {}
    for r in doors:
        verdicts[r["last"]] = verdicts.get(r["last"], 0) + 1
    out = [f"land: {u['title']} — {u['id']} (rulings {u['rulings']})", "",
           f"{u['id']} lands as a merged state. " + "\n".join(bullets(s["what_it_is"])), "",
           "What it does not do, as the code names it:", *bullets(s["what_it_does_not_do"]), "",
           f"What changes. {commits_sentence(c, f)} This landing's base is main at {f['head'][:9]}.", "",
           *merge_sentence(c, f), "",
           f"The numbers. {numbers_sentence(c, f)}", "",
           "The law the unit is built to, each ruling with its line, every one on main at this landing's base "
           "(rule 36, exchange/STANDING_AUTHORITY.md:143):",
           *[f"- {x.get('what', '')} ({x['file']}:{x['line']}"
             + (", in the hand's checkout; main's copy " + {"absent": "does not hold that file",
                                                            "carries": "already carries that line"}.get(x.get("_main"), "holds " + str(x.get("_main"))) if x.get("at") == "hand" else "")
             + ");" for x in c.m["basis"].get("cites", [])],
           "- rule 38, the records carried (exchange/STANDING_AUTHORITY.md:158).", "",
           f"The doors, in their reports' own words: {plural(len(doors), 'door report')} on this unit, "
           + listing(f"{fmt(n)} ending {v}" for v, n in sorted(verdicts.items())) + ":",
           *[f"- {door_line(c, r, where(c, lane, r))};" for r in doors], "",
           f"The records. {lane_counts(c, lane, names_=True)} {redaction_sentence(lane)} {not_carried(c)} The commit carries the "
           f"{plural(f['files'], 'branch-side path')}, these {fmt(len(lane['code']) + 2)} records, fix_plan.md and "
           f"session/HANDOFF_LOG.md. A maker's or an investigator's report is a claim, not a check.", ""]
    if c.m["decisions"]:
        out += ["Advisories, taken or left, each in its door's own heading:", *advisories(c, lane), ""]
    out += [" ".join(x for x in ("What does not change.", " ".join(bullets(s["what_does_not_change"])), invariants(f)) if x), "",
            "The full oracle's verdict is the gate capture's, not this message's.", "",
            f"Revert: git revert of this one commit takes {u['id']} out whole: its "
            f"{plural(f['files'], 'branch-side file')}" + (f", {migration_phrase(f)}" if f.get("new_migrations") or f.get("rekey") else "")
            + (f", the register entry {f['entry']} with its landing note" if f.get("entry_heading") else "")
            + f" and the {fmt(len(lane['code']) + 2)} carried records; the records lane's pull requests carry records "
            "only and are reverted on their own. Never revert part of it.", "",
            trailers(c, f).rstrip("\n")]
    return "\n".join(out) + "\n"


def banner_text(c, f, lane) -> str:
    u, s = c.u, c.m["substance"]
    tag = f"{u['id']}, {u['ruling_tag']}" if u.get("ruling_tag") else u["id"]
    doors = by_agent(r for r in lane["code"] + lane["records"] if r["kind"] == "door")
    refused = [r for r in doors if r["last"] == "REFUSED"]
    sd = lane["code"][0]
    k = f["kinds"]
    t = [f"**⟢ {c.today} · {u['title'].upper()} ({tag}).**",
         "WHAT IT IS, IN THE UNIT'S OWN WORDS.", inline(s["what_it_is"]),
         "WHAT IT DOES NOT DO, AS THE CODE NAMES IT.", inline(s["what_it_does_not_do"]),
         "THE NUMBERS.", f"The branch `{u['branch']}` at `{c.tip[:9]}` is {plural(f.get('own_commits', f['commits']), 'commit')} "
         f"over `{c.mb[:9]}`: {plural(f['files'], 'file')}, +{fmt(f['ins'])} −{fmt(f['del'])}.", numbers_sentence(c, f),
         "A MERGED STATE.", f"This landing is main at its base merged with `{u['branch']}` at `{c.tip[:9]}`: "
         f"{plural(len(k['tip']), 'file')} at the tip's blob, {plural(len(k['clean']), 'clean merge')} carrying both sides' "
         f"patches, and {plural(len(k['resolved']), 'resolved file')}"
         + (": " + "; ".join(f"`{p}`, {f['resolved'][p]}" for p in k["resolved"]) if k["resolved"] else "") + ".",
         "THE DOORS.", f"{plural(len(doors), 'door report')} read this unit: "
         + listing(f"{fmt(sum(r['last'] == v for r in doors))} ending {v}" for v in sorted({r['last'] for r in doors})) + "."]
    for r in refused:
        t.append(f"{('Door ' + r['agent'] + ', ') if r['agent'] else ''}{('round ' + r['round']) if r['round'] else 'its first read'}, `{r['name']}`, REFUSED"
                 + (": " + ", ".join(f'"{b}"' for b in r["b"]) if r["b"] else "") + ".")
    t += [f"The signing door's report is `{dest(c, sd)}`; the final maker's is `{dest(c, lane['code'][1])}`; the records "
          f"lane carries the other {plural(len(lane['records']), 'report')} in {plural(len(lane['parts']), 'pull request')} "
          "after this one (ruling 279).",
          "WHAT DOES NOT CHANGE.", inline(s["what_does_not_change"]), invariants(f)]
    return " ".join(t)


def entry(c, f, lane) -> str:
    u, b = c.u, c.m["basis"]
    short = f"ruling {b['ruling']}" if b["kind"] == "founder" else "unattended"
    head = (f"## {c.today} — product landing: {u['title']} ({u['id']}, {short}; "
            + (f"register entry {f['entry']}, " if f.get("entry_heading") else "") + f"{migration_phrase(f)})")
    summary = (f"{u['id']} lands as a merged state: main at this landing's base merged with `{u['branch']}` at "
               f"`{c.tip[:9]}` ({plural(f['commits'], 'commit')} over `{c.base[:9]}`; {plural(f['files'], 'file')}, "
               f"+{fmt(f['ins'])} −{fmt(f['del'])} over `{c.mb[:9]}`). {inline(c.m['substance']['what_it_is'])}")
    basis = (f"Basis: {basis_value(c, f)}. {lane_counts(c, lane)} {redaction_sentence(lane)} The landing message carries "
             "every ruling it cites with its line and every refusal in its door's own words.")
    return f"\n{head}\n\n{summary}\n\n{basis}\n"


def unquoted(text, lane) -> str:
    """The engine's own words: the text with every verbatim heading and refusal of a report taken out."""
    for r in lane["code"] + lane["records"]:
        for x in sorted([r["heading"], r["heading"][:240].rsplit(" ", 1)[0], *r["b"]], key=len, reverse=True):
            if x:
                text = text.replace(x, "")
    return re.sub(r'"\*\*[A-Z]\d+\..*?\*\*"', "", text)


def generate(c, f, lane) -> dict:
    c.lanes_all = lane["code"] + lane["records"]
    doors = [r for r in lane["code"] if r["kind"] == "door"]
    makers = [r for r in lane["code"] if r["kind"] != "door"]
    out = {"land-msg.txt": message(c, f, lane), "banner.txt": banner_text(c, f, lane), "log-entry.txt": entry(c, f, lane),
           "README-doors.md": readme(c, doors, True, lane=lane), "README-makers.md": readme(c, makers, False, lane=lane)}
    for k, part in enumerate(lane["parts"], 1):       # the records lane's READMEs, read by the door with the rest
        for doors_, kind in ((True, "doors"), (False, "makers")):
            mine = [r for r in part if (r["kind"] == "door") == doors_]
            if mine:
                out[f"README-records-{k}-{kind}.md"] = readme(c, mine, doors_, part=k, lane=lane)
    for name, text in out.items():
        own = unquoted(text, lane)
        if DESCRIPTOR.search(own):
            refuse(f"{name} carries a round descriptor: {DESCRIPTOR.search(own).group(0)!r}")
        guard_name(text, name)
    if "\n" in out["banner.txt"] or out["log-entry.txt"].count("\n") != 6:
        refuse("the banner is not one paragraph, or the entry is not six lines")
    return out


# ---- the records lane's texts (ruling 279): one message and one log entry per part --------------
def records_texts(c, lane, k: int, capline: str) -> dict:
    u, part = c.u, lane["parts"][k - 1]
    c.lanes_all = lane["code"] + lane["records"]
    n = len(lane["parts"])
    names_ = [f"- {dest(c, r)} ({r['kind']}{' ' + r['agent'] if r['agent'] else ''}"
              + (f", round {r['round']}" if r["round"] else "") + f", last line {r['last'][:60]!r})" for r in part]
    dirs = sorted({dest(c, r).rsplit("/", 1)[0] for r in part})
    msg = "\n".join([f"records: {u['title']} — {u['id']}, the records lane, part {k} of {n} (rulings 279 290; rule 38)", "",
                     f"The records lane of {u['id']} (ruling 279), part {k} of {n}: {plural(len(part), 'report')} the "
                     f"orchestrating hand saved for this unit, carried under rule 38 (exchange/STANDING_AUTHORITY.md:158) "
                     f"after the code landing carried the signing door's and the final maker's reports, each with a "
                     f"generated README-records-{k}.md in {listing(d + '/' for d in dirs)}:", *names_, "",
                     f"{redaction_sentence({'code': [], 'records': part})} Under ruling 290, {capline}.", "",
                     f"Revert: git revert of this one commit takes part {k}'s {plural(len(part) + len(dirs), 'file')} out "
                     "whole, and nothing else. Never revert part of it.", "",
                     trailers(c, {}, records=True).rstrip("\n")]) + "\n"
    head = f"## {c.today} — records landing: {u['title']}, the records lane, part {k} of {n} ({u['id']}, ruling 279)"
    ent = (f"\n{head}\n\n{plural(len(part), 'report')} on {u['id']}, carried after its code landing in "
           f"{listing(d + '/' for d in dirs)}, each directory with a generated README-records-{k}.md; "
           f"{redaction_sentence({'code': [], 'records': part})}\n\nBasis: {basis_value(c, {}, records=True)}.\n")
    for name, text in (("records message", msg), ("records entry", ent)):
        if DESCRIPTOR.search(text):
            refuse(f"the {name} carries a round descriptor")
        guard_name(text, name)
    return {"land-msg.txt": msg, "log-entry.txt": ent}
