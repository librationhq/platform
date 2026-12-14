#!/usr/bin/env python3
"""road/test_scan_attack_2464_r1_v1.py: independent adversarial witness tests for PR #2464
(`road/scan.py` clean-slate O(N) home-directory path scanner v2, Founder Ruling E2, Ruling 9 V1).

Every test targets a concrete, deterministic BLOCKING defect strictly inside Founder Ruling E2's
documented threat-model boundary and `road/scan.py`'s explicit guarantees:
  1. Pure O(N^2) quadratic ReDoS in Stage 3 `_URL_BS_LA` (`PATH_START` lookbehind includes `.`
     while branches 2-4 repeat `/++(?:\\./++)*+`, and branch 4 matches `/?`/`/??` without
     requiring a trailing slash while its stop lookahead only stops at `/?/`/`/??/`) and in
     Stage 2 `_ESC_AFTER_ESC_TA` (scanning remaining `\\t`/`\\a` pairs from every `\\t\\\\t`
     or `\\x07\\\\a` site, requiring no `_RAW_HINT`).
  2. Stage 3 URL-embedded backslash & spaced-tilde home-path bypasses: `_URL_BS_LA` misses
     backslash paths after an account segment or subdirectory (both literal backslash and
     percent-encoded backslash), misses WSL/Cygwin/Git-Bash/APFS/Volumes prefixes, and
     `_NON_FILE_URL` + `_TILDE_USER_SPACED_BS` swallow spaced-tilde backslash paths with
     subdirectories.
  3. Stage 2 `file://` URI pre-unquote userinfo stripping bypasses (encoded `@` via percent
     or Unicode escape, percent-encoded scheme, named space escape in userinfo) and
     `_sub_root_safe` corruption of multi-segment/multi-level PowerShell tilde traversals
     and encoded OSC/DCS/ISO/caret/nested-CSI ANSI splits inside the home root.
  4. Stage 1 `_strip_vt500_abort` missing `struct` (ISO-2022 + bare ESC) and `c1_sgr`
     (parameterless `\\x9bm` + bare C1) modes, plus flat-state nested-CSI/ISO inner NEL (`\\x85`)
     abort corruption.
  5. Phase-2 secondary BFS budget starvation (`max_sec_ops = 34` exhausted by up to 18 depth-1
     secondary ops + 29 depth-2 continuations under a short benign multi-mode decoy prefix,
     flipping caught depth-2/3 payloads from `True` to `False`).

Fictional data only; standard library only; runs on Python 3.12+ and 3.14+."""
import os
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import scan  # noqa: E402

ACCT = "fictional-zeta-r1v1"
U = "Us" + "ers"
H = "ho" + "me"
F = "fi" + "le:"
BS = chr(92)
PCT = chr(37)
TILDE = "~"
AT = chr(64)
SHA = "a" * 40


def _cpu_time_min(fn, arg, trials=2):
    """Best-of-N process CPU time to measure algorithmic scaling cleanly."""
    best = float("inf")
    for _ in range(trials):
        t0 = time.process_time()
        fn(arg)
        dt = time.process_time() - t0
        if dt < best:
            best = dt
    return best


