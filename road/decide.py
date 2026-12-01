#!/usr/bin/env python3
"""road/decide.py: the decisions of the two required workflows, outside the YAML so that they can be run and
tabled without GitHub. The workflows call these four verbs and decide nothing themselves.

    decide.py plan --event E [--mode QUEUE|NO-QUEUE] --base COMMIT --head COMMIT [--repo DIR] [--tree DIR]
        runs road/tier.py (beside this file) on the change in DIR and says which jobs this run needs.
        Trust is read at COMMIT, the base as given (main's tip), never at the point the change was cut from.
        --tree: a checkout whose tests are read, so that a prose or tool file a test names gets the suite.
    decide.py attack --attack true|false --after true|false --statuses FILE --head <40 hex> --author LOGIN
        road.yml's `attack` job: FILE is GitHub's list of the head commit's statuses; LOGIN opened the pull request.
        Any value of --attack but a plain `false` asks for it.
    decide.py approval --approval true|false --statuses FILE --head <40 hex> --author LOGIN
        road.yml's `approval` job, likewise (#959). Any value of --approval but a plain `false` asks for it.
    decide.py verdict --jobs a,b,c
        a result job (`road`, `checks`): reads the named jobs' results from $NEEDS (JSON)

WHAT A RUN NEEDS (`plan`), from the event, the one mode line and the tier's flags:
  road.yml, a pull request to main (pull_request_target; no code of the change runs):
      attack, when the tier asks for it or says it is owed after the merge; approval, when the tier asks for it.
      The mode does not bear on either.
      standalone migration probe changes require current main in the PR's history. An existing probe
      needs an exact FLOOR-TEST rule and matching generated ownership before it changes.
  checks.yml, where the change's code runs:
      a pull request      the fast checks; the suite when the tier asks for it AND the mode is NO-QUEUE
      a merge group       the fast checks; the suite when the tier asks for it (the exact candidate)
      a push to main      the fast checks, and the suite when the tier asks: in BOTH modes. A mode line set
                          without a queue must not leave the suite unrun; dropping the run on main is a later
                          change, made when the queue has been seen to run it.
  `fixed` (the checks run once beside the suite's jobs) goes with the suite.
  checks.yml never runs the attack or the approval: they are road.yml's.
When the tier cannot be computed the change carries the full weight: suite, attack, founder and approval.

THE FOUNDER'S TWIN GUARD (`unseen`), under pull_request_target only: `plan` fails, in words, when the change
touches a path on which a wall that asks for the founder stands at a name the code-owner file cannot see, or when
the guard cannot run. It is here because this file is read from main: a change cannot alter the guard that judges
it. Under the other events (checks.yml, where the change's own road/ may run) it does not fail: road/check-fast
holds the same check there, and on a push to main or a merge group it would only repeat what `road` decided.

THE VERDICT of a result job: it passes when the tier job succeeded and every NEEDED job's result is `success`.
A job that was not needed counts as passed, whatever GitHub calls it. `founder` is not a job: GitHub asks for
the founder through the code-owner file (his own paths, the law, the files that say who must approve); the flag is
shown in the summary, and NOTHING HERE READS WHETHER HE APPROVED. `approval` is a job (APPROVAL.md says who
approves): for the other checks, his words as implemented and the floors' probes, `road` asks for it itself.

THE ATTACK: the status that decides is the newest `attack` status on the head commit itself that counts
(road/attack_status.py: `counting`); it must be `success`. Nothing else passes: a pending one (a reviewer that
could not judge) never does, and a failure stands until a later success on the same commit.
road/attack_identity.toml says whose status counts: the named creator's, unless that creator is the pull
request's own author (then nobody's); with none named, nobody's (the default), or anybody's where the file
allows the unbound mode. A status a workflow's own token set never counts.

THE APPROVAL: the same rule, shared (road/attack_status.py `counting`), for the `approval` status that
road/approval_status.py sets, with road/approval_identity.toml saying whose counts. In the unbound mode the words
say that the separation of approver from maker rests on the record.

WHAT IS PRINTED: every text an author chose (a file name, a status's words) goes through road/scan.py's `shown`.
Standard library only; runs on Python 3.12."""
import argparse, json, os, re, subprocess, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import approval_status  # noqa: E402  (the approval's name and whose counts)
import attack_status  # noqa: E402  (the status's name, whose counts, and which is the newest)
import codeowners  # noqa: E402  (which changed paths the code-owner file cannot see)
from codeowners import tier  # noqa: E402  (the map, and how a changed path is read)
from scan import shown  # noqa: E402  (how an author-chosen text is printed)

