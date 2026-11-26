#!/usr/bin/env python3
"""road/decide.py: the decisions of the two required workflows, outside the YAML so that they can be run and
tabled without GitHub. The workflows call these six verbs and decide nothing themselves; each verb takes only its
own options.

    decide.py plan --event E [--mode QUEUE|NO-QUEUE] [--for road] --base COMMIT --head COMMIT [--repo DIR] [--tree DIR]
        runs road/tier.py (beside this file) on the change in DIR and says which jobs this run needs.
        Trust is read at COMMIT, the base as given (main's tip), never at the point the change was cut from.
        --tree: a checkout whose tests are read, so that a prose or tool file a test names gets the suite.
        --for road: road.yml's plan, for a pull request or a merge group alike (#435).
    decide.py attack --attack true|false --after true|false --statuses FILE --head <40 hex> --author LOGIN [--event E]
        road.yml's `attack` job: FILE is GitHub's list of the head commit's statuses; LOGIN opened the pull request.
        Any value of --attack but a plain `false` asks for it. On a merge group (--event merge_group) the words say
        that the pull request has left the queue, and an empty LOGIN is refused.
    decide.py approval --approval true|false --statuses FILE --head <40 hex> --author LOGIN [--event E]
        road.yml's `approval` job, likewise (#959). Any value of --approval but a plain `false` asks for it.
    decide.py number --ref R
        a merge group (#435): the pull request its queue branch names, `[refs/heads/]gh-readonly-queue/main/pr-N-<40
        hex>`, N with no leading zero; written to $GITHUB_OUTPUT as `number`. Any other text: refused, exit 1.
    decide.py group --ref R --pull FILE --base B --head C
        a merge group (#435), run where its programs were checked out: it passes only when R names pull request N;
        FILE (GitHub's record of N) is open into main with a 40-hex head H and a readable author; B is HEAD (the
        commit the programs were read at) and main's tip as this job fetched it (refs/remotes/origin/main); the
        candidate C has exactly one parent, B; H, fetched by id, merges onto B by git's own merge (`merge-tree`) to
        C's tree. Then `head` and `author` go to $GITHUB_OUTPUT. Otherwise exit 1 with one routine line. So a group
        of more than one pull request, or one built on an entry not yet landed, is refused at any setting of the
        queue. It writes nothing to GitHub; git's merge reads the files both sides changed, as data, and runs none.
    decide.py verdict --jobs a,b,c
        a result job (`road`, `checks`): reads the named jobs' results from $NEEDS (JSON)

WHAT A RUN NEEDS (`plan`), from the event, the one mode line and the tier's flags:
  road.yml, a pull request to main (pull_request_target; no code of the change runs), and with `--for road` a merge
  group (main's programs at the group's base; the change is the candidate's own diff, trust is read at the base):
      attack, when the tier asks for it or says it is owed after the merge; approval, when the tier asks for it.
      The mode does not bear on either.
  checks.yml, where the change's code runs:
      a pull request      the fast checks; the suite when the tier asks for it AND the mode is NO-QUEUE
      a merge group       the fast checks; the suite when the tier asks for it (the exact candidate)
      a push to main      the fast checks, and the suite when the tier asks: in BOTH modes. A mode line set
                          without a queue must not leave the suite unrun; dropping the run on main is a later
                          change, made when the queue has been seen to run it.
  `fixed` (the checks run once beside the suite's jobs) goes with the suite.
  checks.yml never runs the attack or the approval: they are road.yml's.
When the tier cannot be computed the change carries the full weight: suite, attack, founder and approval.

THE FOUNDER'S TWIN GUARD (`unseen`), for road.yml only (pull_request_target, or `--for road`): `plan` fails, in words, when the change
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
import argparse, json, os, re, subprocess, sys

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
# #435: a merge group. The queue's branch names; a login GitHub gives; what each refusal says, and its next act.
QUEUE_REF = re.compile(r"(?:refs/heads/)?gh-readonly-queue/main/pr-([1-9][0-9]*)-([0-9a-f]{40})")
LOGIN = re.compile(r"[A-Za-z0-9-]+(?:\[bot\])?")
HEX40 = re.compile(r"[0-9a-f]{40}")
LEFT = "This pull request has left the merge queue: "
NONE_COUNTS = ("No status on its head can count while this holds, so it cannot pass a group: do not enqueue it again until "
               "that changes.")
AGAIN = "then enqueue the pull request again. Editing its description re-judges only the pull request, not a group."
_SETTINGS = ("The queue's settings are not what the road expects: report it on #435 with this run, and enqueue nothing "
             "until the settings are read back.")
_BINDING = ("This refusal is the road's binding, not a fault found in the change: do not enqueue again; report it on #435 "
            "with this run.")
SAY = {
    "names": "The merge group names pull request #{n}.",
    "read_at": "Main's programs were read at {b}, the group's base.",
    "branch": "Refused: the merge group's branch name does not name one pull request into main. The queue's branch "
              "names are GitHub's: report it on #435 with this run.",
    "other": "Refused: the merge group names pull request #{n} but GitHub's record is of #{m}. Report it on #435 with "
             "this run; do not enqueue again.",
    "closed": "Refused: pull request #{n} is not open into main. The queue has dropped it. If it was closed, reopen it; "
              "if its base branch was changed, change it back to main; then enqueue it again, only if it should land into "
              "main.",
    "head": "Refused: GitHub's record of pull request #{n} names no head commit the road can read. Report it on #435 "
            "with this run.",
    "author": "Refused: pull request #{n}'s author is not a GitHub login the road can read. Report it on #435 with this "
              "run.",
    "programs": "Refused: the road's programs were read at {p}, not at the merge group's base {b}. The workflow is not "
                "what the road expects: report it on #435 with this run; do not enqueue again.",
    "base": "Refused: the merge group's base {b} is not main's tip {m} as this job fetched it. If main moved after the "
            "group was built, GitHub is expected to build the group again on the new tip; if the entry does not reappear "
            "in the queue, enqueue it again. If main did not move, a group is built only on main's tip, one pull request "
            "at a time: " + _SETTINGS[0].lower() + _SETTINGS[1:],
    "nomain": "Refused: this job's fetch of main gave no main, so the merge group's base {b} was not compared with main's "
              "tip: nothing about the change was judged. Report it on #435 with this run.",
    "parents": "Refused: the candidate has {p} parents; a group holds one pull request, squashed onto its base. "
               + _SETTINGS,
    "parent": "Refused: the candidate's parent {p} is not the merge group's base {b}; a group holds one pull request, "
              "squashed onto its base. " + _SETTINGS,
    "tree": "Refused: the candidate is not pull request #{n}'s current head {h} merged onto main's tip {b}: its tree "
            "differs. If the pull request was pushed after it entered the queue, that push removed it: enqueue it "
            "again once its checks pass on the new head. If it was not pushed, " + _BINDING[0].lower() + _BINDING[1:],
    "merge": "Refused: pull request #{n}'s head {h} does not merge onto main's tip {b} by git's own merge, though "
             "GitHub built a candidate. If the pull request was pushed after it entered the queue, that push removed it: "
             "resolve the conflict with main, and enqueue it again once its checks pass on the new head. If it was not "
             "pushed, " + _BINDING[0].lower() + _BINDING[1:],
    "fetch": "Refused: pull request #{n}'s head {h}, as GitHub's record names it, could not be fetched by its id: nothing "
             "about the change was judged. Report it on #435 with this run, and enqueue the pull request again only once "
             "that fetch is understood.",
    "bound": "The candidate is pull request #{n}'s head {h}, merged onto main's tip {b}: the attack and the approval are "
             "read on {h}.",
    "unread": "GitHub's record of pull request #{n} could not be read: nothing about the change was judged, and "
              "enqueuing it again is fine.",
}


def plan(event, mode, flags, for_=None):
    """-> {job: needed} for JOBS. for_="road": road.yml's plan, which judges a merge group as a pull request (#435)."""
    if for_ is not None and (for_ != "road" or event not in ("pull_request_target", "merge_group")):
        raise ValueError(f"no plan for road.yml under the event {event!r}")
    if event == "pull_request_target" or for_ == "road":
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


