#!/usr/bin/env python3
"""road/test_queue_witnesses_435.py: issue 435 (`road` judges a merge group). The witnesses of the rules of its
description that the kill table by claim found with no test that fails when the rule is broken. Each drives road.yml's
own steps through the hardened harness (road/test_checks.py `MergeGroup.road`), or `road/decide.py` through its command
line, and asserts the words a person reads whole, written here and never read from road/decide.py. Fictional data only
(repository `o/r`, pull requests #7 and #12, logins such as `the-maker`, emails at example.edu); no network, no
database, no wall clock.     python3 road/test_queue_witnesses_435.py"""
import json, os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the slice's harness and its routine lines)

DECIDE = os.path.join(HERE, "decide.py")


def harness(test):
    """A MergeGroup harness (its setUp: a fictional origin whose main holds this road/, with a reviewer
    and an approver named), cleaned up with `test`."""
    g = T.MergeGroup("test_a_group_of_two_or_a_group_built_on_another_entry_is_refused")
    g.setUp()
    test.addCleanup(g.doCleanups)
    return g


class TheBindingRefusesWhatItsRulesName(unittest.TestCase):
    def test_a_record_of_a_LOWER_number_than_the_branch_names_is_refused(self):
        """"GitHub's record of N: is pull request N". The slice's case serves #8 for a branch of #7 (a higher number);
        a binding that compared only one way would read the record of #7 as #12's."""
        g = harness(self)
        g.N = 12
        head = g.pull()
        cand = g.squash(g.base, head)
        for other in (7, 11):
            with self.subTest(record=other):
                g.serve(head, number=other)
                g.refused(g.road("merge_group", g.group(g.base, cand)), "other", m=other)

    def test_an_author_with_a_suffix_other_than_bot_is_not_a_login(self):
        """"has an author that is a GitHub login": a login is letters, digits and hyphens, or an app's `[bot]` account;
        `[app]` or any other bracketed word is no login GitHub gives."""
        g = harness(self)
        head = g.pull()
        cand = g.squash(g.base, head)
        for login in ("the-maker[app]", "the-maker[admin]"):
            with self.subTest(login=login):
                g.serve(head, login=login)
                g.refused(g.road("merge_group", g.group(g.base, cand)), "author")
        g.serve(head, login="helper-bot[bot]")                                 # the control: an app's account is a login
        r = g.road("merge_group", g.group(g.base, cand))
        self.assertEqual((r.jobs["tier"][0], r.jobs["tier"][1]["author"]), ("success", "helper-bot[bot]"), r.jobs["tier"][3])

    def test_a_candidate_whose_one_parent_is_an_entry_ahead_of_the_base_is_refused_by_its_parent(self):
        """"The candidate has one parent, and that parent is B." Here the group's base is main's tip B, but the candidate's
        one parent is an entry built on B that has not landed (an empty one, so that git's merge of H onto B gives the
        very tree of the candidate). Only the parent rule stands between it and a pass: a binding that took a parent
        descending from B for B would bind it."""
        g = harness(self)
        head = g.pull()
        g.serve(head)
        ahead = T.git(g.work, "commit-tree", T.git(g.work, "rev-parse", f"{g.base}^{{tree}}"), "-p", g.base, "-m", "an entry (#6)")
        g.group(g.base, ahead, n=6)                                            # the entry ahead, as the queue keeps it
        cand = g.squash(ahead, head)
        self.assertEqual(T.git(g.work, "rev-parse", f"{cand}^{{tree}}"),
                         T.git(g.work, "merge-tree", "--write-tree", g.base, head).split("\n")[0])  # the tree alone binds it
        g.refused(g.road("merge_group", g.group(g.base, cand)), "parent", p=ahead, b=g.base)


