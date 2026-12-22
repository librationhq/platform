"""Independent adversarial witness tests for PR #3803 (head c95a05c9).

Proves two blocking regressions on unmodified PR #3803 head c95a05c9:
1. Deleting `crucible/check_census.py` breaks the checked-in live-repo smoke test
   `packages/spine/tests/test_rule_expiry_docket.py:1874`
   (`TestCLISubprocessAndGitDates.test_live_smoke_run_against_real_repository`)
   whenever the repository is checked out as a full (non-shallow, non-partial) clone —
   the only clone mode supported by `tools/rule_expiry_docket.py` repo discovery.
   Hosted CI missed this failure because `checks.yml` checks out shallow clones
   (`fetch-depth: 1`), causing that test to return early before line 1868.
2. Editing `OPERATIONS.md` pushes the `WALL-LAW` file from 100 lines (on main) to
   102 lines, breaching its own line-3 binding cap (`100 lines at most.`).

Pure standard library; zero network; zero database; zero walled paths touched.
"""
from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


def _find_repo_root() -> Path:
    override = os.environ.get("PR3803_REPO_ROOT")
    if override:
        return Path(override).resolve()
    for parent in Path(__file__).resolve().parents:
        if (parent / "3_Engineering.md").is_file() and (parent / "OPERATIONS.md").is_file():
            return parent
    raise RuntimeError("Could not locate repository root")


REPO_ROOT = _find_repo_root()


def _load_tier_module(repo_root: Path):
    road_dir = str(repo_root / "road")
    if road_dir not in sys.path:
        sys.path.insert(0, road_dir)
    import tier  # type: ignore[import-not-found]

    return tier


class TestPR3803CrucibleRetirementWitness(unittest.TestCase):
    def test_full_clone_live_smoke_rule_expiry_docket_passes_on_pr_tree(self) -> None:
        """On a full non-shallow, non-partial clone of the PR tree,
        `test_rule_expiry_docket.test_live_smoke_run_against_real_repository` must pass."""
        tier = _load_tier_module(REPO_ROOT)
        path_map = tier.load_map(str(REPO_ROOT / "road" / "path_map.toml"))

        with tempfile.TemporaryDirectory() as tmp:
            full_repo = Path(tmp) / "full_clone"
            full_repo.mkdir(parents=True)

            required_files = (
                "3_Engineering.md",
                "REVIEW.md",
                "road/path_map.toml",
                "road/tier.py",
                "tools/rule_expiry_docket.py",
                "packages/spine/tests/test_rule_expiry_docket.py",
            )
            for rel in required_files:
                src = REPO_ROOT / rel
                dst = full_repo / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)

            for base in ("tools", "scripts"):
                base_dir = REPO_ROOT / base
                if not base_dir.is_dir():
                    continue
                for src in sorted(base_dir.rglob("check_*.py")):
                    if not src.is_file() or src.is_symlink():
                        continue
                    rel = src.relative_to(REPO_ROOT).as_posix()
                    if tier.classify(rel, path_map)[0] == "WALL-FOUNDER":
                        continue
                    dst = full_repo / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)

            crucible_dir = REPO_ROOT / "crucible"
            if crucible_dir.is_dir():
                (full_repo / "crucible").mkdir(parents=True, exist_ok=True)
                for src in sorted(crucible_dir.iterdir()):
                    if not src.is_file() or src.is_symlink():
                        continue
                    rel = src.relative_to(REPO_ROOT).as_posix()
                    if tier.classify(rel, path_map)[0] == "WALL-FOUNDER":
                        continue
                    shutil.copy2(src, full_repo / rel)

            git_env = {
                **os.environ,
                "GIT_AUTHOR_NAME": "Fictional Reviewer",
                "GIT_AUTHOR_EMAIL": "reviewer@example.edu",
                "GIT_COMMITTER_NAME": "Fictional Reviewer",
                "GIT_COMMITTER_EMAIL": "reviewer@example.edu",
                "GIT_AUTHOR_DATE": "2026-10-01T12:00:00Z",
                "GIT_COMMITTER_DATE": "2026-10-01T12:00:00Z",
                "GIT_TERMINAL_PROMPT": "0",
            }
            for git_args in (
                ["git", "init", "-q"],
                ["git", "add", "."],
                ["git", "commit", "-q", "-m", "full clone snapshot"],
            ):
                subprocess.run(git_args, cwd=full_repo, env=git_env, check=True, capture_output=True)

            proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "unittest",
                    "packages.spine.tests.test_rule_expiry_docket."
                    "TestCLISubprocessAndGitDates.test_live_smoke_run_against_real_repository",
                ],
                cwd=full_repo,
                env={**os.environ, "PYTHONPATH": str(full_repo)},
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                proc.returncode,
                0,
                "packages/spine/tests/test_rule_expiry_docket.py failed on a full non-shallow, "
                "non-partial clone of this tree:\n" + proc.stdout + proc.stderr,
            )

    def test_operations_md_respects_its_own_100_line_cap(self) -> None:
        """OPERATIONS.md line 3 binds the file to `100 lines at most.`."""
        text = (REPO_ROOT / "OPERATIONS.md").read_text(encoding="utf-8")
        lines = text.splitlines()
        m = re.search(r"\b(\d+)\s+lines at most\.", lines[2] if len(lines) >= 3 else "")
        self.assertIsNotNone(m, "OPERATIONS.md line 3 no longer states its line cap")
        assert m is not None
        cap = int(m.group(1))
        self.assertLessEqual(
            len(lines),
            cap,
            f"OPERATIONS.md has {len(lines)} lines, exceeding its own line-3 cap of {cap} lines",
        )


if __name__ == "__main__":
    unittest.main()
