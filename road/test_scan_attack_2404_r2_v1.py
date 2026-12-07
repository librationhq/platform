#!/usr/bin/env python3
"""road/test_scan_attack_2404_r2_v1.py: independent adversarial witness tests for PR #2404
(`road/scan.py` clean-slate O(N) home-path scanner, Founder Ruling E2, Round 2 V1).

Every test targets a concrete blocking defect inside E2's documented threat-model boundary and
`road/scan.py`'s own explicit guarantees:
  1. Pure O(N^2) CPU & O(N^2) RAM blowup in Stage 4 / Stage 5 (`_safe_match_end`,
     `_is_safe_exempt`, `_collect_raw_safe_tokens`, `_mask_ci_workspace`) on repeated exempt
     roots separated by `-`, `@`, or `_`.
  2. Stage 1 x Stage 2 multiplicative variant explosion burning multi-second CPU on a single
     8KB-16KB line.
  3. Stage 3 mixed-slash home-path bypasses across Windows/WSL2/Git-Bash/Cygwin/POSIX and
     PowerShell tilde paths (`has_home_path`, `scan_change`, `shown`, `decide.attack`).
  4. Stage 1 ANSI/control bypasses (`_ANSI_BOUNDARY` gaps for dot/drive-relative/GLOBALROOT/
     Git-Bash roots, `_ANSI_TOKEN_RE` decoy swallowing, asymmetric nested CSI peeling,
     unstripped C0 CR / C1 NEL, and 3-byte ISO-2022/2-byte ESC + bare ESC word splits).
  5. Stage 2 decoded-invisible-inside-encoding bypasses (`_check_stage2` never re-decodes after
     stripping decoded invisibles) and Stage 4 fail-closed gaps (`_CI_WORK_PREFIX` shadowing
     adjacent drive-relative paths, and `raw_safe_tokens` set-collision admitting obfuscated
     runner paths).

Fictional data only; standard library only; runs on Python 3.12+ and 3.14+."""
import os
import sys
import tempfile
import time
import tracemalloc
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import scan  # noqa: E402

ACCT = "fictional-delta-v1"
CAROL = "fictional-carol-v1"
U = "Us" + "ers"
H = "ho" + "me"
F = "fi" + "le:"
PCT = chr(37)
BS = chr(92)
TILDE = "~"
GHA_MAC = "/".join(("", "Users", "runner"))
LIB_MAC = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
SHA = "d" * 40


def _cpu_time_min(fn, arg, trials=2):
    best = float("inf")
    for _ in range(trials):
        t0 = time.process_time()
        fn(arg)
        dt = time.process_time() - t0
        if dt < best:
            best = dt
    return best