class TheWordsOfAGroupAreWhole(unittest.TestCase):
    def group_without_statuses(self):
        g = harness(self)
        head = g.pull()
        g.serve(head, statuses={head: []})
        r = g.road("merge_group", g.group(g.base, g.squash(g.base, head)))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success", "failure", "failure", "failure"])
        return r, head

    def test_a_groups_attack_words_name_who_records_the_verdict_and_on_which_head(self):
        """The attack's failing words on a group, whole: who may record the verdict (a reviewer who built none of the
        change), on which head, and the next act."""
        r, head = self.group_without_statuses()
        again = "then enqueue the pull request again. Editing its description re-judges only the pull request, not a group."
        attack = (f"This pull request has left the merge queue: its head {head} has no passing attack that counts (it carries "
                  "no `attack` status that counts). A reviewer who built none of this change attacks it and records PASS on "
                  f"{head} with `road/attack_status.py --apply`; {again} Only a status created by `reviewer-bot` counts "
                  "(road/attack_identity.toml).")
        self.assertIn(attack, r.jobs["attack"][2].splitlines())

    def test_a_groups_approval_words_are_the_attacks_twin_and_name_who_may_approve(self):
        """The approval's failing words on a group, whole, the attack's twin: who may record the grant (an approver who
        neither made, attacked nor orchestrated the change), on which head, and the next act."""
        r, head = self.group_without_statuses()
        again = "then enqueue the pull request again. Editing its description re-judges only the pull request, not a group."
        approval = (f"This pull request has left the merge queue: its head {head} has no passing approval that counts (it "
                    "carries no `approval` status that counts). An approver who neither made, attacked nor orchestrated this "
                    f"change checks it as APPROVAL.md says and records GRANTED on {head} with `road/approval_status.py --apply`; "
                    f"{again} Only a status created by `approver-bot` counts (road/approval_identity.toml). `founder` is asked "
                    "by GitHub, through the code-owner file; `approval` is asked by this job.")
        self.assertIn(approval, r.jobs["approval"][2].splitlines())

    def test_on_a_pull_request_the_attack_and_approval_words_are_973s_whole(self):
        """"The pull request's failing words and their pins are unchanged": #973's words, whole, on a pull request."""
        g = harness(self)
        head = g.pull()
        g.serve(head, statuses={head: []})
        r = g.road("pull_request_target", {"pull_request": {"number": g.N, "head": {"sha": head}, "user": {"login": "the-maker"}}})
        attack = ("the tier asks for an attack before the merge and the head commit has none that passed: it carries no "
                  "`attack` status that counts. What is missing: a reviewer who built none of this change attacks it, and "
                  "`road/attack_status.py --apply` records PASS on this very commit. Then add a line that names the verdict to "
                  "the pull request's description: an edit of the description starts `road` again, and it judges again "
                  "(closing and reopening the pull request does it too, at the price of a second run of `checks`). Only a "
                  "status created by `reviewer-bot` counts (road/attack_identity.toml).")
        approval = ("the tier asks for an approval and the head commit has none that passed: it carries no `approval` status "
                    "that counts. What is missing: an approver who neither made, attacked nor orchestrated this change checks "
                    "it as APPROVAL.md says, and `road/approval_status.py --apply` records GRANTED on this very commit. Then "
                    "add a line that names the approval to the pull request's description: an edit of the description starts "
                    "`road` again, and it judges again. Only a status created by `approver-bot` counts "
                    "(road/approval_identity.toml). `founder` is asked by GitHub, through the code-owner file; `approval` is "
                    "asked by this job.")
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success", "failure", "failure", "failure"])
        self.assertIn(attack, r.jobs["attack"][2].splitlines())
        self.assertIn(approval, r.jobs["approval"][2].splitlines())


