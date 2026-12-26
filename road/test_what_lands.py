#!/usr/bin/env python3
"""road/test_what_lands.py: issue 1114, rule 1. `road` refuses a pull request when what would land (git's merge of its
head onto main's tip) changes a path its own files do not name. Each witness drives road.yml's own steps through the
closed harness (road/test_checks.py `RoadRun`) with a pull_request_target event, unless it says otherwise, and asserts
the words a person reads whole, written here and never read from road/decide.py. Fictional data only (repository `o/r`,
pull request #7, logins such as `the-maker`, emails at example.edu); no network, no database, no wall clock. Every tree
that holds a twin or a name outside portable Unicode is built by git's plumbing (H10), never through a work tree.
The differential (W30) runs main's program before this change (road/before_1114/decide.py.txt) and this one on the same
pull-request runs and holds them the same but the one landing line.     python3 road/test_what_lands.py"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness)

DECIDE = os.path.join(HERE, "decide.py")
TOOL = "".join(f"step {i} of the helper\n" for i in range(1, 21))
NOTES = "".join(f"line {i} of the notes\n" for i in range(1, 31))
# The words a person reads (#1114's charge, section 7), written here.
REFUSAL = ("**`road` fails:** what would land changes paths this pull request's own files do not name. Merged onto main's "
           "tip `{b}` by git's own merge, its change lands at `{k}` path(s) outside its own files: {paths}. Main moved, "
           "renamed or deleted a file after this branch was cut. Bring the branch up to date with main (merge main into "
           "it) and push; `road` then judges the new head, whose own files name what lands.")
CONFLICT = ("**`road` fails:** this head does not merge onto main's tip `{b}` by git's own merge (a conflict), so what "
            "would land cannot be read. Bring the branch up to date with main and resolve the conflict; `road` judges "
            "again on the new head.")
TWO_BASES = ("**`road` fails:** this head and main's tip `{b}` have more than one merge base, so this pull request's own "
             "files are not one list and rule 1 cannot be read. Bring the branch up to date with main (merge main into "
             "it) and push; `road` judges again on the new head.")
COULD_NOT = ("**`road` fails:** what would land could not be computed (`{command}` exited `{code}`), so rule 1 was not "
             "read and `road` cannot pass this head. Make `road` judge again (an edit of the description); if it fails "
             "again, report it on #1114 with this run.")
LANDING = ("What lands: this head merged onto main's tip `{b}` is tree `{t}` (git `{version}`), and every path it changes "
           "is one of this pull request's own files.")
# The regular expression the landing tools parse the landing line with (#1114's charge, section 9, L1).
LANDING_RE = (r"What lands: this head merged onto main's tip `([0-9a-f]{40})` is tree `([0-9a-f]{40})` \(git `([^`]+)`\), "
              r"and every path it changes is one of this pull request's own files\.")
TWIN = ("**`road` fails:** the code-owner file cannot see {n} changed path(s) on which a wall that asks for the founder "
        "stands (another letter case or Unicode form): {paths}. GitHub would not ask him for them, and `road` does not "
        "read his review. Spell each as road/path_map.toml spells it.")
SPY = '''import json, os, sys
args = sys.argv[1:]
with open({log!r}, "a", encoding="utf-8") as fh:
    fh.write(json.dumps({{"args": args, "env": {{k: v for k, v in os.environ.items() if k.startswith("GIT_CONFIG")}}}}) + "\\n")
if {fail!r} and "merge-tree" in args:
    sys.exit(129)
os.execv({real!r}, [{real!r}] + args)
'''


def git_version():
    return T.git(os.getcwd(), "--version").split(" ", 2)[2]


class Lands(T.RoadRun):
    """The fixture's main, then main moves (by plumbing) after a pull request is cut: the states rule 1's witnesses and
    the differential build on. It holds no test of its own."""

    def main_at(self, parent, files, message="main moves a file (#3)"):
        """Main's next commit, by plumbing, put at main."""
        return self.plumbed(parent, files, message, ref="refs/heads/main")

    def head_at(self, parent, files):
        """The pull request's head, by plumbing, at refs/pull/N/head."""
        return self.plumbed(parent, files, "the change", ref=f"refs/pull/{self.N}/head")

    def tip(self):
        return T.git(self.work, "rev-parse", "refs/heads/main")

    def judge(self, head, statuses=()):
        self.serve(head, statuses={head: list(statuses)})
        return self.road("pull_request_target", self.pr(head))

    def moved(self, old, new, text=TOOL, also=None):
        """The cut adds `old`; the branch edits it (and `also`); then main moves it to `new`. -> (cut, head, main's tip)"""
        cut = self.main_at(self.tip(), {old: text}, "a file (#3)")
        head = self.head_at(cut, {old: text.replace("step 7 of", "step seven of"), **(also or {})})
        tip = self.main_at(cut, {old: None, new: text}, "main moves it (#4)")
        return cut, head, tip

    def refused(self, r, paragraph):
        """The tier job failed with exactly that paragraph as one line of its summary, no landing line, and `road` failed."""
        result, _outputs, summary, log = r.jobs["tier"]
        self.assertEqual(result, "failure", log)
        self.assertIn(paragraph, summary.splitlines(), summary + log)
        self.assertEqual([l for l in summary.splitlines() if l.startswith("What lands:")], [], summary)
        self.assertEqual(r.jobs["road"][0], "failure", r.jobs["road"][3])

    def holds(self, r, b, t):
        """The tier job succeeded and its summary's last line is the landing line, with B, T and the version in full."""
        result, _outputs, summary, log = r.jobs["tier"]
        self.assertEqual(result, "success", log)
        line = LANDING.format(b=b, t=t, version=git_version())
        self.assertEqual(summary.splitlines()[-1], line, summary + log)
        self.assertTrue(re.fullmatch(LANDING_RE, line), line)
        self.assertEqual([l for l in summary.splitlines() if l.startswith("**`road` fails:** what would land")], [])

    def spy(self, fail=False):
        """A `git` first on the steps' PATH (the harness's own folder) that records each call and runs the real one."""
        log = os.path.join(self.dir, "git-calls.log")
        T.put(self.bin, "git", f"#!{sys.executable}\n" + SPY.format(log=log, fail=fail, real=shutil.which("git")))
        os.chmod(os.path.join(self.bin, "git"), 0o755)
        return log

    def calls(self, log):
        if not os.path.exists(log):
            return []
        with open(log, encoding="utf-8") as fh:
            return [json.loads(l) for l in fh]

    def content_merge(self, founder=False):
        """Both sides change one file outside road/ and the root: the merge reads the base's and the head's contents,
        fetched on demand into the tier's checkout. -> (head, B, T computed from the full origin)"""
        name = "docs/fictional-DOSSIER-k7.md" if founder else "docs/notes/a.md"
        cut = self.main_at(self.tip(), {name: NOTES}, "notes (#3)")
        head = self.head_at(cut, {name: NOTES.replace("line 25 of", "line twenty-five of")})
        tip = self.main_at(cut, {name: NOTES.replace("line 3 of", "line three of")}, "main edits the notes (#4)")
        merged = subprocess.run(["git", "-C", self.work, "merge-tree", "--write-tree", "--no-messages", tip, head],
                                capture_output=True, text=True, check=True, env=T.own_env()).stdout.split("\n")[0]
        return head, tip, merged


