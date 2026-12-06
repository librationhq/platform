#!/usr/bin/env python3
"""road/test_queue_attack_rule1_and_draft.py: live attack regression tests for PR #1110 (#435) cures:
  1. [P0-2] #1114 Rule 1 enforcement on merge_group (`bind()` and `plan --event merge_group --for road`) using the
     bound PR head H (never candidate C), blocking main-side renames from PROSE/PRODUCT into every walled path
     (GOAL.md, 3_Engineering.md, PRODUCT_RULINGS.md, road/attack_identity.toml, road/decide.py,
     .github/workflows/road.yml, WALL-FOUNDER, and free paths) as well as multi-merge-base (TWO_BASES) PRs.
  2. Line A Finding 2: draft rejection on merge_group (`draft: true` and missing/non-boolean `draft`).
  3. [P1-2]: explicit `origin/main` + `$CHANGE_SHA` fetch required under commit-SHA `actions/checkout@v4`.

Fictional data only (repository `o/r`, pull request #7, logins `the-maker`, `reviewer-bot`, `approver-bot`, emails at
example.edu); no network, no database, no wall clock.     python3 road/test_queue_attack_rule1_and_draft.py"""
import os, subprocess, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import test_checks as T  # noqa: E402


BODY = "\n".join(f"line {i} of the shared file" for i in range(1, 25)) + "\n"
EDITED = BODY.replace("line 12 of the shared file", "line 12 edited by the pull request")


def harness(test):
    g = T.MergeGroup("test_a_group_of_two_or_a_group_built_on_another_entry_is_refused")
    g.setUp()
    test.addCleanup(g.doCleanups)
    return g


