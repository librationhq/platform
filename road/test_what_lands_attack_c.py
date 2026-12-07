#!/usr/bin/env python3
"""road/test_what_lands_attack_c.py: line C's attack on issue 1114, part one ("asks for less, says more"). Drives
road.yml's own steps through the change's harness (road/test_checks.py `RoadRun`) and rule 1's fixtures
(road/test_what_lands.py `Lands`). Fictional data only (repository `o/r`, pull request #7, logins such as `the-maker`,
`reviewer-bot` and `approver-bot`, emails at example.edu); no network, no database, no wall clock.
    python3 road/test_what_lands_attack_c.py

The finding (TheHarnessRunsAStepWhereGitHubRunsIt, three tests that fail on the candidate): a `run:` step that comes
before its job's checkout, or in a job that has none, runs in the harness in the test process's own working folder (the
repository under test, with the change's own road/decide.py in it). On GitHub it runs in the job's empty workspace. So the
harness is open there (a step may read, write or fetch in the tree under test), and greener than GitHub: where GitHub's
tier or road job fails on every pull request, the harness passes it. The change's suite catches the edits built here only
through pins that count `road.yml`'s scripts or name a step's index, which an edit moves in kind; the harness's own run
never does.
The other classes pass on the candidate. AJobWhoseTierFailedIsSkipped is the witness of a rule the head keeps and the
change's tests do not hold (the report's WITNESS GAPS). TheNextActsTheWordsGiveWork and LineCsCasesThroughTheDifferential
are evidence: each refusal's next act gives a head rule 1 holds, and line C's own 13 cases are today's runs plus one
line."""
import os, re, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness)
import test_what_lands as W  # noqa: E402  (rule 1's fixtures and words)

ROAD_STEPS = "  road:\n"
CHECKOUT_PR = ("      - name: Main's programs\n        uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262  # v4.4.0\n"
               "        with:\n          sparse-checkout: road\n          persist-credentials: false\n")
CHECKOUT_MQ = ("      - name: Main's programs\n        uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262  # v4.4.0\n"
               "        with:\n          ref: ${{ github.event.merge_group.base_sha }}\n"
               "          sparse-checkout: road\n          persist-credentials: false\n")


def road_job_steps_at(text):
    """The index in road.yml's text just after the road job's `steps:` line."""
    job = text.index(ROAD_STEPS)
    steps = text.index("    steps:\n", job)
    return steps + len("    steps:\n")


