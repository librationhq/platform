#!/usr/bin/env python3
"""road/test_scan_attack_2404_r3_v1.py: independent adversarial witness tests for PR #2404
(`road/scan.py` clean-slate O(N) home-path scanner, Founder Ruling E2, Round 3 V1).

Every test targets a concrete, deterministic BLOCKING bypass strictly inside Founder Ruling E2's
documented threat-model boundary and `road/scan.py`'s explicit guarantees:
  1. Stage 2 `_ESC_RE` single-pass decoding corrupts Windows backslash usernames starting with
     `a, b, e, E, f, n, r, t, v` or octal digits (`\\alice`, `\\bob`, `\\eve`, `\\frank`, `\\nick`,
     `\\rob`, `\\tom`, `\\victor`, `\\Eva`, `\\007`) whenever any JSON/JS/Python string escape
     is present, and `_WS_ESC_RE` discards `ws` before `_ESC_RE` runs.
  2. Stage 4 `_mask_spans()` destroys adjacent Windows drive (`C:`) and `file:` URI prefixes
     consumed by `_SAFE_TAIL_RE` when the suffix after `:` is percent- or escape-encoded,
     bypassing `has_home_path()`, `scan_change()`, `shown()`, and `decide.attack()`.
  3. Stage 1 <-> Stage 2 `_ANSI_BOUNDARY` blind spots let ANSI/C0/C1-prefixed encoded roots
     and dual-ANSI NT single-`?` UNC, Volume GUID, and double-slash Git-Bash roots bypass.
  4. Stage 1 global `.replace("\\x07", "").replace("\\x9c", "")` destroys valid OSC/DCS
     terminators so the next peel swallows the entire home path; `_CSI_TAB_RE` misses `\\t`
     inside nested CSI/C1-CSI/caret-CSI; and bare C1 CSI (`\\x9b`) or unpaired C1 bytes
     (`\\x90`/`\\x98`/`\\x9d`/`\\x9e`/`\\x9f`) inside CSI bypass Stage 1.
  5. Stage 3 omits colon-delimited single-slash NT-UNC and mixed-slash UNC, `file:` URI
     single-slash dot-UNC / WSL roots, and dot-preceded drive-relative paths (`foo.C:...`).

Fictional data only; standard library only; runs on Python 3.12+ and 3.14+."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import scan  # noqa: E402

ACCT = "fictional-zara-v1"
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


class ScanAttack2404R3V1(unittest.TestCase):
    def test_f1_stage2_esc_corrupts_windows_backslash_usernames(self):
        """FINDING 1 (road/scan.py:86-94, 423-440): `_ESC_RE` decodes character escapes and C/Python
        control escapes (`\\a\\b\\e\\E\\f\\n\\r\\t\\v`, octal) in the same destructive pass, mangling
        Windows `\\<user>` separators across over a third of common account initials, and `_WS_ESC_RE`
        discards `ws` without feeding `_ESC_RE`."""
        cases = (
            ("win_u0055_alice", f"C:{BS}u0055sers{BS}alice{BS}secret"),
            ("win_u0055_bob", f"C:{BS}u0055sers{BS}bob{BS}secret"),
            ("win_u0055_eve", f"C:{BS}u0055sers{BS}eve{BS}secret"),
            ("win_u0055_frank", f"C:{BS}u0055sers{BS}frank{BS}secret"),
            ("win_u0055_nick", f"C:{BS}u0055sers{BS}nick{BS}secret"),
            ("win_u0055_rob", f"C:{BS}u0055sers{BS}rob{BS}secret"),
            ("win_u0055_tom", f"C:{BS}u0055sers{BS}tom{BS}secret"),
            ("win_u0055_victor", f"C:{BS}u0055sers{BS}victor{BS}secret"),
            ("win_u0055_Eva", f"C:{BS}u0055sers{BS}Eva{BS}secret"),
            ("win_u0055_007", f"C:{BS}u0055sers{BS}007"),
            ("win_x5c_alice", f"C:{BS}x5c{U}{BS}alice{BS}secret"),
            ("win_x5c_nick", f"C:{BS}x5c{U}{BS}nick{BS}secret"),
            ("win_x5c_tom", f"C:{BS}x5c{U}{BS}tom{BS}secret"),
            ("win_u002f_alice", f"{BS}u002f{U}{BS}alice{BS}secret"),
            ("win_x5c_unc_alice", f"{BS * 2}server{BS}x5c{U}{BS}alice{BS}secret"),
            ("json_dbl_esc_u0055_nick", f'{{"p": "C:{BS * 2}u0055sers{BS * 2}nick{BS * 2}secret"}}'),
            ("json_dbl_esc_u0055_alice", f'{{"p": "C:{BS * 2}u0055sers{BS * 2}alice{BS * 2}secret"}}'),
            ("pct_plus_esc_nick", f"C:{BS}u0055sers{PCT}5cnick{PCT}5csecret"),
            ("ws_esc_n_u002f_nick", f"foo{BS}n{BS}u002f{U}{BS}nick{BS}secret"),
            ("ws_esc_n_file_pipe_nick", f"foo{BS}n{F}C|{U}{BS}nick{BS}secret"),
            ("gha_bs_n_u002f_nick", f"{GHA_MAC}/a{BS}n{BS}u002f{U}{BS}nick{BS}secret"),
            ("tilde_u007e_nick", f"{BS}u007ealice{BS}nick{BS}secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Reach outside the guard through scan_change() (file, symlink, commit msg) and decide.attack().
        payload = f"C:{BS}u0055sers{BS}alice{BS}secret"
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "win.json"), "w", encoding="utf-8") as fh:
                fh.write(f'{{"path": "{payload}"}}\n')
            os.symlink(payload, os.path.join(tmp, "win.link"))
            found = scan.scan_change(tmp, [("A", "win.json"), ("A", "win.link")], [f"fix {payload}"])
            self.assertEqual(len(found), 3, found)
            self.assertNotIn("alice", "\n".join(found))

        st = [{
            "context": "attack",
            "state": "failure",
            "description": f"failed at {payload}",
            "creator": {"login": "reviewer-bot"},
            "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
        }]
        _ok, summary = decide.attack(True, False, st, ("", True), SHA, "maker")
        self.assertNotIn("alice", summary)
        self.assertIn("[redacted home-directory path]", summary)

    def test_f2_stage4_mask_spans_corrupts_adjacent_encoded_drive_and_file_uri(self):
        """FINDING 2 (road/scan.py:176, 467-472, 527-537, 548, 618-621): `_SAFE_TAIL_RE` consumes
        adjacent `/C` or `/file` up to `:`, `_check_safe_exempt` only rejects unencoded drive/file
        continuations, and `_mask_spans()` overwrites the prefix with `/ci-safe`, blinding Stage 2."""
        both_cases = (
            ("gha_slash_C_pct55", f"{GHA_MAC}/a/C:{PCT}55sers/{ACCT}/secret"),
            ("gha_dot_C_pct55", f"{GHA_MAC}/a.C:{PCT}55sers/{ACCT}/secret"),
            ("gha_dash_C_pct55", f"{GHA_MAC}/a-C:{PCT}55sers/{ACCT}/secret"),
            ("gha_under_C_pct55", f"{GHA_MAC}/a_C:{PCT}55sers/{ACCT}/secret"),
            ("gha_at_C_pct55", f"{GHA_MAC}/a@C:{PCT}55sers/{ACCT}/secret"),
            ("lib_slash_C_u0055", f"{LIB_MAC}/a/C:{BS}u0055sers/{ACCT}/secret"),
            ("gha_slash_C_x2e", f"{GHA_MAC}/a/C:{BS}x2e/{U}/{ACCT}/secret"),
            ("gha_file_pct2f2f_localhost", f"{GHA_MAC}/a/{F}{PCT}2f{PCT}2flocalhost/{U}/{ACCT}/secret"),
            ("lib_file_pct2f2f_localhost", f"{LIB_MAC}/a/{F}{PCT}2f{PCT}2flocalhost/{U}/{ACCT}/secret"),
            ("gha_file_pct43_pipe_pct55", f"{GHA_MAC}/a/{F}{PCT}43|{PCT}55sers/{ACCT}/secret"),
            ("gha_file_pct2f_tilde", f"{GHA_MAC}/a/{F}{PCT}2f{PCT}2flocalhost/{TILDE}{ACCT}/secret.txt"),
            ("gha_foo_file_pct2f2f", f"{GHA_MAC}/a/foo-{F}{PCT}2f{PCT}2flocalhost/{U}/{ACCT}/secret"),
        )
        for label, sample in both_cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        ci_work_cases = (
            ("ciw_slash_C_pct2e", f"{CI_WORK}repo/C:{PCT}2e/{U}/{ACCT}/secret"),
            ("ciw_slash_C_u0055", f"{CI_WORK}repo/C:{BS}u0055sers/{ACCT}/secret"),
            ("ciw_file_pct2f2f_server", f"{CI_WORK}repo/{F}{PCT}2f{PCT}2fserver/{U}/{ACCT}/secret"),
            ("ciw_file_pct2f_home", f"{CI_WORK}repo/{F}{PCT}2f{PCT}2flocalhost/{H}/{ACCT}/secret"),
            ("ciw_file_pct43_pipe_pct55", f"{CI_WORK}repo/{F}{PCT}43|{PCT}55sers/{ACCT}/secret"),
        )
        for label, sample in ci_work_cases:
            with self.subTest(ciw_case=label):
                self.assertTrue(scan.has_home_path(sample), sample)

        # Reach outside the guard via scan_change() and decide.attack().
        payload = f"{GHA_MAC}/a/{F}{PCT}2f{PCT}2flocalhost/{U}/{ACCT}/secret"
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "ci.txt"), "w", encoding="utf-8") as fh:
                fh.write(payload + "\n")
            found = scan.scan_change(tmp, [("A", "ci.txt")], [payload])
            self.assertEqual(len(found), 2, found)
            self.assertNotIn(ACCT, "\n".join(found))

        st = [{
            "context": "attack",
            "state": "failure",
            "description": payload,
            "creator": {"login": "reviewer-bot"},
            "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
        }]
        _ok, summary = decide.attack(True, False, st, ("", True), SHA, "maker")
        self.assertNotIn(ACCT, summary)
        self.assertIn("[redacted home-directory path]", summary)

        # Negative controls: benign file:line diagnostics and unrelated URL %20 stay allowed.
        self.assertFalse(scan.has_home_path(f"{CI_WORK}repo/file:42: error"))
        self.assertFalse(scan.has_home_path(f"See `{LIB_MAC}/a` and https://example.com/a{PCT}20b"))

    def test_f3_stage1_stage2_ansi_boundary_blind_spots(self):
        """FINDING 3 (road/scan.py:74-80, 221-233): `_ANSI_BOUNDARY` omits encoded root forms
        (`/%XX`, `/h%XX`, `/U\\u`, `C:%XX`, `../%XX`), single-`?` NT-UNC (`/?/`, `\\?\\`),
        NT Volume GUID (`\\Volume{...}\\` where `{` follows `Volume`), and `/c//` Git-Bash."""
        cases = (
            ("ansi_pct5_ansi_5sers", f"foo\x1b[31m/{PCT}5\x1b[0m5sers/{ACCT}/secret"),
            ("nel_pct5_zwsp_5sers", f"foo\x85/{PCT}5\u200b5sers/{ACCT}/secret"),
            ("cr_pct5_zwsp_5sers", f"foo\r/{PCT}5\u200b5sers/{ACCT}/secret"),
            ("ansi_h_pct6f_ansi_me", f"foo\x1b[31m/h{PCT}6\x1b[0mfme/{ACCT}/secret"),
            ("ansi_U_u00_ansi_73ers", f"foo\x1b[31m/U{BS}u00\x1b[0m73ers/{ACCT}/secret"),
            ("ansi_C_pct5_ansi_5sers", f"foo\x1b[31mC:{PCT}5\x1b[0m5sers/{ACCT}/secret"),
            ("ansi_dotdot_pct5_ansi_5sers", f"foo\x1b[31m../{PCT}5\x1b[0m5sers/{ACCT}/secret"),
            ("ansi_nt_q_unc_bs", f"foo\x1b[31m{BS}?{BS}UNC{BS}server{BS}U\x1b[0msers{BS}{ACCT}{BS}secret"),
            ("ansi_nt_q_unc_fwd", f"foo\x1b[31m/?/UNC/server/U\x1b[0msers/{ACCT}/secret"),
            ("ansi_volume_guid_users_dollar", f"foo\x1b[31m{BS}Volume{{1234-abcd}}{BS}U\x1b[0msers${BS}{ACCT}"),
            ("ansi_volume_guid_homes", f"foo\x1b[31m{BS}Volume{{1234-abcd}}{BS}h\x1b[0momes{BS}{ACCT}"),
            ("ansi_gitbash_dblslash", f"foo\x1b[31m/c//U\x1b[0msers/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

    def test_f4_stage1_bel_st_osc_swallow_nested_csi_tab_and_c1_controls(self):
        """FINDING 4 (road/scan.py:45-57, 66-73, 341-359): global `.replace("\\x07", "").replace("\\x9c", "")`
        destroys valid OSC/DCS terminators so the next peel deletes the entire path; `_CSI_TAB_RE`
        misses `\\t` inside nested CSI/C1-CSI/caret-CSI; bare C1 CSI (`\\x9b`) eats the next letter
        with no bare-control fallback; and unpaired C1 bytes inside CSI bypass stripping."""
        cases = (
            ("osc_bel_csi_bel_raw_st", f"\x1b]0;a\x07/U\x1b[31\x07msers/{ACCT}/secret\x1b{BS}"),
            ("osc_bel_c1_csi_bel_st", f"\x1b]0;a\x07/U\x9b31\x07msers/{ACCT}/secret\x1b{BS}"),
            ("dcs_st_csi_st_swallow", f"\x1bPa\x9c/U\x1b[31\x9cmsers/{ACCT}/secret\x1b{BS}"),
            ("osc_c1_st_csi_bel_swallow", f"\x9d0;a\x9c/U\x1b[31\x07msers/{ACCT}/secret\x1b\x1b[0m{BS}"),
            ("nested_csi_tab", f"/U\x1b[3\x1b[31m1\tmsers/{ACCT}/secret"),
            ("nested_c1_csi_tab", f"/U\x9b3\x9b0m1\tmsers/{ACCT}/secret"),
            ("nested_caret_csi_tab", f"/U^[[3^[[0m1\tmsers/{ACCT}/secret"),
            ("c1_bare_9b_Users", f"/U\x9bsers/{ACCT}/secret"),
            ("c1_bare_9b_home", f"/h\x9bome/{ACCT}/secret"),
            ("c1_bare_9b_pct", f"/U{PCT}c2{PCT}9bsers/{ACCT}/secret"),
            ("c1_bare_9b_esc", f"/U{BS}x9bsers/{ACCT}/secret"),
            ("csi_c1_dcs_90", f"/U\x1b[31\x90msers/{ACCT}/secret"),
            ("csi_c1_sos_98", f"/U\x1b[31\x98msers/{ACCT}/secret"),
            ("csi_c1_osc_9d", f"/U\x1b[31\x9dmsers/{ACCT}/secret"),
            ("csi_c1_pm_9e", f"/U\x1b[31\x9emsers/{ACCT}/secret"),
            ("csi_c1_apc_9f", f"/U\x1b[31\x9fmsers/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

    def test_f5_stage3_colon_nt_unc_mixed_unc_file_uri_and_dot_drive(self):
        """FINDING 5 (road/scan.py:126-138, 148, 155-160, 169): `PATH_START` omits colon-delimited
        single-slash NT-UNC and mixed-slash UNC, `file:` single-slash dot-UNC/WSL, and dot-preceded
        drive-relative paths (`foo.C:...`) that `_NON_FILE_URL` explicitly stops before."""
        cases = (
            ("colon_single_q_unc", f"PATH=/bin:/?/UNC/server/{U}/{ACCT}/bin"),
            ("colon_single_qq_unc", f"PATH=/bin:/??/UNC/server/{U}/{ACCT}/bin"),
            ("colon_single_dot_unc", f"PATH=/bin:/./UNC/server/{U}/{ACCT}/bin"),
            ("colon_single_q_wsl", f"PATH=/bin:/?/UNC/wsl.localhost/Ubuntu/{H}/{ACCT}/bin"),
            ("colon_single_dot_wsl", f"PATH=/bin:/./UNC/wsl.localhost/Ubuntu/{H}/{ACCT}/bin"),
            ("colon_fwd_bs_unc", f"key:/{BS}server{BS}{U}{BS}{ACCT}"),
            ("colon_bs_fwd_unc", f"key:{BS}/server/{U}/{ACCT}"),
            ("file_uri_single_dot_unc", f"{F}/./UNC/server/{U}/{ACCT}/secret"),
            ("file_uri_wsl_single_slash", f"{F}/wsl.localhost/Ubuntu/{H}/{ACCT}/secret"),
            ("url_dot_C_users_rel", f"https://example.com/a/foo.C:{U}/{ACCT}/secret"),
            ("url_dot_C_dot_users_rel", f"https://example.com/a/foo.C:./{U}/{ACCT}/secret"),
            ("plain_dot_C_users_rel", f"foo.C:{U}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Negative controls: regular HTTP/HTTPS URLs remain allowed.
        self.assertFalse(scan.has_home_path(f"https://example.com/{U.lower()}/{ACCT}/profile"))
        self.assertFalse(scan.has_home_path(f"http://host/{H}/{ACCT}/dashboard"))


if __name__ == "__main__":
    unittest.main()