FLAGS = ("suite", "attack", "founder", "approval", "attack_after_merge")
FULL = {"suite": True, "attack": True, "founder": True, "approval": True, "attack_after_merge": False}
MODES = ("QUEUE", "NO-QUEUE")
JOBS = ("fast", "suite", "fixed", "attack", "approval")
UNBOUND = ("the attack status is not bound to an identity: the separation of maker and reviewer rests on the "
           "orchestrator")
UNNAMED = ("no reviewer identity is named: the founder names one in road/attack_identity.toml, or allows the "
           "unbound mode there")
OWN = ("the named reviewer is the author of this pull request: no status counts, because a reviewer attacks only "
       "what it did not build")
UNBOUND_APPROVAL = ("the approval status is not bound to an identity: the separation of approver from maker rests "
                    "on the record")
UNNAMED_APPROVAL = ("no approver identity is named: the founder names one in road/approval_identity.toml, or allows "
                    "the unbound mode there")
OWN_APPROVAL = ("the named approver is the author of this pull request: no status counts, because nobody approves "
                "what they made")
WHO = "`founder` is asked by GitHub, through the code-owner file; `approval` is asked by this job."


def plan(event, mode, flags):
    """-> {job: needed} for JOBS."""
    if event == "pull_request_target":
        need = (False, False, flags["attack"] or flags["attack_after_merge"], flags["approval"])
    elif mode not in MODES:
        raise ValueError(f"the mode line must be one of {MODES}, found {mode!r}")
    elif event == "pull_request":
        need = (True, flags["suite"] and mode == "NO-QUEUE", False, False)
    elif event == "merge_group":
        need = (True, flags["suite"], False, False)
    elif event == "push":  # in QUEUE mode too: see the header
        need = (True, flags["suite"], False, False)
    else:
        raise ValueError(f"no plan for the event {event!r}")
    fast, suite, attack, approval = (bool(x) for x in need)
    return {"fast": fast, "suite": suite, "fixed": suite, "attack": attack, "approval": approval}


def verdict(tier_result, needed, results):
    """needed: {job: bool} for the jobs this result job answers for; results: {job: GitHub's word}.
    -> (passes, lines)"""
    if tier_result != "success":
        return False, [f"tier: {tier_result}: without the tier no job can be called unneeded: this fails"]
    ok, lines = True, []
    for j in needed:
        if needed[j]:
            good = results.get(j) == "success"
            ok = ok and good
            lines.append(f"{j}: needed: {results.get(j)}" + ("" if good else "   <- this fails"))
        else:
            lines.append(f"{j}: not needed for this change ({results.get(j)}): counts as passed")
    return ok, lines


