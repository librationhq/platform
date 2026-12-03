#!/usr/bin/env python3
"""Tests of road/verify_checkout.py.

Covers deterministic non-wall, non-floor, non-migration single-PR checkout
verification using real local git repositories:
- valid 2-parent merge commit matching pr_merge_sha with parent1 == main_sha,
  parent2 == pr_head, tree == merge-tree(main_sha, pr_head), green main checks
  and road status, and bounded non-wall changed paths
- stale parent1, missing/1-parent/swapped/stale parent2, evil merge tree mismatch,
  missing git object, SHA mismatch, non-success main checks or road status,
  merge conflict indicators, non-list changed_paths, empty diff, and refusal of
  WALL-*, FLOOR, FLOOR-TEST, db/migrations/**, UNKNOWN, and approval-tier paths
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_checkout as vc  # noqa: E402


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.edu",
         "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
        capture_output=True, text=True, check=True,
    ).stdout.strip()


def put(repo, rel, content="ok\n"):
    full = os.path.join(repo, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(content)
    return full


class VerifyCheckoutTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = os.path.realpath(self._tmp.name)

    def _build_pr_merge_repo(self, changed_rel="packages/spine/walk.py", repo_name="repo"):
        repo = os.path.join(self.dir, repo_name)
        os.makedirs(repo)
        git(repo, "init", "-q", "-b", "main")
        put(repo, "README.md", "base\n")
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "base")
        base_sha = git(repo, "rev-parse", "HEAD")

        git(repo, "checkout", "-qb", "feature")
        put(repo, changed_rel, "feature change\n")
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "feature change")
        pr_head = git(repo, "rev-parse", "HEAD")

        git(repo, "checkout", "-q", "main")
        put(repo, "docs/other.md", "main moved\n")
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "main advance")
        main_sha = git(repo, "rev-parse", "HEAD")

        git(repo, "checkout", "-q", "--detach", main_sha)
        git(repo, "merge", "--no-ff", "--no-edit", "-q", pr_head)
        pr_merge_sha = git(repo, "rev-parse", "HEAD")
        git(repo, "update-ref", "refs/pull/42/merge", pr_merge_sha)
        git(repo, "checkout", "-q", "main")
        return repo, base_sha, main_sha, pr_head, pr_merge_sha

    def _run_cli(self, *args):
        return subprocess.run(
            [sys.executable, os.path.join(HERE, "verify_checkout.py"), *args],
            capture_output=True, text=True,
        )

    def test_happy_path_single_pr_non_wall_checkout_verifies_via_git_and_cli(self):
        repo, _base, main_sha, pr_head, merge_sha = self._build_pr_merge_repo()
        receipt = vc.verify_checkout(
            repo=repo,
            main_sha=main_sha,
            main_checks_conclusion="success",
            pr_merge_sha=merge_sha,
            checks_tested_sha=merge_sha,
            road_status="success",
            changed_paths=["packages/spine/walk.py"],
            pr_head=pr_head,
        )
        self.assertEqual(receipt["verdict"], "VERIFIED")
        self.assertEqual(receipt["main_sha"], main_sha)
        self.assertEqual(receipt["pr_head"], pr_head)
        self.assertEqual(receipt["parent1"], main_sha)
        self.assertEqual(receipt["parent2"], pr_head)
        self.assertEqual(receipt["checks_tested_sha"], merge_sha)

        meta_path = os.path.join(self.dir, "meta.json")
        with open(meta_path, "w", encoding="utf-8") as fh:
            json.dump({
                "main_sha": main_sha,
                "main_checks_conclusion": "success",
                "pr_head": pr_head,
                "pr_merge_sha": merge_sha,
                "checks_tested_sha": merge_sha,
                "road_status": "success",
                "changed_paths": ["packages/spine/walk.py"],
            }, fh)
        res = self._run_cli("--repo", repo, "--metadata", meta_path, "--json")
        self.assertEqual(res.returncode, 0, res.stderr)
        out = json.loads(res.stdout)
        self.assertEqual(out["verdict"], "VERIFIED")
        self.assertEqual(out["parent1"], main_sha)
        self.assertEqual(out["parent2"], pr_head)

        res2 = self._run_cli(
            "--repo", repo,
            "--main-sha", main_sha,
            "--main-checks-conclusion", "success",
            "--pr-head", pr_head,
            "--pr-merge-sha", merge_sha,
            "--checks-tested-sha", merge_sha,
            "--road-status", "success",
            "--changed-paths", "packages/spine/walk.py",
        )
        self.assertEqual(res2.returncode, 0, res2.stderr)
        self.assertIn("VERIFIED", res2.stdout)

    def test_refuses_stale_parent1_non_merge_swapped_stale_parent2_and_evil_merge(self):
        repo, _base, old_main_sha, pr_head, merge_sha = self._build_pr_merge_repo()
        put(repo, "docs/newer.md", "main moved again\n")
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "main moved again")
        new_main_sha = git(repo, "rev-parse", "HEAD")
        self.assertNotEqual(old_main_sha, new_main_sha)

        with self.assertRaises(vc.CheckoutVerificationError) as ctx:
            vc.verify_checkout(
                repo=repo,
                main_sha=new_main_sha,
                main_checks_conclusion="success",
                pr_merge_sha=merge_sha,
                checks_tested_sha=merge_sha,
                road_status="success",
                changed_paths=["packages/spine/walk.py"],
                pr_head=pr_head,
            )
        self.assertEqual(ctx.exception.code, "STALE_PARENT1")

        # 1-parent direct commit on top of main_sha must be refused
        put(repo, "packages/spine/walk.py", "direct commit\n")
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "direct")
        one_parent = git(repo, "rev-parse", "HEAD")
        with self.assertRaises(vc.CheckoutVerificationError) as ctx1p:
            vc.verify_checkout(
                repo=repo,
                main_sha=new_main_sha,
                main_checks_conclusion="success",
                pr_merge_sha=one_parent,
                checks_tested_sha=one_parent,
                road_status="success",
                changed_paths=["packages/spine/walk.py"],
                pr_head=pr_head,
            )
        self.assertEqual(ctx1p.exception.code, "STALE_PARENT2")

        # Swapped parent order (parent1 == feat, parent2 == main) must be refused
        repo_sw, _b, main_sw, feat_sw, _m = self._build_pr_merge_repo(repo_name="repo_swap")
        git(repo_sw, "checkout", "-q", "feature")
        git(repo_sw, "merge", "--no-ff", "--no-edit", "-q", main_sw)
        swapped = git(repo_sw, "rev-parse", "HEAD")
        with self.assertRaises(vc.CheckoutVerificationError) as ctx_sw:
            vc.verify_checkout(
                repo=repo_sw,
                main_sha=main_sw,
                main_checks_conclusion="success",
                pr_merge_sha=swapped,
                checks_tested_sha=swapped,
                road_status="success",
                changed_paths=["packages/spine/walk.py"],
                pr_head=feat_sw,
            )
        self.assertEqual(ctx_sw.exception.code, "STALE_PARENT1")

        # Stale parent2 (PR head advanced after merge commit was tested) must be refused
        git(repo_sw, "checkout", "-q", "feature")
        put(repo_sw, "packages/spine/appeal.py", "v2\n")
        git(repo_sw, "add", ".")
        git(repo_sw, "commit", "-qm", "v2")
        pr_v2 = git(repo_sw, "rev-parse", "HEAD")
        with self.assertRaises(vc.CheckoutVerificationError) as ctx_p2:
            vc.verify_checkout(
                repo=repo_sw,
                main_sha=main_sw,
                main_checks_conclusion="success",
                pr_merge_sha=_m,
                checks_tested_sha=_m,
                road_status="success",
                changed_paths=["packages/spine/walk.py"],
                pr_head=pr_v2,
            )
        self.assertEqual(ctx_p2.exception.code, "STALE_PARENT2")

        # Evil merge (parent1 == main, parent2 == pr_head, but tampered tree) must be refused
        repo_ev, _be, main_ev, feat_ev, _me = self._build_pr_merge_repo(repo_name="repo_evil")
        git(repo_ev, "checkout", "-q", "--detach", main_ev)
        git(repo_ev, "merge", "--no-ff", "--no-commit", "-q", feat_ev)
        put(repo_ev, "packages/spine/walk.py", "evil tampered bytes\n")
        git(repo_ev, "add", ".")
        git(repo_ev, "commit", "--no-edit", "-qm", "evil merge")
        evil_sha = git(repo_ev, "rev-parse", "HEAD")
        with self.assertRaises(vc.CheckoutVerificationError) as ctx_ev:
            vc.verify_checkout(
                repo=repo_ev,
                main_sha=main_ev,
                main_checks_conclusion="success",
                pr_merge_sha=evil_sha,
                checks_tested_sha=evil_sha,
                road_status="success",
                changed_paths=["packages/spine/walk.py"],
                pr_head=feat_ev,
            )
        self.assertEqual(ctx_ev.exception.code, "TREE_MISMATCH")

    def test_refuses_missing_or_non_commit_git_object(self):
        repo, _base, main_sha, pr_head, _merge_sha = self._build_pr_merge_repo()
        missing_sha = "e" * 40
        with self.assertRaises(vc.CheckoutVerificationError) as ctx:
            vc.verify_checkout(
                repo=repo,
                main_sha=main_sha,
                main_checks_conclusion="success",
                pr_merge_sha=missing_sha,
                checks_tested_sha=missing_sha,
                road_status="success",
                changed_paths=["packages/spine/walk.py"],
                pr_head=pr_head,
            )
        self.assertEqual(ctx.exception.code, "MISSING_OR_INVALID_COMMIT")

        blob_sha = git(repo, "rev-parse", f"{main_sha}:README.md")
        with self.assertRaises(vc.CheckoutVerificationError) as ctx2:
            vc.verify_checkout(
                repo=repo,
                main_sha=main_sha,
                main_checks_conclusion="success",
                pr_merge_sha=blob_sha,
                checks_tested_sha=blob_sha,
                road_status="success",
                changed_paths=["packages/spine/walk.py"],
                pr_head=pr_head,
            )
        self.assertEqual(ctx2.exception.code, "MISSING_OR_INVALID_COMMIT")

    def test_refuses_checks_tested_sha_mismatch(self):
        repo, _base, main_sha, pr_head, merge_sha = self._build_pr_merge_repo()
        with self.assertRaises(vc.CheckoutVerificationError) as ctx:
            vc.verify_checkout(
                repo=repo,
                main_sha=main_sha,
                main_checks_conclusion="success",
                pr_merge_sha=merge_sha,
                checks_tested_sha=pr_head,
                road_status="success",
                changed_paths=["packages/spine/walk.py"],
                pr_head=pr_head,
            )
        self.assertEqual(ctx.exception.code, "SHA_MISMATCH")

    def test_refuses_non_success_main_checks_or_road_status(self):
        repo, _base, main_sha, pr_head, merge_sha = self._build_pr_merge_repo()
        for conclusion in ("failure", "cancelled", "timed_out", "pending", "skipped", ""):
            with self.subTest(main_checks=conclusion):
                with self.assertRaises(vc.CheckoutVerificationError) as ctx:
                    vc.verify_checkout(
                        repo=repo,
                        main_sha=main_sha,
                        main_checks_conclusion=conclusion,
                        pr_merge_sha=merge_sha,
                        checks_tested_sha=merge_sha,
                        road_status="success",
                        changed_paths=["packages/spine/walk.py"],
                        pr_head=pr_head,
                    )
                self.assertEqual(ctx.exception.code, "MAIN_CHECKS_NOT_SUCCESS")

        for road in ("failure", "pending", "error", ""):
            with self.subTest(road_status=road):
                with self.assertRaises(vc.CheckoutVerificationError) as ctx:
                    vc.verify_checkout(
                        repo=repo,
                        main_sha=main_sha,
                        main_checks_conclusion="success",
                        pr_merge_sha=merge_sha,
                        checks_tested_sha=merge_sha,
                        road_status=road,
                        changed_paths=["packages/spine/walk.py"],
                        pr_head=pr_head,
                    )
                self.assertEqual(ctx.exception.code, "ROAD_NOT_SUCCESS")

    def test_refuses_wall_floor_migration_unknown_and_approval_paths(self):
        repo, _base, main_sha, pr_head, merge_sha = self._build_pr_merge_repo()
        forbidden_paths = (
            "road/tier.py",
            "road/check-fast",
            ".github/workflows/checks.yml",
            "evals/run_evals.py",
            "3_Engineering.md",
            "OPERATIONS.md",
            "PRODUCT_RULINGS.md",
            "sheets/private.md",
            "db/apply_harness.py",
            "Road/Tier.py",
            "packages/spine/tests/test_appeals.py",
            "web/src/ReportPage.test.tsx",
            "db/migrations/0155_test.sql",
            "DB/Migrations/0155_test.sql",
            "unmapped_root_file.py",
        )
        for wall in forbidden_paths:
            with self.subTest(wall=wall):
                with self.assertRaises(vc.CheckoutVerificationError) as ctx:
                    vc.verify_checkout(
                        repo=repo,
                        main_sha=main_sha,
                        main_checks_conclusion="success",
                        pr_merge_sha=merge_sha,
                        checks_tested_sha=merge_sha,
                        road_status="success",
                        changed_paths=["packages/spine/walk.py", wall],
                        pr_head=pr_head,
                    )
                self.assertEqual(ctx.exception.code, "WALL_PATH_FORBIDDEN")

        with self.assertRaises(vc.CheckoutVerificationError) as ctx_f:
            vc.verify_checkout(
                repo=repo,
                main_sha=main_sha,
                main_checks_conclusion="success",
                pr_merge_sha=merge_sha,
                checks_tested_sha=merge_sha,
                road_status="success",
                changed_paths=["sheets/secret_item.md"],
                pr_head=pr_head,
            )
        self.assertNotIn("secret_item", str(ctx_f.exception))

        # Git commit modifying a WALL-* path while changed_paths claims non-wall must also be refused
        repo2, _b2, main2, pr_head2, merge2 = self._build_pr_merge_repo(
            changed_rel="road/new_helper.py", repo_name="repo_smuggle",
        )
        with self.assertRaises(vc.CheckoutVerificationError) as ctx_smuggle:
            vc.verify_checkout(
                repo=repo2,
                main_sha=main2,
                main_checks_conclusion="success",
                pr_merge_sha=merge2,
                checks_tested_sha=merge2,
                road_status="success",
                changed_paths=["packages/spine/walk.py"],
                pr_head=pr_head2,
            )
        self.assertEqual(ctx_smuggle.exception.code, "WALL_PATH_FORBIDDEN")

    def test_refuses_merge_conflict_non_list_metadata_and_empty_diff(self):
        repo, _base, main_sha, pr_head, merge_sha = self._build_pr_merge_repo()
        with self.assertRaises(vc.CheckoutVerificationError) as ctx1:
            vc.verify_checkout(
                repo=repo,
                main_sha=main_sha,
                main_checks_conclusion="success",
                pr_merge_sha=merge_sha,
                checks_tested_sha=merge_sha,
                road_status="success",
                changed_paths=["UU packages/spine/walk.py"],
                pr_head=pr_head,
            )
        self.assertEqual(ctx1.exception.code, "MERGE_CONFLICT")

        res = self._run_cli(
            "--repo", repo,
            "--main-sha", main_sha,
            "--main-checks-conclusion", "success",
            "--pr-head", pr_head,
            "--pr-merge-sha", merge_sha,
            "--checks-tested-sha", merge_sha,
            "--road-status", "success",
            "--changed-paths", "packages/spine/walk.py",
            "--conflict-indicator",
        )
        self.assertNotEqual(res.returncode, 0)

        # String changed_paths in JSON metadata must be refused
        bad_meta = os.path.join(self.dir, "bad_meta.json")
        with open(bad_meta, "w", encoding="utf-8") as fh:
            json.dump({
                "main_sha": main_sha,
                "main_checks_conclusion": "success",
                "pr_head": pr_head,
                "pr_merge_sha": merge_sha,
                "checks_tested_sha": merge_sha,
                "road_status": "success",
                "changed_paths": "packages/spine/walk.py",
            }, fh)
        res_str = self._run_cli("--repo", repo, "--metadata", bad_meta, "--json")
        self.assertNotEqual(res_str.returncode, 0)
        self.assertEqual(json.loads(res_str.stdout)["reason_code"], "INVALID_METADATA")

        # Empty git diff between main_sha and checks_tested_sha must be refused even when changed_paths is non-empty
        repo_empty = os.path.join(self.dir, "repo_empty_diff")
        os.makedirs(repo_empty)
        git(repo_empty, "init", "-q", "-b", "main")
        put(repo_empty, "README.md", "base\n")
        git(repo_empty, "add", ".")
        git(repo_empty, "commit", "-qm", "base")
        git(repo_empty, "checkout", "-qb", "feat")
        git(repo_empty, "commit", "--allow-empty", "-qm", "empty feat")
        empty_head = git(repo_empty, "rev-parse", "HEAD")
        git(repo_empty, "checkout", "-q", "main")
        main_e = git(repo_empty, "rev-parse", "HEAD")
        git(repo_empty, "checkout", "-q", "--detach", main_e)
        git(repo_empty, "merge", "--no-ff", "--no-edit", "-q", empty_head)
        merge_e = git(repo_empty, "rev-parse", "HEAD")
        with self.assertRaises(vc.CheckoutVerificationError) as ctx_empty:
            vc.verify_checkout(
                repo=repo_empty,
                main_sha=main_e,
                main_checks_conclusion="success",
                pr_merge_sha=merge_e,
                checks_tested_sha=merge_e,
                road_status="success",
                changed_paths=["packages/spine/walk.py"],
                pr_head=empty_head,
            )
        self.assertEqual(ctx_empty.exception.code, "EMPTY_DIFF")


if __name__ == "__main__":
    unittest.main()
