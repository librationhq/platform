#!/usr/bin/env python3
"""Unit tests for road/decide.py --trust-at and speculative defect narrowing (PR-B stage 1)."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import decide  # noqa: E402


def _git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _commit(repo, files, message):
    for rel, content in files.items():
        path = Path(repo) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "-c", "user.name=test", "-c", "user.email=test@example.edu", "commit", "-q", "--allow-empty", "-m", message)
    return _git(repo, "rev-parse", "HEAD")


class DecideTrustAtStage1Tests(unittest.TestCase):
    def _make_repo(self, tmp, widen_after=2):
        repo = Path(tmp) / "repo"
        repo.mkdir()
        _git(repo, "init", "-q", "-b", "main")
        shutil.copytree(HERE, repo / "road", ignore=shutil.ignore_patterns("__pycache__"))
        # Enable widening after `widen_after` clean PRODUCT landings inside this isolated temp repo only.
        pm_path = repo / "road" / "path_map.toml"
        pm = pm_path.read_text(encoding="utf-8")
        pm = pm.replace("widening = false", "widening = true")
        pm_path.write_text(pm, encoding="utf-8")
        start = _commit(repo, {"packages/spine/a.py": "a = 1\n"}, "seed (#1)")
        # Rewrite trust.since to start so trust counts commits after seed.
        pm = pm_path.read_text(encoding="utf-8")
        lines = []
        for line in pm.splitlines():
            if line.strip().startswith("since = "):
                lines.append(f'since = "{start}"')
            elif line.strip().startswith("widen_after = "):
                lines.append(f"widen_after = {widen_after}")
            else:
                lines.append(line)
        pm_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        c1 = _commit(repo, {"packages/spine/p1.py": "x = 1\n"}, "clean landing 1 (#2)")
        c2 = _commit(repo, {"packages/spine/p2.py": "x = 2\n"}, "clean landing 2 (#3)")
        return repo, start, c1, c2

    def test_cli_accepts_trust_at_and_forwards_to_tier_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            # main has 2 clean PRODUCT landings (< widen_after=3 -> EVERY), while unmerged spec base s1 reaches 3 (AFTER).
            repo, _start, _c1, tip = self._make_repo(tmp, widen_after=3)
            _git(repo, "checkout", "-q", "-b", "cand", tip)
            s1 = _commit(repo, {"packages/spine/s1.py": "s = 1\n"}, "speculative 3 (#4)")
            cand = _commit(repo, {"packages/spine/c.py": "c = 1\n"}, "candidate (#5)")
            _git(repo, "checkout", "-q", "main")

            def _run(out_name, extra):
                out_file = Path(tmp) / out_name
                env = {k: v for k, v in os.environ.items() if not k.startswith("GITHUB_")}
                env["GITHUB_OUTPUT"] = str(out_file)
                cp = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(repo / "road" / "decide.py"),
                        "plan",
                        "--event",
                        "merge_group",
                        "--for",
                        "road",
                        "--base",
                        s1,
                        "--head",
                        cand,
                        "--bound-head",
                        cand,
                        *extra,
                        "--repo",
                        str(repo),
                    ],
                    cwd=str(repo),
                    env=env,
                    capture_output=True,
                    text=True,
                )
                kv = dict(line.split("=", 1) for line in out_file.read_text(encoding="utf-8").splitlines() if "=" in line)
                return cp, kv

            cp_head, kv_head = _run("gh_out_head.txt", ["--trust-at", "HEAD"])
            self.assertEqual(cp_head.returncode, 0, cp_head.stderr + cp_head.stdout)
            self.assertEqual(kv_head["suite"], "true")
            self.assertEqual(kv_head["attack"], "true", cp_head.stdout)
            self.assertEqual(kv_head["attack_after_merge"], "false", cp_head.stdout)
            self.assertNotIn("the tier could not be computed", cp_head.stdout)

            # Control: omitting --trust-at reads trust at speculative base s1 (3 clean landings -> AFTER).
            cp_omit, kv_omit = _run("gh_out_omit.txt", [])
            self.assertEqual(cp_omit.returncode, 0, cp_omit.stderr + cp_omit.stdout)
            self.assertEqual(kv_omit["attack"], "false", cp_omit.stdout)
            self.assertEqual(kv_omit["attack_after_merge"], "true", cp_omit.stdout)

    def test_speculative_defect_and_empty_revert_narrow_monotonically(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, _start, _c1, tip = self._make_repo(tmp)
            # Clean speculative predecessor does not narrow already-widened PRODUCT.
            _git(repo, "checkout", "-q", "-b", "spec-clean", tip)
            spec_clean = _commit(repo, {"packages/spine/s1.py": "s = 1\n"}, "clean spec (#4)")
            cand_clean = _commit(repo, {"packages/spine/c1.py": "c = 1\n"}, "cand behind clean (#5)")

            # Speculative predecessor with empty-diff Revert MUST force pre-merge attack.
            _git(repo, "checkout", "-q", "-b", "spec-revert", tip)
            spec_rev = _commit(repo, {}, 'Revert "clean landing 2 (#3)" (#6)')
            cand_rev = _commit(repo, {"packages/spine/c2.py": "c = 2\n"}, "cand behind revert (#7)")

            # Speculative predecessor with empty-diff Defect-in trailer MUST force pre-merge attack.
            _git(repo, "checkout", "-q", "-b", "spec-defect", tip)
            spec_def = _commit(repo, {}, "fix defect (#8)\n\nDefect-in: #3")
            cand_def = _commit(repo, {"packages/spine/c3.py": "c = 3\n"}, "cand behind defect (#9)")

            orig_here = decide.HERE
            orig_load = decide.tier.load_map
            try:
                decide.HERE = str(repo / "road")
                decide.tier.load_map = lambda path=None: orig_load(str(repo / "road" / "path_map.toml"))

                flags_clean, ans_clean = decide.tier_flags(str(repo), spec_clean, cand_clean, trust_at=tip)
                self.assertFalse(flags_clean["attack"], ans_clean)
                self.assertTrue(flags_clean["attack_after_merge"], ans_clean)

                flags_rev, ans_rev = decide.tier_flags(str(repo), spec_rev, cand_rev, trust_at=tip)
                self.assertTrue(flags_rev["attack"], ans_rev)
                self.assertFalse(flags_rev["attack_after_merge"], ans_rev)
                self.assertIn("narrowed by speculative defect signal", ans_rev["line"])

                flags_def, ans_def = decide.tier_flags(str(repo), spec_def, cand_def, trust_at=tip)
                self.assertTrue(flags_def["attack"], ans_def)
                self.assertFalse(flags_def["attack_after_merge"], ans_def)
                self.assertIn("narrowed by speculative defect signal", ans_def["line"])
            finally:
                decide.HERE = orig_here
                decide.tier.load_map = orig_load

    def test_invalid_trust_at_fails_closed_to_full_weight(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, _start, _c1, tip = self._make_repo(tmp)
            _git(repo, "checkout", "-q", "-b", "cand2", tip)
            cand = _commit(repo, {"docs/note.md": "hello\n"}, "docs (#10)")
            flags, ans = decide.tier_flags(str(repo), tip, cand, trust_at="not-a-valid-ref")
            self.assertEqual(flags, decide.FULL, ans)
            self.assertIn("the tier could not be computed", ans["line"])


if __name__ == "__main__":
    unittest.main()
