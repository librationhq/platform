#!/usr/bin/env python3
"""road/decide.py: the decisions of the two required workflows, outside the YAML so that they can be run and
tabled without GitHub. The workflows call these six verbs and decide nothing themselves; each verb takes only its
own options (#435).

    decide.py plan --event E [--mode QUEUE|NO-QUEUE] [--for road] --base COMMIT --head COMMIT [--bound-head COMMIT] [--trust-at COMMIT] [--repo DIR] [--tree DIR]
        runs road/tier.py (beside this file) on the change in DIR and says which jobs this run needs.
        Trust is read at --trust-at when given (main's tip), else at --base, never at the point the change was cut from.
        --tree: a checkout whose tests are read, so that a prose or tool file a test names gets the suite.
        --for road: road.yml's plan, for a pull request or a merge group alike (#435).
        --bound-head: on a merge group under --for road, the bound pull request's head H for rule 1 (#1114).
        On a push in QUEUE mode, and only there, it asks GitHub what the merge queue showed (THE QUEUE'S EVIDENCE below).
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
        a merge group (#435), run where main's programs were checked out: it passes only when R names pull request N;
        FILE (GitHub's record of N) is open into main, `draft` is false, with a 40-hex head H and a readable author;
        HEAD (the commit the programs were read at) is main's tip as this job fetched it (refs/remotes/origin/main);
        B is main's tip or descends linearly from main's tip within MAX_SPECULATIVE_DEPTH single-parent speculative
        commits whose diffs from main's tip (net and per-hop) touch neither `road/`, `.github/`, nor any walled,
        floor-test, or unknown path in road/path_map.toml (while trust narrows monotonically on defect signals in
        main's tip..B); the candidate C has exactly one
        parent, B; H, fetched by id, merges onto B via `merged_tree` to C's tree; and rule 1 (`what_lands(repo, B, H)`,
        #1114) holds on the bound pull request head H. Then `head` and `author` go to $GITHUB_OUTPUT. Otherwise exit 1
        with one routine line.
    decide.py verdict --jobs a,b,c
        a result job (`road`, `checks`): reads the named jobs' results from $NEEDS (JSON)

WHAT A RUN NEEDS (`plan`), from the event, the one mode line and the tier's flags:
  road.yml, a pull request to main (pull_request_target; no code of the change runs), and with `--for road` a merge
  group (main's programs at the group's base; the change is the candidate's own diff, trust is read at the base):
      attack, when the tier asks for it or says it is owed after the merge; approval, when the tier asks for it.
      The mode does not bear on either.
      standalone migration probe changes require current main in the PR's history. An existing probe
      needs an exact FLOOR-TEST rule and matching generated ownership before it changes.
  checks.yml, where the change's code runs:
      a pull request      the fast checks; the suite when the tier asks for it AND the mode is NO-QUEUE
      a merge group       the fast checks; the suite when the tier asks for it (the exact candidate)
      a push to main      in QUEUE mode the fast checks, unless GitHub shows that the merge queue ran them, and all
                          else this change needed, on this very commit (THE QUEUE'S EVIDENCE); never the suite, which
                          the merge group ran. In NO-QUEUE mode the fast checks, and the suite when the tier asks for
                          it: switching ROAD_MODE to NO-QUEUE restores both on main, and asks GitHub nothing.
  `fixed` (the checks run once beside the suite's jobs) goes with the suite.
  checks.yml never runs the attack or the approval: they are road.yml's.
When the tier cannot be computed the change carries the full weight: suite, attack, founder and approval.

THE QUEUE'S EVIDENCE (`queue_ran`, #563), on a push to main in QUEUE mode. `fast` is left out only when GitHub's own
answers show ALL of this, each list of them whole; anything missing, old, doubtful or refused, and any error: `fast`
runs, and one sentence of the summary says why.
  E1  One commit: HEAD, --head and the commit GitHub says was pushed (GITHUB_SHA) are the same.
  E2  That commit has exactly one merge-group run of .github/workflows/checks.yml and one of road.yml, in this repository,
      on the queue's own branch for main, and each ended in success. The branch's name ends with the commit main stood at
      before this push (--base): both runs then compare with the same base.
  E3  No run of either file on that commit was started again, and none ended in anything but success: an earlier push of
      the same commit, or a first start of this very push run that failed, speaks against the queue's run. So this run is
      a first start by its own word (GITHUB_RUN_ATTEMPT is 1), and the list shows it (GITHUB_RUN_ID, checks.yml's push
      run): a list without the run that asks is not GitHub's latest.
  E4  The jobs `fast`, `checks` and `road` passed there (a skipped job did not), and every job of the suite and `fixed`
      when the tier asks for them; every job that passed there ended within the last two hours.
  E5  `checks` and `road` are the checks main requires, no more and no fewer, and main has no ruleset beside them.
`queue_evidence` reads E2, and E3 but for the run that asks, for any one commit; the push rule asks it for its own jobs and
looks for its own run in the list. The API answers without a token, but only 60 times an hour for one address, and runners
share addresses; GH_TOKEN is used when the step has one.

THE FOUNDER'S TWIN GUARD (`unseen`), for road.yml only (pull_request_target, or `--for road`): `plan` fails, in words,
when the change touches a path on which a wall that asks for the founder stands at a name the code-owner file cannot see,
or when the guard cannot run. It is here because this file is read from main: a change cannot alter the guard that judges
it. Under the other events (checks.yml, where the change's own road/ may run) it does not fail: road/check-fast
holds the same check there, and on a push to main or a merge group it would only repeat what `road` decided.

WHAT LANDS (rule 1, #1114), under pull_request_target and merge_group (`--for road` / `group`), NEVER under checks.yml's
events (P1): on `pull_request`, `merge_group` (without `--for road`) and `push`, `plan` runs no `git merge-base --all`
and no `merge-tree`, and its outputs and words are unchanged. What lands is git's merge of the head H onto main's tip B
(`--base`, the tier job's checkout), not the pull request's own files; main may have moved, renamed or deleted a file
after the branch was cut, and the merge then changes a path the code-owner rule, the approval job and the attack never
saw. So:
  P2  `git merge-base --all B H` must print exactly one commit, `start`; more than one: the two-bases paragraph; none
      (unrelated histories): the could-not-compute paragraph. Each exits 1.
  P3  O, the pull request's own files: road/tier.py `read_changes_git(start, H)` (no renames), as the tier reads them.
  P4  T, the tree that lands: `merged_tree(repo, base, head)`, the one function that runs git's merge (`bind` calls it
      too). When B is an ancestor of H, T is H's tree and no merge runs. Otherwise `git -c merge.renames=true -c
      merge.directoryRenames=conflict merge-tree --write-tree --no-messages B H`, in the job's environment less every
      GIT_CONFIG* variable and with GIT_CONFIG_NOSYSTEM=1 and GIT_CONFIG_GLOBAL=/dev/null: exit 0 gives the tree on its
      first line, exit 1 a conflict, anything else an error. The repository's own configuration stays (the checkout
      writes it; a change cannot). The blobs the merge needs are fetched by git on demand with the tier job's kept
      read-only credentials.
  P5  L, what lands: `read_changes_git(B, T)`.
  P6  Rule 1 holds when every path of L is, byte for byte, a path of O. Statuses are not compared, and a path of L that
      asks for nothing is held to the same rule: any edit of a file main moved, renamed or deleted is refused.
  P7  When it holds, exactly one summary line is added, the landing line: "What lands: this head merged onto main's tip
      `B` is tree `T` (git `<version>`), and every path it changes is one of this pull request's own files." (B and T
      in full; the version is `git --version` less its first two words). Everything else is as before this change.
  P8  When it does not, `plan` writes the same outputs (O's flags), prints the refusal paragraph naming each path of L
      that is not in O (a path the map, `tier.load_map()` beside this program, classes WALL-FOUNDER by its rule, as
      `<founder's path: GLOB>`; a name `measure` refuses by its place, "path k of n of what lands"), and exits 1.
  P9  A conflict: the conflict paragraph; exit 1.
  P10 An error (of the merge, a diff, a rev-parse or `git --version`): the could-not-compute paragraph, which prints
      only the failing command's name and its exit code, or an exception's class, never any text from git; exit 1.
  P11 Rule 1 and the founder's twin guard run independently, after the outputs are written; both refusals are printed.
  P12 The flags are O's, as before; `run_attack` and `run_approval` are unchanged.
Git's merge reads the contents of the files both sides changed, and of the candidates for a rename, as data (fetched
with the tier job's read-only token), and runs none of them.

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
import argparse, calendar, json, os, re, signal, subprocess, sys, time, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import approval_status  # noqa: E402  (the approval's name and whose counts)
import attack_status  # noqa: E402  (the status's name, whose counts, and which is the newest)
import codeowners  # noqa: E402  (which changed paths the code-owner file cannot see)
from codeowners import tier  # noqa: E402  (the map, and how a changed path is read)
from scan import shown  # noqa: E402  (how an author-chosen text is printed)
import trust  # noqa: E402  (monotone speculative defect narrowing across trust_rev..base)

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
LANDS = ("What lands: this head merged onto main's tip `{b}` is tree `{t}` (git `{version}`), and every path it changes is "
         "one of this pull request's own files.")
OUTSIDE = ("**`road` fails:** what would land changes paths this pull request's own files do not name. Merged onto main's tip "
           "`{b}` by git's own merge, its change lands at `{k}` path(s) outside its own files: {paths}. Main moved, renamed "
           "or deleted a file after this branch was cut. Bring the branch up to date with main (merge main into it) and "
           "push; `road` then judges the new head, whose own files name what lands.")
CONFLICT = ("**`road` fails:** this head does not merge onto main's tip `{b}` by git's own merge (a conflict), so what "
            "would land cannot be read. Bring the branch up to date with main and resolve the conflict; `road` judges "
            "again on the new head.")
TWO_BASES = ("**`road` fails:** this head and main's tip `{b}` have more than one merge base, so this pull request's own "
             "files are not one list and rule 1 cannot be read. Bring the branch up to date with main (merge main into "
             "it) and push; `road` judges again on the new head.")
UNCOMPUTED = ("**`road` fails:** what would land could not be computed ({why}), so rule 1 was not read and `road` cannot "
              "pass this head. Make `road` judge again (an edit of the description); if it fails again, report it on #1114 "
              "with this run.")
PR_WORDS = {"lands": LANDS, "outside": OUTSIDE, "conflict": CONFLICT, "two_bases": TWO_BASES, "uncomputed": UNCOMPUTED}
# #435: a merge group. The queue's branch names; a login GitHub gives; what each refusal says, and its next act.
QUEUE_REF = re.compile(r"(?:refs/heads/)?gh-readonly-queue/main/pr-([1-9][0-9]*)-([0-9a-f]{40})")
LOGIN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\[bot\])?")
HEX40 = re.compile(r"[0-9a-f]{40}")
MAX_SPECULATIVE_DEPTH = 5
# The queue's evidence for a push to main (E1 to E5 above).
REQUIRED = {"checks", "road"}  # the checks main requires: each is the last job of the workflow file of its name
SUITE_JOB = re.compile(r"suite ([1-9][0-9]*) of ([1-9][0-9]*)")
FRESH = 2 * 60 * 60  # seconds a passed job counts: the queue itself waits one hour for a check
PAUSES = (0, 5, 10)  # seconds before each try: the queue lands seconds after the last check ends
ANSWERS = 10  # seconds one try may take, all its questions together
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
    "read_at": "Main's programs were read at {b}, main's tip.",
    "branch": "Refused: the merge group's branch name does not name one pull request into main. The queue's branch "
              "names are GitHub's: report it on #435 with this run.",
    "other": "Refused: the merge group names pull request #{n} but GitHub's record is of #{m}. Report it on #435 with "
             "this run; do not enqueue again.",
    "closed": "Refused: pull request #{n} is not open into main. The queue has dropped it. If it was closed, reopen it; "
              "if its base branch was changed, change it back to main; then enqueue it again, only if it should land into "
              "main.",
    "draft": "Refused: pull request #{n} is a draft, so it is not ready to land. If it is still in the queue, remove it; "
             "when it is ready, mark it ready for review and enqueue it again once its checks pass.",
    "draft_unread": "Refused: GitHub's record of pull request #{n} does not say whether it is a draft: the group was not "
                    "judged. Report it on #435 with this run.",
    "head": "Refused: GitHub's record of pull request #{n} names no head commit the road can read. Report it on #435 "
            "with this run.",
    "author": "Refused: pull request #{n}'s author is not a GitHub login the road can read. Report it on #435 with this "
              "run.",
    "programs": "Refused: the road's programs were read at {p}, not at main's tip {b}. If main moved between "
                "checkout and fetch, GitHub may rebuild the group on the new tip; if the entry does not reappear in "
                "the queue, enqueue it again. If main did not move, the workflow is not what the road expects: "
                "report it on #435 with this run; do not enqueue again.",
    "base": "Refused: the merge group's base {b} does not descend linearly from main's tip {m} within "
            f"{MAX_SPECULATIVE_DEPTH} speculative commits. If main moved after the group was built, GitHub is "
            "expected to build the group again on the new tip; if the entry does not reappear in the queue, "
            "enqueue it again. If main did not move, " + _SETTINGS[0].lower() + _SETTINGS[1:],
    "predecessor_wall": "Refused: the merge group's base {b} has an unmerged speculative predecessor ahead of "
                        "main's tip {m} that touches a protected wall, floor-test, or unknown path. Speculative "
                        "queue entries behind such an unmerged predecessor must wait for main to advance; once main "
                        "moves, GitHub is expected to rebuild this entry on the new tip (or enqueue it again if it "
                        "does not reappear).",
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
    "outside": "Refused: what this group lands changes `{k}` path(s) that pull request #{n}'s own files do not name: "
               "{paths}. Main moved, renamed or deleted a file after its branch was cut. Remove it from the queue if it "
               "is still there, bring its branch up to date with main, and enqueue it again once its checks pass on the "
               "new head.",
    "two_bases": "Refused: pull request #{n}'s head and main's tip `{b}` have more than one merge base, so its own files "
                 "are not one list. Bring its branch up to date with main, and enqueue it again once its checks pass.",
    "uncomputed": "Refused: what pull request #{n}'s group would land could not be computed ({why}): nothing about the "
                  "change was judged. Report it on #435 with this run.",
    "landing": "What lands: pull request #{n}'s head `{h}` merged onto main's tip `{b}` is the candidate `{c}`, tree "
               "`{t}` (git `{version}`), and every path it changes is one of pull request #{n}'s own files.",
    "bound": "The candidate is pull request #{n}'s head {h}, merged onto main's tip {b}: the attack and the approval are "
             "read on {h}.",
    "unread": "GitHub's record of pull request #{n} could not be read: nothing about the change was judged, and "
              "enqueuing it again is fine.",
}
GROUP_WORDS = {"lands": SAY["landing"], "outside": SAY["outside"], "conflict": SAY["merge"],
               "two_bases": SAY["two_bases"], "uncomputed": SAY["uncomputed"]}
GROUP_PLAN_WORDS = {
    "lands": "",
    "outside": ("**`road` fails:** what would land changes paths this pull request's own files do not name "
                "({k} path(s)): {paths}. Main moved, renamed or deleted a file after its branch was cut. "
                "Remove it from the queue if it is still there, bring its branch up to date with main, and "
                "enqueue it again once its checks pass on the new head."),
    "conflict": ("**`road` fails:** this bound head does not merge cleanly onto main's tip `{b}` by git's own "
                 "merge. Resolve the conflict with main and enqueue it again once its checks pass on the new head."),
    "two_bases": ("**`road` fails:** this bound head and main's tip `{b}` have more than one merge base, so this "
                  "pull request's own files are not one list and rule 1 cannot be read. Bring its branch up to "
                  "date with main and enqueue it again once its checks pass."),
    "uncomputed": ("**`road` fails:** what would land could not be computed ({why}), so rule 1 was not read and "
                   "`road` cannot pass this merge group. Report it on #435 with this run."),
}
FOUNDER = ("`founder` is asked by GitHub through the code-owner file, not by a job; `approval` is asked by the "
           "`approval` job: an approver's status on the head commit (APPROVAL.md).")
GROUP_FOUNDER = ("`founder`: GitHub's code-owner rule read this pull request's own files when it entered the queue, and the "
                 "binding checked that this group changes only those paths; nothing here reads whether he approved. "
                 "`approval` is asked by the `approval` job: an approver's status on the head commit (APPROVAL.md).")


def plan(event, mode, flags, for_=None, ran=False):
    """-> {job: needed} for JOBS. for_="road": road.yml's plan, which judges a merge group as a pull request (#435).
    ran: on a push in QUEUE mode, the merge queue's evidence for this very commit holds (`queue_ran`)."""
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
    elif event == "push":
        need = (not (mode == "QUEUE" and ran is True), flags["suite"] and mode != "QUEUE", False, False)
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


