#!/usr/bin/env python3
"""Adversarial witness for PR #3859 Round 1 (head 39cc26baed91f934753875195d97ad2eaf0dc326).

Proves two blocking fail-open defects in road/decide.py's new --trust-at / speculative narrowing logic:
  1. Diverged or unrelated --trust-at (neither ancestor of --base nor descendant of --base) silently skips
     speculative defect narrowing and admits attack=False / attack_after_merge=True, even when --base itself
     carries a Revert or Defect-in: signal or is already narrowed to EVERY.
  2. Explicit empty --trust-at "" (CLI) and trust_at="" (API) fail open by falling back to --base, allowing
     an unmerged speculative predecessor commit on --base to widen PRODUCT trust from EVERY to AFTER.

Fictional data only (emails at example.edu); standard library only; no network, no wall clock.
    python3 -B -W error::DeprecationWarning -W error::ResourceWarning -m unittest road/test_attack_3859_r1_39cc26ba_v1.py
"""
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


GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_NO_LAZY_FETCH": "1"}


def _git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
        env={**os.environ, **GIT_ENV},
    ).stdout.strip()


def _commit(repo, files, message):
    for rel, content in files.items():
        path = Path(repo) / rel
        if content is None:
            if path.exists():
                path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(
        repo,
        "-c",
        "user.name=reviewer",
        "-c",
        "user.email=reviewer@example.edu",
        "commit",
        "-q",
        "--allow-empty",
        "-m",
        message,
    )
    return _git(repo, "rev-parse", "HEAD")


def _make_repo(tmp, widen_after=2, narrow_for=2):
    repo = Path(tmp) / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    shutil.copytree(HERE, repo / "road", ignore=shutil.ignore_patterns("__pycache__"))
    pm_path = repo / "road" / "path_map.toml"
    pm = pm_path.read_text(encoding="utf-8").replace("widening = false", "widening = true")
    pm_path.write_text(pm, encoding="utf-8")
    start = _commit(repo, {"packages/spine/a.py": "a = 1\n"}, "seed (#1)")
    lines = []
    for line in pm_path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("since = "):
            lines.append(f'since = "{start}"')
        elif line.strip().startswith("widen_after = "):
            lines.append(f"widen_after = {widen_after}")
        elif line.strip().startswith("narrow_for = "):
            lines.append(f"narrow_for = {narrow_for}")
        else:
            lines.append(line)
    pm_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    c1 = _commit(repo, {"packages/spine/p1.py": "x = 1\n"}, "clean landing 1 (#2)")
    c2 = _commit(repo, {"packages/spine/p2.py": "x = 2\n"}, "clean landing 2 (#3)")
    return repo, start, c1, c2


def _tier_flags(repo, base, head, trust_at=None):
    orig_here = decide.HERE
    orig_load = decide.tier.load_map
    try:
        decide.HERE = str(repo / "road")
        decide.tier.load_map = lambda path=None: orig_load(str(repo / "road" / "path_map.toml"))
        return decide.tier_flags(str(repo), base, head, trust_at=trust_at)
    finally:
        decide.HERE = orig_here
        decide.tier.load_map = orig_load