class WhatLands(Lands):
    """Rule 1's witnesses, W1 to W24."""

    def test_W1_W24_main_moves_a_tool_into_road_after_the_cut_and_the_branch_edits_it_at_its_old_name(self):
        """Line C's state (issue 1114): the pull request's own files name only `tools/helper.py`; what lands changes
        `road/helper.py`, a wall. Refused in the routine words, whole (W23); no landing line (W24); O's outputs."""
        cut, head, tip = self.moved("tools/helper.py", "road/helper.py")
        m = T.tier.load_map()
        self.assertEqual((T.tier.classify("tools/helper.py", m)[0], T.tier.classify("road/helper.py", m)[0]), ("TOOL", "WALL-RULE"))
        r = self.judge(head)
        self.refused(r, REFUSAL.format(b=tip, k=1, paths="`road/helper.py`"))
        outputs = r.jobs["tier"][1]
        self.assertEqual((outputs["founder"], outputs["run_attack"], outputs["run_approval"]), ("false", "false", "false"))
        self.assertEqual(r.raw["tier"][-1], b"".join(f"{k}=false\n".encode() for k in (
            "suite", "attack", "founder", "approval", "attack_after_merge", "run_fast", "run_suite", "run_fixed", "run_attack", "run_approval")))
        self.assertEqual(list(r.jobs), ["tier", "road"])

    def test_W2_only_the_path_main_moved_is_named(self):
        cut = self.main_at(self.tip(), {"road/a.py": "a\n", "tools/x.py": TOOL}, "two files (#3)")
        head = self.head_at(cut, {"road/a.py": "b\n", "tools/x.py": TOOL + "one more\n"})
        tip = self.main_at(cut, {"tools/x.py": None, "road/x.py": TOOL}, "main moves one (#4)")
        self.refused(self.judge(head), REFUSAL.format(b=tip, k=1, paths="`road/x.py`"))

    def test_W3_a_rename_from_free_to_free_is_refused_too(self):
        cut, head, tip = self.moved("docs/a1.md", "notes/a1.md")
        self.refused(self.judge(head), REFUSAL.format(b=tip, k=1, paths="`notes/a1.md`"))

    def test_W4_two_candidates_for_one_rename_whichever_git_pairs_is_refused(self):
        cut = self.main_at(self.tip(), {"tools/x.py": TOOL}, "a file (#3)")
        head = self.head_at(cut, {"tools/x.py": TOOL.replace("step 7 of", "step seven of")})
        tip = self.main_at(cut, {"tools/x.py": None, "docs/x.py": TOOL, "road/x.py": TOOL}, "two copies (#4)")
        r = self.judge(head)
        said = [l for l in r.jobs["tier"][2].splitlines() if l.startswith("**`road` fails:** what would land")]
        self.assertIn(said, [[REFUSAL.format(b=tip, k=1, paths=f"`{p}`")] for p in ("docs/x.py", "road/x.py")], r.jobs["tier"][2])
        self.refused(r, said[0])

    def test_W5_a_move_out_of_a_wall_is_refused_and_the_outputs_are_still_os(self):
        cut, head, tip = self.moved("road/x.py", "tools/x.py")
        r = self.judge(head)
        self.refused(r, REFUSAL.format(b=tip, k=1, paths="`tools/x.py`"))
        outputs = r.jobs["tier"][1]
        self.assertEqual((outputs["founder"], outputs["attack"], outputs["run_attack"]), ("true", "true", "true"))

    def test_W6_main_is_its_tip_not_the_events_base_sha(self):
        cut, head, tip = self.moved("tools/helper.py", "road/helper.py")
        event = self.pr(head)
        self.assertEqual(event["pull_request"]["base"]["sha"], cut)            # GitHub's base.sha: the cut
        self.serve(head, statuses={head: []})
        r = self.road("pull_request_target", event)
        self.refused(r, REFUSAL.format(b=tip, k=1, paths="`road/helper.py`"))
        self.assertNotIn(cut, r.jobs["tier"][2])

    def test_W7_W23_each_conflict_gives_the_conflict_paragraph_whole(self):
        for case in ("modify/delete", "rename/delete", "add/add", "a folder renamed, a file added in it"):
            with self.subTest(case=case):
                start = self.tip()
                if case == "modify/delete":
                    cut = self.main_at(start, {"docs/m.md": NOTES})
                    head = self.head_at(cut, {"docs/m.md": NOTES + "more\n"})
                    tip = self.main_at(cut, {"docs/m.md": None})
                elif case == "rename/delete":
                    cut = self.main_at(start, {"tools/r.py": TOOL})
                    head = self.head_at(cut, {"tools/r.py": None})
                    tip = self.main_at(cut, {"tools/r.py": None, "tools/s.py": TOOL})
                elif case == "add/add":
                    cut = start
                    head = self.head_at(cut, {"docs/n.md": "the branch's\n"})
                    tip = self.main_at(cut, {"docs/n.md": "main's\n"})
                else:
                    cut = self.main_at(start, {"old/f1.txt": NOTES, "old/f2.txt": TOOL})
                    head = self.head_at(cut, {"old/new.txt": "new\n"})
                    tip = self.main_at(cut, {"old/f1.txt": None, "old/f2.txt": None, "newdir/f1.txt": NOTES, "newdir/f2.txt": TOOL})
                self.refused(self.judge(head), CONFLICT.format(b=tip))
                self.main_at(start, {}, "main again")                          # the next case starts from the fixture's tip

    def folder_renamed(self):
        """W7's last state, run through the harness once: -> (the tier's checkout, B, H)."""
        cut = self.main_at(self.tip(), {"old/f1.txt": NOTES, "old/f2.txt": TOOL})
        head = self.head_at(cut, {"old/new.txt": "new\n"})
        tip = self.main_at(cut, {"old/f1.txt": None, "old/f2.txt": None, "newdir/f1.txt": NOTES, "newdir/f2.txt": TOOL})
        r = self.judge(head)
        self.refused(r, CONFLICT.format(b=tip))
        return r.here["tier"], tip, head

    def plan_here(self, here, head, **env):
        """`decide.py plan` as the plan step runs it, by its command line, in the tier's checkout, with `env` added to a
        closed environment (the harness itself admits no GIT_* to a step: W49). -> (exit code, what it printed)"""
        base = {"PATH": T.step_path(self.bin), "HOME": tempfile.mkdtemp(dir=self.dir), "LANG": "C.UTF-8"}
        done = subprocess.run(["python3", "road/decide.py", "plan", "--event", "pull_request_target", "--base", "HEAD",
                               "--head", head], cwd=here, capture_output=True, text=True, env={**base, **env})
        return done.returncode, done.stdout

    def test_W8_a_configuration_that_would_place_the_file_cleanly_never_reaches_the_merge(self):
        """The folder-rename state, with git's configuration set, in each way a job's environment or its checkout could
        carry it, to place the branch's file cleanly. Each still gives the conflict paragraph, never the refusal."""
        here, tip, head = self.folder_renamed()
        cfg = T.put(self.dir, "places.gitconfig", "[merge]\n\tdirectoryRenames = true\n")
        home = os.path.join(self.dir, "with-gitconfig"); T.put(home, ".gitconfig", "[merge]\n\tdirectoryRenames = true\n")
        for name, env in (("a: GIT_CONFIG_GLOBAL", {"GIT_CONFIG_GLOBAL": cfg}),
                          ("b: GIT_CONFIG_COUNT", {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "merge.directoryRenames",
                                                   "GIT_CONFIG_VALUE_0": "true"}),
                          ("c: GIT_CONFIG_SYSTEM", {"GIT_CONFIG_SYSTEM": cfg}),
                          ("d: GIT_CONFIG_PARAMETERS", {"GIT_CONFIG_PARAMETERS": "'merge.directoryrenames'='true'"}),
                          ("e: HOME's .gitconfig", {"HOME": home})):
            with self.subTest(name):
                control = subprocess.run(["git", "-C", here, "merge-tree", "--write-tree", "--no-messages", tip, head],
                                         capture_output=True, env={"PATH": os.environ["PATH"], "HOME": self.dir, **env})
                self.assertEqual(control.returncode, 0, control.stderr)        # it would place the file cleanly
                code, said = self.plan_here(here, head, **env)
                self.assertEqual(code, 1, said)
                self.assertIn(CONFLICT.format(b=tip), said.splitlines())
                self.assertNotIn("what would land changes paths", said)
        with self.subTest("f: the repository's own configuration"):            # the checkout writes it; the pins hold
            T.git(here, "config", "merge.directoryRenames", "true")
            control = subprocess.run(["git", "-C", here, "merge-tree", "--write-tree", "--no-messages", tip, head], capture_output=True)
            self.assertEqual(control.returncode, 0, control.stderr)
            code, said = self.plan_here(here, head)
            self.assertIn(CONFLICT.format(b=tip), said.splitlines())
            T.git(here, "config", "--unset", "merge.directoryRenames")
        with self.subTest("g: the merge's own environment and arguments, as a spy records them"):
            log = self.spy()
            code, said = self.plan_here(here, head, GIT_CONFIG_GLOBAL=cfg, GIT_CONFIG_SYSTEM=cfg, GIT_CONFIG="x",
                                        GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="merge.directoryRenames", GIT_CONFIG_VALUE_0="true",
                                        GIT_CONFIG_PARAMETERS="'merge.directoryrenames'='true'")
            self.assertIn(CONFLICT.format(b=tip), said.splitlines())
            merges = [c for c in self.calls(log) if "merge-tree" in c["args"]]
            self.assertEqual([c["args"] for c in merges], [["-C", ".", "-c", "merge.renames=true", "-c", "merge.directoryRenames=conflict",
                                                            "merge-tree", "--write-tree", "--no-messages", tip, head]])
            self.assertEqual(merges[0]["env"], {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"})

    def test_W9_W23_two_merge_bases_and_no_merge_base(self):
        start = self.tip()
        a1 = self.plumbed(start, {"docs/a1.md": "a\n"}, "a1")
        b1 = self.plumbed(start, {"docs/b1.md": "b\n"}, "b1")
        both = T.git(self.work, "merge-tree", "--write-tree", a1, b1).split("\n")[0]
        tip = T.git(self.work, "commit-tree", both, "-p", a1, "-p", b1, "-m", "main merges (#3)")
        crossed = T.git(self.work, "commit-tree", both, "-p", b1, "-p", a1, "-m", "the branch merges")
        head = self.head_at(crossed, {"docs/c.md": "c\n"})
        self.main_at(tip, {}, "main (#4)")
        tip = self.tip()
        self.assertEqual(len(T.git(self.work, "merge-base", "--all", tip, head).split()), 2)
        self.refused(self.judge(head), TWO_BASES.format(b=tip))
        lone = self.head_at(None, {"docs/lone.md": "x\n"})                     # unrelated histories: no merge base
        self.refused(self.judge(lone), COULD_NOT.format(command="merge-base", code=1))

    def test_W10_W24_a_content_merge_fetches_its_blobs_on_demand_and_lands_as_git_merges_it(self):
        head, tip, merged = self.content_merge()
        r = self.judge(head)
        self.holds(r, tip, merged)
        self.assertEqual(r.jobs["road"][0], "success", r.jobs["road"][3])

    def unreachable_after_the_fetch(self, job, n, here):
        if (job, n) == ("tier", 1):                                             # after `git fetch ... "$HEAD_SHA"`
            T.git(here, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "gone.git"))

    def test_W11_W23_a_blob_that_cannot_be_fetched_is_said_without_any_text_from_git(self):
        head, tip, merged = self.content_merge()
        self.after_step = self.unreachable_after_the_fetch
        r = self.judge(head)
        self.refused(r, COULD_NOT.format(command="merge-tree", code=128))
        summary = r.jobs["tier"][2]
        for git_said in ("fatal", "promisor", "Could not read", "does not appear", "unable"):
            self.assertNotIn(git_said, summary)

    def test_W12_a_founder_path_among_the_blobs_is_named_nowhere(self):
        head, tip, merged = self.content_merge(founder=True)
        self.after_step = self.unreachable_after_the_fetch
        r = self.judge(head)
        self.refused(r, COULD_NOT.format(command="merge-tree", code=128))
        for job, (_result, _outputs, summary, log) in r.jobs.items():
            self.assertNotIn("fictional-DOSSIER-k7", summary + log, job)
        self.assertNotIn("fictional-DOSSIER-k7", json.dumps(r.calls))

    def test_W13_a_move_to_a_founder_path_is_named_by_its_rule(self):
        cut, head, tip = self.moved("tools/x.py", "notes/fictional-DOSSIER-m3.md")
        r = self.judge(head)
        self.refused(r, REFUSAL.format(b=tip, k=1, paths="`<founder's path: **DOSSIER**>`"))
        for job, (_result, _outputs, summary, log) in r.jobs.items():
            self.assertNotIn("fictional-DOSSIER-m3", summary + log, job)

    def test_W14_the_map_is_the_programs_not_the_heads(self):
        rule = '  { glob = "**DOSSIER**", class = "WALL-FOUNDER" },\n'
        cut = self.main_at(self.tip(), {"tools/x.py": TOOL}, "a file (#3)")
        own_map = T.plumbing(self.work, "cat-file", "blob", f"{cut}:road/path_map.toml").decode()
        self.assertEqual(own_map.count(rule), 1)
        head = self.head_at(cut, {"tools/x.py": TOOL + "more\n", "road/path_map.toml": own_map.replace(rule, "")})
        tip = self.main_at(cut, {"tools/x.py": None, "notes/fictional-DOSSIER-m3.md": TOOL}, "main moves it (#4)")
        r = self.judge(head)
        self.refused(r, REFUSAL.format(b=tip, k=1, paths="`<founder's path: **DOSSIER**>`"))
        for job, (_result, _outputs, summary, log) in r.jobs.items():
            self.assertNotIn("fictional-DOSSIER-m3", summary + log, job)

    def test_W15_a_move_to_a_name_outside_portable_unicode_is_shown_by_its_place(self):
        name = "docs/xᲉ.md"                                                 # assigned after Unicode 15.0
        cut, head, tip = self.moved("tools/x.py", name)
        self.assertIn(name.encode(), T.names_in(self.work, tip))                # H10's control
        self.assertRaises(T.tier.PortableNameError, T.tier.require_portable_name, name)
        r = self.judge(head)
        self.refused(r, REFUSAL.format(b=tip, k=1, paths="path 1 of 1 of what lands"))
        self.assertNotIn("Ᲊ", r.jobs["tier"][2])

    def test_W16_a_rename_in_letter_case_alone_is_refused(self):
        cut = self.main_at(self.tip(), {"road/Guide.md": NOTES}, "a guide (#3)")
        head = self.head_at(cut, {"road/Guide.md": NOTES + "more\n"})
        tip = self.main_at(cut, {"road/Guide.md": None, "road/guide.md": NOTES}, "main renames it (#4)")
        self.assertIn(b"road/Guide.md", T.names_in(self.work, cut))             # H10's control: the exact byte names
        self.assertEqual((b"road/guide.md" in T.names_in(self.work, tip), b"road/Guide.md" in T.names_in(self.work, tip)), (True, False))
        self.assertIn(b"road/Guide.md", T.names_in(self.work, head))
        self.refused(self.judge(head), REFUSAL.format(b=tip, k=1, paths="`road/guide.md`"))

    def test_W17_rule_1_and_the_twin_guard_each_say_theirs(self):
        cut, head, tip = self.moved("tools/x.py", "road/x.py", also={"Road/y.py": "1\n"})
        self.assertTrue({b"Road/y.py", b"road/decide.py", b"tools/x.py"} <= T.names_in(self.work, head))   # H10's control
        r = self.judge(head)
        self.refused(r, REFUSAL.format(b=tip, k=1, paths="`road/x.py`"))
        self.assertIn(TWIN.format(n=1, paths="`Road/y.py`"), r.jobs["tier"][2].splitlines())
        alone = self.head_at(tip, {"Road/y.py": "1\n"})                          # the twin alone: the twin's paragraph only
        self.assertIn(b"Road/y.py", T.names_in(self.work, alone))
        r = self.judge(alone)
        result, _outputs, summary, log = r.jobs["tier"]
        self.assertEqual(result, "failure", log)
        self.assertIn(TWIN.format(n=1, paths="`Road/y.py`"), summary.splitlines())
        self.assertEqual([l for l in summary.splitlines() if l.startswith("**`road` fails:**")], [TWIN.format(n=1, paths="`Road/y.py`")])
        self.assertEqual(summary.splitlines()[-1], LANDING.format(b=tip, t=T.git(self.work, "rev-parse", f"{alone}^{{tree}}"),
                                                                 version=git_version()))

    def test_W18_W19_an_up_to_date_head_runs_no_merge_and_holds_even_where_merge_tree_would_fail(self):
        head = self.pull(parent=self.tip(), files={"docs/up.md": "up\n"})
        for fail in (False, True):
            with self.subTest(merge_tree_fails=fail):
                log = self.spy(fail)
                r = self.judge(head)
                self.holds(r, self.tip(), T.git(self.work, "rev-parse", f"{head}^{{tree}}"))
                calls = self.calls(log)
                self.assertTrue([c for c in calls if "merge-base" in c["args"]], calls)   # the spy saw the plan step's git
                self.assertEqual([c for c in calls if "merge-tree" in c["args"]], [])
                os.remove(log)

    def test_W20_a_change_already_on_main_lands_nothing_and_holds(self):
        cut = self.tip()
        head = self.head_at(cut, {"docs/e.md": "e\n"})
        tip = self.main_at(cut, {"docs/e.md": "e\n"}, "the same change landed (#5)")
        r = self.judge(head)
        self.holds(r, tip, T.git(self.work, "rev-parse", f"{tip}^{{tree}}"))
        expected = dict.fromkeys(("suite", "attack", "founder", "approval", "attack_after_merge",
                                  "run_attack", "run_approval"), "false")
        if T.road_has_merge_group():
            expected.update(head=head, author="the-maker")
        self.assertEqual(r.jobs["tier"][1], expected)

    def test_W21_main_adding_a_file_beside_the_branchs_holds(self):
        cut = self.tip()
        head = self.head_at(cut, {"tools/t.py": "t\n"})
        tip = self.main_at(cut, {"road/new.py": "n\n"}, "main adds a file (#5)")
        r = self.judge(head)
        merged = T.git(self.work, "merge-tree", "--write-tree", tip, head).split("\n")[0]
        self.holds(r, tip, merged)

    def test_W21_a_branch_that_renames_its_own_file_holds(self):
        """The pull request itself renames a file (main moves nothing): what lands holds a rename, both of whose names are
        the pull request's own files, so rule 1 holds."""
        cut = self.main_at(self.tip(), {"tools/r.py": TOOL}, "a tool (#3)")
        head = self.head_at(cut, {"tools/r.py": None, "tools/r2.py": TOOL})
        tip = self.main_at(cut, {"docs/o.md": "o\n"}, "main adds a file elsewhere (#4)")
        renamed = subprocess.run(["git", "-C", self.work, "diff", "--name-status", "--find-renames", tip,
                                  T.git(self.work, "merge-tree", "--write-tree", tip, head).split("\n")[0]],
                                 capture_output=True, text=True, check=True, env=T.own_env()).stdout
        self.assertEqual(renamed, "R100\ttools/r.py\ttools/r2.py\n")              # the control: L holds a rename
        r = self.judge(head)
        self.holds(r, tip, T.git(self.work, "merge-tree", "--write-tree", tip, head).split("\n")[0])

    def test_W1_W5_every_kind_of_move_has_its_own_state_and_each_is_refused(self):
        """Into each wall class and from each free class, out of a wall, within a wall, between free paths: each move
        on main, of a file the branch edits, is refused naming where it lands (W13 holds a move to the founder's path,
        W16 a change of letter case, W7 a deletion, a folder's rename and an add on both sides, W21 an add beside)."""
        m = T.tier.load_map()
        for kind, old, new, klass in (("TOOL to WALL-RULE", "tools/m1.py", "road/m1.py", "WALL-RULE"),
                                      ("PROSE to WALL-LAW", "docs/m2.md", "GOAL.md", "WALL-LAW"),
                                      ("PROSE to WALL-WORDS", "docs/m3.md", "PRODUCT_RULINGS.md", "WALL-WORDS"),
                                      ("TOOL to FLOOR-TEST", "tools/m4.py", "packages/spine/tests/test_policy_floors.py", "FLOOR-TEST"),
                                      ("PROSE to PRODUCT", "docs/m5.md", "packages/spine/m5.py", "PRODUCT"),
                                      ("PROSE to UNKNOWN", "docs/m6.md", "zz/m6.bin", "UNKNOWN"),
                                      ("out of a wall", "road/m8.py", "tools/m8.py", "TOOL"),
                                      ("within a wall", "road/m9.py", "road/m9b.py", "WALL-RULE"),
                                      ("between free paths", "docs/m10.md", "notes/m10.md", "PROSE")):
            with self.subTest(kind=kind):
                self.assertEqual(T.tier.classify(new, m)[0], klass)
                cut, head, tip = self.moved(old, new)
                self.refused(self.judge(head), REFUSAL.format(b=tip, k=1, paths=f"`{new}`"))

    def test_W23_a_name_an_author_chose_is_printed_through_shown(self):
        """A path that main moved to a name with a backtick and a bar: each is printed as an escape, so it can neither
        close the code span nor a table's cell."""
        cut, head, tip = self.moved("tools/x.py", "docs/a`b|c.md")
        self.assertIn(b"docs/a`b|c.md", T.names_in(self.work, tip))             # H10's control
        self.refused(self.judge(head), REFUSAL.format(b=tip, k=1, paths="`docs/a\\x60b\\x7cc.md`"))


BEFORE = os.path.join(HERE, "before_1114", "decide.py.txt")  # main's road/decide.py before this change, byte for byte
BEFORE_BLOB = "f727c3a4d321e38b618f4c6b6deb8880ae423482"


def before_text():
    """road.yml less the merge-group options main's program before #1114 has no word for (no-op before founder paste)."""
    text = T.workflow("road.yml")
    if not T.road_has_merge_group(text):
        return text
    text = text.replace(' --for road --base "$BASE_SHA" --head "$CHANGE_SHA" --bound-head "$BOUND_HEAD" --trust-at HEAD',
                        ' --base HEAD --head "$CHANGE_SHA"')
    return text.replace(' --author "$AUTHOR" --event "$EVENT"\n', ' --author "$AUTHOR"\n')
# Line C's pull-request cases (13), each a change cut where the fixture cuts it (before main changed a file it does not
# touch), with the records it is served: (name, its files, the login that opened it, its head's statuses by kind).
CASES = (("a product change, nothing recorded", None, "the-maker", ()),
         ("a product change, the attack and the approval recorded", None, "the-maker", ("attack", "approval")),
         ("a product change opened by the named reviewer", None, "reviewer-bot", ("attack", "approval")),
         ("documents only", {"docs/b.md": "b\n"}, "the-maker", ()),
         ("a tool", {"tools/t.py": "t\n"}, "the-maker", ()),
         ("a program of the road's (the founder's)", {"road/x.py": "x\n"}, "the-maker", ("attack",)),
         ("the attack's identity file (the law)", {"road/attack_identity.toml": 'creator = ""\nunbound_allowed = false\n'},
          "the-maker", ()),
         ("a workflow file", {".github/workflows/x.yml": "name: x\n"}, "the-maker", ("attack",)),
         ("a checks file that asks an approver", {".github/actions/x/action.yml": "x\n"}, "the-maker", ("attack", "refused")),
         ("the founder's words", {"PRODUCT_RULINGS.md": "x\n"}, "the-maker", ()),
         ("a floor, its attack pending behind a failure", {"packages/spine/tests/test_appeals.py": "x\n"}, "the-maker",
          ("failed", "pending")),
         ("a path no rule names", {"zz/unknown.bin": "x\n"}, "the-maker", ()),
         ("a planted program beside a product change", {"packages/spine/x.py": "2\n", "road/decide.py": T.PLANTED}, "the-maker",
          ("attack",)))


class TheDifferential(Lands):
    """W30: every pull-request run that rule 1 lets hold is today's run with one more summary line. Main's program before
    this change (road/before_1114/decide.py.txt) and this one, each through the harness on the same origin and the same
    event, give the same raw $GITHUB_OUTPUT bytes, the same summary bytes but the one landing line, the same job results,
    the same `gh` calls, and the same `git for-each-ref` and `git ls-files -s` in each checkout after its job. CI runs it
    on Linux, a case-sensitive file system; the twin and the name outside portable Unicode are built by plumbing.

    It holds no test of its own. The states are many and slow, so they are cut in classes, which road/fast_parts.py deals
    one by one: CASES in each identity mode (`in_each_mode`, below), and the states that move main in one more."""

    def setUp(self):
        super().setUp()
        with open(BEFORE, "rb") as fh:
            data = fh.read()
        self.assertEqual(hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest(), BEFORE_BLOB, "not main's bytes")
        self.compared, self.differ = [], []

    def statuses(self, head, kinds):
        made = {"attack": T.status("success", "attacked", "reviewer-bot", head),
                "approval": T.approval("success", "approved", "approver-bot", head),
                "refused": T.approval("failure", "refused", "approver-bot", head),
                "failed": T.status("failure", "a finding", "reviewer-bot", head),
                "pending": T.status("pending", "cannot judge: x", "reviewer-bot", head)}
        return [made[k] for k in reversed(kinds)]                              # newest first, as GitHub lists them

    def both(self, head, login="the-maker", kinds=(), mode="named"):
        """-> (before's run, this program's run) on one state."""
        self.serve(head, login=login, statuses={head: self.statuses(head, kinds)})
        attack, approval = T.IDENTITIES[mode]
        runs = []
        for program, text in ((BEFORE, before_text()), (DECIDE, None)):
            with open(program, encoding="utf-8") as fh:
                self.overlay = {"road/decide.py": fh.read(), "road/attack_identity.toml": attack, "road/approval_identity.toml": approval}
            event = self.pr(head, login)
            runs.append(T.through(text, self, "pull_request_target", event) if text is not None else self.road("pull_request_target", event))
        self.overlay = {}
        return runs

    def same_but_the_landing_line(self, before, now):
        """-> what differs, [] when nothing but the one landing line of the tier's summary."""
        lines = now.jobs["tier"][2].split("\n")
        landing = [i for i, l in enumerate(lines) if re.fullmatch(LANDING_RE, l)]
        differs = [] if len(landing) == 1 else [f"landing lines: {len(landing)}"]
        if landing:
            del lines[landing[0]]
        mine = {j: (result, outputs, summary) for j, (result, outputs, summary, _log) in now.jobs.items()}
        mine["tier"] = (mine["tier"][0], mine["tier"][1], "\n".join(lines))
        theirs = {j: (result, outputs, summary) for j, (result, outputs, summary, _log) in before.jobs.items()}
        differs += [f"job {j}" for j in set(mine) | set(theirs) if mine.get(j) != theirs.get(j)]
        differs += ["$GITHUB_OUTPUT"] * (now.raw != before.raw) + ["gh calls"] * (now.calls != before.calls)
        differs += ["refs and index after the jobs"] * (now.after != before.after) + ["refs"] * (now.refs != before.refs)
        return differs

    def compare(self, name, head, login="the-maker", kinds=(), mode="named"):  # each state judged while main is as built
        T.git(self.work, "update-ref", f"refs/pull/{self.N}/head", head)
        found = self.same_but_the_landing_line(*self.both(head, login, kinds, mode))
        self.compared.append(name)
        self.differ.extend([f"{name} ({mode}): {found}"] if found else [])

    def all_the_same(self, states):
        print(f"pull-request runs compared: {len(self.compared)}; differ: {len(self.differ)}", file=sys.stderr)
        self.assertEqual((len(self.compared), self.differ), (states, []))


def in_each_mode(base, test, judge):
    """{name: class}: `base` with the one test `test`, `judge(self, mode)`, once for each of the three identity modes. They
    are named here and not taken from the harness's table: a mode that is missing there is red, and not left out."""
    def made(mode):
        return {"__module__": base.__module__, test: lambda self: judge(self, mode)}
    return {f"{base.__name__}_{mode}": type(f"{base.__name__}_{mode}", (base,), made(mode))
            for mode in ("named", "unbound", "closed")}


def line_cs_cases(self, mode):
    for name, files, login, kinds in CASES:
        self.compare(name, self.pull(files=files), login, kinds, mode)
    self.assertGreaterEqual(len(CASES), 13)
    self.all_the_same(len(CASES))


globals().update(in_each_mode(
    TheDifferential, "test_W30_every_pull_request_run_that_holds_is_todays_run_with_one_more_summary_line", line_cs_cases))


class TheDifferentialWhereMainMoves(TheDifferential):
    def test_W30_seven_more_states_are_todays_runs_with_one_more_summary_line(self):
        at = T.git(self.work, "rev-parse", "main~1")                            # the fixture's cut
        head = self.head_at(at, {"docs/g.md": "g\n"})
        self.main_at(self.tip(), {"docs/other.md": "o\n"}, "main changes files the branch does not touch (#3)")
        self.compare("a branch cut before main changed files it does not touch", head)
        head, _tip, _merged = self.content_merge()
        self.compare("a content merge, its blobs fetched on demand", head)
        self.compare("an up-to-date head", self.head_at(self.tip(), {"docs/up.md": "up\n"}))
        cut = self.tip()
        head = self.head_at(cut, {"docs/e.md": "e\n"})
        self.main_at(cut, {"docs/e.md": "e\n"}, "the same change landed (#6)")
        self.compare("an empty L", head)
        at = T.git(self.work, "rev-parse", "main~1")
        self.compare("a founder path in O", self.head_at(at, {"docs/fictional-DOSSIER-z.md": "x\n"}), kinds=("attack",))
        odd = self.head_at(at, {"docs/y\u1c89.md": "x\n"})
        self.assertIn("docs/y\u1c89.md".encode(), T.names_in(self.work, odd))  # H10's control
        self.compare("a name outside portable Unicode in O", odd)
        twin = self.head_at(at, {"Road/x.py": "1\n"})
        self.assertTrue({b"Road/x.py", b"road/decide.py"} <= T.names_in(self.work, twin))
        self.compare("a twin in O", twin)
        self.all_the_same(7)


if __name__ == "__main__":
    unittest.main()