class Rule1OnMergeGroup(unittest.TestCase):
    """[P0-2]: #1114 Rule 1 enforced on merge_group using the bound PR head H (both in `bind()` and in `plan --for road`)."""

    def moved_pr(self, g, old, new, body=BODY, edited=EDITED):
        """Commit `old` on main (removing any pre-existing `new` at the cut so `tip` holds a clean rename to `new`),
        branch a PR head H that edits `old` (carrying valid attack+approval statuses on H), and move `old` -> `new`
        on main so git's merge applies H's edit onto `new`."""
        cut_files = {old: body}
        if new in ("road/attack_identity.toml", "road/decide.py"):
            cut_files[new] = None
        base_cut = g.plumbed(T.git(g.work, "rev-parse", "refs/heads/main"), cut_files, "add file (#3)", ref="refs/heads/main")
        head = g.plumbed(base_cut, {old: edited}, "edit file at old name", ref=f"refs/pull/{g.N}/head")
        tip = g.plumbed(base_cut, {old: None, new: body}, "main moves file (#4)", ref="refs/heads/main")
        cand = g.squash(tip, head)
        # Verify the attack precondition: PR's own diff names ONLY `old`, while candidate `cand` edits `new`!
        own_paths = {p for _s, p in T.tier.read_changes_git(base_cut, head, g.work)}
        cand_paths = {p for _s, p in T.tier.read_changes_git(tip, cand, g.work)}
        self.assertEqual(own_paths, {old})
        self.assertEqual(cand_paths, {new})
        g.serve(head, statuses={head: [T.status("success", "attacked", "reviewer-bot", head),
                                       T.approval("success", "approved", "approver-bot", head)]})
        return tip, head, cand

    def test_main_side_rename_into_any_walled_or_other_path_fails_merge_group_road_and_plan(self):
        with open(os.path.join(HERE, "decide.py"), encoding="utf-8") as fh:
            decide_src = fh.read()
        decide_edited = decide_src + "\n# harmless comment edited at old path\n"
        id_body = T.IDENTITIES["named"][0] + "".join(f"# identity note line {i}\n" for i in range(1, 20))
        id_edited = id_body.replace("# identity note line 10", "# identity note line 10 edited")
        cases = (
            ("PROSE -> WALL-LAW (GOAL.md)", "docs/draft.md", "GOAL.md", "`GOAL.md`", False, BODY, EDITED),
            ("PROSE -> WALL-LAW (3_Engineering.md)", "docs/draft.md", "3_Engineering.md", "`3_Engineering.md`", False, BODY, EDITED),
            ("PROSE -> WALL-WORDS (PRODUCT_RULINGS.md)", "docs/draft.md", "PRODUCT_RULINGS.md", "`PRODUCT_RULINGS.md`", False, BODY, EDITED),
            ("PRODUCT -> WALL-RULE (road/attack_identity.toml)", "packages/spine/x.py", "road/attack_identity.toml",
             "`road/attack_identity.toml`", False, id_body, id_edited),
            ("PRODUCT -> WALL-RULE (road/decide.py)", "packages/spine/x.py", "road/decide.py", "`road/decide.py`",
             False, decide_src, decide_edited),
            ("PRODUCT -> WALL-RULE (.github/workflows/road.yml)", "packages/spine/x.py", ".github/workflows/road.yml",
             "`.github/workflows/road.yml`", False, BODY, EDITED),
            ("PROSE -> WALL-FOUNDER (sheets/secret.md)", "docs/draft.md", "sheets/secret.md",
             "`<founder's path: sheets/**>`", True, BODY, EDITED),
            ("PROSE -> free path (docs/moved.md)", "docs/draft.md", "docs/moved.md", "`docs/moved.md`", False, BODY, EDITED),
        )
        for label, old, new, expected_path, is_founder_secret, body, edited in cases:
            with self.subTest(label=label):
                g = harness(self)
                tip, head, cand = self.moved_pr(g, old, new, body, edited)
                # 1. End-to-end merge_group workflow (`road.yml`) MUST refuse in tier and fail `road`!
                r = g.road("merge_group", g.group(tip, cand))
                g.refused(r, "outside", k=1, paths=expected_path)
                if is_founder_secret:
                    self.assertNotIn("secret.md", r.jobs["tier"][2] + r.jobs["tier"][3])
                # 2. Direct `decide.py plan --event merge_group --for road --bound-head H` MUST also refuse!
                done = subprocess.run([sys.executable, os.path.join(HERE, "decide.py"), "plan",
                                       "--event", "merge_group", "--for", "road",
                                       "--base", tip, "--head", cand, "--bound-head", head, "--repo", g.work],
                                      capture_output=True, text=True, env=T.own_env())
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn("what would land changes paths this pull request's own files do not name", done.stdout)
                self.assertIn(expected_path, done.stdout)
                if is_founder_secret:
                    self.assertNotIn("secret.md", done.stdout + done.stderr)
                # 3. Direct `decide.py plan --event merge_group --for road --bound-head ""` (bypassed group) MUST refuse!
                empty = subprocess.run([sys.executable, os.path.join(HERE, "decide.py"), "plan",
                                        "--event", "merge_group", "--for", "road",
                                        "--base", tip, "--head", cand, "--bound-head", "", "--repo", g.work],
                                       capture_output=True, text=True, env=T.own_env())
                self.assertEqual(empty.returncode, 1, empty.stdout + empty.stderr)
                self.assertIn("empty `--bound-head`", empty.stdout)

        # Control: after merging main into the PR branch so its own files name the target path, binding & plan PASS!
        g = harness(self)
        tip, head, _cand = self.moved_pr(g, "docs/draft.md", "docs/moved.md")
        merged_tree = T.git(g.work, "merge-tree", "--write-tree", tip, head).split("\n")[0]
        updated_head = T.git(g.work, "commit-tree", merged_tree, "-p", head, "-p", tip, "-m", "merge main into PR")
        T.git(g.work, "update-ref", f"refs/pull/{g.N}/head", updated_head)
        cand2 = g.squash(tip, updated_head)
        g.serve(updated_head, statuses={updated_head: []})
        r = g.road("merge_group", g.group(tip, cand2))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "road")], ["success", "success"], r.jobs["tier"][3])

    def test_multi_merge_base_two_bases_pr_fails_merge_group_bind_and_plan(self):
        """A criss-cross merge history with two merge bases between main's tip and bound PR head H MUST fail both
        `bind()` (through `merge_group` `road`) and `plan --event merge_group --for road --bound-head H`."""
        g = harness(self)
        start = T.git(g.work, "rev-parse", "refs/heads/main")
        a = g.plumbed(start, {"docs/left.md": "left\n"}, "branch A")
        b = g.plumbed(start, {"docs/right.md": "right\n"}, "branch B")
        tree_ab = T.git(g.work, "merge-tree", "--write-tree", a, b).split("\n")[0]
        tip = T.git(g.work, "commit-tree", tree_ab, "-p", a, "-p", b, "-m", "main criss-cross (#5)")
        head_base = T.git(g.work, "commit-tree", tree_ab, "-p", b, "-p", a, "-m", "pr criss-cross")
        head = g.plumbed(head_base, {"docs/pr.md": "pr\n"}, "pr change", ref=f"refs/pull/{g.N}/head")
        T.git(g.work, "checkout", "-q", "--detach")
        T.git(g.work, "update-ref", "refs/heads/main", tip)
        bases = T.git(g.work, "merge-base", "--all", tip, head).split()
        self.assertEqual(len(bases), 2, bases)
        cand = g.squash(tip, head)
        g.serve(head, statuses={head: []})
        # 1. End-to-end merge_group workflow MUST refuse with two_bases!
        r = g.road("merge_group", g.group(tip, cand))
        g.refused(r, "two_bases", b=tip)
        # 2. Direct `plan --event merge_group --for road --bound-head H` MUST refuse with TWO_BASES!
        done = subprocess.run([sys.executable, os.path.join(HERE, "decide.py"), "plan",
                               "--event", "merge_group", "--for", "road",
                               "--base", tip, "--head", cand, "--bound-head", head, "--repo", g.work],
                              capture_output=True, text=True, env=T.own_env())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("have more than one merge base", done.stdout)
        # 3. Control: merging main into PR collapses to one merge base and PASSES merge_group `road`!
        merged = T.git(g.work, "merge-tree", "--write-tree", tip, head).split("\n")[0]
        fixed_head = T.git(g.work, "commit-tree", merged, "-p", head, "-p", tip, "-m", "sync with main")
        T.git(g.work, "update-ref", f"refs/pull/{g.N}/head", fixed_head)
        cand2 = g.squash(tip, fixed_head)
        g.serve(fixed_head, statuses={fixed_head: []})
        r2 = g.road("merge_group", g.group(tip, cand2))
        self.assertEqual([r2.jobs[j][0] for j in ("tier", "road")], ["success", "success"], r2.jobs["tier"][3])