class TheHarnessRunsAStepWhereGitHubRunsIt(T.RoadRun):
    """A job's steps before its checkout, and a job with no checkout: on GitHub they run in the job's workspace, a folder
    that is empty until the checkout fills it (UNVERIFIED-HERE: GitHub docs, "Variables", GITHUB_WORKSPACE, "the default
    working directory on the runner for steps"). The harness must run them in a folder of its own run, never in the test's."""

    def a_served_head(self):
        head = self.pull()
        self.serve(head, statuses={head: [T.status("success", "attacked", "reviewer-bot", head),
                                          T.approval("success", "approved", "approver-bot", head)]})
        return head

    def test_a_step_before_its_jobs_checkout_runs_in_a_folder_of_the_run_with_no_program_in_it(self):
        head = self.a_served_head()
        text = T.workflow("road.yml")
        at = road_job_steps_at(text)
        step = ("      - name: Where it runs\n        run: |\n"
                '          echo "cwd=$(pwd -P)" >> "$GITHUB_STEP_SUMMARY"\n'
                '          if test -e road/decide.py; then echo "a program is here" >> "$GITHUB_STEP_SUMMARY"; fi\n')
        r = T.through(text[:at] + step + text[at:], self, "pull_request_target", self.pr(head))
        summary = r.jobs["road"][2]
        where = re.search(r"^cwd=(.*)$", summary, re.M).group(1)
        self.assertNotIn("a program is here", summary, "a step before the checkout found road/decide.py: " + where)
        self.assertTrue(where.startswith(os.path.realpath(self.dir) + os.sep),
                        f"a step before the checkout ran outside the harness's run, in {where} (the test's own folder)")

    def test_a_road_job_without_its_checkout_fails_as_on_github(self):
        """GitHub: the verdict step runs `python3 road/decide.py` in an empty workspace and fails; `road` fails."""
        head = self.a_served_head()
        text = T.workflow("road.yml")
        at = road_job_steps_at(text)
        checkout = CHECKOUT_MQ if T.road_has_merge_group(text) else CHECKOUT_PR
        self.assertEqual(text[at:at + len(checkout)], checkout)
        r = T.through(text[:at] + text[at + len(checkout):], self, "pull_request_target", self.pr(head))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval")], ["success"] * 3)   # the control
        self.assertEqual(r.jobs["road"][0], "failure",
                         "the road job has no checkout, yet the harness ran a program for it and `road` passed:\n" + r.jobs["road"][2])

    def test_a_git_step_before_the_tiers_checkout_fails_as_in_githubs_empty_workspace(self):
        """GitHub: before its checkout a job's workspace is no repository, so `git log` there fails, the tier job fails, and
        `road` fails on every pull request. (The change's suite sees this edit only through its count of road.yml's scripts and
        W11/W12's step index; the harness's own run passes it.)"""
        head = self.a_served_head()
        text = T.workflow("road.yml")
        old = ("    steps:\n      # A pull request: the ref is empty, which under this trigger is main at its tip."
               if T.road_has_merge_group(text) else "    steps:\n      # No ref: under this trigger that is main, at its tip.")
        self.assertEqual(text.count(old), 1)
        new = ('    steps:\n      - name: Note where main is\n        run: git log -1 --format=%H > "$RUNNER_TEMP/at.txt"\n'
               + old[len("    steps:\n"):])
        r = T.through(text.replace(old, new), self, "pull_request_target", self.pr(head))
        self.assertEqual(r.jobs["tier"][0], "failure",
                         "a git step before the tier's checkout ran in the test's own repository and passed:\n" + r.jobs["tier"][3])


class AJobWhoseTierFailedIsSkipped(W.Lands):
    """The harness runs attack and approval only where the tier succeeded (GitHub skips a job whose `needs` failed): a
    witness the change's own tests lack (see the report's WITNESS GAPS)."""

    def test_a_refused_tier_skips_the_attack_and_the_approval_even_where_its_outputs_ask_for_them(self):
        cut, head, tip = self.moved("tools/x.py", "road/x.py", also={".github/actions/x/action.yml": "x\n"})
        r = self.judge(head, statuses=[T.status("success", "attacked", "reviewer-bot", head)])
        self.refused(r, W.REFUSAL.format(b=tip, k=1, paths="`road/x.py`"))
        outputs = r.jobs["tier"][1]
        self.assertEqual((outputs["run_attack"], outputs["run_approval"]), ("true", "true"))    # O asks for both
        self.assertEqual(list(r.jobs), ["tier", "road"])
        self.assertEqual([c for c in r.calls if "statuses" in str(c)], [])