def attack(needs_attack, after_merge, statuses, who, head, author="", group=False):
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
                "run of `checks`).", bound, "attack", group and f"A reviewer who built none of this change attacks it "
                f"and records PASS on {head} with `road/attack_status.py --apply`; {AGAIN}")


def held(asks, context, statuses, who, head, author, unnamed, own, untold, cure, bound, what="", group=""):
    """The rule the attack and the approval share. -> (passes, words). The status that decides is the newest one
    of `context` on the head commit itself that counts (road/attack_status.py `counting`); it must be `success`.
    asks: what the tier asks for, in words; unnamed, own, untold: why none can count (nobody named; the named
    creator opened the pull request; the author was not given); cure: what is missing and how to get it."""
    creator, unbound_allowed = who
    author = author.strip()  # blanks only: not given
    left, again = (LEFT, f" {NONE_COUNTS}") if group else ("", "")  # a group where no status can count (#435)
    if not creator and not unbound_allowed:
        return False, f"{left}the tier asks for {asks} and no status can count: {unnamed}.{again}"
    if creator and (not author or creator.casefold() == author.casefold()):  # GitHub compares logins without case
        return False, f"{left}the tier asks for {asks} and no status can count: " + (own if author else untold) + again
    counted = attack_status.counting(statuses, who, head, context)
    s = counted[0] if counted else None
    if s and s.get("state") == "success":
        return True, f"the head commit's newest `{context}` status that counts is success ({shown(s.get('description'))}). {bound}"
    missing = (f"its newest `{context}` status that counts is {shown(s.get('state'))} "
               f"({shown(s.get('description'))})" if s else f"it carries no `{context}` status that counts")
    stands = next((x for x in counted[1:] if s.get("state") == "pending" and x.get("state") in ("failure", "error")), None)
    if stands:
        missing += f"; behind it a failure stands ({shown(stands.get('description'))})"
    if group:
        return False, f"{LEFT}its head {head} has no passing {what} that counts ({missing}). {group} {bound}"
    return False, f"the tier asks for {asks} and the head commit has none that passed: {missing}. {cure} {bound}"