class AnAuthorsTextIsPrintedThroughShown(unittest.TestCase):
    def folder(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        return tmp

    def test_a_branch_name_is_printed_through_shown(self):
        """"The texts an author chose (a branch name, ...) are printed through `shown`": a newline, a backtick or a
        backslash of theirs becomes an escape, so it can neither end the line nor close the code span."""
        tmp = self.folder()
        ref = "gh-readonly-queue/main/pr-7-x`\n::error::y\\"
        done = subprocess.run([sys.executable, DECIDE, "number", "--ref", ref], capture_output=True, text=True, cwd=tmp,
                              env=dict(T.own_env(), GITHUB_OUTPUT=T.put(tmp, "out")))
        self.assertEqual((done.returncode, done.stdout), (1, T.SAID["branch"] + "\nThe branch name, as given: "
                                                          "`gh-readonly-queue/main/pr-7-x\\x60\\x0a::error::y\\x5c`.\n"))

    def test_a_records_number_is_printed_through_shown(self):
        """"The texts an author chose (..., a record's number ...) are printed through `shown`": a record whose number is
        text is refused, and that text is printed with its backtick, backslash and angle brackets escaped."""
        tmp = self.folder()
        good = "gh-readonly-queue/main/pr-7-" + "0" * 40
        for number, m in (("7`\n", '"7\\x60\\x5cn"'), ("<b>7</b>", '"\\x3cb\\x3e7\\x3c/b\\x3e"')):
            with self.subTest(number=number):
                pull = T.put(tmp, "pull.json", json.dumps({"number": number, "state": "open", "draft": False, "base": {"ref": "main"},
                                                           "head": {"sha": "1" * 40}, "user": {"login": "the-maker"}}))
                done = subprocess.run([sys.executable, DECIDE, "group", "--ref", good, "--pull", pull, "--base", "0" * 40,
                                       "--head", "2" * 40], capture_output=True, text=True, cwd=tmp, env=T.own_env())
                self.assertEqual((done.returncode, done.stdout), (1, T.SAID["other"].format(n=7, m=m) + "\n"))


class NothingIsStored(unittest.TestCase):
    def test_number_and_group_write_no_file_of_their_own_where_they_run(self):
        """"Nothing is stored: `number` and `group` only read, and the slice writes no file ... of its own": run in the
        tier job's checkout at the group's base, a group that binds leaves the checkout as it was (with Python's own
        bytecode cache off) and writes only its two outputs."""
        g = harness(self)
        head = g.pull()
        cand = g.squash(g.base, head)
        event = g.group(g.base, cand)["merge_group"]
        origin = os.path.join(g.dir, "origin.git")
        T.git(g.dir, "clone", "-q", "--mirror", g.work, origin)
        T.git(origin, "config", "uploadpack.allowAnySHA1InWant", "true")
        here = os.path.join(g.dir, "here")
        T.git(g.dir, "clone", "-q", "file://" + origin, here)
        T.git(here, "checkout", "-q", "--detach", g.base)
        pull = T.put(g.dir, "pull.json", json.dumps({"number": g.N, "state": "open", "draft": False, "base": {"ref": "main"},
                                                     "head": {"sha": head}, "user": {"login": "the-maker"}}))
        out = T.put(g.dir, "out")
        env = dict(T.own_env(), GITHUB_OUTPUT=out, PYTHONDONTWRITEBYTECODE="1")
        listed = lambda: T.git(here, "status", "--porcelain", "--ignored", "--untracked-files=all")  # noqa: E731
        self.assertEqual(listed(), "")
        for argv in (["number", "--ref", event["head_ref"]],
                     ["group", "--ref", event["head_ref"], "--pull", pull, "--base", g.base, "--head", cand]):
            done = subprocess.run([sys.executable, "road/decide.py", *argv], cwd=here, capture_output=True, text=True, env=env)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertEqual(listed(), "", argv[0])
        with open(out, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), f"number={g.N}\nhead={head}\nauthor=the-maker\n")


