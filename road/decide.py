#!/usr/bin/env python3
"""road/decide.py: the decisions of the two required workflows, outside the YAML so that they can be run and
tabled without GitHub. The workflows call these three verbs and decide nothing themselves.

    decide.py plan --event E [--mode QUEUE|NO-QUEUE] [--ref REF] --base COMMIT --head COMMIT [--repo DIR]
        runs road/tier.py (beside this file) on the change in DIR and says which jobs this run needs
    decide.py attack --attack true|false --after true|false --statuses FILE --head <40 hex>
        road.yml's `attack` job: FILE is GitHub's list of the head commit's statuses
    decide.py verdict --jobs a,b,c
        a result job (`road`, `checks`): reads the named jobs' results from $NEEDS (JSON)

WHAT A RUN NEEDS (`plan`), from the event, the one mode line and the tier's flags:
  road.yml, a pull request to main (pull_request_target; no code of the change runs):
      attack, when the tier asks for it or says it is owed after the merge. The mode does not bear on it.
  checks.yml, where the change's code runs:
      a pull request      the fast checks; the suite when the tier asks for it AND the mode is NO-QUEUE
      a merge group       the fast checks; the suite when the tier asks for it (the exact candidate, once)
      a push to main      NO-QUEUE: the fast checks, and the suite when the tier asks; QUEUE: nothing
      a push to reform/suite-*   (experiment) the fast checks and the suite, as a merge group that needs it
  `fixed` (the checks run once beside the suite's jobs) goes with the suite.
When the tier cannot be computed the change carries the full weight: suite, attack and founder.

THE VERDICT of a result job: it passes when the tier job succeeded and every NEEDED job's result is `success`.
A job that was not needed counts as passed, whatever GitHub calls it. `founder` is not a job: GitHub asks for
the founder through the code-owner file; the flag is shown in the summary.

THE ATTACK: the status that decides is the newest `attack` status on the head commit itself that counts
(road/attack_status.py: `newest`); it must be `success`. road/attack_identity.toml says whose status counts:
the named creator's; with none named, nobody's (the default), or anybody's where the file allows the unbound mode.
Standard library only; runs on Python 3.12."""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import attack_status  # noqa: E402  (the status's name, whose counts, and which is the newest)

FLAGS = ("suite", "attack", "founder", "attack_after_merge")
FULL = {"suite": True, "attack": True, "founder": True, "attack_after_merge": False}
MODES = ("QUEUE", "NO-QUEUE")
JOBS = ("fast", "suite", "fixed", "attack")
EXPERIMENT_SUITE = "refs/heads/reform/suite-"  # EXPERIMENT: leaves at enactment, with its trigger in checks.yml
UNBOUND = ("the attack status is not bound to an identity: the separation of maker and reviewer rests on the "
           "orchestrator")
UNNAMED = ("no reviewer identity is named: the founder names one in road/attack_identity.toml, or allows the "
           "unbound mode there")


def plan(event, mode, ref, flags):
    """-> {job: needed} for JOBS."""
    if event == "pull_request_target":
        need = (False, False, flags["attack"] or flags["attack_after_merge"])
    elif mode not in MODES:
        raise ValueError(f"the mode line must be one of {MODES}, found {mode!r}")
    elif event == "pull_request":
        need = (True, flags["suite"] and mode == "NO-QUEUE", False)
    elif event == "merge_group":
        need = (True, flags["suite"], False)
    elif event == "push" and ref.startswith(EXPERIMENT_SUITE):
        need = (True, True, False)
    elif event == "push":
        need = (mode == "NO-QUEUE", flags["suite"] and mode == "NO-QUEUE", False)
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


def attack(needs_attack, after_merge, statuses, who, head):
    """-> (passes, words). statuses: GitHub's list for the commit `head`, newest first; who: (creator,
    unbound_allowed) as road/attack_status.py's `identity()` gives it."""
    creator, unbound_allowed = who
    bound = (f"Only a status created by `{creator}` counts (road/attack_identity.toml)." if creator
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
    s = attack_status.newest(statuses, who, head)
    if s and s.get("state") == "success":
        return True, (f"the head commit's newest `{attack_status.CONTEXT}` status that counts is success "
                      f"({s.get('description')}). {bound}")
    missing = (f"its newest `{attack_status.CONTEXT}` status that counts is {s.get('state')} ({s.get('description')})"
               if s else f"it carries no `{attack_status.CONTEXT}` status that counts")
    return False, (f"the tier asks for an attack before the merge and the head commit has none that passed: {missing}. "
                   "What is missing: a reviewer who built none of this change attacks it, and "
                   "`road/attack_status.py --apply` records the verdict on this very commit; then re-run this job. "
                   f"{bound}")


def tier_flags(repo, base, head):
    """Run road/tier.py on the change from the merge base of base and head to head: two commits' trees are
    compared, nothing is checked out. -> (flags, tier's answer). Any failure gives the full weight, and says why."""
    try:
        def commit(name):
            return subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", "--end-of-options",
                                   name + "^{commit}"], capture_output=True, text=True, check=True).stdout.strip()
        base, head = commit(base), commit(head)
        start = subprocess.run(["git", "-C", repo, "merge-base", base, head], capture_output=True, text=True,
                               check=True).stdout.strip()
        done = subprocess.run([sys.executable, os.path.join(HERE, "tier.py"), "--base", start, "--head", head],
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
    plan(a.event, a.mode, a.ref, FULL)  # an event or a mode with no plan is refused before anything runs
    flags, answer = tier_flags(a.repo or ".", a.base, a.head)
    need = plan(a.event, a.mode, a.ref, flags)
    out = {**{f: flags[f] for f in FLAGS}, **{"run_" + j: need[j] for j in JOBS}}
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.writelines(f"{k}={'true' if v else 'false'}\n" for k, v in out.items())
    text = [f"### The tier of this change ({a.event}{', mode ' + a.mode if a.mode else ''})", "", answer.get("line", ""),
            "", "| flag | | first paths that ask |", "|---|---|---|"]
    text += [f"| {f} | {'YES' if flags[f] else 'no'} | {', '.join(f'`{p}`' for p in answer.get('reasons', {}).get(f, []))} |"
             for f in FLAGS]
    text += ["", "This run needs: " + (", ".join(j for j in JOBS if need[j]) or "nothing beyond the tier") + ".",
             "`founder` is asked by GitHub through the code-owner file, not by a job."]
    _say("\n".join(text))
    return 0


def cmd_attack(a):
    with open(a.statuses, encoding="utf-8") as fh:
        ok, words = attack(a.attack == "true", a.after == "true", json.load(fh), attack_status.identity(), a.head)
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
    _say(f"### {'passes' if ok else 'FAILS'}\n\n" + "\n".join(f"- {line}" for line in lines))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("verb", choices=("plan", "attack", "verdict"))
    for name in ("event", "mode", "ref", "base", "head", "repo", "attack", "after", "statuses", "jobs"):
        ap.add_argument("--" + name, default="")
    a = ap.parse_args(argv)
    try:
        return {"plan": cmd_plan, "attack": cmd_attack, "verdict": cmd_verdict}[a.verb](a)
    except Exception as e:  # a decision that cannot be made fails its job, and so the result job
        print(f"decide.py {a.verb}: {type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