def attack(needs_attack, after_merge, statuses, who, head, author=""):
    """-> (passes, words). statuses: GitHub's list for the commit `head`, newest first; who: (creator,
    unbound_allowed) as road/attack_status.py's `identity()` gives it; author: the login that opened the pull
    request. Every word of a status is printed through `shown`."""
    creator, unbound_allowed = who
    author = author.strip()  # blanks only: not given
    bound = (f"Only a status created by `{shown(creator)}` counts (road/attack_identity.toml)." if creator
             else f"Note: {UNBOUND}." if unbound_allowed else f"Note: {UNNAMED}.")
    if not needs_attack:
        if after_merge:
            return True, ("every path that needs attack is in a class trust has widened: this change may merge "
                          "without the reviewer and an attack is OWED AFTER THE MERGE. Nothing is stored: the sweep "
                          "of main finds what is owed by running road/tier.py over merged changes and looking for "
                          f"the `{attack_status.CONTEXT}` status. {bound}")
        return True, "the tier asks for no attack"
    return held("an attack before the merge", attack_status.CONTEXT, statuses, who, head, author, UNNAMED,
                f"{OWN} (`{shown(creator)}`).",
                "the pull request's author was not given, so the named reviewer cannot be told from it.",
                "What is missing: a reviewer who built none of this change attacks it, and "
                "`road/attack_status.py --apply` records PASS on this very commit. Then add a line that names the "
                "verdict to the pull request's description: an edit of the description starts `road` again, and "
                "it judges again (closing and reopening the pull request does it too, at the price of a second "
                "run of `checks`).", bound)


def held(asks, context, statuses, who, head, author, unnamed, own, untold, cure, bound):
    """The rule the attack and the approval share. -> (passes, words). The status that decides is the newest one
    of `context` on the head commit itself that counts (road/attack_status.py `counting`); it must be `success`.
    asks: what the tier asks for, in words; unnamed, own, untold: why none can count (nobody named; the named
    creator opened the pull request; the author was not given); cure: what is missing and how to get it."""
    creator, unbound_allowed = who
    author = author.strip()  # blanks only: not given
    if not creator and not unbound_allowed:
        return False, f"the tier asks for {asks} and no status can count: {unnamed}."
    if creator and (not author or creator.casefold() == author.casefold()):  # GitHub compares logins without case
        return False, f"the tier asks for {asks} and no status can count: " + (own if author else untold)
    counted = attack_status.counting(statuses, who, head, context)
    s = counted[0] if counted else None
    if s and s.get("state") == "success":
        return True, f"the head commit's newest `{context}` status that counts is success ({shown(s.get('description'))}). {bound}"
    missing = (f"its newest `{context}` status that counts is {shown(s.get('state'))} "
               f"({shown(s.get('description'))})" if s else f"it carries no `{context}` status that counts")
    stands = next((x for x in counted[1:] if s.get("state") == "pending" and x.get("state") in ("failure", "error")), None)
    if stands:
        missing += f"; behind it a failure stands ({shown(stands.get('description'))})"
    return False, f"the tier asks for {asks} and the head commit has none that passed: {missing}. {cure} {bound}"


def approval(needs_approval, statuses, who, head, author=""):
    """-> (passes, words): road.yml's `approval` job, by the attack's own rule (`held`). who: (creator,
    unbound_allowed) as road/approval_status.py's `identity()` gives it."""
    creator, unbound_allowed = who
    bound = (f"Only a status created by `{shown(creator)}` counts (road/approval_identity.toml)." if creator
             else f"Note: {UNBOUND_APPROVAL}." if unbound_allowed else f"Note: {UNNAMED_APPROVAL}.")
    if not needs_approval:
        return True, f"the tier asks for no approval. {WHO}"
    passes, words = held("an approval", approval_status.CONTEXT, statuses, who, head, author, UNNAMED_APPROVAL,
                         f"{OWN_APPROVAL} (`{shown(creator)}`).",
                         "the pull request's author was not given, so the named approver cannot be told from it.",
                         "What is missing: an approver who neither made, attacked nor orchestrated this change checks "
                         "it as APPROVAL.md says, and `road/approval_status.py --apply` records GRANTED on this very "
                         "commit. Then add a line that names the approval to the pull request's description: an edit "
                         "of the description starts `road` again, and it judges again.", bound)
    return passes, f"{words} {WHO}"