class TheNextActsTheWordsGiveWork(W.Lands):
    """Each refusal's next act, done as its words say (bring the branch up to date with main: merge main into it, and
    resolve a conflict), gives a head that rule 1 holds, whose own files name what lands."""

    def merged_main(self, head, tip, tree=None):
        """The branch with main merged into it (parents: the head, then main's tip), at refs/pull/N/head."""
        tree = tree or T.git(self.work, "merge-tree", "--write-tree", head, tip).split("\n")[0]
        made = T.git(self.work, "commit-tree", tree, "-p", head, "-p", tip, "-m", "merge main into the branch")
        T.git(self.work, "update-ref", f"refs/pull/{self.N}/head", made)
        return made

    def tree_of(self, commit):
        return T.git(self.work, "rev-parse", f"{commit}^{{tree}}")

    def test_the_refusals_next_act_gives_a_head_whose_own_files_name_what_lands(self):
        cut, head, tip = self.moved("tools/helper.py", "road/helper.py")
        self.refused(self.judge(head), W.REFUSAL.format(b=tip, k=1, paths="`road/helper.py`"))
        after = self.merged_main(head, tip)
        r = self.judge(after, statuses=[T.status("success", "attacked", "reviewer-bot", after)])
        self.holds(r, tip, self.tree_of(after))
        outputs = r.jobs["tier"][1]
        self.assertEqual((outputs["founder"], outputs["run_attack"]), ("true", "true"))      # its own files now name road/
        self.assertEqual(r.jobs["road"][0], "success", r.jobs["road"][3])

    def test_the_conflicts_next_act_resolved_either_way_gives_a_head_rule_1_holds(self):
        start = self.tip()
        for case in ("modify/delete, the edit kept", "a folder renamed, the file placed where git suggests"):
            with self.subTest(case=case):
                if case.startswith("modify"):
                    cut = self.main_at(start, {"docs/m.md": W.NOTES})
                    head = self.head_at(cut, {"docs/m.md": W.NOTES + "more\n"})
                    tip = self.main_at(cut, {"docs/m.md": None})
                    resolved = {"docs/m.md": W.NOTES + "more\n"}
                else:
                    cut = self.main_at(start, {"old/f1.txt": W.NOTES, "old/f2.txt": W.TOOL})
                    head = self.head_at(cut, {"old/new.txt": "new\n"})
                    tip = self.main_at(cut, {"old/f1.txt": None, "old/f2.txt": None, "newdir/f1.txt": W.NOTES, "newdir/f2.txt": W.TOOL})
                    resolved = {"newdir/new.txt": "new\n"}
                self.refused(self.judge(head), W.CONFLICT.format(b=tip))
                after = self.merged_main(head, tip, self.tree_of(T.plumb(self.work, tip, resolved)))
                r = self.judge(after, statuses=ok(after))                  # (newdir/ is a path no rule names: it owes the attack)
                self.holds(r, tip, self.tree_of(after))
                self.assertEqual(r.jobs["road"][0], "success", r.jobs["road"][3])
                self.main_at(start, {}, "main again")

    def test_the_two_bases_next_act_gives_a_head_rule_1_holds(self):
        start = self.tip()
        a1 = self.plumbed(start, {"docs/a1.md": "a\n"}, "a1")
        b1 = self.plumbed(start, {"docs/b1.md": "b\n"}, "b1")
        both = T.git(self.work, "merge-tree", "--write-tree", a1, b1).split("\n")[0]
        main = T.git(self.work, "commit-tree", both, "-p", a1, "-p", b1, "-m", "main merges (#3)")
        crossed = T.git(self.work, "commit-tree", both, "-p", b1, "-p", a1, "-m", "the branch merges")
        head = self.head_at(crossed, {"docs/c.md": "c\n"})
        self.main_at(main, {}, "main (#4)")
        tip = self.tip()
        self.refused(self.judge(head), W.TWO_BASES.format(b=tip))
        after = self.merged_main(head, tip)
        r = self.judge(after)
        self.holds(r, tip, self.tree_of(after))


def ok(head, who=("reviewer-bot", "approver-bot")):
    return [T.status("success", "attacked", who[0], head), T.approval("success", "approved", who[1], head)]