def _is_apply_probe_path(path):
    """Whether `path` (raw, slash-normalized, or case/Unicode-folded) enters `db/apply_probe_*.py`."""
    return tier.is_apply_probe_path(path)


def _safe_probe_label(path, m):
    try:
        klass, rule, _wants = tier.measure(path, m)
    except (tier.PortableNameError, tier.UnwritablePathError):
        return "<unreadable path>"
    if klass == "WALL-FOUNDER":
        return f"<founder's path: {rule['glob']}>"
    return shown(path)


def _require_probe_enrollment(repo, base, head, start, trust_at=None, *,
                              bound_head=None, require_bound_head=False):
    """The base owns the first edit through the protected map and owner files."""
    changes = {path: status for status, path in tier.read_changes_git(start, head, repo)}
    probes = [path for path in changes if _is_apply_probe_path(path)]
    if not probes:
        return
    if start != base:
        raise ValueError("probe enrollment requires a branch based on current main. Update the branch "
                         "or replay only its outstanding contribution on current main, then run the checks again.")
    m = tier.load_map()
    for path in probes:
        parts = path.split("/")
        if len(parts) != 2 or parts[0] != "db" or not tier.APPLY_PROBE_NAME.fullmatch(parts[1]):
            raise ValueError(f"probe enrollment requires a valid probe filename for {_safe_probe_label(path, m)}")

    if trust_at is not None:
        rev = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", "--end-of-options",
                              trust_at + "^{commit}"], capture_output=True, text=True)
        trust_rev = rev.stdout.strip()
        if rev.returncode != 0 or not trust_rev:
            raise ValueError("probe enrollment requires a readable trust commit")
        anc = subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", "--end-of-options",
                              trust_rev, base], capture_output=True)
        if anc.returncode != 0:
            raise ValueError("probe enrollment requires a branch based on current main. Update the branch "
                             "or replay only its outstanding contribution on current main, then run the checks again.")
        policy_base = trust_rev
    else:
        policy_base = base

    if require_bound_head or bound_head is not None:
        if not isinstance(bound_head, str) or not HEX40.fullmatch(bound_head.lower()):
            raise ValueError("probe enrollment requires a valid bound commit")
        bound = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", "--end-of-options",
                                bound_head + "^{commit}"], capture_output=True, text=True)
        bound_rev = bound.stdout.strip()
        if bound.returncode != 0 or not HEX40.fullmatch(bound_rev) or bound_rev != bound_head.lower():
            raise ValueError("probe enrollment requires a readable bound commit")
        bound_anc = subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", "--end-of-options",
                                    policy_base, bound_rev], capture_output=True)
        if bound_anc.returncode != 0:
            raise ValueError("probe enrollment requires a branch based on current main. Update the branch "
                             "or replay only its outstanding contribution on current main, then run the checks again.")

    map_path, owners_path = "road/path_map.toml", ".github/CODEOWNERS"
    at_head = _tree_entries(repo, head, [map_path, owners_path, *probes])
    for path in probes:
        if changes[path] != "D" and at_head.get(path) not in (b"100644", b"100755"):
            raise ValueError(f"probe enrollment requires a regular file at {_safe_probe_label(path, m)}")
    at_base = _tree_entries(repo, policy_base, [map_path, *probes])
    existing = [path for path in probes if changes[path] != "A" or path in at_base]
    if not existing:
        return

    baseline = tier.parse_map(tomllib.loads(_policy_blob(repo, policy_base, map_path, at_base).decode("utf-8")))
    pending = [path for path in existing if not _explicit_floor_probe(path, baseline)]
    if not pending:
        return
    labels = [_safe_probe_label(path, m) for path in pending]
    if changes.get(map_path) != "M":
        raise ValueError(f"probe enrollment requires changes to {map_path} for {labels}")
    candidate = tier.parse_map(tomllib.loads(_policy_blob(repo, head, map_path, at_head).decode("utf-8")))
    if any(not _explicit_floor_probe(path, candidate) for path in pending):
        raise ValueError(f"probe enrollment requires an exact effective FLOOR-TEST entry for {labels}")
    expected_owners = codeowners.render(candidate).encode("utf-8")
    if expected_owners != codeowners.render(baseline).encode("utf-8") and changes.get(owners_path) != "M":
        raise ValueError(f"probe enrollment requires changes to {owners_path} for {labels}")
    owners = _policy_blob(repo, head, owners_path, at_head)
    if owners != expected_owners:
        raise ValueError("probe enrollment requires the generated CODEOWNERS for the candidate map")