def _span(repo, base, head):
    """-> (base, head, start) as commit ids: start is the merge base, where the change leaves main."""
    def commit(name):
        return subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", "--end-of-options",
                               name + "^{commit}"], capture_output=True, text=True, check=True).stdout.strip()
    base, head = commit(base), commit(head)
    start = subprocess.run(["git", "-C", repo, "merge-base", base, head], capture_output=True, text=True,
                           check=True).stdout.strip()
    return base, head, start


def unseen(repo, base, head):
    """THE FOUNDER'S TWIN GUARD, in road.yml's tier job (main's code: no code of the change). -> the changed
    paths, as they may be shown, on which a wall that asks for the founder stands at a name the code-owner file
    cannot see (road/codeowners.py `unseen`: a twin spelling of such a file, of a folder that holds one, or of a
    folder on the way). GitHub would not ask him for them, and `road` does not read his review, so they fail
    `road`. His own paths are named by place, never by name; a name the road cannot judge (outside portable
    Unicode 15.0) and a path a clone cannot write (road/tier.py `require_writable`, #747) are listed too, by
    place. Raises when the change cannot be read."""
    _base, head, start = _span(repo, base, head)
    changes, m, out = tier.read_changes_git(start, head, repo), tier.load_map(), []
    for k, (_status, path) in enumerate(changes, 1):
        place = f"changed path {k} of {len(changes)}"
        try:
            blind = codeowners.unseen([path], m)
            his = tier.classify(path, m)[0] == "WALL-FOUNDER"
        except tier.UnwritablePathError:  # never named: it may be the founder's
            out.append(f"{place} (a path some machine that clones this repository cannot write)")
            continue
        except tier.PortableNameError:
            out.append(f"{place} (a name outside portable Unicode 15.0, which cannot be judged)")
            continue
        if blind:
            out.append(place if his else f"`{shown(path)}`")
    return out


def _tree_entries(repo, rev, paths):
    records = subprocess.run(["git", "-C", repo, "--literal-pathspecs", "ls-tree", "--full-tree", "-z",
                              rev, "--", *paths], capture_output=True, check=True).stdout.split(b"\0")
    entries = {}
    for record in filter(None, records):
        mode, name = record.split(b"\t", 1)
        entries[os.fsdecode(name)] = mode.split(b" ", 1)[0]
    return entries


def _policy_blob(repo, rev, path, entries):
    if entries.get(path) not in (b"100644", b"100755"):
        raise ValueError(f"probe enrollment requires a regular file at {path}")
    return subprocess.run(["git", "-C", repo, "show", f"{rev}:{path}"], capture_output=True, check=True).stdout


def _require_probe_enrollment(repo, base, head, start):
    """The base owns the first edit through the protected map and owner files."""
    changes = {path: status for status, path in tier.read_changes_git(start, head, repo)}
    probes = [path for path in changes if os.path.dirname(path) == "db"
              and path.startswith("db/apply_probe_") and path.endswith(".py")]
    if not probes:
        return
    if start != base:
        raise ValueError("probe enrollment requires a branch based on current main. Update the branch "
                         "or replay only its outstanding contribution on current main, then run the checks again.")
    for path in probes:
        if not tier.APPLY_PROBE_NAME.fullmatch(os.path.basename(path)):
            raise ValueError(f"probe enrollment requires a valid probe filename for {path}")

    map_path, owners_path = "road/path_map.toml", ".github/CODEOWNERS"
    at_head = _tree_entries(repo, head, [map_path, owners_path, *probes])
    for path in probes:
        if changes[path] != "D" and at_head.get(path) not in (b"100644", b"100755"):
            raise ValueError(f"probe enrollment requires a regular file at {path}")
    existing = [path for path in probes if changes[path] != "A"]
    if not existing:
        return

    at_base = _tree_entries(repo, base, [map_path])
    baseline = tier.parse_map(tomllib.loads(_policy_blob(repo, base, map_path, at_base).decode("utf-8")))
    pending = [path for path in existing if not _explicit_floor_probe(path, baseline)]
    if not pending:
        return
    if changes.get(map_path) != "M":
        raise ValueError(f"probe enrollment requires changes to {map_path} for {pending}")
    candidate = tier.parse_map(tomllib.loads(_policy_blob(repo, head, map_path, at_head).decode("utf-8")))
    if any(not _explicit_floor_probe(path, candidate) for path in pending):
        raise ValueError(f"probe enrollment requires an exact effective FLOOR-TEST entry for {pending}")
    expected_owners = codeowners.render(candidate).encode("utf-8")
    if expected_owners != codeowners.render(baseline).encode("utf-8") and changes.get(owners_path) != "M":
        raise ValueError(f"probe enrollment requires changes to {owners_path} for {pending}")
    owners = _policy_blob(repo, head, owners_path, at_head)
    if owners != expected_owners:
        raise ValueError("probe enrollment requires the generated CODEOWNERS for the candidate map")