# Line C's own 13 pull-request cases (its round-three differential of issue 435): the statuses' creators, commits and
# words vary where the change's 13 vary the paths. (name, files or None, the login that opened it, statuses of head)
CASES_C = (("docs", {"docs/b.md": "b\n"}, "the-maker", lambda h: []),
           ("product, both recorded", None, "the-maker", ok),
           ("product, nothing recorded", None, "the-maker", lambda h: []),
           ("product opened by the named reviewer", None, "reviewer-bot", ok),
           ("product opened by the approver, another letter case", None, "Approver-Bot", ok),
           ("product, a pending attack and a refusal over passes", None, "the-maker",
            lambda h: [T.status("pending", "cannot judge: x", "reviewer-bot", h), T.approval("failure", "refused", "approver-bot", h)] + ok(h)),
           ("product, statuses of another commit", None, "the-maker", lambda h: ok(T.OTHER)),
           ("product, statuses by a workflow's own token", None, "the-maker", lambda h: ok(h, ("github-actions[bot]",) * 2)),
           ("product, statuses by other logins", None, "the-maker", lambda h: ok(h, ("someone", "someone-else"))),
           ("a road program", {"road/notes.md": "x\n"}, "the-maker", ok),
           ("a twin of road/", "TWIN", "the-maker", ok),
           ("a finding's words an author chose", None, "the-maker",
            lambda h: [T.status("failure", "<b>BLOCK</b> `x`\n::error::y", "reviewer-bot", h)]),
           ("no author", None, "", ok))


class LineCsCasesThroughTheDifferential(W.Lands):
    """Main's program before this change and this one, through the harness: line C's own 13 cases in three identity
    modes, and five more states, each the same but the one landing line."""

    def both(self, head, login, listed, mode):
        self.serve(head, login=login, statuses={head: listed})
        attack, approval = T.IDENTITIES[mode]
        runs = []
        for program, text in ((W.BEFORE, W.before_text()), (W.DECIDE, T.workflow("road.yml"))):
            with open(program, encoding="utf-8") as fh:
                self.overlay = {"road/decide.py": fh.read(), "road/attack_identity.toml": attack, "road/approval_identity.toml": approval}
            runs.append(T.through(text, self, "pull_request_target", self.pr(head, login)))
        self.overlay = {}
        return runs

    same_but_the_landing_line = W.TheDifferential.same_but_the_landing_line

    def test_line_cs_cases_and_five_more_states_are_todays_runs_with_one_more_line(self):
        differ, compared = [], 0

        def compare(name, head, login="the-maker", statuses=lambda h: [], mode="named"):
            nonlocal compared
            T.git(self.work, "update-ref", f"refs/pull/{self.N}/head", head)
            found = self.same_but_the_landing_line(*self.both(head, login, statuses(head), mode))
            compared += 1
            differ.extend([f"{name} ({mode}): {found}"] if found else [])
        cut = T.git(self.work, "rev-parse", "main~1")
        for mode in ("named", "unbound", "closed"):
            for name, files, login, statuses in CASES_C:
                head = self.head_at(cut, {"Road/Tier.py": "1\n"}) if files == "TWIN" else self.pull(files=files)
                compare(name, head, login, statuses, mode)
        compare("a head already in main", cut)
        first = self.pull(files={"docs/g.md": "g\n"})
        merged = T.git(self.work, "commit-tree", T.git(self.work, "merge-tree", "--write-tree", first, self.tip()).split("\n")[0],
                       "-p", first, "-p", self.tip(), "-m", "merge main into the branch")
        self.main_at(self.tip(), {"docs/later.md": "l\n"}, "main moves on (#5)")
        compare("a branch that merged main, main moved on after", merged)
        compare("a .gitattributes of the branch's own", self.head_at(cut, {".gitattributes": "*.md merge=union\n", "docs/z.md": "z\n"}),
                statuses=ok)
        compare("a name with a newline in its own files", self.head_at(cut, {"docs/x\ny.md": "x\n"}))
        self.main_at(self.tip(), {"README.md": None, "docs/README.md": "a\n"}, "main moves a file the branch does not touch (#6)")
        compare("main moved a file the branch does not touch", self.head_at(cut, {"docs/w.md": "w\n"}))
        print(f"line C's runs compared: {compared}; differ: {len(differ)}", file=sys.stderr)
        self.assertEqual((compared, differ), (39 + 5, []))


if __name__ == "__main__":
    unittest.main()