def _explicit_floor_probe(path, m):
    klass, rule = tier.classify(path, m)
    return klass == "FLOOR-TEST" and rule["glob"] == path and not rule["retired"]


def _read_speculative_landings(base, repo, trust_rev):
    """Read every first-parent speculative commit in trust_rev..base without pathspec TREESAME pruning,
    attaching non-walled paths from trust.read_history() so empty-diff Defect-in:/Revert commits are kept."""
    by_commit = {l["commit"]: l["paths"] for l in trust.read_history(base, repo, trust_rev)}
    out = subprocess.run(
        ["git", "-C", repo, "log", "--first-parent", "-z", "--format=" + trust._FORMAT,
         "--end-of-options", f"{trust_rev}..{base}"],
        capture_output=True, check=True,
    ).stdout
    tok = [os.fsdecode(t) for t in out.split(b"\0")]
    landings, i = [], 0
    while i < len(tok) and tok[i].lstrip("\n"):
        commit, subject, trailers = tok[i].lstrip("\n"), tok[i + 1], tok[i + 2]
        if not HEX40.fullmatch(commit) or tok[i + 3] != "":
            raise ValueError(f"speculative history: unreadable record at token {i}")
        i += 4
        pr = trust._PR.search(subject)
        landings.append({
            "commit": commit,
            "subject": subject,
            "pr": int(pr.group(1)) if pr else None,
            "defect_in": [v.strip() for v in trailers.split("\x1f") if v.strip()],
            "paths": by_commit.get(commit, []),
        })
    return landings[::-1]


