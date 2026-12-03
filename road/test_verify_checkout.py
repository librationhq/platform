#!/usr/bin/env python3
"""Tests of road/verify_checkout.py.

Covers deterministic non-wall single-PR checkout verification using real local git
repositories:
- valid merge commit matching pr_merge_sha with parent1 == main_sha, green main
  checks and road status, and non-wall changed paths
- stale parent1 (main moved), missing git object, SHA mismatch, non-success main
  checks or road status, merge conflict indicators, and any WALL-* path refusal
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

        # Feature branch modifies changed_rel
        git(repo, "checkout", "-qb", "feature")
        put(repo, changed_rel, "feature change\n")
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "feature change")
        pr_head = git(repo, "rev-parse", "HEAD")

        # Main advances cleanly on another file
        git(repo, "checkout", "-q", "main")
        put(repo, "docs/other.md", "main moved\n")
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "main advance")
        main_sha = git(repo, "rev-parse", "HEAD")

        # Create merge commit simulating refs/pull/N/merge (parent1=main_sha, parent2=pr_head)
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
        )
        self.assertEqual(receipt["verdict"], "VERIFIED")
        self.assertEqual(receipt["main_sha"], main_sha)
        self.assertEqual(receipt["checks_tested_sha"], merge_sha)
        self.assertEqual(receipt["parent1"], main_sha)

        # CLI with JSON metadata file
        meta_path = os.path.join(self.dir, "meta.json")
        with open(meta_path, "w", encoding="utf-8") as fh:
            json.dump({
                "main_sha": main_sha,
                "main_checks_conclusion": "success",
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

        # CLI with explicit flags
        res2 = self._run_cli(
            "--repo", repo,
            "--main-sha", main_sha,
            "--main-checks-conclusion", "success",
            "--pr-merge-sha", merge_sha,
            "--checks-tested-sha", merge_sha,
            "--road-status", "success",
            "--changed-paths", "packages/spine/walk.py",
        )
        self.assertEqual(res2.returncode, 0, res2.stderr)
        self.assertIn("VERIFIED", res2.stdout)

    def test_refuses_stale_parent1_when_main_advances(self):
        repo, _base, old_main_sha, _pr_head, merge_sha = self._build_pr_merge_repo()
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
            )
        self.assertEqual(ctx.exception.code, "STALE_PARENT1")

    def test_refuses_missing_or_non_commit_git_object(self):
        repo, _base, main_sha, _pr_head, _merge_sha = self._build_pr_merge_repo()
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
            )
        self.assertEqual(ctx.exception.code, "MISSING_OR_INVALID_COMMIT")

        # Blob object SHA instead of commit SHA must also be refused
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
            )
        self.assertEqual(ctx.exception.code, "SHA_MISMATCH")

    def test_refuses_non_success_main_checks_or_road_status(self):
        repo, _base, main_sha, _pr_head, merge_sha = self._build_pr_merge_repo()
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
                    )
                self.assertEqual(ctx.exception.code, "ROAD_NOT_SUCCESS")

    def test_refuses_any_wall_path_and_git_diff_wall_smuggling(self):
        repo, _base, main_sha, _pr_head, merge_sha = self._build_pr_merge_repo()
        wall_paths = (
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
        )
        for wall in wall_paths:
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
                    )
                self.assertEqual(ctx.exception.code, "WALL_PATH_FORBIDDEN")
        # Founder walled path name must not leak into error message
        with self.assertRaises(vc.CheckoutVerificationError) as ctx_f:
            vc.verify_checkout(
                repo=repo,
                main_sha=main_sha,
                main_checks_conclusion="success",
                pr_merge_sha=merge_sha,
                checks_tested_sha=merge_sha,
                road_status="success",
                changed_paths=["sheets/secret_item.md"],
            )
        self.assertNotIn("secret_item", str(ctx_f.exception))

        # Git commit itself modifying a WALL-* path while changed_paths claims non-wall must also be refused
        repo2, _b2, main2, _h2, merge2 = self._build_pr_merge_repo(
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
            )
        self.assertEqual(ctx_smuggle.exception.code, "WALL_PATH_FORBIDDEN")

    def test_refuses_merge_conflict_indicators_and_empty_paths(self):
        repo, _base, main_sha, _pr_head, merge_sha = self._build_pr_merge_repo()
        with self.assertRaises(vc.CheckoutVerificationError) as ctx1:
            vc.verify_checkout(
                repo=repo,
                main_sha=main_sha,
                main_checks_conclusion="success",
                pr_merge_sha=merge_sha,
                checks_tested_sha=merge_sha,
                road_status="success",
                changed_paths=["UU packages/spine/walk.py"],
            )
        self.assertEqual(ctx1.exception.code, "MERGE_CONFLICT")

        res = self._run_cli(
            "--repo", repo,
            "--main-sha", main_sha,
            "--main-checks-conclusion", "success",
            "--pr-merge-sha", merge_sha,
            "--checks-tested-sha", merge_sha,
            "--road-status", "success",
            "--changed-paths", "packages/spine/walk.py",
            "--conflict-indicator",
        )
        self.assertNotEqual(res.returncode, 0)

        with self.assertRaises(vc.CheckoutVerificationError):
            vc.verify_checkout(
                repo=repo,
                main_sha=main_sha,
                main_checks_conclusion="success",
                pr_merge_sha=merge_sha,
                checks_tested_sha=merge_sha,
                road_status="success",
                changed_paths=[],
            )


if __name__ == "__main__":
    unittest.main()