class ScanAttack2404R2V1(unittest.TestCase):
    def test_f1_stage4_stage5_quadratic_cpu_and_memory_blowup(self):
        """FINDING 1 (road/scan.py:153,344-345,354,368-370,383-403,472-490):
        `_SAFE_TAIL_RE` consumes `-`, `@`, and `_` (all valid `PATH_START` left boundaries), and
        neither `_has_home_path_raw`, `_collect_raw_safe_tokens`, nor `_mask_ci_workspace` advances
        past `_safe_match_end`, yielding pure O(N^2) CPU and O(N^2) memory (>100MB for 67KB)."""
        # Deterministic O(N^2) memory proof in _collect_raw_safe_tokens (immune to CPU speed).
        for name, unit, tail in (
            ("runner_dash_pct", f"{GHA_MAC}/-", f" {PCT}20"),
            ("ciwork_at_pct", f"{CI_WORK}@", f" {PCT}20"),
            ("libci_under_esc", f"{LIB_MAC}/_", f" {BS}n"),
        ):
            with self.subTest(mem_probe=name):
                s_small = (unit * 200) + tail
                s_large = (unit * 3200) + tail
                tracemalloc.start()
                scan.has_home_path(s_small)
                _c, peak_small = tracemalloc.get_traced_memory()
                tracemalloc.stop()

                tracemalloc.start()
                t0 = time.process_time()
                scan.has_home_path(s_large)
                dt_large = time.process_time() - t0
                _c, peak_large = tracemalloc.get_traced_memory()
                tracemalloc.stop()

                # O(N) should allocate O(len(s_large)) (< 8 MB), never ~73-103 MB (>1,000x input).
                self.assertLess(
                    peak_large, 8 * 1024 * 1024,
                    f"{name}: len={len(s_large)} allocated {peak_large / (1024 * 1024):.1f}MB "
                    f"(small={peak_small / (1024 * 1024):.2f}MB, cpu={dt_large:.3f}s; O(N^2) RAM blowup)",
                )

        # O(N^2) CPU proof on has_home_path() and shown() without percent/escape triggers.
        cpu_probes = (
            ("has_home_path_runner_dash", scan.has_home_path, lambda k: f"{GHA_MAC}/-" * k),
            ("has_home_path_ciwork_at", scan.has_home_path, lambda k: f"{CI_WORK}@" * k),
            ("shown_ciwork_at", lambda s: scan.shown(s, ""), lambda k: f"{CI_WORK}@" * k),
        )
        for name, fn, gen in cpu_probes:
            with self.subTest(cpu_probe=name):
                dt_small = _cpu_time_min(fn, gen(250))
                dt_large = _cpu_time_min(fn, gen(4000))  # 16x input
                self.assertLess(
                    dt_large, 0.35,
                    f"{name}: 16x input took {dt_large:.3f}s (1x={dt_small:.4f}s; expected O(N))",
                )
                if dt_large > 0.02:
                    self.assertLess(
                        dt_large / max(dt_small, 0.0005), 40.0,
                        f"{name} quadratic scaling: 1x={dt_small:.4f}s 16x={dt_large:.4f}s "
                        f"(ratio={dt_large / max(dt_small, 0.0005):.1f}x for 16x input)",
                    )

    def test_f2_stage1_stage2_multiplicative_variant_dos(self):
        """FINDING 2 (road/scan.py:230-289,406-459):
        `has_home_path` iterates `_check_stage2(v)` over all Stage 1 strip variants without
        deduplicating intermediate strings, and `_check_stage2` repeatedly re-invokes
        `_strip_variants`, causing ~300 strip passes and ~1,900 full-line scans (>3-5s on 8-16KB)."""
        probes = (
            ("s1_s2_8kb", f"\x85\x1b[3\x1b[3\x1b[31m1m1m\x00\x07\u200b{PCT}25255cu0025{BS}x25255c" + "a" * 8000 + H),
            ("s1_s2_16kb", f"\x85\x1b[3\x1b[3\x1b[31m1m1m\x00\x07\u200b{PCT}25255c{BS}u0025" + "a" * 16000 + H),
        )
        for name, sample in probes:
            with self.subTest(probe=name):
                dt = _cpu_time_min(scan.has_home_path, sample, trials=1)
                self.assertLess(
                    dt, 0.5,
                    f"{name} (len={len(sample)}) burned {dt:.3f}s CPU (multiplicative Stage 1x2 blowup)",
                )

    def test_f3_stage3_mixed_slash_and_powershell_tilde_bypasses(self):
        """FINDING 3 (road/scan.py:88,119-123,133-137):
        `PATH_START` restricts POSIX/WSL/Git-Bash/Cygwin roots and `_TILDE_HOME` to forward slashes
        only and fails on slash-backslash prefixes, allowing cross-platform mixed-slash and
        PowerShell tilde paths to bypass `has_home_path`, `scan_change`, `shown`, and `decide.attack`."""
        cases = (
            ("mixed_users_bs_carol", f"/{U}{BS}{CAROL}{BS}secret.txt"),
            ("mixed_users_bs_delta", f"/{U}{BS}{ACCT}{BS}secret.txt"),
            ("mixed_slash_bs_users_fwd", f"/{BS}{U}/{CAROL}/secret.txt"),
            ("mixed_slash_bs_users_bs", f"/{BS}{U}{BS}{CAROL}{BS}secret.txt"),
            ("mixed_wsl_bs", f"/mnt/c/{U}{BS}{CAROL}{BS}secret.txt"),
            ("mixed_gitbash_bs", f"/c/{U}{BS}{CAROL}{BS}secret.txt"),
            ("mixed_cygwin_bs", f"/cygdrive/c/{U}{BS}{CAROL}{BS}secret.txt"),
            ("mixed_home_bs", f"/{H}{BS}{CAROL}{BS}secret.txt"),
            ("mixed_dot_home_bs", f"/./{H}{BS}{CAROL}{BS}secret.txt"),
            ("powershell_tilde_bs_dotdot", f"{TILDE}{BS}..{BS}{CAROL}{BS}secret.txt"),
            ("powershell_tilde_fwd_dotdot_bs", f"{TILDE}/..{BS}{CAROL}/secret.txt"),
            ("powershell_tilde_user_bs", f"{TILDE}{CAROL}{BS}.ssh{BS}id_rsa"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Reach through scan_change() and decide.attack() (outside the guard).
        sample = f"/{U}{BS}{CAROL}{BS}secret.txt"
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "win.txt"), "w", encoding="utf-8") as fh:
                fh.write(f"path = {sample}\n")
            found = scan.scan_change(tmp, [("A", "win.txt")], [f"commit {sample}"])
            self.assertEqual(len(found), 2, found)
            self.assertNotIn(CAROL, "\n".join(found))

        st = [{
            "context": "attack",
            "state": "failure",
            "description": f"failed at {sample}",
            "creator": {"login": "reviewer-bot"},
            "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
        }]
        _ok, summary = decide.attack(True, False, st, ("", True), SHA, "maker")
        self.assertNotIn(CAROL, summary)
        self.assertIn("[redacted home-directory path]", summary)

    def test_f4_stage1_ansi_boundary_decoy_nested_csi_and_cr_nel_bypasses(self):
        """FINDING 4 (road/scan.py:42-45,50,61-72,212-227,234,245-289):
        `_ANSI_BOUNDARY` misses valid Stage 3 roots, `_ANSI_TOKEN_RE` lets earlier decoys swallow
        subsequent boundary spacing, `peel_ansi` fails on asymmetric nested CSI depths, C0 CR
        (`\\r`) and C1 NEL (`\\x85`) are not stripped inside words/ANSI, and 3-byte ISO-2022/2-byte
        ESC + bare ESC word splits bypass Stage 1."""
        cases = (
            # _ANSI_BOUNDARY gaps on dual-ANSI prefix + mid-word split
            ("dual_ansi_dot_users", f"foo\x1b[31m/./U\x1b[0msers/{ACCT}/secret"),
            ("dual_ansi_bs_dot_users", f"foo\x1b[31m{BS}.{BS}U\x1b[0msers{BS}{ACCT}{BS}secret"),
            ("dual_ansi_drive_rel", f"foo\x1b[31mC:U\x1b[0msers{BS}{ACCT}{BS}secret"),
            ("dual_ansi_drive_dot_rel", f"foo\x1b[31mC:.{BS}U\x1b[0msers{BS}{ACCT}{BS}secret"),
            ("dual_ansi_globalroot", f"foo\x1b[31m/GLOBALROOT/Device/HarddiskVolume3/U\x1b[0msers/{ACCT}/secret"),
            ("dual_ansi_gitbash_dot", f"foo\x1b[31m/c/./U\x1b[0msers/{ACCT}/secret"),
            # _ANSI_TOKEN_RE + skip_until decoy swallowing
            ("decoy_volumes", f"foo\x1b[31m/Volumes/a/b bar\x1b[0m/U\x1b[31msers/{ACCT}/secret"),
            ("decoy_unc_share", f"foo\x1b[31m//host/share/bar\x1b[0m/U\x1b[31msers/{ACCT}/secret"),
            ("decoy_home_colon", f"foo\x1b[31m/{H}:bar\x1b[0m/U\x1b[31msers/{ACCT}/secret"),
            # Asymmetric nested CSI depth
            ("asym_nested_csi", f"foo\x1b[31m/U\x1b[3\x1b[31m1msers/{ACCT}/secret"),
            # 3-byte ISO-2022 / 2-byte ESC + bare ESC word split
            ("iso2022_dollar_b_bare_esc", f"foo\x1b$B/U\x1bsers/{ACCT}/secret"),
            ("esc_hash_8_bare_esc", f"foo\x1b#8/U\x1bsers/{ACCT}/secret"),
            ("esc_2byte_7_bare_esc", f"foo\x1b7/U\x1bsers/{ACCT}/secret"),
            # C0 CR (\r) and C1 NEL (\x85)
            ("c0_cr_mid_word", f"/U\rsers/{ACCT}/secret"),
            ("c0_cr_pct", f"/U{PCT}0dsers/{ACCT}/secret"),
            ("c0_cr_esc", f"/U{BS}rsers/{ACCT}/secret"),
            ("c0_cr_inside_csi", f"foo\x1b[31\rm/{U}/{ACCT}/secret"),
            ("c0_cr_inside_osc", f"/U\x1b]0;a\rb\x07sers/{ACCT}/secret"),
            ("c1_nel_mid_word", f"/U\x85sers/{ACCT}/secret"),
            ("c1_nel_pct", f"/U{PCT}c2{PCT}85sers/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

    def test_f5_stage2_decoded_invisible_and_stage4_fail_closed_bypasses(self):
        """FINDING 5 (road/scan.py:131,149,355,383-403,412-455):
        - `_check_stage2` never re-decodes after stripping invisibles decoded in Stage 2.
        - `_CI_WORK_PREFIX` consumes the `/` before an adjacent drive-relative path, blinding
          `home_w` in `has_home_path()` and `scan_change()`.
        - `_collect_raw_safe_tokens` records string values instead of spans, letting a clean runner
          token on the same line exempt an obfuscated runner path in `has_home_path()` and `shown()`."""
        stage2_cases = (
            ("pct_zwsp_inside_pct2f", f"{PCT}2{PCT}E2{PCT}80{PCT}8Bf{U}{PCT}2f{ACCT}{PCT}2fsecret"),
            ("pct_nul_inside_pct2f", f"{PCT}2{PCT}00f{U}/{ACCT}/secret"),
            ("pct_csi_inside_pct2f", f"{PCT}2{PCT}1b{PCT}5b31mf{U}/{ACCT}/secret"),
            ("esc_zwsp_inside_pct2f", f"{PCT}2{BS}u200bf{U}/{ACCT}/secret"),
            ("esc_nul_inside_pct2f", f"{PCT}2{BS}x00f{U}/{ACCT}/secret"),
            ("double_pct_plus_pct_zwsp", f"{PCT}25{PCT}E2{PCT}80{PCT}8B2f{U}/{ACCT}/secret"),
            ("esc_bs_plus_esc_zwsp_u002f", f"{BS}x5c{BS}u200bu002f{U}/{ACCT}/secret"),
        )
        for label, sample in stage2_cases:
            with self.subTest(stage2=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # CI_WORK shadows adjacent Windows drive-relative home path in has_home_path / scan_change.
        for label, sample in (
            ("ci_work_plus_drive_rel", f"{CI_WORK}C:{U}/{CAROL}/secret"),
            ("ci_work_plus_drive_dot_rel", f"{CI_WORK}C:./{U}/{CAROL}/secret"),
        ):
            with self.subTest(ci_shadow=label):
                self.assertTrue(scan.has_home_path(sample), sample)

        # raw_safe_tokens set-collision admits obfuscated runner paths on same line.
        pct_users = f"{PCT}55sers"
        pct_home = f"{PCT}68ome"
        for label, sample in (
            ("raw_safe_plus_pct_runner", f"{GHA_MAC}/a /{pct_users}/runner/a"),
            ("raw_safe_plus_esc_runner", f"{GHA_MAC}/a {BS}u002f{U}{BS}u002frunner/a"),
            ("raw_safe_plus_pct_ci_work", f"{CI_WORK}a /{pct_home}/runner/work/a"),
        ):
            with self.subTest(safe_collision=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Negative controls: benign standalone runner + unrelated percent-encoding or JSON \n stay allowed.
        self.assertFalse(scan.has_home_path(f"See `{LIB_MAC}/a` and https://example.com/a{PCT}20b"))
        self.assertFalse(scan.has_home_path(f'{{"p": "{LIB_MAC}/stage-macos.sh{BS}n"}}'))


if __name__ == "__main__":
    unittest.main()