def tier_flags(repo, base, head, tree=None, trust_at=None, *,
               require_probe_enrollment=False, bound_head=None, require_bound_head=False):
    """Run road/tier.py on the change from the merge base of base and head to head: two commits' trees are
    compared, nothing is checked out. Trust is read at `trust_at` when given (main's tip), else at `base` itself,
    not at the merge base: a change cut from an old commit must not carry that old commit's trust. tree: a checkout
    whose test files tier.py reads. -> (flags, tier's answer). Any failure gives the full weight, and says why."""
    try:
        base, head, start = _span(repo, base, head)
    except Exception as e:  # could not compute: the full weight
        return dict(FULL), {"line": f"the tier could not be computed ({type(e).__name__}: {e}): "
                                    "the change carries the full weight", "reasons": {}}
    if require_probe_enrollment:
        _require_probe_enrollment(repo, base, head, start, trust_at=trust_at,
                                  bound_head=bound_head, require_bound_head=require_bound_head)
    try:
        trust_rev = (subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", "--end-of-options",
                                     trust_at + "^{commit}"], capture_output=True, text=True, check=True).stdout.strip()
                     if trust_at is not None else base)
        done = subprocess.run([sys.executable, os.path.join(HERE, "tier.py"), "--base", start, "--head", head,
                               "--trust-at", trust_rev, *(["--tree", os.path.abspath(tree)] if tree else [])],
                              cwd=repo, capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError(done.stderr.strip()[-300:] or f"tier.py exit {done.returncode}")
        answer = json.loads(done.stdout)
        if answer["needs"].get("attack_after_merge") is True and base != trust_rev:
            anc = subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", "--end-of-options",
                                  trust_rev, base], capture_output=True)
            if anc.returncode not in (0, 1):
                raise RuntimeError(f"merge-base exited {anc.returncode}")
            if anc.returncode == 1:
                rev_anc = subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", "--end-of-options",
                                          base, trust_rev], capture_output=True)
                if rev_anc.returncode != 0:
                    raise RuntimeError(f"trust-at {trust_rev[:12]} is not comparable with base {base[:12]}")
            if anc.returncode == 0:
                m = tier.load_map()
                earlier = trust.read_history(trust_rev, repo, m["trust"]["since"])
                spec_landings = _read_speculative_landings(base, repo, trust_rev)
                narrowed = set()
                history = list(earlier)
                for landing in spec_landings:
                    hit = trust.narrowed_by(landing, history, m)
                    if landing["subject"].startswith('Revert "') and not landing["paths"]:
                        hit |= set(tier.LADDER_CLASSES)
                    narrowed |= hit
                    history.append(landing)
                touched_ladder = {c for c in tier.LADDER_CLASSES if answer.get("classes", {}).get(c)}
                if narrowed & touched_ladder:
                    answer["needs"]["attack"] = True
                    answer["needs"]["attack_after_merge"] = False
                    reasons = answer.setdefault("reasons", {})
                    if "attack_after_merge" in reasons:
                        reasons["attack"] = reasons.pop("attack_after_merge")
                    needs = answer["needs"]
                    asked = [f for f in tier.FLAGS if f != "attack_after_merge" and needs[f]]
                    classes = answer.get("classes") or {}
                    total = sum(classes.values())
                    unknown = answer.get("unknown_paths") or []
                    answer["line"] = (
                        f"{total} changed paths ({', '.join(f'{k} {v}' for k, v in sorted(classes.items())) or 'none'}): "
                        + ("needs the fast checks and " + ", ".join(asked) if asked else "needs only the fast checks")
                        + (f"; {len(unknown)} paths match no rule" if unknown else "")
                        + "; narrowed by speculative defect signal"
                    )
        return {f: answer["needs"][f] is True for f in FLAGS}, answer
    except Exception as e:  # could not compute: the full weight
        return dict(FULL), {"line": f"the tier could not be computed ({type(e).__name__}: {e}): "
                                    "the change carries the full weight", "reasons": {}}