def _explicit_floor_probe(path, m):
    klass, rule = tier.classify(path, m)
    return klass == "FLOOR-TEST" and rule["glob"] == path and not rule["retired"]


def tier_flags(repo, base, head, tree=None, *, require_probe_enrollment=False):
    """Run road/tier.py on the change from the merge base of base and head to head: two commits' trees are
    compared, nothing is checked out. Trust is read at `base` itself (the caller names main's tip), not at the
    merge base: a change cut from an old commit must not carry that old commit's trust. tree: a checkout whose
    test files tier.py reads. -> (flags, tier's answer). Any failure gives the full weight, and says why."""
    try:
        base, head, start = _span(repo, base, head)
    except Exception as e:  # could not compute: the full weight
        return dict(FULL), {"line": f"the tier could not be computed ({type(e).__name__}: {e}): "
                                    "the change carries the full weight", "reasons": {}}
    if require_probe_enrollment:
        _require_probe_enrollment(repo, base, head, start)
    try:
        done = subprocess.run([sys.executable, os.path.join(HERE, "tier.py"), "--base", start, "--head", head,
                               "--trust-at", base, *(["--tree", os.path.abspath(tree)] if tree else [])],
                              cwd=repo, capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError(done.stderr.strip()[-300:] or f"tier.py exit {done.returncode}")
        answer = json.loads(done.stdout)
        return {f: answer["needs"][f] is True for f in FLAGS}, answer
    except Exception as e:  # could not compute: the full weight
        return dict(FULL), {"line": f"the tier could not be computed ({type(e).__name__}: {e}): "
                                    "the change carries the full weight", "reasons": {}}


def _say(text, key="GITHUB_STEP_SUMMARY"):
    print(text)
    if os.environ.get(key):
        with open(os.environ[key], "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def cmd_plan(a):
    plan(a.event, a.mode, FULL)  # an event or a mode with no plan is refused before anything runs
    flags, answer = tier_flags(a.repo or ".", a.base, a.head, a.tree or None,
                               require_probe_enrollment=a.event == "pull_request_target")
    need = plan(a.event, a.mode, flags)
    out = {**{f: flags[f] for f in FLAGS}, **{"run_" + j: need[j] for j in JOBS}}
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.writelines(f"{k}={'true' if v else 'false'}\n" for k, v in out.items())
    reasons = answer.get("reasons", {})
    text = [f"### The tier of this change ({shown(a.event)}{', mode ' + shown(a.mode) if a.mode else ''})", "",
            shown(answer.get("line", "")), "", "| flag | | first paths that ask |", "|---|---|---|"]
    text += [f"| {f} | {'YES' if flags[f] else 'no'} | {', '.join(f'`{shown(p)}`' for p in reasons.get(f, []))} |"
             for f in FLAGS]
    unbound = (f" Note: {UNBOUND_APPROVAL}." if flags["approval"] and approval_status.identity() == ("", True) else "")
    text += ["", "This run needs: " + (", ".join(j for j in JOBS if need[j]) or "nothing beyond the tier") + ".",
             "`founder` is asked by GitHub through the code-owner file, not by a job; `approval` is asked by the "
             "`approval` job: an approver's status on the head commit (APPROVAL.md)." + unbound]
    if not a.tree:
        text.append("`suite` is by the paths' classes alone here: checks.yml also reads which files the tests name.")
    blind = []
    if a.event == "pull_request_target":  # road.yml, read from main: the guard no change can alter (see the header)
        try:
            blind = unseen(a.repo or ".", a.base, a.head)
        except Exception as e:  # a guard that cannot run has not passed
            blind = None
            text += ["", f"**`road` fails:** the guard of the founder's paths could not run ({type(e).__name__}: "
                         f"{shown(e)}), so no change can be shown to leave them seen."]
        if blind:
            text += ["", f"**`road` fails:** the code-owner file cannot see {len(blind)} changed path(s) on which a wall "
                         "that asks for the founder stands (another letter case or Unicode form): " + ", ".join(blind)
                         + ". GitHub would not ask him for them, and `road` does not read his review. Spell each as "
                         "road/path_map.toml spells it."]
    _say("\n".join(text))
    return 1 if blind or blind is None else 0


def cmd_attack(a):
    if not re.fullmatch(r"[0-9a-f]{40}", a.head):
        raise ValueError("--head is the head commit's id, forty hex digits")
    with open(a.statuses, encoding="utf-8") as fh:
        statuses = json.load(fh)
    if not isinstance(statuses, list):
        raise ValueError("the statuses file does not hold a list")
    # any value but a plain `false` asks for the attack, as for the approval (#959, line B: it only narrows)
    ok, words = attack(a.attack != "false", a.after == "true", statuses, attack_status.identity(), a.head, a.author)
    _say(f"### attack: {'passes' if ok else 'FAILS'}\n\n{words}")
    return 0 if ok else 1


def cmd_approval(a):
    if not re.fullmatch(r"[0-9a-f]{40}", a.head):
        raise ValueError("--head is the head commit's id, forty hex digits")
    with open(a.statuses, encoding="utf-8") as fh:
        statuses = json.load(fh)
    if not isinstance(statuses, list):
        raise ValueError("the statuses file does not hold a list")
    ok, words = approval(a.approval != "false", statuses, approval_status.identity(), a.head, a.author)
    _say(f"### approval: {'passes' if ok else 'FAILS'}\n\n{words}")
    return 0 if ok else 1


def cmd_verdict(a):
    jobs = [j for j in a.jobs.split(",") if j]
    if not jobs or set(jobs) - set(JOBS):
        raise ValueError(f"--jobs names jobs of {JOBS}")
    needs = json.loads(os.environ["NEEDS"])
    outputs = needs.get("tier", {}).get("outputs") or {}
    needed = {j: outputs.get("run_" + j) != "false" for j in jobs}  # anything but a plain `false` is needed
    ok, lines = verdict(needs.get("tier", {}).get("result"), needed, {j: needs.get(j, {}).get("result") for j in jobs})
    _say(f"### {'passes' if ok else 'FAILS'}\n\n" + "\n".join(f"- {shown(line)}" for line in lines))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("verb", choices=("plan", "attack", "approval", "verdict"))
    for name in ("event", "mode", "base", "head", "repo", "tree", "attack", "after", "approval", "statuses", "author",
                 "jobs"):
        ap.add_argument("--" + name, default="")
    a = ap.parse_args(argv)
    try:
        return {"plan": cmd_plan, "attack": cmd_attack, "approval": cmd_approval, "verdict": cmd_verdict}[a.verb](a)
    except Exception as e:  # a decision that cannot be made fails its job, and so the result job
        print(f"decide.py {a.verb}: {type(e).__name__}: {shown(e)}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