def approval(needs_approval, statuses, who, head, author="", group=False):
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
                         "of the description starts `road` again, and it judges again.", bound, "approval",
                         group and "An approver who neither made, attacked nor orchestrated this change checks it as "
                         f"APPROVAL.md says and records GRANTED on {head} with `road/approval_status.py --apply`; {AGAIN}")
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


def tier_flags(repo, base, head, tree=None):
    """Run road/tier.py on the change from the merge base of base and head to head: two commits' trees are
    compared, nothing is checked out. Trust is read at `base` itself (the caller names main's tip), not at the
    merge base: a change cut from an old commit must not carry that old commit's trust. tree: a checkout whose
    test files tier.py reads. -> (flags, tier's answer). Any failure gives the full weight, and says why."""
    try:
        base, head, start = _span(repo, base, head)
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


def _git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def _out(**values):
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.writelines(f"{k}={v}\n" for k, v in values.items())


def _refuse(key, **values):
    _say(SAY[key].format(**values))
    return 1


def cmd_number(a):
    found = QUEUE_REF.fullmatch(a.ref)
    if not found:
        _say(f"{SAY['branch']}\nThe branch name, as given: `{shown(a.ref)}`.")
        return 1
    _out(number=int(found.group(1)))
    _say(SAY["names"].format(n=int(found.group(1))) + f" Its branch name carries {found.group(2)}, which the road does not read.")
    return 0


def bind(ref, pull, base, cand):
    """#435: -> (the routine line's key, its values) of the first condition the merge group fails, or (None, the
    bound pull request's head and author). Run in the checkout of the programs; see the header."""
    found = QUEUE_REF.fullmatch(ref)
    if not found:
        return "branch", {}
    n = int(found.group(1))
    if not isinstance(pull, dict):
        return "unread", {"n": n}
    if type(pull.get("number")) is not int or pull["number"] != n:  # (a bool is not a number)
        return "other", {"n": n, "m": shown(json.dumps(pull.get("number")))}
    if pull.get("state") != "open" or (pull.get("base") or {}).get("ref") != "main":
        return "closed", {"n": n}
    head, login = (pull.get("head") or {}).get("sha"), (pull.get("user") or {}).get("login")
    if not isinstance(head, str) or not HEX40.fullmatch(head):
        return "head", {"n": n}
    if not isinstance(login, str) or not LOGIN.fullmatch(login):
        return "author", {"n": n}
    if not HEX40.fullmatch(base) or not HEX40.fullmatch(cand):
        raise ValueError("--base and --head are commit ids, forty hex digits")
    here = _git("rev-parse", "--verify", "HEAD^{commit}").stdout.strip()
    if here != base:
        return "programs", {"p": shown(here), "b": base}
    tip = _git("rev-parse", "--verify", "--quiet", "refs/remotes/origin/main^{commit}").stdout.strip()
    if not tip:
        return "nomain", {"b": base}
    if tip != base:
        return "base", {"b": base, "m": tip}
    listed = _git("rev-list", "--parents", "-n", "1", cand + "^{commit}")
    if listed.returncode:
        raise RuntimeError("the candidate commit is not in this checkout")
    parents = listed.stdout.split()[1:]
    if len(parents) != 1:
        return "parents", {"p": len(parents)}
    if parents[0] != base:
        return "parent", {"p": parents[0], "b": base}
    if _git("fetch", "--no-tags", "--filter=blob:none", "origin", head).returncode:
        return "fetch", {"n": n, "h": head}
    merged = _git("merge-tree", "--write-tree", base, head)
    if merged.returncode == 1:
        return "merge", {"n": n, "h": head, "b": base}
    if merged.returncode:
        raise RuntimeError(f"git merge-tree exit {merged.returncode}")
    if merged.stdout.split("\n", 1)[0].strip() != _git("rev-parse", "--verify", cand + "^{tree}").stdout.strip():
        return "tree", {"n": n, "h": head, "b": base}
    return None, {"head": head, "author": login, "n": n}


