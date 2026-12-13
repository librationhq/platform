#!/usr/bin/env python3
"""road/test_scan_attack_2404_r3_v2.py: independent adversarial witness tests for PR #2404 Round 3
(`road/scan.py` clean-slate O(N) home-path scanner, Founder Ruling E2, Ruling 9 V2).

Covers 5 blocking defects strictly inside Founder Ruling E2's documented threat-model boundary:
  1. Stage 2 `_ESC_RE` destroys Windows backslash path separators before common username initial
     letters (`a/b/e/E/f/n/r/t/v`) whenever any JSON/JS/Python string escape triggers decoding.
  2. Stage 4 `_check_safe_exempt` + `_mask_spans` safe-span masking poisoning erases trailing
     URI-scheme or drive-letter prefixes before `:` on adjacent encoded URI and drive-relative
     paths, turning encoded file-URI schemes into `/ci-safe://...` (whitelisted by `_NON_FILE_URL`)
     and stripping the drive letter before encoded segments.
  3. Stage 1 `_strip_compact` `bel_clean` globally deletes OSC/DCS terminators (`\\x07`/`\\x9c`)
     and suppresses `record_canon` on Pass 1 and Pass 2 whenever any OSC and CSI co-occur on a
     line (blinding Stage 2 even on standard OSC title + SGR reset lines, and breaking OSC +
     CSI-BEL/ST lines), while `_CSI_TAB_RE` misses BEL+TAB, nested-CSI+TAB, and ESC+BEL/TAB+`[`.
  4. Stage 1 `_ANSI_STRUCT_PAT`/`_BARE_ESC_RE` still consume the leading ASCII letter after bare
     `ESC` + delimiter (` `, `(`, `"`, `-`) on file-URI and drive-relative roots, and
     `_ANSI_BOUNDARY` omits encoded roots after `/` or `../`, single-`?` NT UNC prefixes, and
     double-slash Git Bash drive roots.
  5. Stage 3 `_NON_FILE_URL` -> `PATH_START` handoff drops URL-embedded single-backslash Windows/
     NT roots, non-UNC double-backslash NT device roots, dot-preceded drive-relative roots, and
     single-slash custom file-URI tilde roots; Stage 3 also misses NT `GLOBALROOT` + `??` + `UNC`
     paths and localhost `Device` file URIs.

Fictional data only; standard library only; runs on Python 3.12+ and 3.14+."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import scan  # noqa: E402

ACCT = "fictional-r3v2-acct"
U = "Us" + "ers"
H = "ho" + "me"
F = "fi" + "le:"
BS = chr(92)
PCT = chr(37)
TILDE = "~"
GHA_MAC = "/".join(("", "Users", "runner"))
LIB_MAC = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
SHA = "e" * 40


class ScanAttack2404R3V2(unittest.TestCase):
    def _assert_outside_guard_catches(self, payload, secret_token, *, check_decide=True):
        """Reach the scanner from outside `has_home_path`: `scan_change` (file + commit msg)
        and `decide.attack` (status summary via `shown`)."""
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "sample.txt"), "w", encoding="utf-8") as fh:
                fh.write(payload + "\n")
            found = scan.scan_change(tmp, [("A", "sample.txt")], [payload])
            self.assertEqual(len(found), 2, f"scan_change missed {payload!r}: {found}")
            self.assertNotIn(secret_token, "\n".join(found))
        if check_decide:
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

    def test_finding1_stage2_esc_re_destroys_windows_backslash_usernames(self):
        """FINDING 1 (road/scan.py:86-94, 380-401, 423-440): `_ESC_RE` unconditionally decodes
        single-letter C escapes (`a/b/e/E/f/n/r/t/v`) in the same pass as `u/x/U/N`/octal escapes,
        erasing the backslash separator before Windows usernames starting with those letters."""
        cases = (
            ("win_u0055_alice", f"C:{BS}u0055sers{BS}alice{BS}secret"),
            ("win_u0055_bob", f"C:{BS}u0055sers{BS}bob{BS}secret"),
            ("win_u0055_eve", f"C:{BS}u0055sers{BS}eve{BS}secret"),
            ("win_u0055_Eva", f"C:{BS}u0055sers{BS}Eva{BS}secret"),
            ("win_u0055_frank", f"C:{BS}u0055sers{BS}frank{BS}secret"),
            ("win_u0055_nick", f"C:{BS}u0055sers{BS}nick{BS}secret"),
            ("win_u0055_rob", f"C:{BS}u0055sers{BS}rob{BS}secret"),
            ("win_u0055_tom", f"C:{BS}u0055sers{BS}tom{BS}secret"),
            ("win_u0055_victor", f"C:{BS}u0055sers{BS}victor{BS}secret"),
            ("win_x55_alice", f"C:{BS}x55sers{BS}alice{BS}secret"),
            ("win_U00000055_alice", f"C:{BS}U00000055sers{BS}alice{BS}secret"),
            ("win_es6_u55_alice", f"C:{BS}u{{55}}sers{BS}alice{BS}secret"),
            ("win_named_U_alice", f"C:{BS}N{{LATIN CAPITAL LETTER U}}sers{BS}alice{BS}secret"),
            ("win_x5c_alice", f"C:{BS}x5c{U}{BS}alice{BS}secret"),
            ("win_pct5c_u0055_alice", f"C:{PCT}5c{BS}u0055sers{BS}alice{BS}secret"),
            ("esc_u002f_win_alice", f"{BS}u002f{U}{BS}alice{BS}secret"),
            ("esc_x5c_win_bob", f"{BS}x5c{U}{BS}bob{BS}secret"),
            ("esc_oct057_win_alice", f"{BS}057{U}{BS}alice{BS}secret"),
            ("esc_x5c_unc_alice", f"{BS}x5c{BS}x5cfileserver{BS}{U}{BS}alice{BS}secret"),
            ("esc_x5c_wsl_tom", f"{BS}x5c{BS}x5cwsl.localhost{BS}Ubuntu{BS}{H}{BS}tom{BS}secret"),
            ("esc_u002f_home_nick", f"{BS}u002f{H}{BS}nick{BS}secret"),
            ("esc_x20_drive_rel_alice", f"foo{BS}x20C:{U}{BS}alice{BS}secret"),
            ("esc_x0a_bs_root_nick", f"foo{BS}x0a{BS}{U}{BS}nick{BS}secret"),
            ("esc_u000a_unc_tom", f"foo{BS}u000a{BS * 2}server{BS}{U}{BS}tom{BS}secret"),
            ("dbl_esc_u0055_alice", f"C:{BS * 2}u0055sers{BS * 2}alice{BS * 2}secret"),
            ("runner_ws_esc_u0073_alice", f"{GHA_MAC}{BS}n/U{BS}u0073ers{BS}alice{BS}secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(f"C:{BS}u0055sers{BS}alice{BS}secret", "alice")

        # Negative controls: benign trailing escape after root or safe runner stays allowed.
        self.assertFalse(scan.has_home_path(f"/{H}{BS}n"))
        self.assertFalse(scan.has_home_path(f"/{H}{BS}t"))
        self.assertFalse(scan.has_home_path(f'{{"p": "{LIB_MAC}/stage-macos.sh{BS}n"}}'))

    def test_finding2_stage4_mask_spans_poisoning_on_adjacent_encoded_file_and_drive(self):
        """FINDING 2 (road/scan.py:176, 450-476, 527-537, 545-549): `_SAFE_TAIL_RE` consumes
        trailing URI-scheme and drive-letter tokens up to `:`, `_check_safe_exempt` only rejects
        raw unencoded forms, and `_mask_spans` replaces the span with `/ci-safe` — turning
        encoded file-URI schemes into `/ci-safe://...` (whitelisted by `_NON_FILE_URL`) and
        erasing the drive letter before encoded segments."""
        both_scan_and_shown = (
            ("gha_file_pct2f2f_localhost", f"{GHA_MAC}/file:{PCT}2f{PCT}2flocalhost/{U}/{ACCT}/secret"),
            ("gha_file_pct2f2f_homes", f"{GHA_MAC}/file:{PCT}2f{PCT}2ffileserver/{H}s/{ACCT}/secret"),
            ("gha_file_pct2f2f_tilde", f"{GHA_MAC}/file:{PCT}2f{PCT}2flocalhost/{TILDE}{ACCT}/secret.txt"),
            ("libci_file_pct2f2f_localhost", f"{LIB_MAC}/file:{PCT}2f{PCT}2flocalhost/{U}/{ACCT}/secret"),
            ("gha_drive_pct55", f"{GHA_MAC}/C:{PCT}55sers/{ACCT}/secret"),
            ("gha_drive_pct2e", f"{GHA_MAC}/C:{PCT}2e/{U}/{ACCT}/secret"),
            ("gha_drive_u0055", f"{GHA_MAC}/C:{BS}u0055sers/{ACCT}/secret"),
            ("gha_drive_u002e", f"{GHA_MAC}/C:{BS}u002e/{U}/{ACCT}/secret"),
            ("gha_drive_x55", f"{GHA_MAC}/C:{BS}x55sers/{ACCT}/secret"),
            ("libci_drive_pct55", f"{LIB_MAC}/C:{PCT}55sers/{ACCT}/secret"),
        )
        for label, sample in both_scan_and_shown:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        ciw_scan_only = (
            ("ciw_file_pct2f2f_localhost", f"{CI_WORK}repo/file:{PCT}2f{PCT}2flocalhost/{U}/{ACCT}/secret"),
            ("ciw_drive_pct55", f"{CI_WORK}repo/C:{PCT}55sers/{ACCT}/secret"),
            ("ciw_drive_pct2e", f"{CI_WORK}repo/C:{PCT}2e/{U}/{ACCT}/secret"),
            ("ciw_dot_drive_pct55", f"{CI_WORK}repo.C:{PCT}55sers/{ACCT}/secret"),
            ("ciw_dash_drive_pct55", f"{CI_WORK}repo-C:{PCT}55sers/{ACCT}/secret"),
            ("ciw_under_drive_pct55", f"{CI_WORK}repo_C:{PCT}55sers/{ACCT}/secret"),
            ("ciw_at_drive_pct55", f"{CI_WORK}repo@C:{PCT}55sers/{ACCT}/secret"),
        )
        for label, sample in ciw_scan_only:
            with self.subTest(ciw_case=label):
                self.assertTrue(scan.has_home_path(sample), sample)

        self._assert_outside_guard_catches(f"{GHA_MAC}/file:{PCT}2f{PCT}2flocalhost/{U}/{ACCT}/secret", ACCT)
        self._assert_outside_guard_catches(f"{CI_WORK}repo/C:{PCT}55sers/{ACCT}/secret", ACCT, check_decide=False)

        # Negative controls: benign compiler/diagnostic line numbers after colon stay allowed.
        self.assertFalse(scan.has_home_path(f"{GHA_MAC}/file:42: error"))
        self.assertFalse(scan.has_home_path(f"{CI_WORK}repo/file:42: error"))
        self.assertFalse(scan.has_home_path(f"{GHA_MAC}/C:42: ok"))

    def test_finding3_stage1_bel_clean_osc_destruction_suppressed_canon_and_csi_tab(self):
        """FINDING 3 (road/scan.py:68, 350-377): when OSC/DCS terminators (`0x07`/`0x9c`) and any
        CSI co-occur, `bel_clean` globally deletes `0x07`/`0x9c` and suppresses `record_canon` on
        Pass 1 and Pass 2 — blinding Stage 2 even on standard OSC + SGR lines and breaking OSC +
        CSI-BEL/ST lines — while `_CSI_TAB_RE` misses BEL+TAB, nested-CSI+TAB, and ESC+BEL/TAB+`[`."""
        cases = (
            ("osc_bel_sgr_canon_zwsp", f"foo\x1b]0;title\x07{PCT}2\u200bf{U}/{ACCT}/secret \x1b[0m"),
            ("osc_bel_sgr_canon_pctzwsp", f"foo\x1b]0;title\x07{PCT}2{PCT}E2{PCT}80{PCT}8Bf{U}/{ACCT}/secret \x1b[0m"),
            ("osc_bel_sgr_canon_esc", f"foo\x1b]0;title\x07{BS}u00\u200b2f{U}/{ACCT}/secret \x1b[0m"),
            ("osc_st_sgr_canon_zwsp", f"foo\x1b]0;title\x9c{PCT}2\u200bf{U}/{ACCT}/secret \x1b[0m"),
            ("osc_bel_plus_csi_bel", f"foo\x1b]0;title\x07/{U[0]}\x1b[31\x07m{U[1:]}/{ACCT}/secret"),
            ("osc_st_plus_csi_st", f"foo\x1b]0;title\x9c/{U[0]}\x1b[31\x9cm{U[1:]}/{ACCT}/secret"),
            ("c1_osc_plus_c1_csi_st", f"foo\x9d0;title\x9c/{U[0]}\x9b31\x9cm{U[1:]}/{ACCT}/secret"),
            ("dcs_st_plus_csi_st", f"foo\x1bPpayload\x9c/{U[0]}\x1b[31\x9cm{U[1:]}/{ACCT}/secret"),
            ("osc_bel_swallow_st_end", f"a\x1b]0;foo\x07/{U[0]}\x1b[31\x07m{U[1:]}/{ACCT}/secret\x1b{BS}"),
            ("csi_bel_and_tab", f"/{U[0]}\x1b[31\x07\tm{U[1:]}/{ACCT}/secret"),
            ("csi_nested_plus_tab", f"/{U[0]}\x1b[3\x1b[31m\tm{U[1:]}/{ACCT}/secret"),
            ("esc_bel_lbracket", f"/{U[0]}\x1b\x07[31m{U[1:]}/{ACCT}/secret"),
            ("esc_tab_lbracket", f"/{U[0]}\x1b\t[31m{U[1:]}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(
            f"foo\x1b]0;title\x07{PCT}2{PCT}E2{PCT}80{PCT}8Bf{U}/{ACCT}/secret \x1b[0m", ACCT
        )

    def test_finding4_stage1_bare_esc_root_eating_and_ansi_boundary_omissions(self):
        """FINDING 4 (road/scan.py:45-51, 69, 74-80): `_ANSI_STRUCT_PAT`/`_BARE_ESC_RE` still eat
        leading ASCII letters after bare ESC + delimiter on file-URI and drive-relative roots, and
        `_ANSI_BOUNDARY` omits encoded roots after `/` or `../`, single-`?` NT UNC prefixes, and
        double-slash Git Bash drive roots."""
        cases = (
            ("bare_esc_sp_file_localhost", f"\x1b {F}//localhost/{U[0]}\x1b[0m{U[1:]}/{ACCT}/secret"),
            ("bare_esc_sp_file_homes", f"\x1b {F}//fileserver/{H[0]}\x1b[0m{H[1:]}s/{ACCT}/secret"),
            ("bare_esc_paren_file_localhost", f"\x1b({F}//localhost/{U[0]}\x1b[0m{U[1:]}/{ACCT}/secret"),
            ("bare_esc_dquote_file_localhost", f'\x1b"{F}//localhost/{U[0]}\x1b[0m{U[1:]}/{ACCT}/secret"'),
            ("bare_esc_dash_file_localhost", f"\x1b-{F}//localhost/{U[0]}\x1b[0m{U[1:]}/{ACCT}/secret"),
            ("bare_esc_sp_drive_rel", f"\x1b C:{U[0]}\x1b[0m{U[1:]}/{ACCT}/secret"),
            ("bare_esc_paren_drive_rel", f"\x1b(C:{U[0]}\x1b[0m{U[1:]}{BS}{ACCT}{BS}secret)"),
            ("bare_esc_dquote_drive_rel", f'\x1b"C:{U[0]}\x1b[0m{U[1:]}/{ACCT}/secret"'),
            ("ansi_bnd_slash_pct55", f"foo\x1b[31m/{PCT}5\x1b[0m5sers/{ACCT}/secret"),
            ("ansi_bnd_slash_u_pct73", f"foo\x1b[31m/U{PCT}7\x1b[0m3ers/{ACCT}/secret"),
            ("ansi_bnd_slash_u_esc73", f"foo\x1b[31m/U{BS}u00\x1b[0m73ers/{ACCT}/secret"),
            ("ansi_bnd_slash_pct68", f"foo\x1b[31m/{PCT}6\x1b[0m8ome/{ACCT}/secret"),
            ("ansi_bnd_slash_h_esc6f", f"foo\x1b[31m/h{BS}x6\x1b[0mfme/{ACCT}/secret"),
            ("ansi_bnd_dotdot_pct55", f"foo\x1b[31m../{PCT}5\x1b[0m5sers/{ACCT}/secret"),
            ("ansi_bnd_dotdot_u_pct73", f"foo\x1b[31m../U{PCT}7\x1b[0m3ers/{ACCT}/secret"),
            ("ansi_bnd_slash_pct2e", f"foo\x1b[31m/{PCT}2\x1b[0me/{U}/{ACCT}/secret"),
            ("ansi_bnd_single_q_unc", f"foo\x1b[31m/?/UNC/host/{U[0]}\x1b[0m{U[1:]}/{ACCT}/secret"),
            ("ansi_bnd_single_q_bs_unc", f"foo\x1b[31m{BS}?{BS}UNC{BS}host{BS}{U[0]}\x1b[0m{U[1:]}{BS}{ACCT}"),
            ("ansi_bnd_gitbash_dblslash", f"foo\x1b[31m/c//{U[0]}\x1b[0m{U[1:]}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(f"\x1b {F}//localhost/{U[0]}\x1b[0m{U[1:]}/{ACCT}/secret", ACCT)

    def test_finding5_stage3_url_backslash_handoff_and_nt_globalroot_file_device_gaps(self):
        """FINDING 5 (road/scan.py:113-119, 126-138, 161-170): `_NON_FILE_URL` stops before
        slash-backslash, `_DRIVE_STOP`, and `_FILE_STOP`, but `PATH_START` only defines `home_u`
        for double-backslash UNC tails, dropping URL-embedded single-backslash Windows/NT roots,
        non-UNC double-backslash NT device paths, dot-preceded drive-relative paths, and custom
        single-slash file-URI tilde paths; Stage 3 also misses NT `GLOBALROOT` + `??` + `UNC`
        and localhost `Device` file URIs."""
        cases = (
            ("url_root_bs_users", f"https://example.com/{BS}{U}{BS}{ACCT}{BS}secret"),
            ("url_path_bs_users", f"https://example.com/a/{BS}{U}{BS}{ACCT}{BS}secret"),
            ("url_path_bs_users_fwd", f"https://example.com/a/{BS}{U}/{ACCT}/secret"),
            ("url_path_bs_home", f"https://example.com/a/{BS}{H}{BS}{ACCT}{BS}secret"),
            ("url_path_bs_dot_users", f"https://example.com/a/{BS}.{BS}{U}{BS}{ACCT}{BS}secret"),
            ("url_path_bs_fwd_users", f"https://example.com/a/{BS}/{U}/{ACCT}/secret"),
            ("url_path_pct5c_users", f"https://example.com/a/{PCT}5c{U}{PCT}5c{ACCT}"),
            ("url_path_bs_device", f"https://example.com/a/{BS}Device{BS}HarddiskVolume3{BS}{U}{BS}{ACCT}"),
            ("url_path_bs_qq_unc", f"https://example.com/a/{BS}??{BS}UNC{BS}server{BS}{U}{BS}{ACCT}"),
            ("url_path_nt_dot_device", f"https://example.com/a/{BS * 2}.{BS}Device{BS}HarddiskVolume3{BS}{U}{BS}{ACCT}"),
            ("url_dot_drive_rel", f"https://example.com/a/foo.C:{U}/{ACCT}/secret"),
            ("url_dot_drive_dot_rel", f"https://example.com/a/foo.C:./{U}/{ACCT}/secret"),
            ("url_foofile_tilde", f"https://example.com/foo{F}/{TILDE}{ACCT}/secret.txt"),
            ("nt_globalroot_qq_unc_ext", f"{BS * 2}?{BS}GLOBALROOT{BS}??{BS}UNC{BS}server{BS}{U}{BS}{ACCT}"),
            ("nt_globalroot_qq_unc", f"{BS}GLOBALROOT{BS}??{BS}UNC{BS}server{BS}{U}{BS}{ACCT}"),
            ("file_localhost_device", f"{F}//localhost/Device/HarddiskVolume3/{U}/{ACCT}"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(f"https://example.com/a/{BS}{U}{BS}{ACCT}{BS}secret", ACCT)

        # Negative controls: normal web URLs remain allowed.
        self.assertFalse(scan.has_home_path(f"https://example.com/{U.lower()}/{ACCT}/profile"))
        self.assertFalse(scan.has_home_path(f"https://example.com/{H}/{ACCT}/dashboard"))
        self.assertFalse(scan.has_home_path(f"https://example.edu/{TILDE}{ACCT}/notes.txt"))


if __name__ == "__main__":
    unittest.main()