class ScanAttack2464R1V1(unittest.TestCase):
    def _assert_outside_guard_catches(self, payload, secret_token):
        """Drive the scanner from outside `has_home_path`: `scan_change` (file contents,
        symlink target, commit message) and `decide.attack` (status summary via `shown`)."""
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "sample.txt"), "w", encoding="utf-8") as fh:
                fh.write(payload + "\n")
            os.symlink(payload, os.path.join(tmp, "sample.link"))
            found = scan.scan_change(
                tmp,
                [("A", "sample.txt"), ("A", "sample.link")],
                [payload],
            )
            home_findings = [f for f in found if f.startswith("home-directory path at ")]
            self.assertTrue(
                any(f.startswith("home-directory path at sample.txt:") for f in home_findings),
                f"scan_change missed file contents for {payload!r}: {found}",
            )
            self.assertTrue(
                any(f.startswith("home-directory path at the link target of 'sample.link':") for f in home_findings),
                f"scan_change missed symlink target for {payload!r}: {found}",
            )
            self.assertTrue(
                any(f.startswith("home-directory path at commit message 1:") for f in home_findings),
                f"scan_change missed commit message for {payload!r}: {found}",
            )
            self.assertNotIn(secret_token, "\n".join(found))

        st = [{
            "context": "attack",
            "state": "failure",
            "description": payload,
            "creator": {"login": "reviewer-bot"},
            "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
        }]
        _ok, summary = decide.attack(True, False, st, ("", True), SHA, "maker")
        self.assertNotIn(secret_token, summary)
        self.assertIn("[redacted home-directory path]", summary)

    def test_finding1_quadratic_redos_in_stage3_url_bs_la_and_stage2_esc_ta(self):
        """FINDING 1 (road/scan.py:131-136, 162-174, 274-283): pure O(N^2) quadratic ReDoS in
        Stage 3 `_URL_BS_LA` (`/.`, `/?a`, `/??a` with `_RAW_HINT` present) and Stage 2
        `_ESC_AFTER_ESC_TA` (`\\t\\\\t`, `\\x07\\\\a`, requiring no `_RAW_HINT`)."""
        probes = (
            ("url_bs_la_slash_qqa", lambda n: "a" + "/??a" * n + f" {H}", 1000, 4000),
            ("url_bs_la_slash_qa", lambda n: "a" + "/?a" * n + f" {H}", 1000, 4000),
            ("url_bs_la_slash_dot", lambda n: "a" + "/." * n + f" {H}", 1500, 6000),
            ("url_bs_la_https_dot_bs", lambda n: "https://a.com" + "/." * n + f"{BS}x {H}", 1500, 6000),
            ("stage2_tab_esct_x", lambda n: f"\t{BS}t" * n + "x", 1500, 6000),
            ("stage2_bel_esca_x", lambda n: f"\x07{BS}a" * n + "x", 1500, 6000),
            ("stage2_tab_esct_lbrack", lambda n: f"\t{BS}t" * n + "[", 1500, 6000),
        )
        for name, gen, n_small, n_large in probes:
            with self.subTest(probe=name):
                s_small = gen(n_small)
                s_large = gen(n_large)  # 4x input size -> O(N) <= ~4x, O(N^2) ~16x
                dt_small = _cpu_time_min(scan.has_home_path, s_small)
                dt_large = _cpu_time_min(scan.has_home_path, s_large)
                self.assertLess(
                    dt_large,
                    0.25,
                    f"{name} (len={len(s_large)}) took {dt_large:.4f}s "
                    f"(small len={len(s_small)} took {dt_small:.4f}s; O(N^2) ReDoS)",
                )
                if dt_large > 0.02:
                    ratio = dt_large / max(dt_small, 0.0005)
                    self.assertLess(
                        ratio,
                        8.0,
                        f"{name} quadratic scaling on 4x input: "
                        f"small={dt_small:.4f}s large={dt_large:.4f}s (ratio={ratio:.1f}x)",
                    )

        # Also verify O(N) on `shown()` for the Stage 2 trigger (no `_RAW_HINT` needed).
        s_shown_small = f"\t{BS}t" * 1500 + "x"
        s_shown_large = f"\t{BS}t" * 6000 + "x"
        dt_sh_small = _cpu_time_min(lambda s: scan.shown(s, ""), s_shown_small)
        dt_sh_large = _cpu_time_min(lambda s: scan.shown(s, ""), s_shown_large)
        self.assertLess(
            dt_sh_large,
            0.25,
            f"shown(stage2_tab_esct_x) took {dt_sh_large:.4f}s (small={dt_sh_small:.4f}s)",
        )

    def test_finding2_stage3_url_embedded_backslash_and_spaced_tilde_bypasses(self):
        """FINDING 2 (road/scan.py:219-232, 274-283): `_URL_BS_LA` requires the backslash
        immediately after `Users`/`home` and omits WSL/Cygwin/Git-Bash/APFS/Volumes roots, while
        `_NON_FILE_URL` + `_TILDE_USER_SPACED_BS` swallow spaced-tilde backslash paths with
        subdirectories."""
        cases = (
            ("url_a_users_acct_bs", f"https://example.com/a/{U}/{ACCT}{BS}secret"),
            ("url_a_home_acct_bs", f"https://example.com/a/{H}/{ACCT}{BS}secret"),
            ("url_a_users_acct_pct5c", f"https://example.com/a/{U}/{ACCT}{PCT}5csecret"),
            ("url_a_users_sub_bs", f"https://example.com/a/{U}/{ACCT}/sub{BS}file"),
            ("url_a_home_sub_bs", f"https://example.com/a/{H}/{ACCT}/sub{BS}file"),
            ("url_a_mnt_c_users_bs", f"https://example.com/a/mnt/c/{U}/{ACCT}{BS}secret"),
            ("url_a_cygdrive_users_bs", f"https://example.com/a/cygdrive/c/{U}/{ACCT}{BS}secret"),
            ("url_a_gitbash_c_users_bs", f"https://example.com/a/c/{U}/{ACCT}{BS}secret"),
            ("url_a_apfs_users_bs", f"https://example.com/a/System/Volumes/Data/{U}/{ACCT}{BS}secret"),
            ("url_a_volumes_users_bs", f"https://example.com/a/Volumes/Macintosh HD/{U}/{ACCT}{BS}secret"),
            ("url_query_eq_users_bs", f"https://example.com/a?x=1/{U}/{ACCT}{BS}secret"),
            ("url_colon_seg_users_bs", f"https://example.com/a:b/{U}/{ACCT}{BS}secret"),
            ("url_tilde_sub_spaced_bs", f"https://example.com/{TILDE}{ACCT}/sub/Docs Dir{BS}secret"),
            ("url_tilde_spaced_sub_bs", f"https://example.com/{TILDE}{ACCT}/Docs Dir/sub{BS}secret"),
            ("url_tilde_dotdot_spaced_bs", f"https://example.com/{TILDE}/a/../{ACCT}/My Dir{BS}foo"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(
            f"https://example.com/a/{U}/{ACCT}{BS}secret", ACCT
        )

        # Negative controls: plain forward-slash web URLs remain allowed.
        for ok_sample in (
            f"https://example.com/a/{U.lower()}/{ACCT}/profile",
            f"https://example.com/a/{H}/{ACCT}/dashboard",
            f"https://example.com/{TILDE}{ACCT}/sub/Docs Dir",
            f"https://example.com/{TILDE}/a/../b",
        ):
            with self.subTest(allow=ok_sample):
                self.assertFalse(scan.has_home_path(ok_sample), ok_sample)

    def test_finding3_stage2_file_userinfo_and_root_safe_powershell_ansi_bypasses(self):
        """FINDING 3 (road/scan.py:144-146, 200-208, 1390-1439, 1516-1540): `_FILE_USERINFO_STRIP_RE`
        only runs pre-unquote when raw `@` and literal `file` appear (bypassed by `%40`, `\\u0040`,
        `f%69le://`, `\\N{SPACE}`); `_sub_root_safe` omits `\\` in `_ROOT_TAIL_RE` tilde traversals
        and omits encoded OSC/DCS/ISO/caret/nested-CSI splits."""
        cases = (
            # Stage 2 file:// userinfo stripping blind spots
            ("file_pct20_pct40_pct55", f"{F}//user{PCT}20name{PCT}40localhost/{PCT}55sers/{ACCT}"),
            ("file_pct20_pct40_pct68", f"{F}//user{PCT}20name{PCT}40localhost/{PCT}68ome/{ACCT}"),
            ("file_pct20_u0040_pct55", f"{F}//user{PCT}20name{BS}u0040localhost/{PCT}55sers/{ACCT}"),
            ("file_x20_pct40_users", f"{F}//user{BS}x20name{PCT}40localhost/{U}/{ACCT}"),
            ("file_u0020_u0040_users", f"{F}//user{BS}u0020name{BS}u0040localhost/{U}/{ACCT}"),
            ("file_pct69_scheme_pct20", f"f{PCT}69le://user{PCT}20name{AT}localhost/{PCT}55sers/{ACCT}"),
            ("file_named_space_userinfo", f"{F}//user{BS}N{{SPACE}}name{AT}localhost/{U}/{ACCT}"),
            ("file_pct2f2f_pct20_pct40", f"{F}{PCT}2f{PCT}2fuser{PCT}20name{PCT}40localhost/{PCT}55sers/{ACCT}"),
            ("file_pct3a_pct20_pct40", f"fi" f"le{PCT}3a//user{PCT}20name{PCT}40localhost/{PCT}55sers/{ACCT}"),
            ("file_dbl_pct_userinfo", f"{F}//user{PCT}2520name{PCT}2540localhost/{PCT}2555sers/{ACCT}"),
            # Stage 2 _sub_root_safe PowerShell tilde multi-segment/multi-level traversals
            ("rs_tilde_sub_dotdot_x41", f"{BS}u007e{BS}sub{BS}..{BS}x41lice"),
            ("rs_tilde_sub_dotdot_u0061", f"{BS}u007e{BS}sub{BS}..{BS}u0061lice"),
            ("rs_tilde_oct_sub_dotdot_061", f"{BS}176{BS}sub{BS}..{BS}061lice"),
            ("rs_tilde_dbl_dotdot_x41", f"{BS}u007e{BS}..{BS}..{BS}x41lice"),
            ("rs_tilde_mixed_dotdot_x41", f"{BS}u007e/a{BS}b{BS}..{BS}x41lice"),
            # Stage 2 _sub_root_safe encoded OSC/DCS/ISO/caret/nested-CSI splits
            ("rs_osc_enc_rbrack_x41", f"C:{BS}Us{BS}x1b{BS}x5d0;title{BS}x07ers{BS}x41lice"),
            ("rs_osc_u005d_x41", f"C:{BS}Us{BS}u001b{BS}u005d0;t{BS}u0007ers{BS}x41lice"),
            ("rs_dcs_enc_P_x41", f"C:{BS}Us{BS}x1b{BS}x50foo{BS}x1b{BS}x5cers{BS}x41lice"),
            ("rs_iso_enc_lparen_x41", f"C:{BS}Us{BS}x1b{BS}x28Bers{BS}x41lice"),
            ("rs_caret_enc_5e_x41", f"C:{BS}Us{BS}x5e[[31mers{BS}x41lice"),
            ("rs_nested_csi_enc_x41", f"C:{BS}Us{BS}x1b[3{BS}x1b[31m1mers{BS}x41lice"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(
            f"{F}//user{PCT}20name{PCT}40localhost/{PCT}55sers/{ACCT}", ACCT
        )
        self._assert_outside_guard_catches(
            f"{BS}u007e{BS}sub{BS}..{BS}x41lice", "lice"
        )

        # Negative controls: benign prose combining file:// relative path + https:// userinfo stays allowed.
        self.assertFalse(
            scan.has_home_path(
                f"{F}//./relative.txt https://{ACCT}{AT}github.com/{U.lower()}/{ACCT}"
            )
        )

    def test_finding4_stage1_vt500_missing_struct_c1sgr_and_nested_nel_bypasses(self):
        """FINDING 4 (road/scan.py:852-1149, 1254-1277): `_strip_vt500_abort` only runs in
        `bare=False` and `bare=True` (omitting `struct` and `c1_sgr` modes), and nested CSI/ISO
        sequences with an inner NEL (`\\x85`) abort corrupt the home root across every mode."""
        cases = (
            ("vt500_bare_esc_iso_restart", f"/\x1b{U[0]}\x1b(B{U[1]}\x1b[31\x1b[0m{U[2:]}/{ACCT}/secret"),
            ("vt500_bare_esc_iso_nel", f"/\x1b{U[0]}\x1b(B{U[1]}\x1b[31\x85{U[2:]}/{ACCT}/secret"),
            ("vt500_bare_colon_iso_nel", f"C\x1b:{U[0]}\x1b(B{U[1]}\x1b[31\x85{U[2:]}/{ACCT}/secret"),
            ("vt500_bare_colon_iso_restart", f"C\x1b:{U[0]}\x1b(B{U[1]}\x1b[31\x1b[0m{U[2:]}/{ACCT}/secret"),
            ("vt500_c1_bare_c1m_restart", f"/\x9b{U[0]}\x9bm{U[1]}\x1b[31\x1b[0m{U[2:]}/{ACCT}/secret"),
            ("vt500_c1_bare_c1m_nel", f"/\x9b{U[0]}\x9bm{U[1]}\x1b[31\x85{U[2:]}/{ACCT}/secret"),
            ("vt500_nested_csi_inner_nel", f"/{U[0]}\x1b[3\x1b[31\x851m{U[1:]}/{ACCT}/secret"),
            ("vt500_iso_split_csi_nel", f"/{U[0]}\x1b(\x1b[31\x85B{U[1:]}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(
            f"/\x1b{U[0]}\x1b(B{U[1]}\x1b[31\x1b[0m{U[2:]}/{ACCT}/secret", ACCT
        )

    def test_finding5_phase2_secondary_bfs_budget_starvation(self):
        """FINDING 5 (road/scan.py:1864-1915): Phase-1 depth-0 can emit up to 11 Stage-1
        secondary variants (`p_sec_d[1]`) and 7 Stage-2 secondary variants (`p_sec_s[1]`),
        generating up to 29 depth-2 continuations (47 ops > `max_sec_ops = 34`), starving valid
        multi-layer payloads behind a short benign decoy prefix."""
        decoy = (
            f"foo\x1b[0m//bar a\x1b(B b\x1b: c\x9b/ d\x9bm e\x9bU f\x1b[31\x18 g^[[31\x18 "
            f"{F}//u{PCT}20v{AT}host/x{BS}033[0m "
            f"p{BS}n/q{BS}033[1m "
            f"{BS * 4}x1b[31m{BS * 4}u200b "
            f"r{BS}u0020{BS}040{PCT}2520\u200b"
        )
        # Control: decoy alone is benign.
        self.assertFalse(scan.has_home_path(decoy))

        payloads = (
            (
                "vt500_bare_btext_4step",
                f"foo\x1b[31\x18/\x1b{U[:2]}\x1b[31\x18{PCT}65rs{PCT}2{PCT}e2{PCT}80{PCT}8bf{ACCT}",
            ),
            (
                "vt500_bare_btext_D1_S2_D3",
                f"foo\x1b[31\x18/\x1b{U[:2]}\x1b[31\x18{PCT}65{PCT}e2{PCT}80{PCT}8b{PCT}72s{PCT}\x1b[31\x182f{ACCT}",
            ),
            (
                "c1sgr_btext_4step",
                f"foo\x9bm/\x9b{U[:2]}\x9bm{PCT}65rs{PCT}2{PCT}e2{PCT}80{PCT}8bf{ACCT}",
            ),
        )
        for label, payload in payloads:
            with self.subTest(case=label):
                # Baseline control: scanner catches each payload on its own.
                self.assertTrue(scan.has_home_path(payload), f"baseline failed for {label}")
                combined = decoy + " " + payload
                self.assertTrue(
                    scan.has_home_path(combined),
                    f"Phase-2 BFS starved {label} behind benign decoy prefix",
                )
                self.assertEqual(scan.shown(combined, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(decoy + " " + payloads[0][1], ACCT)


if __name__ == "__main__":
    unittest.main()