class _Failed(Exception):
    """A git command of rule 1 that failed: only its name and its exit code are ever printed."""
    def __init__(self, command, code):
        super().__init__(f"`{command}` exited `{code}`")


def _git(repo, *args, env=None):
    """-> git's output, in `repo`; a failure raises _Failed with the command's name and code, and nothing git said."""
    done = subprocess.run(["git", "-C", repo, *args], capture_output=True, env=env)
    if done.returncode != 0:
        raise _Failed(args[0] if not args[0].startswith("-") else "git " + args[0], done.returncode)
    return done.stdout


def merged_tree(repo, base, head):
    """P4: the tree git's merge of `head` onto `base` gives, the one place this file runs git's merge (`bind` calls it
    too). -> ("tree", T), ("conflict", None) or ("error", "<command> exited <code>"). When `base` is an ancestor of
    `head`, T is the head's tree and no merge runs. Otherwise the merge runs with renames on and a renamed folder a
    conflict, pinned, in the job's environment less every GIT_CONFIG* variable and with no system or global
    configuration; the repository's own stays (the checkout writes it)."""
    if not isinstance(base, str) or not isinstance(head, str) or base.startswith("-") or head.startswith("-"):
        return "error", "rev-parse exited 128"
    up = subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", "--end-of-options", base, head], capture_output=True)
    if up.returncode == 0:
        done = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", "--end-of-options", head + "^{tree}"],
                              capture_output=True, text=True)
        return ("tree", done.stdout.strip()) if done.returncode == 0 else ("error", f"rev-parse exited {done.returncode}")
    if up.returncode != 1:
        return "error", f"merge-base exited {up.returncode}"
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_CONFIG")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    done = subprocess.run(["git", "-C", repo, "-c", "merge.renames=true", "-c", "merge.directoryRenames=conflict",
                           "merge-tree", "--write-tree", "--no-messages", base, head],
                          capture_output=True, text=True, env=env)
    if done.returncode == 0:
        return "tree", done.stdout.split("\n", 1)[0]
    if done.returncode == 1:
        return "conflict", None
    return "error", f"merge-tree exited {done.returncode}"


def what_lands(repo, base, head, words=None, merged=None, **more):
    """RULE 1 (#1114, P2 to P10): -> (holds, the landing line or the paragraph that refuses). O, the pull request's own
    files, from the one merge base; T, git's merge of the head onto main's tip (`merged_tree`); L, main's tip to T. It
    holds when every path of L is, byte for byte, a path of O. A path outside O is named through `shown`, a founder's
    path by its rule in the map beside this program, a name the map's `measure` refuses by its place. words: the texts
    (PR_WORDS on a pull request; on a merge group, GROUP_WORDS), each given `more` too (#435)."""
    words = words or PR_WORDS
    say = lambda key, **values: words[key].format(**{**values, **more})  # noqa: E731
    try:
        b = _git(repo, "rev-parse", "--verify", "--quiet", "--end-of-options", base + "^{commit}").decode().strip()
        h = _git(repo, "rev-parse", "--verify", "--quiet", "--end-of-options", head + "^{commit}").decode().strip()
        bases = _git(repo, "merge-base", "--all", "--end-of-options", b, h).decode().split()
        if len(bases) != 1:
            return False, say("two_bases", b=b) if bases else say("uncomputed", why="`merge-base` exited `1`")
        own = {path for _status, path in tier.read_changes_git(bases[0], h, repo)}
        if merged is None:
            kind, t = merged_tree(repo, b, h)
            if kind == "conflict":
                return False, say("conflict", b=b)
            if kind == "error":
                command, code = t.rsplit(" exited ", 1)
                return False, say("uncomputed", why=f"`{command}` exited `{code}`")
        else:
            t = merged
        lands = tier.read_changes_git(b, t, repo)
        version = _git(repo, "--version").decode().strip().split(" ", 2)[2]
        m, named = tier.load_map(), []
        outside = [(k, path) for k, (_status, path) in enumerate(lands, 1) if path not in own]
        for k, path in outside:
            try:
                klass, rule, _needs = tier.measure(path, m)
            except tier.PortableNameError:  # a name it cannot judge, or one a clone cannot write: by its place
                named.append(f"path {k} of {len(lands)} of what lands")
                continue
            named.append(f"`<founder's path: {shown(rule['glob'])}>`" if klass == "WALL-FOUNDER" else f"`{shown(path)}`")
    except _Failed as e:
        return False, say("uncomputed", why=str(e))
    except subprocess.CalledProcessError as e:  # a diff of road/tier.py's
        return False, say("uncomputed", why=f"`{e.cmd[3] if len(e.cmd) > 3 else 'git'}` exited `{e.returncode}`")
    except Exception as e:  # anything else: its class alone
        return False, say("uncomputed", why=f"`{type(e).__name__}`")
    if outside:
        return False, say("outside", b=b, k=len(outside), paths=", ".join(named))
    return True, say("lands", b=b, t=t, version=shown(version))


def _ask(*args):
    """A git command of the binding, in the checkout of the programs: -> its CompletedProcess."""
    return subprocess.run(["git", *args], capture_output=True, text=True)