def _run_plan_cli(repo, out_file, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GITHUB_")}
    env.update(GIT_ENV)
    env["GITHUB_OUTPUT"] = str(out_file)
    cp = subprocess.run(
        [sys.executable, "-B", str(repo / "road" / "decide.py"), "plan", *args],
        cwd=str(repo),
        env=env,
        capture_output=True,
        text=True,
    )
    kv = {}
    if out_file.exists():
        kv = dict(line.split("=", 1) for line in out_file.read_text(encoding="utf-8").splitlines() if "=" in line)
    return cp, kv


class TrustAtFailClosedWitness(unittest.TestCase):
    def test_diverged_trust_at_cannot_skip_speculative_defect_narrowing(self):
        """Finding 1A: when main advances from M0 to M1 while speculative base S1 (built on M0) carries a
        Revert or Defect-in: signal, M1 and S1 have diverged (neither is an ancestor of the other).
        decide.py MUST NOT silently skip narrowing and admit attack=False / attack_after_merge=True."""
        with tempfile.TemporaryDirectory() as tmp:
            repo, _start, _c1, m0 = _make_repo(tmp, widen_after=2)

            _git(repo, "checkout", "-q", "-b", "spec-rev", m0)
            s_rev = _commit(repo, {"packages/spine/p2.py": None}, 'Revert "clean landing 2 (#3)" (#6)')
            cand_rev = _commit(repo, {"packages/spine/cand1.py": "c = 1\n"}, "cand behind revert (#7)")

            _git(repo, "checkout", "-q", "-b", "spec-def", m0)
            s_def = _commit(repo, {}, "fix defect (#8)\n\nDefect-in: #3")
            cand_def = _commit(repo, {"packages/spine/cand2.py": "c = 2\n"}, "cand behind defect (#9)")

            _git(repo, "checkout", "-q", "main")
            m1 = _commit(repo, {"packages/spine/m1.py": "m = 1\n"}, "clean landing 3 (#10)")

            # Control: when trust_at is M0 (ancestor of S1), speculative narrowing forces pre-merge attack.
            ctrl_rev, ans_ctrl = _tier_flags(repo, s_rev, cand_rev, trust_at=m0)
            self.assertTrue(ctrl_rev["attack"], ans_ctrl)
            self.assertFalse(ctrl_rev["attack_after_merge"], ans_ctrl)

            # Attack (API): diverged trust_at=M1 MUST still require pre-merge attack for Revert and Defect-in.
            div_rev, ans_rev = _tier_flags(repo, s_rev, cand_rev, trust_at=m1)
            self.assertTrue(div_rev["attack"], ans_rev)
            self.assertFalse(div_rev["attack_after_merge"], ans_rev)

            div_def, ans_def = _tier_flags(repo, s_def, cand_def, trust_at=m1)
            self.assertTrue(div_def["attack"], ans_def)
            self.assertFalse(div_def["attack_after_merge"], ans_def)

            # Attack (CLI): plan --trust-at M1 MUST NOT emit attack=false / attack_after_merge=true.
            cp, kv = _run_plan_cli(
                repo,
                Path(tmp) / "out_div.txt",
                "--event", "merge_group",
                "--for", "road",
                "--base", s_rev,
                "--head", cand_rev,
                "--bound-head", cand_rev,
                "--trust-at", m1,
                "--repo", str(repo),
            )
            self.assertEqual(cp.returncode, 0, cp.stdout + cp.stderr)
            self.assertEqual(kv["attack"], "true", cp.stdout)
            self.assertEqual(kv["attack_after_merge"], "false", cp.stdout)

    def test_unrelated_or_diverged_trust_at_cannot_weaken_narrowed_base(self):
        """Finding 1B: when base is already narrowed to EVERY by a Revert, a diverged or unrelated orphan
        --trust-at whose own line is AFTER MUST NOT weaken pre-merge attack to attack_after_merge=True,
        while a legitimate strict-descendant --trust-at (base < trust_at) continues to work."""
        with tempfile.TemporaryDirectory() as tmp:
            repo, _start, c1, m0 = _make_repo(tmp, widen_after=2)
            # Legitimate control: candidate cut from c1 (1 landing < 2), main legitimately widened at m0 (c1 < m0).
            _git(repo, "checkout", "-q", "-b", "from-c1", c1)
            cand_old = _commit(repo, {"packages/spine/old.py": "o = 1\n"}, "from c1 (#4)")

            # Main gets narrowed by a Revert at m_bad.
            _git(repo, "checkout", "-q", "main")
            m_bad = _commit(repo, {"packages/spine/p2.py": None}, 'Revert "clean landing 2 (#3)" (#5)')
            cand = _commit(repo, {"packages/spine/cand.py": "c = 1\n"}, "cand (#6)")

            # Diverged side branch off m0 stays widened (AFTER).
            _git(repo, "checkout", "-q", "-b", "side-widened", m0)
            side = _commit(repo, {"packages/spine/side.py": "s = 1\n"}, "side (#7)")

            # Completely unrelated orphan branch with 2 clean PRODUCT commits (AFTER, zero common ancestor).
            _git(repo, "checkout", "-q", "--orphan", "orphan-widened")
            _git(repo, "rm", "-rfq", ".")
            _commit(repo, {"packages/spine/o1.py": "1\n"}, "orphan 1 (#8)")
            orphan = _commit(repo, {"packages/spine/o2.py": "2\n"}, "orphan 2 (#9)")
            _git(repo, "checkout", "-q", "main")

            # Non-regression control: base (c1) is a strict ancestor of trust_at (m0) -> reads trust at m0.
            legit, ans_legit = _tier_flags(repo, c1, cand_old, trust_at=m0)
            self.assertFalse(legit["attack"], ans_legit)
            self.assertTrue(legit["attack_after_merge"], ans_legit)

            # Control: base m_bad alone requires pre-merge attack.
            base_only, ans_base = _tier_flags(repo, m_bad, cand, trust_at=None)
            self.assertTrue(base_only["attack"], ans_base)
            self.assertFalse(base_only["attack_after_merge"], ans_base)

            # Attack: neither diverged side nor unrelated orphan may weaken m_bad's pre-merge attack.
            for label, ref in (("diverged-side", side), ("unrelated-orphan", orphan)):
                with self.subTest(trust_at=label):
                    flags, ans = _tier_flags(repo, m_bad, cand, trust_at=ref)
                    self.assertTrue(flags["attack"], ans)
                    self.assertFalse(flags["attack_after_merge"], ans)

    def test_explicit_empty_trust_at_fails_closed_and_cannot_widen_from_speculative_base(self):
        """Finding 2: explicit empty --trust-at '' (CLI) and trust_at='' (API) MUST fail closed to FULL,
        never silently falling back to speculative --base and counting unmerged commits toward widening."""
        with tempfile.TemporaryDirectory() as tmp:
            # widen_after=3 while main has only 2 clean PRODUCT landings -> main is EVERY.
            repo, _start, _c1, m0 = _make_repo(tmp, widen_after=3)
            _git(repo, "checkout", "-q", "-b", "spec", m0)
            s1 = _commit(repo, {"packages/spine/s1.py": "s = 1\n"}, "unmerged spec 3 (#4)")
            cand = _commit(repo, {"packages/spine/cand.py": "c = 1\n"}, "cand (#5)")
            _git(repo, "checkout", "-q", "main")

            # Control: --trust-at HEAD (main) keeps PRODUCT at EVERY -> attack=true.
            cp_ok, kv_ok = _run_plan_cli(
                repo,
                Path(tmp) / "out_head.txt",
                "--event", "merge_group",
                "--for", "road",
                "--base", s1,
                "--head", cand,
                "--bound-head", cand,
                "--trust-at", "HEAD",
                "--repo", str(repo),
            )
            self.assertEqual(cp_ok.returncode, 0, cp_ok.stdout + cp_ok.stderr)
            self.assertEqual(kv_ok["attack"], "true", cp_ok.stdout)
            self.assertEqual(kv_ok["attack_after_merge"], "false", cp_ok.stdout)

            # Control: omitting --trust-at preserves legacy behavior (trust read at --base).
            cp_omit, kv_omit = _run_plan_cli(
                repo,
                Path(tmp) / "out_omit.txt",
                "--event", "merge_group",
                "--for", "road",
                "--base", s1,
                "--head", cand,
                "--bound-head", cand,
                "--repo", str(repo),
            )
            self.assertEqual(cp_omit.returncode, 0, cp_omit.stdout + cp_omit.stderr)
            self.assertEqual(kv_omit["attack"], "false", cp_omit.stdout)
            self.assertEqual(kv_omit["attack_after_merge"], "true", cp_omit.stdout)

            # Attack (CLI): explicit empty --trust-at "" MUST fail closed to FULL (never widen using s1).
            cp_empty, kv_empty = _run_plan_cli(
                repo,
                Path(tmp) / "out_empty.txt",
                "--event", "merge_group",
                "--for", "road",
                "--base", s1,
                "--head", cand,
                "--bound-head", cand,
                "--trust-at", "",
                "--repo", str(repo),
            )
            self.assertEqual(cp_empty.returncode, 0, cp_empty.stdout + cp_empty.stderr)
            self.assertEqual(kv_empty["attack"], "true", cp_empty.stdout)
            self.assertEqual(kv_empty["attack_after_merge"], "false", cp_empty.stdout)
            self.assertEqual(kv_empty["founder"], "true", cp_empty.stdout)
            self.assertEqual(kv_empty["approval"], "true", cp_empty.stdout)
            self.assertIn("the tier could not be computed", cp_empty.stdout)

            # Attack (API): explicit empty trust_at="" MUST fail closed to FULL (not silently fall back to base).
            flags_empty, ans_empty = _tier_flags(repo, s1, cand, trust_at="")
            self.assertEqual(flags_empty, decide.FULL, ans_empty)
            self.assertIn("the tier could not be computed", ans_empty["line"])


if __name__ == "__main__":
    unittest.main()
