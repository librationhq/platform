#!/usr/bin/env python3
"""road/decide.py: the decisions of the two required workflows, outside the YAML so that they can be run and
tabled without GitHub. The workflows call these three verbs and decide nothing themselves.

    decide.py plan --event E [--mode QUEUE|NO-QUEUE] --base COMMIT --head COMMIT [--repo DIR] [--tree DIR]
        uses road/tier.py (beside this file) to classify the change in DIR and says which jobs this run needs.
        Trust is read at COMMIT, the base as given (main's tip), never at the point the change was cut from.
        --tree: a checkout whose tests are read, so that a prose or tool file a test names gets the suite.
    decide.py attack --attack true|false --after true|false --statuses FILE --head <40 hex> --author LOGIN
        road.yml's `attack` job: FILE is GitHub's list of the head commit's statuses; LOGIN opened the pull request
    decide.py verdict --jobs a,b,c
        a result job (`road`, `checks`): reads the named jobs' results from $NEEDS (JSON)

WHAT A RUN NEEDS (`plan`), from the event, the one mode line and the tier's flags:
  road.yml, a pull request to main (pull_request_target; no code of the change runs):
      attack, when the tier asks for it or says it is owed after the merge. The mode does not bear on it.
      existing standalone migration probes need an exact wall rule and generated ownership before changes.
  checks.yml, where the change's code runs:
      a pull request      the fast checks; the suite when the tier asks for it AND the mode is NO-QUEUE
      a merge group       the fast checks; the suite when the tier asks for it (the exact candidate)
      a push to main      the fast checks, and the suite when the tier asks: in BOTH modes. A mode line set
                          without a queue must not leave the suite unrun; dropping the run on main is a later
                          change, made when the queue has been seen to run it.
  `fixed` (the checks run once beside the suite's jobs) goes with the suite.
When the tier cannot be computed the change carries the full weight: suite, attack and founder.

THE VERDICT of a result job: it passes when the tier job succeeded and every NEEDED job's result is `success`.
A job that was not needed counts as passed, whatever GitHub calls it. `founder` is not a job: GitHub asks for
the founder through the code-owner file; the flag is shown in the summary.

THE ATTACK: the status that decides is the newest `attack` status on the head commit itself that counts
(road/attack_status.py: `counting`); it must be `success`. Nothing else passes: a pending one (a reviewer that
could not judge) never does, and a failure stands until a later success on the same commit.
road/attack_identity.toml says whose status counts: the named creator's, unless that creator is the pull
request's own author (then nobody's); with none named, nobody's (the default), or anybody's where the file
allows the unbound mode.

WHAT IS PRINTED: every text an author chose (a file name, a status's words) goes through road/scan.py's `shown`.
Standard library only; runs on Python 3.12."""
import argparse, json, os, re, subprocess, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import attack_status, codeowners, tier  # noqa: E402
from scan import shown  # noqa: E402  (how an author-chosen text is printed)

FLAGS = ("suite", "attack", "founder", "attack_after_merge")
FULL = {"suite": True, "attack": True, "founder": True, "attack_after_merge": False}
MODES = ("QUEUE", "NO-QUEUE")
JOBS = ("fast", "suite", "fixed", "attack")
UNBOUND = ("the attack status is not bound to an identity: the separation of maker and reviewer rests on the "
           "orchestrator")
UNNAMED = ("no reviewer identity is named: the founder names one in road/attack_identity.toml, or allows the "
           "unbound mode there")
OWN = ("the named reviewer is the author of this pull request: no status counts, because a reviewer attacks only "
       "what it did not build")