def _parents(commit):
    """-> the commit's parents, or None when it is not in this checkout."""
    listed = _ask("rev-list", "--parents", "-n", "1", "--end-of-options", commit + "^{commit}")
    return None if listed.returncode else listed.stdout.split()[1:]


def _out(**values):
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.writelines(f"{k}={v}\n" for k, v in values.items())


def cmd_number(a):
    found = QUEUE_REF.fullmatch(a.ref)
    if not found:
        _say(f"{SAY['branch']}\nThe branch name, as given: `{shown(a.ref)}`.")
        return 1
    _out(number=int(found.group(1)))
    _say(SAY["names"].format(n=int(found.group(1))) + f" Its branch name carries {found.group(2)}, which the road does not read.")
    return 0


_SPECULATIVE_WALL_CLASSES = frozenset({
    "WALL-RULE", "WALL-CHECKS", "WALL-LAW", "WALL-FOUNDER", "WALL-WORDS",
    "FLOOR-TEST", "UNKNOWN",
})


def _touches_wall_9(path, m=None):
    """Whether `path` touches `road/`, `.github/`, or any speculative-disallowed wall, floor-test, or unknown path
    in `road/path_map.toml` (raw, slash-normalized, or case/Unicode-folded). Raises `tier.PortableNameError` /
    `tier.UnwritablePathError` on non-portable or unwritable names so callers fail closed."""
    if m is None:
        m = tier.load_map()
    tier.require_writable(path)
    slash = path.replace("\\", "/")
    tier.require_writable(slash)
    for raw_seg in slash.split("/"):
        decomposed = tier._fold_raw(raw_seg)
        if "\\" in decomposed or "/" in decomposed:
            raise tier.UnwritablePathError(
                "a name whose folded form contains a path separator: a clone cannot write it safely"
            )
        stripped = decomposed.rstrip(". ")
        if decomposed in (".git", "git~1") or stripped in (".git", "git~1"):
            raise tier.UnwritablePathError(
                "a name git refuses to write (.git or git~1 in some form): a clone of it stops"
            )
        if raw_seg not in ("", ".", "..") and (decomposed in ("", ".", "..") or not stripped or not stripped.strip()):
            raise tier.UnwritablePathError(
                "a name whose folded form is an empty or dot segment: a clone cannot write it safely"
            )
    norm = tier._norm(slash)
    if norm is None:
        return True
    folded = tier.fold(norm).replace("\\", "/")
    tier.require_writable(folded)
    folded_norm = tier._norm(folded)
    if folded_norm is None:
        return True
    folded_again = tier.fold(folded_norm).replace("\\", "/")
    tier.require_writable(folded_again)
    folded_again_norm = tier._norm(folded_again)
    if folded_again_norm is None:
        return True
    folded_wall_classes = _SPECULATIVE_WALL_CLASSES - {"UNKNOWN"}
    for candidate in (path, slash, norm):
        if candidate in ("road", ".github") or candidate.startswith(("road/", ".github/")):
            return True
        if _is_apply_probe_path(candidate):
            return True
        if candidate and tier.measure(candidate, m)[0] in _SPECULATIVE_WALL_CLASSES:
            return True
    for candidate in (folded, folded_norm, folded_again, folded_again_norm):
        if candidate in ("road", ".github") or candidate.startswith(("road/", ".github/")):
            return True
        if _is_apply_probe_path(candidate):
            return True
        if candidate and tier.measure(candidate, m)[0] in folded_wall_classes:
            return True
    return False


def bind(ref, pull, base, cand):
    """#435: -> (the routine line's key, its values) of the first condition the merge group fails ("said": rule 1's own
    text), or (None, the bound pull request's head, author, number and landing line). Run in the checkout of the
    programs; uses #1114's single `merged_tree` and enforces rule 1 (`what_lands`) on the bound pull request head H."""
    found = QUEUE_REF.fullmatch(ref)
    if not found:
        return "branch", {}
    n = int(found.group(1))
    if not isinstance(pull, dict):
        return "unread", {"n": n}
    if type(pull.get("number")) is not int or pull["number"] != n:  # (a bool is not a number)
        return "other", {"n": n, "m": shown(json.dumps(pull.get("number")))}
    base_obj = pull.get("base")
    if pull.get("state") != "open" or not isinstance(base_obj, dict) or base_obj.get("ref") != "main":
        return "closed", {"n": n}
    if pull.get("draft") is True:
        return "draft", {"n": n}
    if type(pull.get("draft")) is not bool:  # missing, null, text, a number: not read
        return "draft_unread", {"n": n}
    head_obj, user_obj = pull.get("head"), pull.get("user")
    head = head_obj.get("sha") if isinstance(head_obj, dict) else None
    login = user_obj.get("login") if isinstance(user_obj, dict) else None
    if not isinstance(head, str) or not HEX40.fullmatch(head):
        return "head", {"n": n}
    if not isinstance(login, str) or not LOGIN.fullmatch(login):
        return "author", {"n": n}
    if not HEX40.fullmatch(base) or not HEX40.fullmatch(cand):
        raise ValueError("--base and --head are commit ids, forty hex digits")
    here = _ask("rev-parse", "--verify", "HEAD^{commit}").stdout.strip()
    tip = _ask("rev-parse", "--verify", "--quiet", "refs/remotes/origin/main^{commit}").stdout.strip()
    if not tip:
        return "nomain", {"b": base}
    if here != tip:
        return "programs", {"p": shown(here), "b": tip}
    if base != tip:
        chain = [base]
        cur = base
        for _ in range(MAX_SPECULATIVE_DEPTH):
            ps = _parents(cur)
            if ps is None or len(ps) != 1:
                return "base", {"b": base, "m": tip}
            cur = ps[0]
            chain.append(cur)
            if cur == tip:
                break
        else:
            return "base", {"b": base, "m": tip}
        try:
            m = tier.load_map()
            spans = [(tip, base)] + [(chain[i + 1], chain[i]) for i in range(len(chain) - 1)]
            wall_hit = False
            for old_rev, new_rev in spans:
                for _status, path in tier.read_changes_git(old_rev, new_rev, "."):
                    if _touches_wall_9(path, m):
                        wall_hit = True
                        break
                if wall_hit:
                    break
        except subprocess.CalledProcessError as e:
            return "uncomputed", {"n": n, "why": f"`{e.cmd[3] if len(e.cmd) > 3 else 'git'}` exited `{e.returncode}`"}
        except Exception as e:
            return "uncomputed", {"n": n, "why": f"`{type(e).__name__}`"}
        if wall_hit:
            return "predecessor_wall", {"b": base, "m": tip}
    parents = _parents(cand)
    if parents is None:
        raise RuntimeError("the candidate commit is not in this checkout")
    if len(parents) != 1:
        return "parents", {"p": len(parents)}
    if parents[0] != base:
        return "parent", {"p": parents[0], "b": base}
    if _ask("fetch", "--no-tags", "--filter=blob:none", "origin", head).returncode:
        return "fetch", {"n": n, "h": head}
    kind, merged = merged_tree(".", base, head)  # #1114's single merge function, git config isolated
    if kind == "conflict":
        return "merge", {"n": n, "h": head, "b": base}
    if kind == "error":
        command, code = merged.rsplit(" exited ", 1)
        return "uncomputed", {"n": n, "why": f"`{command}` exited `{code}`"}
    tree = _ask("rev-parse", "--verify", cand + "^{tree}").stdout.strip()
    if merged != tree:
        return "tree", {"n": n, "h": head, "b": base}
    holds, said = what_lands(".", base, head, GROUP_WORDS, merged=merged, n=n, h=head, c=cand)  # #1114 rule 1 on bound PR head H
    if not holds:
        return "said", {"text": said}
    return None, {"head": head, "author": login, "n": n, "tip": tip, "landing": said}


