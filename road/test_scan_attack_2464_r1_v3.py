#!/usr/bin/env python3
"""road/test_scan_attack_2464_r1_v3.py: independent adversarial witness tests for PR #2464 Round 1
(`road/scan.py` clean-slate O(N) home-path scanner v2, Founder Ruling E2, Ruling 9 V3 of 3).

Every test targets a concrete, deterministic BLOCKING defect strictly inside Founder Ruling E2's
documented threat-model boundary and `road/scan.py`'s explicit guarantees:
  1. Quadratic O(N^2) CPU ReDoS in three independent regexes (`_URL_BS_LA`, `_FILE_USERINFO_STRIP_RE`
     / `_URL_USERINFO_ESC`, and `_ESC_AFTER_ESC_TA`), breaking `road/scan.py`'s O(N) complexity
     guarantee (~4x per 2x input growth; multi-minute stall on single ~200KB lines).
  2. Stage 1 `_boundary_space()` / `_BOUNDARY_ACTIVE_ROOT_RE` over-splitting bypass when ANSI/ZWSP
     prefixes a path and also splits an encoded colon/dot/slash/username inside the active root.
  3. Stage 2 pre-unquote `file://` userinfo stripping bypasses (encoded `@`/scheme/slashes or named
     `\\N{SPACE}`) and `_sub_root_safe()` / `_ROOT_TAIL_RE` separator destruction on `file:C|`,
     spaced/long tilde traversals, and `\\x1b\\t[` / `\\x1b\\a[` CSI splits.
  4. Stage 1 nested 8-bit C1 OSC/DCS/SOS/PM/APC peeling omissions, bare-ESC + VT500 abort and
     caret-nested C1 CSI fast-path gaps, delayed caret-CSI eating after `\\r`/`\\x00`, and Stage
     1<->2 `all_modes_canon=(depth < 2)` canonical drops.
  5. Stage 3 `_URL_BS_LA` handoff omission for URL-embedded mixed-slash home paths whose backslash
     occurs after the username segment (`/foo/Users/<acct>\\secret`, `/mnt/c/Users/<acct>\\secret`,
     `/System/Volumes/Data/Users/<acct>\\secret`, `/~<acct>/a/Docs Dir\\sub`).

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

ACCT = "fictional-v3-omega"
U = "Us" + "ers"
H = "ho" + "me"
F = "fi" + "le:"
BS = chr(92)
PCT = chr(37)
TILDE = "~"
SHA = "f" * 40


def _cpu_min(fn, arg, trials=2):
    """Best-of-N process CPU time: deterministic under sibling scheduling noise."""
    best = float("inf")
    for _ in range(trials):
        t0 = time.process_time()
        fn(arg)
        dt = time.process_time() - t0
        if dt < best:
            best = dt
    return best


class ScanAttack2464R1V3(unittest.TestCase):
    def _assert_outside_guard_catches(self, payload, secret_token, *, include_symlink=True):
        """Reach the scanner from outside `has_home_path`: `scan_change` (file, optional symlink,
        commit message) and `decide.attack` (status description routed through `shown`)."""
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "sample.txt"), "w", encoding="utf-8") as fh:
                fh.write(payload + "\n")
            changes = [("A", "sample.txt")]
            if include_symlink and "\x00" not in payload:
                os.symlink(payload, os.path.join(tmp, "sample.link"))
                changes.append(("A", "sample.link"))
            found = scan.scan_change(tmp, changes, [payload])
            want_min = len(changes) + 1
            self.assertGreaterEqual(len(found), want_min, f"scan_change missed {payload!r}: {found}")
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

    def test_f1_quadratic_redos_in_url_bs_la_file_userinfo_and_esc_ta(self):
        """FINDING 1 (road/scan.py:132, 200-208, 278-279, 283, 1516-1523): Three independent
        quadratic O(N^2) regexes break `road/scan.py`'s O(N) complexity guarantee:
          - `_URL_BS_LA` matches `/?a`/`/??a` while its inner stop lookahead only stops at `/?/`/`/?\\`/`/?$`.
          - `_FILE_USERINFO_STRIP_RE` embeds `_URL_USERINFO_ESC` whose class includes every char of
            `file:%2f%2f` and `file%3a%2f%2f`.
          - `_ESC_AFTER_ESC_TA` scans all following `\\t`/`\\a` runs from every `\\t\\\\t` or `\\x07\\\\a`."""
        probes = (
            ("url_bs_la_slash_qq_a", lambda n: f"{U.lower()} https://a.com" + "/??a" * n),
            ("url_bs_la_slash_q_a", lambda n: f"{U.lower()} https://a.com" + "/?a" * n),
            ("file_userinfo_pct2f", lambda n: f"{F}{PCT}2f{PCT}2f" * n + " @"),
            ("file_userinfo_pct3a", lambda n: f"file{PCT}3a{PCT}2f{PCT}2f" * n + " @"),
            ("esc_after_esc_ta_tab", lambda n: f"\t{BS}t" * n + " "),
            ("esc_after_esc_ta_bel", lambda n: f"\x07{BS}a" * n + " "),
        )
        for name, gen in probes:
            with self.subTest(dos=name):
                s1, s4 = gen(800), gen(3200)
                t1 = _cpu_min(scan.has_home_path, s1)
                t4 = _cpu_min(scan.has_home_path, s4)
                self.assertLess(
                    t4, 0.20,
                    f"{name} N=3200 ({len(s4)}B) took {t4:.4f}s (N=800={t1:.4f}s)",
                )
                if t4 > 0.015:
                    self.assertLess(
                        t4 / max(t1, 0.0005), 8.0,
                        f"{name} quadratic scaling on 4x input: N=800={t1:.4f}s N=3200={t4:.4f}s",
                    )

        # Reach from outside the guard: shown() and scan_change() also inherit the quadratic stall.
        s_out = f"{U.lower()} https://a.com" + "/??a" * 3200
        t_shown = _cpu_min(scan.shown, s_out, trials=1)
        self.assertLess(t_shown, 0.20, f"shown() quadratic stall: {t_shown:.4f}s on {len(s_out)}B")

    def test_f2_stage1_boundary_space_over_splitting_bypasses_encoded_roots(self):
        """FINDING 2 (road/scan.py:105-113, 363-387): `_boundary_space()` inserts spaces inside
        active paths whose prefix is omitted from `_BOUNDARY_ACTIVE_ROOT_RE` (drive letter before
        encoded `:`, `/Users/.` or `/home/.` before encoded `/`, `/Users%2f` before encoded user,
        `.`/`%2e` of `../Users`, UNC/NT-device host prefix before `%2fhomes`/`%2fUsers$`),
        while `clean` remains glued to the leading token."""
        cases = (
            ("ansi_C_pct3a", f"foo\x1b[0mC\x1b[0m{PCT}3\x1b[0ma{U}/{ACCT}"),
            ("zwsp_C_pct3a", f"foo\u200bC\u200b{PCT}3\u200ba{U}/{ACCT}"),
            ("ansi_C_u003a", f"foo\x1b[0mC\x1b[0m{BS}u00\x1b[0m3a{U}/{ACCT}"),
            ("ansi_C_072", f"foo\x1b[0mC\x1b[0m{BS}07\x1b[0m2{U}/{ACCT}"),
            ("ansi_users_dot_pct2f", f"foo\x1b[0m/{U}/.\x1b[0m{PCT}2\x1b[0mf{ACCT}"),
            ("zwsp_users_dot_pct2f", f"foo\u200b/{U}/.\u200b{PCT}2\u200bf{ACCT}"),
            ("ansi_home_dot_pct2f", f"foo\x1b[0m/{H}/.\x1b[0m{PCT}2\x1b[0mf{ACCT}"),
            ("ansi_users_pct2f_pct61", f"foo\x1b[0m/{U}{PCT}2\x1b[0mf\x1b[0m{PCT}6\x1b[0m1lice"),
            ("zwsp_users_pct2f_pct61", f"foo\u200b/{U}{PCT}2\u200bf\u200b{PCT}6\u200b1lice"),
            ("ansi_drv_users_pct2f_pct61", f"foo\x1b[0mC:{U}{PCT}2\x1b[0mf\x1b[0m{PCT}6\x1b[0m1lice"),
            ("ansi_tilde_pct2f_pct66", f"foo\x1b[0m{TILDE}{ACCT}{PCT}2\x1b[0mf\x1b[0m{PCT}6\x1b[0m6oo"),
            ("ansi_dot_pct2e_users", f"foo\x1b[0m.\x1b[0m{PCT}2\x1b[0me/{U}/{ACCT}"),
            ("zwsp_dot_pct2e_users", f"foo\u200b.\u200b{PCT}2\u200be/{U}/{ACCT}"),
            ("ansi_pct2e_pct2e_users", f"foo\x1b[0m{PCT}2\x1b[0me\x1b[0m{PCT}2\x1b[0me/{U}/{ACCT}"),
            ("ansi_u002e_u002e_users", f"foo\x1b[0m{BS}u00\x1b[0m2e\x1b[0m{BS}u00\x1b[0m2e/{U}/{ACCT}"),
            ("ansi_unc_srv_pct2f_homes", f"foo\x1b[0m//server\x1b[0m{PCT}2\x1b[0mf{H}s/{ACCT}"),
            ("ansi_unc_srv_pct2f_usersd", f"foo\x1b[0m//server\x1b[0m{PCT}2\x1b[0mf{U}$/{ACCT}"),
            ("ansi_device_vol_pct2f_homes", f"foo\x1b[0m/Device/HarddiskVolume3\x1b[0m{PCT}2\x1b[0mf{H}s/{ACCT}"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(f"foo\u200b/{U}/.\u200b{PCT}2\u200bf{ACCT}", ACCT)

    def test_f3_stage2_file_userinfo_and_root_safe_escape_bypasses(self):
        """FINDING 3 (road/scan.py:144-146, 200-208, 1380, 1402-1424, 1447, 1516-1539):
        - Pre-unquote `file://` userinfo stripping gates on literal `@`, literal `file`, single-pass
          `:`/`/`/`\\`, and omits `\\N{...}` in `_URL_USERINFO_ESC`, so standard RFC 3986/escape
          variants decode to space-containing userinfo and bypass Stage 3.
        - `_sub_root_safe()` / `_ROOT_TAIL_RE` omits `|` drive-pipe roots, spaced and >40-char tilde
          traversals, and `\\x1b\\t[` / `\\x1b\\a[` CSI splits, destroying backslash separators."""
        cases = (
            # file:// userinfo bypasses
            ("file_pct20_pct40", f"{F}//a{PCT}20b{PCT}40localhost/{PCT}55sers/{ACCT}"),
            ("file_pct20_u0040", f"{F}//a{PCT}20b{BS}u0040localhost/{PCT}55sers/{ACCT}"),
            ("file_pct69_scheme", f"f{PCT}69le://a{PCT}20b@localhost/{PCT}55sers/{ACCT}"),
            ("file_named_space", f"{F}//a{BS}N{{SPACE}}b@localhost/{U}/{ACCT}"),
            ("file_oct057_slashes", f"{F}{BS}057{BS}057a{PCT}20b@localhost/{U}/{ACCT}"),
            ("file_dbl_pct3a", f"file{PCT}253a//a{PCT}20b@localhost/{U}/{ACCT}"),
            ("file_dbl_pct2f", f"{F}{PCT}252f{PCT}252fa{PCT}20b@localhost/{U}/{ACCT}"),
            # _sub_root_safe / _ROOT_TAIL_RE bypasses
            ("rs_file_pipe_x41lice", f"{F}C|{BS}u0055sers{BS}x41lice"),
            ("rs_file_pipe_u0061lice", f"{F}C|{BS}u0055sers{BS}u0061lice"),
            ("rs_file_3slash_pipe_x41lice", f"{F}///C|{BS}u0055sers{BS}x41lice"),
            ("rs_tilde_space_x41lice", f"{BS}u007e/My Documents/..{BS}x41lice"),
            ("rs_tilde_space_061lice", f"{BS}176/My Documents/..{BS}061lice"),
            ("rs_tilde_long40_x41lice", f"{BS}u007e/" + "a" * 40 + f"/..{BS}x41lice"),
            ("rs_x1b_esctab_lbrack", f"C:{BS}Us{BS}x1b{BS}t[31mers{BS}x41lice"),
            ("rs_x1b_escbel_lbrack", f"C:{BS}Us{BS}x1b{BS}a[31mers{BS}x41lice"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(f"{F}//a{PCT}20b{PCT}40localhost/{PCT}55sers/{ACCT}", ACCT)
        self._assert_outside_guard_catches(f"{F}C|{BS}u0055sers{BS}x41lice", "x41lice")

        # Negative controls: prose combining relative file:// and https:// with userinfo stays allowed.
        self.assertFalse(scan.has_home_path(f"{F}//./rel.txt https://{ACCT}{chr(64)}example.edu/{U.lower()}/{ACCT}"))
        self.assertFalse(scan.has_home_path(f"{F}//localhost/tmp/a.txt and bob{chr(64)}example.edu/{U.lower()}/list"))

    def test_f4_stage1_nested_c1_osc_dcs_vt500_bare_caret_and_depth2_closure_drops(self):
        """FINDING 4 (road/scan.py:543-586, 708-726, 953-960, 1061-1072, 1120-1124, 1815):
        - `_peel_osc_dcs_stack()` omits nested 8-bit C1 OSC/DCS/SOS/PM/APC (`\\x9d`/`\\x90`/`\\x98`/`\\x9e`/`\\x9f`).
        - `_strip_vt500_abort(..., bare=True)` disables ISO-2022/2-byte ESC handling while `bare=False`
          eats path letters after bare `\\x1b`; C1 `\\x9b` fast-path omits `(?!\\^\\[\\[)`.
        - Unclosed caret-CSI (`^[[31`) before `\\r`/`\\x00` survives control stripping and eats `/U` or
          `/h` on the next Stage 1 pass after Stage 2 decodes an embedded ANSI escape.
        - `apply_strip()` sets `all_modes_canon=(depth < 2)`, dropping depth-2 VT500/bare/C1-SGR/struct
          canonical outputs before Stage 2 can decode reassembled percent/Unicode escapes."""
        cases = (
            # Nested 8-bit C1 OSC/DCS/SOS/PM/APC inside 7-bit/8-bit OSC/DCS
            ("nested_c1_osc_in_7bit_osc", f"/{U[:2]}\x1b]0;\x9d1;inner\x9couter\x07{U[2:]}/{ACCT}"),
            ("nested_c1_osc_in_8bit_osc", f"/{U[:2]}\x9d0;\x9d1;inner\x9couter\x9c{U[2:]}/{ACCT}"),
            ("nested_c1_dcs_in_7bit_dcs", f"/{U[:2]}\x1bPouter\x90inner\x9cstill_outer\x1b{BS}{U[2:]}/{ACCT}"),
            ("nested_c1_dcs_in_8bit_dcs", f"/{U[:2]}\x90outer\x90inner\x9cstill_outer\x9c{U[2:]}/{ACCT}"),
            ("nested_c1_pm_in_7bit_osc", f"/{U[:2]}\x1b]0;\x9einner\x9couter\x07{U[2:]}/{ACCT}"),
            ("nested_c1_apc_in_7bit_dcs", f"/{U[:2]}\x1bPouter\x9finner\x9cstill\x1b{BS}{U[2:]}/{ACCT}"),
            # Bare ESC + VT500 ESC-aborted CSI/OSC/DCS and C1 caret-nested CSI + ESC M
            ("bare_esc_csi_st_abort", f"/\x1b{U[:2]}\x1b[31\x1b{BS}{U[2:]}/{ACCT}"),
            ("bare_esc_csi_iso_abort", f"/\x1b{U[:2]}\x1b[31\x1b(B{U[2:]}/{ACCT}"),
            ("bare_esc_osc_iso_abort", f"/\x1b{U[:2]}\x1b]0;foo\x1b(B{U[2:]}/{ACCT}"),
            ("bare_esc_csi_esc7_abort", f"/\x1b{U[:2]}\x1b[31\x1b7{U[2:]}/{ACCT}"),
            ("c1_caret_nested_escM", f"/{U[0]}\x9b^[[0m31m\x1bM{U[1:]}/{ACCT}"),
            # Delayed caret-CSI eating after CR/NUL stripped
            ("caret_cr_zwsp_u001b_users", f"^[[31\r /U{BS}u00\u200b1b[0msers/{ACCT}"),
            ("caret_cr_zwsp_pct1b_users", f"^[[31\r /U{PCT}1\u200bb[0msers/{ACCT}"),
            ("caret_nul_zwsp_u001b_home", f"^[[31\x00 /h{BS}u00\u200b1b[0mome/{ACCT}"),
            # Depth-2 all_modes_canon=False closure drops
            ("d2_nel_abort_pct65", f"/{U[:2]}{PCT}{BS}u00\u200b1b[31{BS}u00\u200b8565rs/{ACCT}"),
            ("d2_esc_restart_pct65", f"/{U[:2]}{PCT}{BS}u00\u200b1b[31{BS}u00\u200b1b[0m65rs/{ACCT}"),
            ("d2_bare_esc_pct65", f"/{BS}u00\u200b1b{U[:2]}{PCT}{BS}u00\u200b1b[0m65rs/{ACCT}"),
            ("d2_c1_sgr_pct65", f"/{BS}u00\u200b9b{U[:2]}{PCT}{BS}u00\u200b9bm65rs/{ACCT}"),
            ("d2_pct_nel_abort_u0065", f"/{U[:2]}{BS}u00{PCT}\u200b1b[31{PCT}\u200b8565rs/{ACCT}"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(f"/{U[:2]}\x1b]0;\x9d1;inner\x9couter\x07{U[2:]}/{ACCT}", ACCT)
        self._assert_outside_guard_catches(f"/{U[:2]}{PCT}{BS}u00\u200b1b[31{BS}u00\u200b8565rs/{ACCT}", ACCT)

    def test_f5_stage3_url_embedded_post_user_backslash_paths_bypass(self):
        """FINDING 5 (road/scan.py:230, 274-280, 283): When a non-file URL contains a mixed-slash
        home path whose backslash appears after the username segment, `_NON_FILE_URL` rejects the
        URL due to `_WIN_BS`, but `_URL_BS_LA` only accepts `_WIN_BS` immediately after `Users/`
        or `home/`, causing `PATH_START` to drop the path completely."""
        cases = (
            ("url_foo_users_user_bs", f"https://example.com/foo/{U}/{ACCT}{BS}secret"),
            ("url_foo_home_user_bs", f"https://example.com/foo/{H}/{ACCT}{BS}secret"),
            ("url_mnt_c_users_user_bs", f"https://example.com/mnt/c/{U}/{ACCT}{BS}secret"),
            ("url_c_users_user_bs", f"https://example.com/c/{U}/{ACCT}{BS}secret"),
            ("url_apfs_users_user_bs", f"https://example.com/System/Volumes/Data/{U}/{ACCT}{BS}secret"),
            ("url_tilde_sub_space_bs", f"https://example.com/{TILDE}{ACCT}/a/Docs Dir{BS}sub"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        self._assert_outside_guard_catches(f"https://example.com/foo/{U}/{ACCT}{BS}secret", ACCT)

        # Negative controls: plain forward-slash URLs and JSON newline escapes remain allowed.
        for ok_sample in (
            f"https://example.com/foo/{U.lower()}/{ACCT}/profile",
            f"https://example.com/foo/{H}/{ACCT}/dashboard",
            f'{{"url": "https://example.com/foo/{U.lower()}/{ACCT}{BS}n"}}',
            f'{{"url": "https://example.com/foo/{H}/{ACCT}{BS}r{BS}n"}}',
        ):
            self.assertFalse(scan.has_home_path(ok_sample), ok_sample)


if __name__ == "__main__":
    unittest.main()