def plan(event, mode, flags):
    """-> {job: needed} for JOBS."""
    if event == "pull_request_target":
        need = (False, False, flags["attack"] or flags["attack_after_merge"])
    elif mode not in MODES:
        raise ValueError(f"the mode line must be one of {MODES}, found {mode!r}")
    elif event == "pull_request":
        need = (True, flags["suite"] and mode == "NO-QUEUE", False)
    elif event == "merge_group":
        need = (True, flags["suite"], False)
    elif event == "push":  # in QUEUE mode too: see the header
        need = (True, flags["suite"], False)
    else:
        raise ValueError(f"no plan for the event {event!r}")
    fast, suite, attack = (bool(x) for x in need)
    return {"fast": fast, "suite": suite, "fixed": suite, "attack": attack}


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
    if not creator and not unbound_allowed:
        return False, f"the tier asks for an attack before the merge and no status can count: {UNNAMED}."
    if creator and (not author or creator.casefold() == author.casefold()):  # GitHub compares logins without case
        return False, ("the tier asks for an attack before the merge and no status can count: "
                       + (f"{OWN} (`{shown(creator)}`)." if author else
                          "the pull request's author was not given, so the named reviewer cannot be told from it."))
    counted = attack_status.counting(statuses, who, head)
    s = counted[0] if counted else None
    if s and s.get("state") == "success":
        return True, (f"the head commit's newest `{attack_status.CONTEXT}` status that counts is success "
                      f"({shown(s.get('description'))}). {bound}")
    missing = (f"its newest `{attack_status.CONTEXT}` status that counts is {shown(s.get('state'))} "
               f"({shown(s.get('description'))})" if s else f"it carries no `{attack_status.CONTEXT}` status that counts")
    stands = next((x for x in counted[1:] if s.get("state") == "pending" and x.get("state") in ("failure", "error")), None)
    if stands:
        missing += f"; behind it a failure stands ({shown(stands.get('description'))})"
    return False, (f"the tier asks for an attack before the merge and the head commit has none that passed: {missing}. "
                   "What is missing: a reviewer who built none of this change attacks it, and "
                   "`road/attack_status.py --apply` records PASS on this very commit. Then add a line that names the "
                   "verdict to the pull request's description: an edit of the description starts `road` again, and "
                   "it judges again (closing and reopening the pull request does it too, at the price of a second "
                   f"run of `checks`). {bound}")


def _revisions(repo, base, head):
    def commit(name):
        return subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", "--end-of-options",
                               name + "^{commit}"], capture_output=True, text=True, check=True).stdout.strip()
    return commit(base), commit(head)


def _pr_changes(repo, base, head):
    """Paths changed on the branch, less entries already identical on main (including mode)."""
    starts = subprocess.run(["git", "-C", repo, "merge-base", "--all", base, head], capture_output=True,
                            text=True, check=True).stdout.splitlines()
    if len(starts) != 1:
        raise ValueError("update the branch onto current main: the PR has no unique merge base")
    start = starts[0]
    changes = tier.read_changes_git(start, head, repo)
    if start == base:
        return changes

    # A rename on main can cause Git to apply the branch's edit or addition at
    # another name. A raw-head workflow has no merged tree to classify in that case.
    main_changes = tier.read_changes_git(start, base, repo)
    removed = {path for status, path in main_changes if status in ("D", "T")}
    if removed and any(status in ("A", "T") for status, _ in main_changes):
        added_dirs = {folder for status, path in changes if status in ("A", "T")
                      for folder in _parent_dirs(path)}
        shared_dirs = added_dirs.intersection(folder for path in removed for folder in _parent_dirs(path))
        entries = _tree_entries(repo, base, sorted(shared_dirs)) if shared_dirs else {}
        moved_dir = any(not entries.get(folder, b"").startswith(b"040000 tree ") for folder in shared_dirs)
        if moved_dir or any(path in removed for status, path in changes if status != "D"):
            raise ValueError("update the branch onto current main: a concurrent move may change a proposed path")
    # Main-only changes are outside the branch delta. On a squash stack, the
    # branch delta may also contain earlier work already landed unchanged.
    different = {path for _, path in tier.read_changes_git(base, head, repo)}
    return [(status, path) for status, path in changes if path in different]


def _parent_dirs(path):
    folder = os.path.dirname(path)
    while folder:
        yield folder
        folder = os.path.dirname(folder)


def _tree_entries(repo, rev, paths):
    records = subprocess.run(["git", "-C", repo, "--literal-pathspecs", "ls-tree", "--full-tree", "-z",
                              rev, "--", *paths], capture_output=True, check=True).stdout.split(b"\0")
    entries = {}
    for record in filter(None, records):
        entry, name = record.split(b"\t", 1)
        entries[os.fsdecode(name)] = entry
    return entries


def _regular_blob(entry):
    return entry.startswith((b"100644 blob ", b"100755 blob "))


def _policy_blob(repo, rev, path, entries):
    if not _regular_blob(entries.get(path, b"")):
        raise ValueError(f"probe enrollment requires a regular file at {path}")
    return subprocess.run(["git", "-C", repo, "show", f"{rev}:{path}"], capture_output=True, check=True).stdout