class SpeculativeQueueHardening(unittest.TestCase):
    """Hardened speculative 1x2 merge queue (Wall-9 + fail-closed speculative chain + trust isolation)."""

    def _ok(self, head):
        return {head: [T.status("success", "attacked", "reviewer-bot", head),
                       T.approval("success", "approved", "approver-bot", head)]}

    def test_01_positive_speculative_pos2_passes_all_jobs_and_tiers_only_prs_own_diff(self):
        """Scenario 1: origin/main -> P -> C where P modifies an ordinary product file passes tier, attack,
        approval, and road; all four jobs execute protected origin/main's road/ programs; and tier diffs P..C only."""
        g = harness(self)
        pred = g.plumbed(g.base, {"packages/spine/pred.py": "pred = 1\n"}, "predecessor (#6)")
        g.group(g.base, pred, n=6)
        head = g.pull()
        cand = g.squash(pred, head)
        g.serve(head, statuses=self._ok(head))
        r = g.road("merge_group", g.group(pred, cand))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success"] * 4, r.jobs["tier"][3])
        self.assertEqual(r.refs, dict.fromkeys(("tier", "attack", "approval", "road"), "refs/heads/main"))
        self.assertIn(T.SAID["read_at"].format(b=g.base), r.jobs["tier"][2].splitlines())
        self.assertEqual((r.jobs["tier"][1]["head"], r.jobs["tier"][1]["author"]), (head, "the-maker"))
        # Tier isolation control: a docs-only PR behind product predecessor P needs neither attack nor approval.
        docs_head = g.pull(files={"docs/only.md": "prose\n"})
        docs_cand = g.squash(pred, docs_head)
        g.serve(docs_head, statuses={docs_head: []})
        r_docs = g.road("merge_group", g.group(pred, docs_cand))
        self.assertEqual([(j, r_docs.jobs[j][0]) for j in r_docs.jobs], [("tier", "success"), ("road", "success")],
                         r_docs.jobs["tier"][3])
        self.assertEqual((r_docs.jobs["tier"][1]["run_attack"], r_docs.jobs["tier"][1]["run_approval"]), ("false", "false"))

    def test_02_positive_speculative_pos3_depth_2_passes_cleanly(self):
        """Scenario 2: origin/main -> P1 -> P2 -> C (speculative depth 2) passes cleanly."""
        g = harness(self)
        p1 = g.plumbed(g.base, {"packages/spine/p1.py": "p1 = 1\n"}, "pred 1 (#5)")
        p2 = g.plumbed(p1, {"docs/p2.md": "p2\n"}, "pred 2 (#6)")
        g.group(g.base, p1, n=5)
        g.group(p1, p2, n=6)
        head = g.pull()
        cand = g.squash(p2, head)
        g.serve(head, statuses=self._ok(head))
        r = g.road("merge_group", g.group(p2, cand))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success"] * 4, r.jobs["tier"][3])
        self.assertEqual(r.refs, dict.fromkeys(("tier", "attack", "approval", "road"), "refs/heads/main"))

    def test_03_adversarial_predecessor_touching_road_decide_is_refused_and_never_executed(self):
        """Scenario 3: a speculative predecessor P touching road/decide.py (or a case-folded twin Road/evil.py)
        is refused fail-closed (`predecessor_wall`), and planted code in P never runs."""
        g = harness(self)
        head = g.pull()
        g.serve(head, statuses=self._ok(head))
        for label, files in (("road/decide.py", {"road/decide.py": T.PLANTED}),
                             ("Road/evil.py (case-folded twin)", {"Road/evil.py": "x = 1\n"})):
            with self.subTest(label=label):
                pred = g.plumbed(g.base, files, "wall pred (#6)")
                g.group(g.base, pred, n=6)
                cand = g.squash(pred, head)
                r = g.road("merge_group", g.group(pred, cand))
                g.refused(r, "predecessor_wall", b=pred, m=g.base)
                self.assertNotIn("PLANTED", r.calls)

    def test_04_adversarial_predecessor_touching_dot_github_is_refused(self):
        """Scenario 4: a speculative predecessor touching .github/workflows/checks.yml (directly, via a case-folded
        twin, or earlier in a depth-2 chain) is refused fail-closed (`predecessor_wall`)."""
        g = harness(self)
        head = g.pull()
        g.serve(head, statuses=self._ok(head))
        for label, files in ((".github/workflows/checks.yml", {".github/workflows/checks.yml": "name: hacked\n"}),
                             (".GitHub/workflows/evil.yml (twin)", {".GitHub/workflows/evil.yml": "name: twin\n"})):
            with self.subTest(label=label):
                pred = g.plumbed(g.base, files, "github wall pred (#6)")
                g.group(g.base, pred, n=6)
                cand = g.squash(pred, head)
                g.refused(g.road("merge_group", g.group(pred, cand)), "predecessor_wall", b=pred, m=g.base)
        # Depth-2 chain where P1 touches .github/workflows/checks.yml and P2 touches only ordinary docs
        p1 = g.plumbed(g.base, {".github/workflows/checks.yml": "name: deep\n"}, "pred 1 (#5)")
        p2 = g.plumbed(p1, {"docs/innocent.md": "ok\n"}, "pred 2 (#6)")
        g.group(g.base, p1, n=5)
        g.group(p1, p2, n=6)
        cand2 = g.squash(p2, head)
        g.refused(g.road("merge_group", g.group(p2, cand2)), "predecessor_wall", b=p2, m=g.base)

    def test_05_adversarial_predecessor_merge_commit_is_refused(self):
        """Scenario 5: a 2-parent merge commit as P (or anywhere in origin/main..P) is refused fail-closed."""
        g = harness(self)
        head = g.pull()
        g.serve(head, statuses=self._ok(head))
        side = g.plumbed(g.base, {"docs/side.md": "side\n"}, "side branch")
        tree = T.git(g.work, "rev-parse", f"{side}^{{tree}}")
        merge_pred = T.git(g.work, "commit-tree", tree, "-p", g.base, "-p", side, "-m", "merge pred (#6)")
        g.group(g.base, merge_pred, n=6)
        cand = g.squash(merge_pred, head)
        g.refused(g.road("merge_group", g.group(merge_pred, cand)), "base", b=merge_pred, m=g.base)
        # Also rejected when the merge commit is an ancestor of a linear child P2
        p2 = g.plumbed(merge_pred, {"docs/after_merge.md": "after\n"}, "after merge (#8)")
        g.group(merge_pred, p2, n=8)
        cand2 = g.squash(p2, head)
        g.refused(g.road("merge_group", g.group(p2, cand2)), "base", b=p2, m=g.base)

    def test_06_adversarial_unrelated_branch_predecessor_is_refused(self):
        """Scenario 6: a base P that does not descend from origin/main (older fork or orphan root) is refused."""
        g = harness(self)
        head = g.pull()
        g.serve(head, statuses=self._ok(head))
        # Older fork off g.start (behind origin/main)
        fork = g.plumbed(g.start, {"docs/fork.md": "fork\n"}, "fork (#6)")
        g.group(g.start, fork, n=6)
        cand_fork = g.squash(fork, head)
        g.refused(g.road("merge_group", g.group(fork, cand_fork)), "base", b=fork, m=g.base)
        # Truly unrelated orphan commit (root commit with 0 parents)
        orphan = T.git(g.work, "commit-tree", T.git(g.work, "rev-parse", f"{g.base}^{{tree}}"), "-m", "orphan root")
        g.group(orphan, orphan, n=8)
        cand_orphan = T.git(g.work, "commit-tree", T.git(g.work, "rev-parse", f"{head}^{{tree}}"), "-p", orphan, "-m", "cand (#7)")
        g.refused(g.road("merge_group", g.group(orphan, cand_orphan)), "base", b=orphan, m=g.base)

    def test_07_adversarial_speculative_depth_6_refused_while_depth_5_passes(self):
        """Scenario 7: speculative depth 5 (MAX_SPECULATIVE_DEPTH) passes; depth 6 is refused fail-closed."""
        g = harness(self)
        head = g.pull()
        g.serve(head, statuses=self._ok(head))
        cur = g.base
        for i in range(1, 6):
            cur = g.plumbed(cur, {f"docs/d{i}.md": f"depth {i}\n"}, f"pred {i} (#{10 + i})")
            g.group(g.base, cur, n=10 + i)
        # Boundary control: depth 5 passes cleanly
        cand5 = g.squash(cur, head)
        r5 = g.road("merge_group", g.group(cur, cand5))
        self.assertEqual([r5.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success"] * 4, r5.jobs["tier"][3])
        # Depth 6 > 5: refused fail-closed
        d6 = g.plumbed(cur, {"docs/d6.md": "depth 6\n"}, "pred 6 (#16)")
        g.group(cur, d6, n=16)
        cand6 = g.squash(d6, head)
        g.refused(g.road("merge_group", g.group(d6, cand6)), "base", b=d6, m=g.base)

    def test_08_adversarial_predecessor_renames_file_that_pr_edits_refused_by_rule1(self):
        """Scenario 8: speculative predecessor P renames a file that PR #N's head H edits -> Rule 1 `what_lands`
        refuses both end-to-end and via direct `decide.py plan`."""
        g = harness(self)
        body = "\n".join(f"shared line {i} for rename detection" for i in range(1, 25)) + "\n"
        edited = body.replace("shared line 12 for rename detection", "shared line 12 edited by pr")
        tip = g.plumbed(g.base, {"docs/shared.md": body}, "add shared file (#3)", ref="refs/heads/main")
        head = g.plumbed(tip, {"docs/shared.md": edited}, "edit shared file", ref=f"refs/pull/{g.N}/head")
        pred = g.plumbed(tip, {"docs/shared.md": None, "docs/renamed.md": body}, "pred renames file (#6)")
        g.group(tip, pred, n=6)
        cand = g.squash(pred, head)
        self.assertEqual({p for _s, p in T.tier.read_changes_git(pred, cand, g.work)}, {"docs/renamed.md"})
        g.serve(head, statuses=self._ok(head))
        r = g.road("merge_group", g.group(pred, cand))
        g.refused(r, "outside", k=1, paths="`docs/renamed.md`")
        # Direct `plan --event merge_group --for road` also refuses
        done = subprocess.run([sys.executable, DECIDE, "plan", "--event", "merge_group", "--for", "road",
                               "--base", pred, "--head", cand, "--bound-head", head, "--trust-at", tip, "--repo", g.work],
                              capture_output=True, text=True, env=T.own_env())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("`docs/renamed.md`", done.stdout)

    def test_09_adversarial_checkout_head_not_equal_origin_main_is_refused(self):
        """Scenario 9: if the checkout HEAD is a speculative commit P != origin/main, `decide.py group` refuses
        fail-closed with `programs` naming main's tip."""
        g = harness(self)
        pred = g.plumbed(g.base, {"docs/p.md": "p\n"}, "pred (#6)")
        g.group(g.base, pred, n=6)
        head = g.pull()
        cand = g.squash(pred, head)
        event = g.group(pred, cand)["merge_group"]
        origin = os.path.join(g.dir, "origin.git")
        T.git(g.dir, "clone", "-q", "--mirror", g.work, origin)
        T.git(origin, "config", "uploadpack.allowAnySHA1InWant", "true")
        here = os.path.join(g.dir, "here")
        T.git(g.dir, "clone", "-q", "file://" + origin, here)
        T.git(here, "fetch", "-q", "origin", pred, cand)
        T.git(here, "checkout", "-q", "--detach", pred)  # wrong checkout: speculative P instead of origin/main!
        pull = T.put(g.dir, "pull.json", json.dumps({"number": g.N, "state": "open", "draft": False,
                                                     "base": {"ref": "main"}, "head": {"sha": head},
                                                     "user": {"login": "the-maker"}}))
        done = subprocess.run([sys.executable, DECIDE, "group", "--ref", event["head_ref"], "--pull", pull,
                               "--base", pred, "--head", cand], cwd=here, capture_output=True, text=True, env=T.own_env())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(T.SAID["programs"].format(p=pred, b=g.base), done.stdout.splitlines())

    def test_10_trust_isolation_unmerged_speculative_predecessor_is_not_counted_by_trust(self):
        """Scenario 10: unmerged speculative predecessor P is NOT counted by road/trust.py because road.yml passes
        `--trust-at HEAD` (protected origin/main). Even when P would tip PRODUCT across `widen_after`, road.yml keeps
        `attack=true` and refuses a PR without an attack status."""
        g = harness(self)
        # g.start -> road (#1) -> main moves (#2). Add 1 clean PRODUCT commit on main (widen_after is 2 in road_copy).
        tip = g.plumbed(g.base, {"packages/spine/one.py": "one = 1\n"}, "first product (#3)", ref="refs/heads/main")
        # Unmerged speculative predecessor P adds a 2nd clean PRODUCT commit on top of tip (would widen if counted!).
        pred = g.plumbed(tip, {"packages/spine/two.py": "two = 2\n"}, "second product speculative (#6)")
        g.group(tip, pred, n=6)
        head = g.plumbed(tip, {"packages/spine/pr.py": "pr = 3\n"}, "pr product", ref=f"refs/pull/{g.N}/head")
        cand = g.squash(pred, head)
        g.serve(head, statuses={head: []})
        # End-to-end road.yml: trust MUST be read at HEAD (tip), so PRODUCT has NOT widened -> attack required & fails!
        r = g.road("merge_group", g.group(pred, cand))
        self.assertEqual(r.jobs["tier"][0], "success", r.jobs["tier"][3])
        self.assertEqual((r.jobs["tier"][1]["attack"], r.jobs["tier"][1]["attack_after_merge"],
                          r.jobs["tier"][1]["run_attack"]), ("true", "false", "true"))
        self.assertEqual((r.jobs["attack"][0], r.jobs["road"][0]), ("failure", "failure"))
        # Positive control: if trust WERE read at speculative pred P, PRODUCT would widen (attack=false, after=true).
        out = T.put(g.dir, "control-out.txt")
        ctrl = subprocess.run([sys.executable, os.path.join(g.work, "road", "decide.py"), "plan",
                               "--event", "merge_group", "--for", "road", "--base", pred, "--head", cand,
                               "--bound-head", head, "--trust-at", pred, "--repo", g.work],
                              capture_output=True, text=True, env=dict(T.own_env(), GITHUB_OUTPUT=out))
        self.assertEqual(ctrl.returncode, 0, ctrl.stdout + ctrl.stderr)
        with open(out, encoding="utf-8") as fh:
            got = dict(line.rstrip("\n").split("=") for line in fh)
        self.assertEqual((got["attack"], got["attack_after_merge"]), ("false", "true"))

    def test_11_touches_wall_9_blocks_backslash_nfkd_slash_and_ignorable_dot_traversal(self):
        """Pre-flight Wall-9 hardening: backslash paths, NFKD-slash paths, ignorable-char dot-traversal,
        and non-portable/unwritable names all fail closed."""
        sys.path.insert(0, os.path.join(os.path.dirname(DECIDE)))
        import decide as decide_mod  # noqa: E402
        for bad in (
            "road\\decide.py",
            ".GITHUB\\workflows\\road.yml",
            "../road/decide.py",
        ):
            self.assertTrue(decide_mod._touches_wall_9(bad), f"expected Wall-9 hit for {bad!r}")
        for unwritable in (
            "road.\uff0fdecide.py",
            "docs/..\u200b/road/decide.py",
            "docs/..\u200b/.github/workflows/checks.yml",
        ):
            with self.assertRaises(T.tier.UnwritablePathError, msg=f"expected fail-closed UnwritablePathError for {unwritable!r}"):
                decide_mod._touches_wall_9(unwritable)
        for ok in ("docs/readme.md", "packages/spine/api/app.py"):
            self.assertFalse(decide_mod._touches_wall_9(ok), f"unexpected Wall-9 hit for {ok!r}")
        with self.assertRaises(T.tier.PortableNameError):
            decide_mod._touches_wall_9(".git/config")

    def test_12_adversarial_predecessor_floor_test_founder_unknown_and_per_hop_revert_refused(self):
        """R2 hardening: FLOOR-TEST (`db/apply_harness.py`), WALL-FOUNDER, UNKNOWN, and a depth-2
        P1-edits-wall + P2-reverts-wall chain (empty net diff) are all refused fail-closed (`predecessor_wall`)."""
        g = harness(self)
        head = g.pull()
        g.serve(head, statuses=self._ok(head))
        for label, files in (
            ("FLOOR-TEST db/apply_harness.py", {"db/apply_harness.py": "# altered harness\n"}),
            ("WALL-FOUNDER sheets/secret.txt", {"sheets/secret.txt": "founder\n"}),
            ("UNKNOWN unmapped/weird.xyz", {"unmapped/weird.xyz": "unknown\n"}),
        ):
            with self.subTest(case=label):
                pred = g.plumbed(g.base, files, f"pred {label} (#6)")
                g.group(g.base, pred, n=6)
                cand = g.squash(pred, head)
                g.refused(g.road("merge_group", g.group(pred, cand)), "predecessor_wall", b=pred, m=g.base)
        # Depth-2 cancel-out: P1 edits road/decide.py, P2 restores main's exact bytes -> net diff is empty,
        # yet per-hop scan still refuses fail-closed.
        base_tree = T.git(g.work, "rev-parse", f"{g.base}^{{tree}}")
        p1 = g.plumbed(g.base, {"road/decide.py": T.PLANTED}, "p1 edits decide (#5)")
        p2 = T.git(g.work, "commit-tree", base_tree, "-p", p1, "-m", "p2 reverts decide (#6)")
        g.group(g.base, p1, n=5)
        g.group(p1, p2, n=6)
        self.assertEqual(T.tier.read_changes_git(g.base, p2, g.work), [])
        cand2 = g.squash(p2, head)
        g.refused(g.road("merge_group", g.group(p2, cand2)), "predecessor_wall", b=p2, m=g.base)

    def test_13_adversarial_speculative_defect_never_rewidens_in_deeper_chain(self):
        """R2 monotone trust narrowing: once a speculative predecessor carries a defect signal (Revert),
        even 2+ subsequent clean speculative PRODUCT commits cannot re-widen trust for position-4 PR #7."""
        g = harness(self)
        t1 = g.plumbed(g.base, {"packages/spine/one.py": "one = 1\n"}, "first product (#3)", ref="refs/heads/main")
        tip = g.plumbed(t1, {"packages/spine/two.py": "two = 2\n"}, "second product (#4)", ref="refs/heads/main")
        p1 = g.plumbed(tip, {"packages/spine/two.py": None}, 'Revert "second product (#4)"')
        p2 = g.plumbed(p1, {"packages/spine/three.py": "three = 3\n"}, "clean spec 1 (#5)")
        p3 = g.plumbed(p2, {"packages/spine/four.py": "four = 4\n"}, "clean spec 2 (#6)")
        g.group(tip, p1, n=4)
        g.group(p1, p2, n=5)
        g.group(p2, p3, n=6)
        head = g.plumbed(tip, {"packages/spine/unattacked.py": "risk = 1\n"}, "unattacked PR", ref=f"refs/pull/{g.N}/head")
        cand = g.squash(p3, head)
        g.serve(head, statuses={head: []})
        r = g.road("merge_group", g.group(p3, cand))
        self.assertEqual(r.jobs["tier"][0], "success", r.jobs["tier"][3])
        self.assertEqual((r.jobs["tier"][1]["attack"], r.jobs["tier"][1]["attack_after_merge"]), ("true", "false"))
        self.assertEqual((r.jobs["attack"][0], r.jobs["road"][0]), ("failure", "failure"))


if __name__ == "__main__":
    unittest.main()