def cmd_group(a):
    try:
        with open(a.pull, encoding="utf-8") as fh:
            pull = json.load(fh)
    except (OSError, ValueError):  # the read failed: the workflow left no file
        pull = None
    key, values = bind(a.ref, pull, a.base, a.head)
    if key:
        return _refuse(key, **values)
    _out(head=values["head"], author=values["author"])
    _say("\n".join((SAY["names"].format(n=values["n"]), SAY["read_at"].format(b=a.base),
                     SAY["bound"].format(n=values["n"], h=values["head"], b=a.base))))
    return 0


def _event(a):
    """--event of the attack and the approval: a merge group's words, and its author never empty (#435)."""
    if a.event not in ("", "pull_request_target", "merge_group"):
        raise ValueError(f"no words for the event {a.event!r}")
    if a.event == "merge_group" and not a.author.strip():
        raise ValueError("--author: on a merge group, the bound pull request's author is never empty")
    return a.event == "merge_group"


def _say(text, key="GITHUB_STEP_SUMMARY"):
    print(text)
    if os.environ.get(key):
        with open(os.environ[key], "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def cmd_plan(a):
    plan(a.event, a.mode, FULL, a.for_)  # an event or a mode with no plan is refused before anything runs
    flags, answer = tier_flags(a.repo or ".", a.base, a.head, a.tree or None)
    need = plan(a.event, a.mode, flags, a.for_)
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
    if a.event == "pull_request_target" or a.for_ == "road":  # road.yml, main's programs: the guard no change can alter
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
    group = _event(a)
    ok, words = attack(a.attack != "false", a.after == "true", statuses, attack_status.identity(), a.head, a.author, group)
    _say(f"### attack: {'passes' if ok else 'FAILS'}\n\n{words}")
    return 0 if ok else 1


def cmd_approval(a):
    if not re.fullmatch(r"[0-9a-f]{40}", a.head):
        raise ValueError("--head is the head commit's id, forty hex digits")
    with open(a.statuses, encoding="utf-8") as fh:
        statuses = json.load(fh)
    if not isinstance(statuses, list):
        raise ValueError("the statuses file does not hold a list")
    group = _event(a)
    ok, words = approval(a.approval != "false", statuses, approval_status.identity(), a.head, a.author, group)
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
    verbs = ap.add_subparsers(dest="verb", required=True)
    for verb, names in (("plan", ("event", "mode", "base", "head", "repo", "tree")),  # each verb its own options (#435)
                        ("attack", ("attack", "after", "statuses", "head", "author", "event")),
                        ("approval", ("approval", "statuses", "head", "author", "event")),
                        ("verdict", ("jobs",)), ("number", ("ref",)), ("group", ("ref", "pull", "base", "head"))):
        sub = verbs.add_parser(verb)
        for name in names:
            sub.add_argument("--" + name, default="")
        if verb == "plan":
            sub.add_argument("--for", dest="for_", choices=("road",), default=None)
    a = ap.parse_args(argv)
    try:
        return {"plan": cmd_plan, "attack": cmd_attack, "approval": cmd_approval, "verdict": cmd_verdict,
                "number": cmd_number, "group": cmd_group}[a.verb](a)
    except Exception as e:  # a decision that cannot be made fails its job, and so the result job
        print(f"decide.py {a.verb}: {type(e).__name__}: {shown(e)}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