def cmd_group(a):
    try:
        with open(a.pull, encoding="utf-8") as fh:
            pull = json.load(fh)
    except (OSError, ValueError):  # the read failed: the workflow left no file
        pull = None
    key, values = bind(a.ref, pull, a.base, a.head)
    if key:
        _say(values["text"] if key == "said" else SAY[key].format(**values))
        return 1
    _out(head=values["head"], author=values["author"])
    _say("\n".join((SAY["names"].format(n=values["n"]), SAY["read_at"].format(b=values["tip"]),
                    SAY["bound"].format(n=values["n"], h=values["head"], b=a.base), values["landing"])))
    return 0


class _Unproven(Exception):
    """Why the queue's evidence does not hold, in words of this file alone: nothing GitHub or the step's token said."""


def _github(path):
    """One GET of GitHub's API about this repository, its JSON answer read. No redirect is followed, so a token goes to
    no other host; a failure is told by GitHub's code or the error's class, never by its text."""
    from advisory_http import Request, read_public  # only this rule needs it: the other verbs ask GitHub nothing
    repository, token = os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("GH_TOKEN")
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repository):
        raise _Unproven("this run does not name its repository")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Libration-road"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        return json.loads(read_public(Request(f"https://api.github.com/repos/{repository}/{path}", headers=headers), 8_000_000))
    except _Unproven:  # `_within`'s own
        raise
    except Exception as e:
        code = re.fullmatch(r"public metadata HTTP error ([0-9]{3})", str(e))
        raise _Unproven(f"GitHub gave no answer to read ({'code ' + code[1] if code else type(e).__name__})") from None


def _whole(answer, key):
    """The list GitHub's answer holds under `key`, when this one page is all of it."""
    if answer["total_count"] != len(answer[key]):
        raise _Unproven("a list GitHub gave is not whole")
    return answer[key]


def _group_jobs(runs, name, base):
    """-> {job: when it ended} for the jobs that passed in the one merge-group run of the workflow file `name`."""
    runs = [r for r in runs if r["path"] == f".github/workflows/{name}"]
    if any(r["run_attempt"] != 1 or r["conclusion"] not in (None, "success") for r in runs):
        raise _Unproven(f"a run of {name} on this commit was started again or did not pass")
    runs = [r for r in runs if r["event"] == "merge_group"]
    if len(runs) != 1:
        raise _Unproven(f"GitHub shows {len(runs)} merge-group runs of {name} on this commit, not one")
    if (runs[0]["status"], runs[0]["conclusion"]) != ("completed", "success"):
        raise _Unproven(f"the merge-group run of {name} has not ended in success")
    branch = QUEUE_REF.fullmatch(runs[0]["head_branch"])
    if not branch:
        raise _Unproven(f"the merge-group run of {name} is not on the queue's own branch for main")
    if base is not None and branch[2] != base:
        raise _Unproven(f"the merge-group run of {name} started from another commit than main stood at")
    jobs = _whole(_github(f"actions/runs/{runs[0]['id']:d}/jobs?filter=latest&per_page=100"), "jobs")
    if any(j["run_attempt"] != 1 for j in jobs) or len({j["name"] for j in jobs}) != len(jobs):
        raise _Unproven(f"a job of the merge-group run of {name} was started again or has a twin")
    return {j["name"]: calendar.timegm(time.strptime(j["completed_at"], "%Y-%m-%dT%H:%M:%SZ")) for j in jobs
            if (j["status"], j["conclusion"]) == ("completed", "success")}


def queue_evidence(commit, base=None):
    """What the merge queue showed on ONE commit (E2, and E3 but for the run that asks): -> (the commit's runs, as GitHub
    lists them; {job: when it ended, in seconds}) for the jobs of checks.yml that passed in the commit's merge-group run,
    `suite` among them when every one of its jobs did, and for `road`, the other check main requires. commit: a full id;
    base: the commit the run must have started from, when that matters. Raises _Unproven with the reason when nothing can
    be said."""
    if not HEX40.fullmatch(commit):
        raise _Unproven("the commit is not named by its full id")
    runs = _whole(_github(f"actions/runs?head_sha={commit}&per_page=100"), "workflow_runs")
    if any((r["head_sha"], r["repository"]["full_name"], r["head_repository"]["full_name"])
           != (commit, *[os.environ["GITHUB_REPOSITORY"]] * 2) for r in runs):
        raise _Unproven("GitHub answered about another commit or another repository")
    road, passed = _group_jobs(runs, "road.yml", base), _group_jobs(runs, "checks.yml", base)
    if "road" not in road:
        raise _Unproven("`road` did not pass in its merge-group run")
    parts = {name: SUITE_JOB.fullmatch(name).groups() for name in passed if SUITE_JOB.fullmatch(name)}
    if parts and set(parts.values()) == {(str(k), str(len(parts))) for k in range(1, len(parts) + 1)}:
        passed["suite"] = min(passed[name] for name in parts)
    return runs, {**passed, "road": road["road"]}