class DraftRejectionAndExplicitFetch(unittest.TestCase):
    """Line A Finding 2 (draft rejection) and [P1-2] (explicit origin/main + $CHANGE_SHA fetch)."""

    def test_draft_true_and_missing_draft_fail_while_draft_false_passes(self):
        g = harness(self)
        head = g.pull()
        cand = g.squash(g.base, head)
        ok_statuses = {head: [T.status("success", "attacked", "reviewer-bot", head),
                              T.approval("success", "approved", "approver-bot", head)]}
        for label, draft_val, key in (("draft=True", True, "draft"),
                                      ("draft omitted", None, "draft_unread"),
                                      ("draft='false'", "false", "draft_unread"),
                                      ("draft=0", 0, "draft_unread")):
            with self.subTest(label=label):
                g.serve(head, statuses=ok_statuses, draft=draft_val)
                r = g.road("merge_group", g.group(g.base, cand))
                g.refused(r, key)
        g.serve(head, statuses=ok_statuses, draft=False)
        r = g.road("merge_group", g.group(g.base, cand))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success"] * 4, r.jobs["tier"][3])

    def test_explicit_origin_main_fetch_is_required_under_commit_sha_checkout(self):
        """[P1-2]: Under commit-SHA `actions/checkout@v4` (modeled by RoadRun), `refs/remotes/origin/main` is not
        pre-populated. Removing `+refs/heads/main:refs/remotes/origin/main` from road.yml's fetch causes `nomain` refusal;
        the real post-paste fetch passes."""
        g = harness(self)
        head = g.pull()
        cand = g.squash(g.base, head)
        g.serve(head, statuses={head: [T.status("success", "attacked", "reviewer-bot", head),
                                       T.approval("success", "approved", "approver-bot", head)]})
        text = T.merge_group_road_yml()
        old = 'origin +refs/heads/main:refs/remotes/origin/main "$CHANGE_SHA"'
        self.assertIn(old, text)
        broken = text.replace(old, 'origin "$CHANGE_SHA"')
        r_bad = T.through(broken, g, "merge_group", g.group(g.base, cand))
        g.refused(r_bad, "nomain", b=g.base)
        r_ok = g.road("merge_group", g.group(g.base, cand))
        self.assertEqual([r_ok.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success"] * 4, r_ok.jobs["tier"][3])

    def test_plan_merge_group_rejects_missing_non_hex_whitespace_and_unbound_head(self):
        """R2 [P1] cure (#1684): standalone `plan --event merge_group --for road` MUST fail closed whenever
        --bound-head is omitted, empty, whitespace, non-40-hex (e.g. HEAD), unknown, or unbound (e.g. base B),
        never fall back to candidate C or emit PR wording, and emit no duplicate What lands: line on pass."""
        g = harness(self)
        tip, head, cand = Rule1OnMergeGroup.moved_pr(self, g, "docs/draft.md", "GOAL.md")
        cmd_base = [sys.executable, os.path.join(HERE, "decide.py"), "plan",
                    "--event", "merge_group", "--for", "road", "--base", tip, "--head", cand, "--repo", g.work]
        for label, extra, expected in (
            ("omitted", [], "missing or invalid `--bound-head`"),
            ("empty", ["--bound-head", ""], "empty `--bound-head`"),
            ("whitespace", ["--bound-head", "   "], "missing or invalid `--bound-head`"),
            ("HEAD", ["--bound-head", "HEAD"], "missing or invalid `--bound-head`"),
            ("unbound base B", ["--bound-head", tip], "does not match bound head"),
            ("unknown 40-hex", ["--bound-head", "f" * 40], "could not be computed"),
            ("actual bound head H (rule 1 rename)", ["--bound-head", head],
             "what would land changes paths this pull request's own files do not name"),
        ):
            with self.subTest(label=label):
                done = subprocess.run(cmd_base + extra, capture_output=True, text=True, env=T.own_env())
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn(expected, done.stdout)
                self.assertNotIn("Make `road` judge again", done.stdout)
        # Control: clean merge_group candidate with valid --bound-head passes with zero duplicate What lands: lines.
        clean_head = g.plumbed(tip, {"docs/clean.md": "clean\n"}, "clean change")
        clean_cand = g.squash(tip, clean_head)
        ok = subprocess.run([sys.executable, os.path.join(HERE, "decide.py"), "plan",
                             "--event", "merge_group", "--for", "road",
                             "--base", tip, "--head", clean_cand, "--bound-head", clean_head, "--repo", g.work],
                            capture_output=True, text=True, env=T.own_env())
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertEqual([ln for ln in ok.stdout.splitlines() if ln.startswith("What lands:")], [], ok.stdout)

    def test_bind_hardening_non_dict_pull_fields_and_hyphen_logins(self):
        """R2 [P2] cures (#1684): truthy non-dict base/head/user JSON returns routine refusal exit 1 (not AttributeError
        exit 2), LOGIN forbids leading/trailing hyphens while accepting single-char and [bot] logins, and merged_tree()
        rejects leading-hyphen revisions."""
        ref = f"refs/heads/gh-readonly-queue/main/pr-7-{'a' * 40}"
        base_pull = {"number": 7, "state": "open", "draft": False, "base": {"ref": "main"},
                     "head": {"sha": "a" * 40}, "user": {"login": "the-maker"}}
        for label, patch, key in (
            ("base string", {"base": "main"}, "closed"),
            ("base list", {"base": ["main"]}, "closed"),
            ("head string", {"head": "a" * 40}, "head"),
            ("head list", {"head": ["a" * 40]}, "head"),
            ("user string", {"user": "the-maker"}, "author"),
            ("user list", {"user": ["the-maker"]}, "author"),
            ("leading hyphen login", {"user": {"login": "-flag"}}, "author"),
            ("double hyphen login", {"user": {"login": "--version"}}, "author"),
            ("trailing hyphen login", {"user": {"login": "maker-"}}, "author"),
        ):
            with self.subTest(direct_bind=label):
                self.assertEqual(decide.bind(ref, {**base_pull, **patch}, "b" * 40, "c" * 40), (key, {"n": 7}))
        for login in ("a", "the-maker", "reviewer-bot[bot]"):
            self.assertIsNotNone(decide.LOGIN.fullmatch(login), login)
        for bad in ("-flag", "--version", "maker-"):
            self.assertIsNone(decide.LOGIN.fullmatch(bad), bad)
        # End-to-end road.yml verification for non-dict JSON, hyphen login, valid [bot] login, and merged_tree guard.
        g = harness(self)
        head = g.pull()
        cand = g.squash(g.base, head)
        self.assertEqual(decide.merged_tree(g.work, "--flag", head)[0], "error")
        self.assertEqual(decide.merged_tree(g.work, g.base, "--flag")[0], "error")
        ok_statuses = {head: [T.status("success", "attacked", "reviewer-bot", head),
                              T.approval("success", "approved", "approver-bot", head)]}
        g.serve(head, statuses=ok_statuses, base=["main"])
        g.refused(g.road("merge_group", g.group(g.base, cand)), "closed")
        g.serve(head, login="-flag", statuses=ok_statuses)
        g.refused(g.road("merge_group", g.group(g.base, cand)), "author")
        g.serve(head, login="reviewer-bot[bot]", statuses=ok_statuses)
        r = g.road("merge_group", g.group(g.base, cand))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success"] * 4, r.jobs["tier"][3])


if __name__ == "__main__":
    unittest.main()
