#!/usr/bin/env python3
"""road/test_scan_attack_2404_r3_v3.py: independent adversarial witness tests for PR #2404 Round 3
(`road/scan.py` clean-slate O(N) home-path scanner, Founder Ruling E2, Ruling 9 V3 of 3).

Every test targets a concrete blocking defect inside Founder Ruling E2's documented threat-model
boundary and `road/scan.py`'s own explicit guarantees:
  1. Stage 4 `_mask_spans()` / `_check_safe_exempt()` fail-open erasure: prepending a safe CI/runner
     root before an adjacent percent- or escape-encoded Windows drive-relative path or `file:` URI
     causes `_SAFE_TAIL_RE` + `_mask_spans()` to erase the `C` or `file` token before Stage 2 runs,
     turning rejected inputs into `False` and leaking personal usernames unredacted through
     `shown()`, `scan_change()`, and `decide.attack()`.
  2. Stage 2 `_decode_stage2_fp()` destructive escape corruption: percent-encoded invisibles/ANSI
     or standard string escapes in/before Windows, UNC, NT Device, WSL, or `file:` backslash paths
     run `_ESC_RE` unconditionally before Stage 1 stripping or preservation, destroying backslash
     separators before usernames starting with `[abefnrtvE0-7]`.
  3. Stage 3 cross-platform gaps: non-URL colon-delimited `://` POSIX/CI-workspace paths (leaking
     unredacted after `[ci-workspace]/`), colon-delimited mixed-slash UNC paths, URL-embedded
     single-backslash Windows/NT roots after `_NON_FILE_URL` stops at `/\\`, NT `WebDavRedirector`,
     and `file://localhost/` NT Device/GLOBALROOT/WSL-UNC paths.
  4. Stage 1 ANSI/ESC/control bypasses: bare ESC before `[0-9:?]` misclassified as a 2-byte ESC
     sequence in `_ANSI_STRUCT_PAT` / `_BARE_ESC_RE`, co-occurring OSC/DCS terminator + CSI BEL/ST,
     VT100 TAB after an inner nested CSI, dual-ANSI prefix + CSI-split percent-encoded roots
     missing from `_ANSI_BOUNDARY`, and the hard-coded 12-layer peel cap in `_peel_and_strip()`.

Fictional data only; standard library only; runs on Python 3.12+ and 3.14+."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import scan  # noqa: E402

ACCT = "fictional-omega-r3v3"
U = "Us" + "ers"
H = "ho" + "me"
F = "fi" + "le:"
BS = chr(92)
PCT = chr(37)
GHA_MAC = "/".join(("", "Users", "runner"))
LIB_MAC = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
SHA = "e" * 40


class ScanAttack2404R3V3(unittest.TestCase):
    def test_finding1_stage4_mask_spans_erases_adjacent_encoded_drive_and_file_uri(self):
        """FINDING 1 (road/scan.py:176, 467-472, 527-548): `_check_safe_exempt()` only checks raw
        `_DRIVE_USERS_RE` / `_FILE_STOP_RE` at `:` before Stage 2 decoding, so `_mask_spans()`
        erases `C` or `file` into `/ci-safe` and blinds Stage 2 + leaks via `shown()`/`decide`."""
        # Baseline controls: without the safe prefix, the scanner rejects these encoded paths.
        self.assertTrue(scan.has_home_path(f"C:{PCT}2e/{U}/{ACCT}/secret"))
        self.assertTrue(scan.has_home_path(f"C:{PCT}55sers/{ACCT}/secret"))
        self.assertTrue(scan.has_home_path(f"{F}{PCT}2f{PCT}2fhost/{U}/{ACCT}/secret"))

        # Prepending a safe CI/runner root MUST NOT weaken detection or leak through shown()/decide.
        cases = (
            ("gha_erases_C_pct55", f"{GHA_MAC}/a/C:{PCT}55sers/{ACCT}/secret"),
            ("gha_erases_C_pct2e", f"{GHA_MAC}/a/C:{PCT}2e/{U}/{ACCT}/secret"),
            ("gha_erases_C_pct2e_bs", f"{GHA_MAC}/a/C:{PCT}2e{PCT}5c{U}{PCT}5c{ACCT}"),
            ("gha_erases_C_u0055", f"{GHA_MAC}/a/C:{BS}u0055sers/{ACCT}/secret"),
            ("gha_erases_C_u002e", f"{GHA_MAC}/a/C:{BS}u002e/{U}/{ACCT}/secret"),
            ("libci_erases_C_pct55", f"{LIB_MAC}/a/C:{PCT}55sers/{ACCT}/secret"),
            ("ciwork_erases_C_pct2e", f"{CI_WORK}repo/C:{PCT}2e/{U}/{ACCT}/secret"),
            ("gha_erases_file_pct2f2f_host", f"{GHA_MAC}/a/{F}{PCT}2f{PCT}2fhost/{U}/{ACCT}/secret"),
            ("gha_erases_file_pct2f2f_localhost", f"{GHA_MAC}/a/{F}{PCT}2f{PCT}2flocalhost/{H}/{ACCT}/secret"),
            ("gha_dash_file_pct2f2f", f"{GHA_MAC}/a-{F}{PCT}2f{PCT}2fhost/{U}/{ACCT}/secret"),
            ("ciwork_erases_file_pct2f2f", f"{CI_WORK}repo/{F}{PCT}2f{PCT}2fhost/{U}/{ACCT}/secret"),
            ("gha_colon_pct2f2f_users", f"{GHA_MAC}/a:{PCT}2f{PCT}2f{U}/{ACCT}/secret"),
            ("libci_colon_u002f2f_home", f"{LIB_MAC}/a:{BS}u002f{BS}u002f{H}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Reach outside the guard through scan_change() and decide.attack().
        payload = f"{GHA_MAC}/a/C:{PCT}2e/{U}/{ACCT}/secret"
        with self.subTest(outside="scan_change"):
            with tempfile.TemporaryDirectory() as tmp:
                with open(os.path.join(tmp, "note.txt"), "w", encoding="utf-8") as fh:
                    fh.write(payload + "\n")
                found = scan.scan_change(tmp, [("A", "note.txt")], [payload])
                self.assertEqual(len(found), 2, found)
                self.assertNotIn(ACCT, "\n".join(found))

        with self.subTest(outside="decide_attack"):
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

        # Negative controls: benign runner paths and file:lineno stay allowed.
        self.assertFalse(scan.has_home_path(f"{GHA_MAC}/work/repo/a.py"))
        self.assertFalse(scan.has_home_path(f"{CI_WORK}repo/file:42: error"))

    def test_finding2_stage2_destructive_escape_corruption_on_windows_usernames(self):
        """FINDING 2 (road/scan.py:404-443): `_decode_stage2_fp()` runs `_ESC_RE` immediately after
        percent-decoding (dropping the post-percent intermediate before Stage 1 strips invisibles)
        and applies destructive C/Python escapes to Windows backslash separators before usernames
        starting with `[abefnrtvE0-7]`."""
        cases = (
            # Percent-encoded invisible/ANSI in Windows/UNC/file-URI/Device/WSL paths
            ("pct_zwsp_win_alice", f"C:{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}alice{BS}secret"),
            ("pct_zwsp_win_bob", f"C:{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}bob{BS}secret"),
            ("pct_zwsp_win_eve", f"C:{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}eve{BS}secret"),
            ("pct_zwsp_win_frank", f"C:{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}frank{BS}secret"),
            ("pct_zwsp_win_nick", f"C:{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}nick{BS}secret"),
            ("pct_zwsp_win_rob", f"C:{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}rob{BS}secret"),
            ("pct_zwsp_win_tom", f"C:{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}tom{BS}secret"),
            ("pct_zwsp_win_victor", f"C:{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}victor{BS}secret"),
            ("pct_zwsp_win_0user", f"C:{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}0user{BS}secret"),
            ("pct_5c_zwsp_alice", f"C:{PCT}5cU{PCT}E2{PCT}80{PCT}8Bsers{PCT}5calice{PCT}5csecret"),
            ("pct_5c_ansi_tom", f"C:{PCT}5cU{PCT}1b{PCT}5b31msers{PCT}5ctom{PCT}5csecret"),
            ("pct_5c_nul_nick", f"C:{PCT}5cU{PCT}00sers{PCT}5cnick{PCT}5csecret"),
            ("unc_pct_zwsp_alice", f"{BS * 2}fileserver{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}alice{BS}secret"),
            ("file_uri_pct_zwsp_tom", f"{F}///C:{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}tom{BS}secret"),
            ("device_pct_zwsp_nick", f"{BS}Device{BS}HarddiskVolume3{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}nick{BS}secret"),
            ("wsl_pct_zwsp_alice", f"{BS * 2}wsl.localhost{BS}Ubuntu{BS}{H[0]}{PCT}E2{PCT}80{PCT}8B{H[1:]}{BS}alice{BS}secret"),
            # Standard string escapes in/before Windows backslash paths
            ("esc_u005c_win_tom", f"C:{BS}u005c{U}{BS}tom{BS}secret"),
            ("esc_u005c_win_alice", f"C:{BS}u005c{U}{BS}alice{BS}secret"),
            ("esc_x5c_win_tom", f"C:{BS}x5c{U}{BS}tom{BS}secret"),
            ("esc_oct_win_alice", f"C:{BS}134{U}{BS}alice{BS}secret"),
            ("esc_u_brace_win_nick", f"C:{BS}u{{5c}}{U}{BS}nick{BS}secret"),
            ("esc_U_win_bob", f"C:{BS}U0000005c{U}{BS}bob{BS}secret"),
            ("esc_N_bs_win_tom", f"C:{BS}N{{REVERSE SOLIDUS}}{U}{BS}tom{BS}secret"),
            ("esc_x73_win_alice", f"C:{BS}U{BS}x73ers{BS}alice{BS}secret"),
            ("esc_u200b_win_tom", f"C:{BS}U{BS}u200bsers{BS}tom{BS}secret"),
            ("esc_u005c_unc_alice", f"{BS}u005c{BS}u005cserver{BS}{U}{BS}alice{BS}secret"),
            ("esc_x0a_drive_rel_tom", f"foo{BS}x0aC:{U}{BS}tom{BS}secret"),
            ("esc_u000a_drive_rel_alice", f"foo{BS}u000aC:{U}{BS}alice{BS}secret"),
            ("esc_u0020_drive_rel_nick", f"foo{BS}u0020C:{U}{BS}nick{BS}secret"),
            ("esc_f_drive_rel_tom", f"foo{BS}fC:{U}{BS}tom{BS}secret"),
            ("esc_x0a_unc_tom", f"foo{BS}x0a{BS * 2}server{BS}{U}{BS}tom{BS}secret"),
            ("esc_x0a_bs_users_alice", f"foo{BS}x0a{BS}{U}{BS}alice{BS}secret"),
            ("esc_x0a_nt_unc_tom", f"foo{BS}x0a{BS * 2}?{BS}UNC{BS}server{BS}{U}{BS}tom{BS}secret"),
            ("esc_x0a_device_alice", f"foo{BS}x0a{BS}Device{BS}HarddiskVolume3{BS}{U}{BS}alice{BS}secret"),
            ("esc_x0a_wsl_nick", f"foo{BS}x0a{BS * 2}wsl.localhost{BS}Ubuntu{BS}{H}{BS}nick{BS}secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Reach outside the guard through scan_change() and decide.attack().
        payload = f"C:{BS}U{PCT}E2{PCT}80{PCT}8Bsers{BS}alice{BS}secret"
        with self.subTest(outside="scan_change"):
            with tempfile.TemporaryDirectory() as tmp:
                with open(os.path.join(tmp, "win.txt"), "w", encoding="utf-8") as fh:
                    fh.write(payload + "\n")
                found = scan.scan_change(tmp, [("A", "win.txt")], [payload])
                self.assertEqual(len(found), 2, found)
                self.assertNotIn("alice", "\n".join(found))

        with self.subTest(outside="decide_attack"):
            st = [{
                "context": "attack",
                "state": "failure",
                "description": payload,
                "creator": {"login": "reviewer-bot"},
                "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
            }]
            _ok, summary = decide.attack(True, False, st, ("", True), SHA, "maker")
            self.assertNotIn("alice", summary)
            self.assertIn("[redacted home-directory path]", summary)

        # Negative controls: plain /home\n, /home\r, /home\t remain allowed.
        for ok_sample in (f"/{H}{BS}n", f"/{H}{BS}r", f"/{H}{BS}t"):
            self.assertFalse(scan.has_home_path(ok_sample), ok_sample)

    def test_finding3_stage3_colon_dblslash_url_single_bs_and_device_file_uri_bypasses(self):
        """FINDING 3 (road/scan.py:118, 126-137, 152-163, 170): `PATH_START` forbids `//` and mixed
        `/\\` / `\\/` after `:` even when not a URL scheme (leaking unredacted after `[ci-workspace]/`),
        leaves single-backslash Windows/NT paths unmatched after `_NON_FILE_URL` stops at `/\\`, and
        omits `WebDavRedirector` and `file://localhost/` NT Device/GLOBALROOT/WSL-UNC forms."""
        cases = (
            # Non-URL colon-delimited `://` POSIX/APFS/Volumes/WSL/Git-Bash/UNC & CI-workspace paths
            ("colon_dblslash_path_users", f"PATH=/usr/bin://{U}/{ACCT}/bin"),
            ("colon_dblslash_path_home", f"PATH=/usr/bin://{H}/{ACCT}/bin"),
            ("colon_dblslash_docker", f"docker run -v /app://{H}/{ACCT}/work img"),
            ("colon_dblslash_grep", f"src/app.py:42://{U}/{ACCT}/secret"),
            ("colon_dblslash_ciwork", f"{CI_WORK}repo://{U}/{ACCT}/secret"),
            ("colon_dblslash_ghamac", f"{GHA_MAC}/bin://{U}/{ACCT}/bin"),
            ("colon_dblslash_ipv4", f"127.0.0.1://{H}/{ACCT}/secret"),
            ("colon_dblslash_double_colon", f"key:://{U}/{ACCT}/secret"),
            ("colon_dblslash_apfs", f"PATH=/bin://System/Volumes/Data/{U}/{ACCT}/bin"),
            ("colon_dblslash_volumes", f"PATH=/bin://Volumes/Macintosh HD/{U}/{ACCT}/bin"),
            ("colon_dblslash_wsl_mnt", f"PATH=/bin://mnt/c/{U}/{ACCT}/bin"),
            ("colon_dblslash_gitbash", f"PATH=/bin://c/{U}/{ACCT}/bin"),
            ("colon_dblslash_unc_server", f"PATH=/bin://fileserver/{U}/{ACCT}/bin"),
            ("colon_mixed_slash_bs_unc", f"PATH=/bin:/{BS}server{BS}{U}{BS}{ACCT}"),
            ("colon_mixed_bs_slash_unc", f"PATH=/bin:{BS}/server/{U}/{ACCT}"),
            # URL-embedded single-backslash Windows/NT roots after `_NON_FILE_URL` stops at `/\\`
            ("url_single_bs_users", f"https://example.com/a/{BS}{U}{BS}{ACCT}{BS}secret"),
            ("url_single_bs_users_root", f"https://example.com/{BS}{U}{BS}{ACCT}{BS}secret"),
            ("url_single_bs_home", f"https://example.com/a/{BS}{H}{BS}{ACCT}{BS}secret"),
            ("url_single_bs_device", f"https://example.com/a/{BS}Device{BS}HarddiskVolume3{BS}{U}{BS}{ACCT}"),
            ("url_single_bs_globalroot", f"https://example.com/a/{BS}GLOBALROOT{BS}Device{BS}HarddiskVolume3{BS}{U}{BS}{ACCT}"),
            ("url_single_bs_qq_unc", f"https://example.com/a/{BS}??{BS}UNC{BS}server{BS}{U}{BS}{ACCT}"),
            # NT WebDavRedirector & file://localhost/ NT Device/GLOBALROOT/WSL-UNC
            ("device_webdav_ssl", f"{BS}Device{BS}WebDavRedirector{BS}server@SSL{BS}DavWWWRoot{BS}{U}{BS}{ACCT}"),
            ("device_webdav_ssl_443", f"{BS}Device{BS}WebDavRedirector{BS}server@SSL@443{BS}DavWWWRoot{BS}{U}{BS}{ACCT}"),
            ("file_localhost_device", f"{F}//localhost/Device/HarddiskVolume3/{U}/{ACCT}/secret"),
            ("file_localhost_globalroot", f"{F}//localhost/GLOBALROOT/Device/HarddiskVolume3/{U}/{ACCT}/secret"),
            ("file_localhost_nt_unc_wsl", f"{F}//localhost/?/UNC/wsl.localhost/Ubuntu/{H}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Reach outside the guard through scan_change() and decide.attack() (CI workspace leak).
        payload = f"{CI_WORK}repo://{U}/{ACCT}/secret"
        with self.subTest(outside="scan_change"):
            with tempfile.TemporaryDirectory() as tmp:
                with open(os.path.join(tmp, "env.sh"), "w", encoding="utf-8") as fh:
                    fh.write(f"export PATH={payload}\n")
                found = scan.scan_change(tmp, [("A", "env.sh")], [payload])
                self.assertEqual(len(found), 2, found)
                self.assertNotIn(ACCT, "\n".join(found))

        with self.subTest(outside="decide_attack"):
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

        # Negative controls: regular non-file URLs stay allowed.
        for ok_sample in (
            f"https://example.com/{U.lower()}/{ACCT}/profile",
            f"http://host/{H}/{ACCT}",
            f"git://host/{H}/{ACCT}",
            f"foo://host/{U}/{ACCT}",
        ):
            self.assertFalse(scan.has_home_path(ok_sample), ok_sample)

    def test_finding4_stage1_bare_esc_osc_csi_bel_nested_tab_and_dual_ansi_pct_bypasses(self):
        """FINDING 4 (road/scan.py:47, 68-69, 74-80, 221-233, 240, 350-376):
        - Bare ESC before `[0-9:?]` is eaten as a 2-byte ESC in both primary and bare peel.
        - Co-occurring OSC/DCS terminator + CSI BEL/ST globally strips the OSC/DCS terminator.
        - VT100 TAB after an inner nested CSI survives `_CSI_TAB_RE` and breaks outer CSI stripping.
        - Dual-ANSI prefix + CSI-split `%XX` root misses `_ANSI_BOUNDARY`, gluing the prefix onto `/`.
        - Fixed 12-layer peel cap in `_peel_and_strip()` misses 14-deep nested CSI."""
        cases = (
            # Bare ESC before digit / colon / question mark
            ("bare_esc_in_pct2f", f"{PCT}\x1b2f{U}/{ACCT}/secret"),
            ("bare_esc_in_pct55", f"/{PCT}5\x1b5sers/{ACCT}/secret"),
            ("bare_esc_in_u002f", f"{BS}u\x1b002f{U}/{ACCT}/secret"),
            ("bare_esc_in_x2f", f"{BS}x\x1b2f{U}/{ACCT}/secret"),
            ("bare_esc_in_octal", f"{BS}0\x1b57{U}/{ACCT}/secret"),
            ("bare_esc_before_colon_drive", f"C\x1b:{U}{BS}{ACCT}{BS}secret"),
            ("bare_esc_before_q_nt_unc", f"{BS * 2}\x1b?{BS}UNC{BS}server{BS}{U}{BS}{ACCT}"),
            # Co-occurring OSC/DCS terminator + CSI BEL/ST
            ("osc_bel_plus_csi_bel", f"foo\x1b]0;title\x07/{U[0]}\x1b[31\x07m{U[1:]}/{ACCT}/secret"),
            ("osc_st_plus_csi_st", f"foo\x1b]0;title\x9c/{U[0]}\x1b[31\x9cm{U[1:]}/{ACCT}/secret"),
            ("dcs_st_plus_csi_st", f"foo\x1bPdcs\x9c/{U[0]}\x1b[31\x9cm{U[1:]}/{ACCT}/secret"),
            # VT100 TAB after inner nested CSI
            ("tab_after_inner_csi_split", f"/{U[0]}\x1b[3\x1b[31m\t1m{U[1:]}/{ACCT}/secret"),
            ("tab_after_inner_csi_prefix", f"foo\x1b[3\x1b[31m\t1m/{U}/{ACCT}/secret"),
            ("tab_after_inner_c1_csi", f"/{U[0]}\x9b3\x9b31m\t1m{U[1:]}/{ACCT}/secret"),
            ("tab_after_inner_caret_csi", f"/{U[0]}^[[3^[[31m\t1m{U[1:]}/{ACCT}/secret"),
            # Dual-ANSI prefix + CSI-split percent-encoded root (_ANSI_BOUNDARY blind spot)
            ("dual_ansi_slash_pct55", f"foo\x1b[31m/{PCT}5\x1b[0m5sers/{ACCT}/secret"),
            ("dual_ansi_slash_U_pct73", f"foo\x1b[31m/U{PCT}7\x1b[0m3ers/{ACCT}/secret"),
            ("dual_ansi_slash_pct68", f"foo\x1b[31m/{PCT}6\x1b[0m8ome/{ACCT}/secret"),
            ("dual_ansi_dot_pct2e", f"foo\x1b[31m.{PCT}2\x1b[0me/{U}/{ACCT}/secret"),
            # >12-deep nested CSI bypassing fixed 12-pass peel loop
            ("nested_csi_14_deep", f"/{U[:2]}" + "\x1b[" * 14 + "0m" * 14 + f"{U[2:]}/{ACCT}"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Reach outside the guard through scan_change() and decide.attack().
        payload = f"foo\x1b[31m/{PCT}5\x1b[0m5sers/{ACCT}/secret"
        with self.subTest(outside="scan_change"):
            with tempfile.TemporaryDirectory() as tmp:
                with open(os.path.join(tmp, "ansi.txt"), "w", encoding="utf-8") as fh:
                    fh.write(payload + "\n")
                found = scan.scan_change(tmp, [("A", "ansi.txt")], [payload])
                self.assertEqual(len(found), 2, found)
                self.assertNotIn(ACCT, "\n".join(found))

        with self.subTest(outside="decide_attack"):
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


if __name__ == "__main__":
    unittest.main()