def _push_ran(commit, base, flags):
    """The push rule's own questions (the run that asks, E4, E5), after `queue_evidence`: -> the jobs that passed; raises
    _Unproven."""
    runs, passed = queue_evidence(commit, base)
    asks = [(r["path"], r["event"]) for r in runs if str(r["id"]) == os.environ.get("GITHUB_RUN_ID")]
    if asks != [(".github/workflows/checks.yml", "push")]:
        raise _Unproven("GitHub's list of this commit's runs does not show the push run that asks")
    needed = sorted(REQUIRED | {job for job, needs in plan("merge_group", "QUEUE", flags).items() if needs})
    missing = [job for job in needed if job not in passed]
    if missing:
        raise _Unproven(f"{', '.join(f'`{job}`' for job in missing)} did not pass in the merge group")
    if any(not 0 <= time.time() - ended <= FRESH for ended in passed.values()):  # each suite job too
        raise _Unproven("the merge group's results are not of the last two hours")
    required = _github("branches/main")["protection"]["required_status_checks"]["contexts"]
    if sorted(required) != sorted(REQUIRED) or _github("rules/branches/main") != []:
        raise _Unproven("main asks for other checks than `checks` and `road`, or has a ruleset nothing here reads")
    return needed


def _within(seconds, call):
    """call(), or _Unproven after so many seconds, whatever it waits for (no OSError: the network's code would go on)."""
    def late(*_):
        raise _Unproven(f"GitHub did not answer within {seconds} seconds")
    before = signal.signal(signal.SIGALRM, late)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        return call()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, before)


def queue_ran(repo, base, head, flags):
    """THE QUEUE'S EVIDENCE for a push to main: -> (whether all of it holds, the summary's sentence). A few short tries,
    each a whole reading of its own; every doubt and every error is a no."""
    here = {_ask("-C", repo, "rev-parse", "--verify", "--quiet", "--end-of-options", name + "^{commit}").stdout.strip()
            for name in ("HEAD", head)} | {os.environ.get("GITHUB_SHA")}
    if len(here) != 1:
        return False, "`fast` runs: the commit checked out, the one asked about and the one pushed are not the same."
    if os.environ.get("GITHUB_RUN_ATTEMPT") != "1":
        return False, "`fast` runs: this push run was started again, or does not say that it is a first start."
    for pause in PAUSES:
        time.sleep(pause)
        try:
            jobs = _within(ANSWERS, lambda: _push_ran(*here, base, flags))
            return True, (f"`fast` does not run again: GitHub shows that {', '.join(f'`{job}`' for job in jobs)} passed in the "
                          f"merge queue on this very commit, from the same base `{base}`.")
        except _Unproven as e:
            why = str(e)
        except Exception as e:  # an answer of another shape: its class alone
            why = f"GitHub's answer could not be read ({type(e).__name__})"
    return False, f"`fast` runs: {why}."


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
    flags, answer = tier_flags(a.repo or ".", a.base, a.head, a.tree or None, a.trust_at,
                               require_probe_enrollment=(a.event == "pull_request_target" or a.for_ == "road"),
                               bound_head=(a.bound_head if a.event == "merge_group" else None),
                               require_bound_head=(a.event == "merge_group" and a.for_ == "road"))
    ran, evidence = queue_ran(a.repo or ".", a.base, a.head, flags) if (a.event, a.mode) == ("push", "QUEUE") else (False, "")
    need = plan(a.event, a.mode, flags, a.for_, ran)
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
             (GROUP_FOUNDER if a.event == "merge_group" and a.for_ == "road" else FOUNDER) + unbound]
    if evidence:
        text.append(evidence)
    if not a.tree:
        text.append("`suite` is by the paths' classes alone here: checks.yml also reads which files the tests name.")
    blind, lands = [], True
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
    if a.event == "pull_request_target":  # rule 1 (#1114), beside the guard: see the header
        lands, said = what_lands(a.repo or ".", a.base, a.head)
        text += [said] if lands else ["", said]
    elif a.event == "merge_group" and a.for_ == "road":  # rule 1 (#1114) on merge_group using bound PR head H
        if not a.bound_head or not HEX40.fullmatch(a.bound_head):
            how = "an empty" if a.bound_head == "" else "a missing or invalid"
            lands, said = False, (f"**`road` fails:** merge_group plan received {how} `--bound-head`; "
                                  "the candidate was not bound to a 40-hex pull request head.")
        else:
            repo = a.repo or "."
            try:
                b = _git(repo, "rev-parse", "--verify", "--quiet", "--end-of-options", a.base + "^{commit}").decode().strip()
                _git(repo, "rev-parse", "--verify", "--quiet", "--end-of-options", a.bound_head + "^{commit}")
                c_tree = _git(repo, "rev-parse", "--verify", "--quiet", "--end-of-options", a.head + "^{tree}").decode().strip()
                kind, merged = merged_tree(repo, b, a.bound_head)
            except _Failed as e:
                lands, said = False, (f"**`road` fails:** merge_group candidate binding could not be computed ({e}); "
                                      "report it on #435 with this run.")
            else:
                if kind == "conflict":
                    lands, said = False, GROUP_PLAN_WORDS["conflict"].format(b=b)
                elif kind == "error":
                    command, code = merged.rsplit(" exited ", 1)
                    lands, said = False, GROUP_PLAN_WORDS["uncomputed"].format(why=f"`{command}` exited `{code}`")
                elif merged != c_tree:
                    lands, said = False, (f"**`road` fails:** merge_group candidate `{shown(a.head)}` tree `{c_tree}` "
                                          f"does not match bound head `{a.bound_head}` merged onto `{b}` (`{merged}`); "
                                          "do not enqueue again without verifying the group binding.")
                else:
                    lands, said = what_lands(repo, b, a.bound_head, GROUP_PLAN_WORDS, merged=merged)
        if not lands:
            text += ["", said]
    _say("\n".join(text))
    return 1 if blind or blind is None or not lands else 0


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
            sub.add_argument("--bound-head", dest="bound_head", default=None)
            sub.add_argument("--trust-at", dest="trust_at", default=None)
    a = ap.parse_args(argv)
    try:
        return {"plan": cmd_plan, "attack": cmd_attack, "approval": cmd_approval, "verdict": cmd_verdict,
                "number": cmd_number, "group": cmd_group}[a.verb](a)
    except Exception as e:  # a decision that cannot be made fails its job, and so the result job
        print(f"decide.py {a.verb}: {type(e).__name__}: {shown(e)}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