def _require_probe_enrollment(repo, base, head, changes):
    """The base owns the first edit through the protected map and owner files."""
    probes = [path for path in changes if os.path.dirname(path) == "db"
              and path.startswith("db/apply_probe_") and path.endswith(".py")]
    if not probes:
        return
    for path in probes:
        if not tier.APPLY_PROBE_NAME.fullmatch(os.path.basename(path)):
            raise ValueError(f"probe enrollment requires a valid probe filename for {path}")

    map_path, owners_path = "road/path_map.toml", ".github/CODEOWNERS"
    at_base = _tree_entries(repo, base, [map_path, *probes])
    at_head = _tree_entries(repo, head, [map_path, owners_path, *probes])
    existing = []
    for path in probes:
        if changes[path] != "D":
            proposed = at_head.get(path, b"")
            if not _regular_blob(proposed):
                raise ValueError(f"probe enrollment requires a regular file at {path}")
        if changes[path] != "A" or path in at_base:
            existing.append(path)
    if not existing:
        return

    baseline = tier.parse_map(tomllib.loads(_policy_blob(repo, base, map_path, at_base).decode("utf-8")))
    pending = [path for path in existing if not _explicit_floor_probe(path, baseline)]
    if not pending:
        return
    if changes.get(map_path) != "M" or changes.get(owners_path) != "M":
        raise ValueError(f"probe enrollment requires changes to {map_path} and {owners_path} for {pending}")
    candidate = tier.parse_map(tomllib.loads(_policy_blob(repo, head, map_path, at_head).decode("utf-8")))
    if any(not _explicit_floor_probe(path, candidate) for path in pending):
        raise ValueError(f"probe enrollment requires an exact effective FLOOR-TEST entry for {pending}")
    owners = _policy_blob(repo, head, owners_path, at_head)
    if owners != codeowners.render(candidate).encode("utf-8"):
        raise ValueError("probe enrollment requires the generated CODEOWNERS for the candidate map")


def _explicit_floor_probe(path, m):
    klass, rule = tier.classify(path, m)
    return klass == "FLOOR-TEST" and rule["glob"] == path and not rule["retired"]


def tier_flags(repo, base, head, tree=None, *, require_probe_enrollment=False):
    """Classify the proposed contribution, with trust read at the supplied base.
    The target event has the raw PR head. The other workflows already supply a
    merge candidate or push result and its base, so compare their two trees.
    Enrollment failures stop the deciding job. Classification failures take full weight."""
    if require_probe_enrollment:
        base, head = _revisions(repo, base, head)
        changes = _pr_changes(repo, base, head)
        _require_probe_enrollment(repo, base, head, {path: status for status, path in changes})
    try:
        if not require_probe_enrollment:
            base, head = _revisions(repo, base, head)
            changes = tier.read_changes_git(base, head, repo)
        answer = tier.assess(changes, repo=repo, trust_at=base, tree=tree)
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
    text += ["", "This run needs: " + (", ".join(j for j in JOBS if need[j]) or "nothing beyond the tier") + ".",
             "`founder` is asked by GitHub through the code-owner file, not by a job."]
    if not a.tree:
        text.append("`suite` is by the paths' classes alone here: checks.yml also reads which files the tests name.")
    _say("\n".join(text))
    return 0


def cmd_attack(a):
    if not re.fullmatch(r"[0-9a-f]{40}", a.head):
        raise ValueError("--head is the head commit's id, forty hex digits")
    with open(a.statuses, encoding="utf-8") as fh:
        statuses = json.load(fh)
    if not isinstance(statuses, list):
        raise ValueError("the statuses file does not hold a list")
    ok, words = attack(a.attack == "true", a.after == "true", statuses, attack_status.identity(), a.head, a.author)
    _say(f"### attack: {'passes' if ok else 'FAILS'}\n\n{words}")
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
    ap.add_argument("verb", choices=("plan", "attack", "verdict"))
    for name in ("event", "mode", "base", "head", "repo", "tree", "attack", "after", "statuses", "author", "jobs"):
        ap.add_argument("--" + name, default="")
    a = ap.parse_args(argv)
    try:
        return {"plan": cmd_plan, "attack": cmd_attack, "verdict": cmd_verdict}[a.verb](a)
    except Exception as e:  # a decision that cannot be made fails its job, and so the result job
        print(f"decide.py {a.verb}: {type(e).__name__}: {shown(e)}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
