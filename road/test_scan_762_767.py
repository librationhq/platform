#!/usr/bin/env python3
"""Tests for road/scan.py: #767 credential shapes, #762 home-directory paths, single-pass O(N)
normalization, #959 shown() redaction, scan_change() safety, whole-repo sweep, and 64 KB O(N) scaling.

All secret and home-directory fixtures are assembled dynamically so this file itself produces zero
road/scan.py findings and zero pii-lint findings. Standard library only; Python 3.12 & 3.14."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import clocks  # noqa: E402
import decide  # noqa: E402
import scan  # noqa: E402
import tier  # noqa: E402

# Dynamically assembled path roots and secrets (never literal in this file).
_U = "/" + "Users" + "/"
_H = "/" + "home" + "/"
_WU = "\\" + "Users" + "\\"
_WH = "\\" + "home" + "\\"
_VOL = "/" + "Volumes" + "/"
_SV = "/" + "System" + "/" + "Volumes" + "/" + "Data"
_FILE = "file" + "://"
_ALICE = "alice"
_BOB = "bob"
_CI_USER = "libration" + "-ci"

_AWS = "AK" + "IA" + "0123456789ABCDEF"
_PEM = "-----" + "BEGIN RSA PRIVATE " + "KEY-----"
_GH = "gh" + "p_" + "a" * 30
_SLACK = "xox" + "b-" + "1234567890"
_OPENAI_OLD = "sk" + "-" + "A" * 32
_GOOGLE = "AI" + "za" + "0" * 35
_OPENAI_MID = "T3Bl" + "bkFJ"
_OPENAI_74 = "sk-" + "proj-" + "a" * 74 + _OPENAI_MID + "b" * 74
_OPENAI_58 = "sk-" + "svcacct-" + "a" * 58 + _OPENAI_MID + "b" * 58
_ANT_API = "sk-" + "ant-" + "api03-" + "a" * 93 + "AA"
_ANT_ADMIN = "sk-" + "ant-" + "admin01-" + "b" * 93 + "AA"
_ANT_OAT = "sk-" + "ant-" + "oat01-" + "c" * 67


class CredentialShapes767(unittest.TestCase):
    def test_all_nine_vendor_shapes_positive(self):
        positives = [
            ("aws", _AWS),
            ("pem_rsa", _PEM),
            ("pem_plain", "-----" + "BEGIN PRIVATE " + "KEY-----"),
            ("gh_p", _GH),
            ("gh_o", "gh" + "o_" + "B" * 36),
            ("gh_u", "gh" + "u_" + "C" * 30),
            ("gh_s", "gh" + "s_" + "D" * 30),
            ("gh_r", "gh" + "r_" + "E" * 30),
            ("slack_a", "xox" + "a-" + "abc-123-456"),
            ("slack_b", _SLACK),
            ("slack_p", "xox" + "p-" + "1234-5678-90"),
            ("slack_r", "xox" + "r-" + "abcdefghij"),
            ("openai_legacy", _OPENAI_OLD),
            ("google", _GOOGLE),
            ("openai_proj_74", _OPENAI_74),
            ("openai_svcacct_58", _OPENAI_58),
            ("openai_service_74", "sk-" + "service-" + "x" * 74 + _OPENAI_MID + "y" * 74),
            ("openai_admin_58", "sk-" + "admin-" + "m" * 58 + _OPENAI_MID + "n" * 58),
            ("anthropic_api03", _ANT_API),
            ("anthropic_admin01", _ANT_ADMIN),
            ("anthropic_oat01", _ANT_OAT),
        ]
        for label, token in positives:
            with self.subTest(label=label):
                self.assertEqual(scan.scan_text("f.txt", f"token={token}"), ["key shape at f.txt:1"])

    def test_boundary_negatives(self):
        negatives = [
            ("aws_short", "AK" + "IA" + "0123456789ABCDE"),
            ("aws_lower", "AK" + "IA" + "0123456789abcdef"),
            ("pem_public", "-----" + "BEGIN PUBLIC " + "KEY-----"),
            ("gh_short", "gh" + "p_" + "a" * 29),
            ("gh_bad_prefix", "gh" + "x_" + "a" * 36),
            ("slack_short", "xox" + "b-" + "123456789"),
            ("slack_bad_prefix", "xox" + "c-" + "1234567890"),
            ("openai_legacy_short", "sk" + "-" + "A" * 31),
            ("google_short", "AI" + "za" + "0" * 34),
            ("openai_proj_trailing", _OPENAI_74 + "z"),
            ("openai_proj_wrong_len", "sk-" + "proj-" + "a" * 60 + _OPENAI_MID + "b" * 60),
            ("openai_proj_wrong_mid", "sk-" + "proj-" + "a" * 74 + "XXXXXXXX" + "b" * 74),
            ("ant_api_short", "sk-" + "ant-" + "api03-" + "a" * 92 + "AA"),
            ("ant_api_bad_suffix", "sk-" + "ant-" + "api03-" + "a" * 93 + "AB"),
            ("ant_api_trailing", _ANT_API + "x"),
            ("ant_oat_short", "sk-" + "ant-" + "oat01-" + "c" * 66),
        ]
        for label, text in negatives:
            with self.subTest(label=label):
                self.assertEqual(scan.scan_text("f.txt", text), [])


class HomePaths762(unittest.TestCase):
    def test_real_world_home_path_families_caught(self):
        positives = [
            ("macos", _U + _ALICE + "/repo"),
            ("linux", _H + _BOB + "/work"),
            ("volumes_users", _VOL + "Macintosh HD" + _U + _ALICE),
            ("volumes_home", _VOL + "DataDisk" + _H + _BOB),
            ("sys_volumes_users", _SV + _U + _ALICE),
            ("sys_volumes_home", _SV + _H + _BOB),
            ("file_uri_posix", _FILE + _U + _ALICE),
            ("file_uri_upper", "FILE" + "://" + _U + _ALICE),
            ("file_uri_localhost", _FILE + "localhost" + _U + _ALICE),
            ("file_uri_home", _FILE + _H + _BOB),
            ("file_uri_volumes", _FILE + _VOL + "Macintosh%20HD" + _U + _ALICE),
            ("file_uri_sys_vol", _FILE + "localhost" + _SV + _U + _ALICE),
            ("file_uri_win_drive", _FILE + "/C:" + _U + _ALICE),
            ("file_uri_win_lower", _FILE + "/c:/users/" + _ALICE),
            ("file_uri_unc", _FILE + "//server" + _U + _ALICE),
            ("file_uri_host", _FILE + "server" + _U + _ALICE),
            ("win_drive_bs", "C:" + _WU + _ALICE),
            ("win_drive_fs", "C:" + _U + _ALICE),
            ("win_drive_lower", "d:/users/" + _ALICE),
            ("win_home_bs", "C:" + _WH + _BOB),
            ("win_unc", "\\\\server" + _WU + _ALICE),
            ("win_unc_admin_share", "\\\\server\\c$" + _WU + _ALICE),
            ("win_nt_drive", "\\\\?\\C:" + _WU + _ALICE),
            ("win_nt_unc", "\\\\?\\UNC\\server" + _WU + _ALICE),
            ("win_nt_unc_admin_share", "\\\\?\\UNC\\server\\c$" + _WU + _ALICE),
            ("ci_user_suffix_digit", _U + _CI_USER + "2"),
            ("ci_user_suffix_dot", _U + _CI_USER + ".bak"),
            ("ci_user_win_drive", "C:" + _WU + _CI_USER),
            ("ci_user_linux_home", _H + _CI_USER),
            ("ci_user_file_uri", _FILE + _U + _CI_USER),
            ("ci_user_volumes", _VOL + "Disk" + _U + _CI_USER),
            ("ci_user_sys_vol", _SV + _U + _CI_USER),
            ("ci_user_dotdot_escape", _U + _CI_USER + "/../" + _ALICE),
            ("ci_user_dotdot_end", _U + _CI_USER + "/.."),
            ("posix_upper_users", "/USERS/" + _ALICE),
            ("posix_upper_home", "/HOME/" + _BOB),
            ("volumes_lower_case", "/volumes/Disk/users/" + _ALICE),
            ("sys_vol_lower_case", "/system/volumes/data/users/" + _ALICE),
            ("private_lower_case", "/private/users/" + _ALICE),
            ("diff_del_line", "-" + _U + _ALICE + "/f"),
            ("diff_del_ansi", "\x1b[31m-" + _U + _ALICE + "/f\x1b[0m"),
            ("private_users", "/private" + _U + _ALICE + "/f"),
            ("private_home", "/private" + _H + _ALICE + "/f"),
            ("mnt_drive", "/mnt/c" + _U + _ALICE + "/f"),
            ("cygdrive", "/cygdrive/c" + _U + _ALICE + "/f"),
            ("file_private", _FILE + "/private" + _U + _ALICE + "/f"),
            ("file_mnt", _FILE + "/mnt/c" + _U + _ALICE + "/f"),
            ("file_wsl_dollar", _FILE + "wsl$/Ubuntu" + _H + _ALICE + "/f"),
            ("file_wsl_localhost", _FILE + "wsl.localhost/Ubuntu" + _H + _ALICE + "/f"),
            ("file_bs_server", _FILE + "server" + _WU + _ALICE),
            ("file_bs_admin", _FILE + "server\\c$" + _WU + _ALICE),
            ("file_bs_wsl_dollar", _FILE + "wsl$\\Ubuntu" + _WH + _ALICE),
            ("file_bs_wsl_localhost", _FILE + "wsl.localhost\\Ubuntu" + _WH + _ALICE),
            ("volumes_long_name", _VOL + ("V" * 120) + _U + _ALICE),
            ("fwd_slash_unc", "//server" + _U + _ALICE + "/f"),
            ("fwd_wsl_dollar", "//wsl$/Ubuntu" + _H + _ALICE + "/f"),
            ("fwd_wsl_localhost", "//wsl.localhost/Ubuntu" + _U + _ALICE + "/f"),
            ("fwd_nt_unc", "//?/UNC/server" + _U + _ALICE + "/f"),
            ("fwd_dot_unc_admin", "//./UNC/server/c$" + _U + _ALICE + "/f"),
            ("fwd_globalroot_unc", "//./GLOBALROOT/??/UNC/server" + _U + _ALICE + "/f"),
            ("fwd_q_globalroot_unc", "//?/GLOBALROOT/??/UNC/server" + _H + _ALICE + "/f"),
            ("fwd_device_unc", "//./Device/server" + _U + _ALICE + "/f"),
            ("nt_globalroot_unc", "\\\\.\\GLOBALROOT\\??\\UNC\\server" + _WU + _ALICE + "\\f"),
            ("nt_device_unc", "\\\\.\\Device\\server" + _WU + _ALICE + "\\f"),
            ("win_drive_dot", "C:." + _WU + _ALICE + "\\f"),
            ("win_drive_bar", "C|" + _WU + _ALICE + "\\f"),
            ("dot_user_posix", _U + "." + _ALICE + "/f"),
            ("dot_user_win", "C:" + _WU + "." + _ALICE),
            ("dash_user_posix", _U + "-" + _ALICE + "/f"),
            ("url_query_win_bs", "https://example.edu/upload?local=C:" + _WU + _ALICE),
            ("url_paren_win_bs", "https://example.edu(C:" + _WU + _ALICE + ")"),
            ("mailto_paren_win_bs", "mailto:ops@example.edu(C:" + _WU + _ALICE + ")"),
            ("url_open_paren", "https://example.edu(" + _U + _ALICE + ")"),
            ("url_open_bracket", "https://example.edu[" + _U + _ALICE + "]"),
            ("url_ipv6_open_bracket", "https://[::1][" + _U + _ALICE + "]"),
            ("url_userinfo_open_bracket", "https://git@[" + _U + _ALICE + "]"),
            ("url_open_brace", "https://example.edu{" + _U + _ALICE + "}"),
            ("json_formfeed", json.dumps("\f" + _U + _ALICE)),
            ("json_backspace", json.dumps("\b" + _U + _ALICE)),
            ("json_url_formfeed", json.dumps("https://example.edu\f" + _U + _ALICE)),
            ("wsl_dollar", "\\\\wsl$\\Ubuntu" + _WH + _BOB),
            ("wsl_localhost", "\\\\wsl.localhost\\Ubuntu" + _WH + _BOB),
            ("wsl_localhost_upper", "\\\\WSL.LOCALHOST\\Debian\\USERS\\" + _ALICE),
            ("json_win_drive", json.dumps("C:" + _WU + "nancy")),
            ("json_escaped_slashes", r"\/" + "Users" + r"\/" + _ALICE),
            ("json_unc", json.dumps("\\\\server" + _WU + _ALICE)),
            ("json_wsl", json.dumps("\\\\wsl$\\Ubuntu" + _WH + _BOB)),
            ("url_breakout_space", "https://example.edu " + _U + _ALICE),
            ("url_breakout_quote", '"https://example.edu" "' + _U + _ALICE + '"'),
            ("url_breakout_pipe", "https://example.edu|" + _U + _ALICE),
            ("url_breakout_angle", "<https://example.edu>" + _U + _ALICE),
            ("url_breakout_tick", "`https://example.edu`" + _U + _ALICE),
            ("url_breakout_paren", "(https://example.edu)" + _U + _ALICE),
            ("url_breakout_md_link", "[link](https://example.edu)" + _U + _ALICE),
            ("url_breakout_comma", "https://example.edu," + _U + _ALICE),
            ("url_breakout_semi", "https://example.edu;" + _U + _ALICE),
            ("url_breakout_comma_file", "https://example.edu," + _FILE + _U + _ALICE),
            ("url_breakout_comma_win", "https://example.edu,C:" + _WU + _ALICE),
            ("url_breakout_paren_win", "(https://example.edu)C:" + _WU + _ALICE),
            ("url_breakout_paren_file", "(https://example.edu)" + _FILE + _U + _ALICE),
            ("url_breakout_bracket", "[https://example.edu]" + _U + _ALICE),
            ("url_breakout_brace", "{https://example.edu}" + _U + _ALICE),
            ("url_breakout_json_nl", json.dumps("https://example.edu\n" + _U + _ALICE)),
            ("url_breakout_json_tab", json.dumps("https://example.edu\t" + _H + _BOB)),
            ("url_breakout_json_cr", json.dumps("https://example.edu\r" + _U + _ALICE)),
            ("url_breakout_json_quote", '"https://example.edu\\"' + _U + _ALICE + '"'),
            ("env_assign", "HOME=" + _U + _ALICE),
        ]
        want = ["home-directory path at p.txt:1 (use a relative path or an environment variable)"]
        for label, text in positives:
            with self.subTest(label=label):
                self.assertTrue(scan.has_home_path(text), text)
                self.assertEqual(scan.scan_text("p.txt", text), want)

    def test_benign_urls_and_relative_paths_not_flagged(self):
        negatives = [
            ("https", "https://example.edu" + _U + _ALICE),
            ("http", "http://example.edu" + _H + _BOB),
            ("ftp", "ftp://files.example.edu" + _U + _ALICE),
            ("ssh", "ssh://git.example.edu" + _H + _BOB),
            ("ws", "ws://localhost:8080" + _U + _ALICE),
            ("wss", "wss://example.edu" + _H + _BOB),
            ("git", "git://example.edu" + _H + _BOB),
            ("mailto", "mailto:person@example.edu" + _U + _ALICE),
            ("ipv6_proto_rel", "//[2001:db8::1]" + _U + _ALICE),
            ("ipv6_port", "//[::1]:8080" + _H + _BOB),
            ("ipv6_https", "https://[2001:db8::1]" + _U + _ALICE),
            ("ipv6_http", "http://[::1]" + _H + _BOB),
            ("ipv6_http_query", "http://[::1]:8080/login?next=" + _H + _BOB),
            ("ipv6_ws_query", "ws://[::1]:8080/api?path=" + _U + _ALICE),
            ("ipv6_ssh_userinfo", "ssh://git@[2001:db8::1]" + _H + _BOB),
            ("ipv6_ansi_https", "\x1b[34mhttps://[::1]" + _U + _ALICE + "\x1b[0m"),
            ("json_two_urls", json.dumps("https://example.edu" + _U + _ALICE + "\nhttps://example.org" + _H + _BOB)),
            ("json_dash_url", json.dumps("https://example.edu" + _U + _ALICE + "\n-https://example.org" + _H + _BOB)),
            ("json_escaped_https", "https:" + r"\/\/" + "example.edu" + r"\/" + "Users" + r"\/" + _ALICE),
            ("rel_users", "foo" + _U + _ALICE),
            ("rel_home", "a" + _H + _BOB),
            ("rel_src_home", "src" + _H + "index.tsx"),
            ("rel_app_users", "app/" + "users/" + "profile"),
            ("rest_lower_users", "/" + "users/" + "profile"),
            ("ansi_url_home_query", "\x1b[34mhttps://example.edu/login?redirect=" + _H + "dashboard\x1b[0m"),
            ("ansi_url_users_query", "\x1b[34mhttps://example.edu/docs?path=" + _U + _ALICE + "\x1b[0m"),
            ("ansi_url_dash_users", "\x1b[34mhttps://example.edu/v1-" + _U + _ALICE + "\x1b[0m"),
            ("ansi_mailto_home_query", "\x1b[34mmailto:ops@example.edu?subject=" + _H + "help\x1b[0m"),
            ("dot_rel", "." + _U + _ALICE),
            ("tilde_rel", "~" + _U + _ALICE),
            ("shell_var", _U + "$USER/repo"),
            ("dot_only", _U + "."),
            ("dotdot_only", _U + ".."),
            ("dot_slash", _U + "./" + _ALICE),
            ("file_uri_non_home", _FILE + "/etc/hosts"),
            ("file_uri_repo", _FILE + "/repo/web/src/app.mjs"),
            ("ci_service_account_root", _U + _CI_USER),
            ("ci_service_account_subpath", _U + _CI_USER + "/stage-macos.sh"),
        ]
        for label, text in negatives:
            with self.subTest(label=label):
                self.assertFalse(scan.has_home_path(text), text)
                self.assertEqual(scan.scan_text("p.txt", text), [])


class NormalizationSinglePass(unittest.TestCase):
    def test_ansi_invisibles_and_one_layer_encodings(self):
        key_cases = [
            ("csi_sgr", "AK\x1b[31mIA\x1b[0m" + _AWS[4:]),
            ("c1_csi", "AK\x9b31mIA" + _AWS[4:]),
            ("osc_bel", "AK\x1b]8;;https://example.edu\x07IA" + _AWS[4:]),
            ("osc_st", "AK\x1b]0;title\x1b\\IA" + _AWS[4:]),
            ("zwsp", "AK\u200bIA\ufeff" + _AWS[4:]),
            ("soft_hyphen", "AK\u00adIA\u2060" + _AWS[4:]),
            ("percent", "%41KIA" + _AWS[4:]),
            ("hex_esc", r"\x41KIA" + _AWS[4:]),
            ("unicode_esc", r"\u0041KIA" + _AWS[4:]),
            ("json_ansi", r"AK\u001b[31mIA" + _AWS[4:]),
        ]
        for label, text in key_cases:
            with self.subTest(kind="key", label=label):
                self.assertEqual(scan.scan_text("n.txt", text), ["key shape at n.txt:1"])

        path_cases = [
            ("csi_wrap", "\x1b[32m" + _U + _ALICE + "\x1b[0m"),
            ("csi_breakout", "https://example.edu\x1b[0m" + _U + _ALICE),
            ("osc_bel", _U + "\x1b]0;x\x07" + _ALICE),
            ("zwsp", _U + "\u200b" + _ALICE),
            ("percent_path", "%2F" + "Users" + "%2F" + _ALICE),
            ("percent_breakout", "https://example.edu%0a" + _U + _ALICE),
            ("hex_path", r"\x2f" + "Users" + r"\x2f" + _ALICE),
            ("unicode_path", r"\u002f" + "home" + r"\u002f" + _BOB),
        ]
        want = ["home-directory path at n.txt:1 (use a relative path or an environment variable)"]
        for label, text in path_cases:
            with self.subTest(kind="path", label=label):
                self.assertEqual(scan.scan_text("n.txt", text), want)

    def test_synthetic_two_layer_encoding_out_of_scope(self):
        # Single-pass guarantee (Founder Ruling G0 / #3876): double-percent is NOT decoded twice.
        doubled = "%252F" + "Users" + "%252F" + _ALICE
        self.assertEqual(scan.scan_text("n.txt", doubled), [])


class Shown959AndDecide(unittest.TestCase):
    def test_shown_redacts_home_paths_and_keys_and_escapes_html_and_commands(self):
        self.assertEqual(scan.shown(_U + _ALICE), "[redacted home-directory path]")
        self.assertEqual(scan.shown(f"{_AWS} {_U}{_ALICE}"), "[redacted home-directory path]")
        # Post-KEYS.sub home-path check: raw key glued before a home root becomes [redacted]/<root>/<user>.
        self.assertEqual(scan.shown("foo" + _AWS + _U + _ALICE), "[redacted home-directory path]")
        # Raw key redaction preserves benign %20 context.
        self.assertEqual(scan.shown("ok %20 " + _AWS), "ok %20 [redacted]")
        # Key-swap protection: obfuscated key alongside raw key (or containing an inner raw key) redacts completely.
        self.assertEqual(scan.shown(f"ok {_AWS} and AK\x1b[31mIA{_AWS[4:]}"), "[redacted]")
        self.assertEqual(scan.shown(f"ok {_AWS} and %41KIA{_AWS[4:]}"), "[redacted]")
        for obfuscator in ("\u200b", "%41"):
            outer = _ANT_API[:20] + _AWS + _ANT_API[40:-1] + (obfuscator + "A" if obfuscator == "\u200b" else obfuscator)
            self.assertEqual(scan.shown(outer), "[redacted]")
            self.assertNotIn(_ANT_API[:20], scan.shown(outer))
        # Line B HTML protection and runner command escaping preserved.
        self.assertEqual(scan.shown("<a href=x>hi</a>"), "\\x3ca href=x\\x3ehi\\x3c/a\\x3e")
        self.assertNotIn("##[", scan.shown("x##[error]y"))
        self.assertEqual(scan.shown("a|b`c\\d\ne"), "a\\x7cb\\x60c\\x5cd\\x0ae")
        # ANSI SGR-colored benign URLs and RFC 3986 IPv6 URLs are escaped, NOT destructively redacted.
        for benign in (
            "\x1b[34mhttps://example.edu/login?redirect=" + _H + "dashboard\x1b[0m",
            "\x1b[34mhttps://example.edu/docs?path=" + _U + _ALICE + "\x1b[0m",
            "\x1b[34mhttps://example.edu/v1-" + _U + _ALICE + "\x1b[0m",
            "\x1b[34mmailto:ops@example.edu?subject=" + _H + "help\x1b[0m",
            "https://[2001:db8::1]" + _U + _ALICE,
            "http://[::1]" + _H + _BOB,
            "http://[::1]:8080/login?next=" + _H + _BOB,
            "ws://[::1]:8080/api?path=" + _U + _ALICE,
            "ssh://git@[2001:db8::1]" + _H + _BOB,
            "\x1b[34mhttps://[::1]" + _U + _ALICE + "\x1b[0m",
        ):
            self.assertNotEqual(scan.shown(benign), "[redacted home-directory path]", benign)

    def test_decide_attack_redacts_secrets_and_home_paths_in_status_description(self):
        sha = "0" * 40
        url = f"https://api.github.com/repos/o/r/statuses/{sha}"
        for bad, expected in ((f"leaked {_AWS}", "[redacted]"),
                              (f"at {_U}{_ALICE}/f", "[redacted home-directory path]")):
            entry = {"context": "attack", "state": "failure", "description": bad,
                     "creator": {"login": "reviewer"}, "url": url}
            passes, words = decide.attack(True, False, [entry], ("", True), sha)
            self.assertFalse(passes)
            self.assertIn(expected, words)
            self.assertNotIn(_AWS, words)
            self.assertNotIn(_ALICE, words)


class ScanChangeSafety(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = os.path.realpath(self._tmp.name)

    def _put(self, rel, data):
        full = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        mode = "wb" if isinstance(data, bytes) else "w"
        kw = {} if isinstance(data, bytes) else {"encoding": "utf-8"}
        with open(full, mode, **kw) as fh:
            fh.write(data)
        return full

    def test_simultaneous_key_and_home_path_never_leaked(self):
        self._put("both.txt", f"{_AWS} {_U}{_ALICE}\n")
        findings = scan.scan_change(self.dir, [("A", "both.txt")])
        self.assertEqual(findings, [
            "key shape at both.txt:1",
            "home-directory path at both.txt:1 (use a relative path or an environment variable)",
        ])
        joined = "\n".join(findings)
        self.assertNotIn(_AWS, joined)
        self.assertNotIn(_ALICE, joined)

        # Simultaneous key + home path in the filename itself (status D so no disk file needed).
        bad_name = _U + _ALICE + "/" + _AWS + ".txt"
        name_findings = scan.scan_change(self.dir, [("D", bad_name)])
        self.assertEqual(name_findings, [
            "key shape at the name of changed path 1 of 1:1",
            "home-directory path at the name of changed path 1 of 1:1 (use a relative path or an environment variable)",
        ])
        self.assertNotIn(_AWS, "\n".join(name_findings))
        self.assertNotIn(_ALICE, "\n".join(name_findings))

        # Raw key alone in filename redacts the key in label; commit messages flag both shapes too.
        key_name = _AWS + ".txt"
        self._put(key_name, "clean\n")
        kf = scan.scan_change(self.dir, [("A", key_name)], [f"msg {_U}{_ALICE}"])
        self.assertEqual(kf, [
            "key shape at the name of '[redacted].txt':1",
            "home-directory path at commit message 1:1 (use a relative path or an environment variable)",
        ])
        self.assertNotIn(_AWS, "\n".join(kf))
        self.assertNotIn(_ALICE, "\n".join(kf))

        # Obfuscated outer key with incidental inner AWS key in filename never leaks outer key prefix.
        for obfuscator in ("\u200bA", "%41"):
            outer = _ANT_API[:20] + _AWS + _ANT_API[40:-1] + obfuscator
            of = scan.scan_change(self.dir, [("D", outer + ".txt")])
            self.assertEqual(of, ["key shape at the name of changed path 1 of 1:1"])
            self.assertNotIn(_ANT_API[:20], "\n".join(of))

    def test_unreadable_file_reports_finding(self):
        full = self._put("locked.txt", "clean\n")
        os.chmod(full, 0o000)
        self.addCleanup(os.chmod, full, 0o600)
        if os.geteuid() != 0:
            self.assertEqual(
                scan.scan_change(self.dir, [("A", "locked.txt")]),
                ["could not read file contents (changed path 1 of 1)"],
            )
        # Also exercise via mocked OSError so it is covered regardless of uid.
        real_open = os.open

        def deny_leaf(path, *args, **kwargs):
            if path == "locked.txt":
                raise PermissionError("denied")
            return real_open(path, *args, **kwargs)

        with patch("os.open", side_effect=deny_leaf):
            self.assertEqual(
                scan.scan_change(self.dir, [("A", "locked.txt")]),
                ["could not read file contents (changed path 1 of 1)"],
            )

    def test_component_nofollow_blocks_dir_symlinks_traversal_unreadable_parent_and_loops(self):
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        outside_secret = os.path.join(outside.name, "secret.txt")
        with open(outside_secret, "w", encoding="utf-8") as fh:
            fh.write(_AWS + "\n")

        # 1. Intermediate directory symlink into WALL-FOUNDER his dir (regular file & inner symlink).
        self._put("his_dir/private.md", _AWS + "\n")
        os.symlink(_U + _ALICE + "/target", os.path.join(self.dir, "his_dir", "inner_link"))
        os.symlink("his_dir", os.path.join(self.dir, "alias_dir"))
        his = lambda p: p == "his_dir" or p.startswith("his_dir/")  # noqa: E731
        with patch("os.readlink", side_effect=AssertionError("must not readlink inside his")):
            for rel in ("alias_dir/private.md", "alias_dir/inner_link"):
                self.assertEqual(
                    scan.scan_change(self.dir, [("A", rel)], his=his),
                    ["could not read file contents (changed path 1 of 1)"],
                )

        # 2. Intermediate directory symlink escaping tree.
        os.symlink(outside.name, os.path.join(self.dir, "escape_dir"))
        self.assertEqual(
            scan.scan_change(self.dir, [("A", "escape_dir/secret.txt")]),
            ["could not read file contents (changed path 1 of 1)"],
        )

        # 3. Relative '..' and absolute path traversal rejected without touching disk.
        self._put("sub/clean.txt", "ok\n")
        for bad in ("sub/../his_dir/private.md", "../outside/secret.txt", outside_secret):
            with patch("os.open", side_effect=AssertionError("must not open traversal path")):
                self.assertEqual(
                    scan.scan_change(self.dir, [("A", bad)], his=his),
                    ["could not read file contents (changed path 1 of 1)"],
                )

        # 4. Unreadable parent directory and intermediate symlink loop.
        locked_dir = os.path.join(self.dir, "locked_dir")
        self._put("locked_dir/secret.txt", _AWS + "\n")
        os.chmod(locked_dir, 0o000)
        self.addCleanup(os.chmod, locked_dir, 0o700)
        if os.geteuid() != 0:
            self.assertEqual(
                scan.scan_change(self.dir, [("A", "locked_dir/secret.txt")]),
                ["could not read file contents (changed path 1 of 1)"],
            )
        real_open = os.open

        def deny_parent(path, *args, **kwargs):
            if path == "locked_dir":
                raise PermissionError("denied")
            return real_open(path, *args, **kwargs)

        with patch("os.open", side_effect=deny_parent):
            self.assertEqual(
                scan.scan_change(self.dir, [("A", "locked_dir/secret.txt")]),
                ["could not read file contents (changed path 1 of 1)"],
            )
        os.symlink("loop_dir", os.path.join(self.dir, "loop_dir"))
        self.assertEqual(
            scan.scan_change(self.dir, [("A", "loop_dir/secret.txt")]),
            ["could not read file contents (changed path 1 of 1)"],
        )

    def test_symlink_readlink_only_never_follows_and_flags_bad_targets(self):
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        secret_file = os.path.join(outside.name, "secret.txt")
        with open(secret_file, "w", encoding="utf-8") as fh:
            fh.write(_AWS + "\n")
        os.symlink(os.path.relpath(secret_file, self.dir), os.path.join(self.dir, "safe_link"))
        os.symlink(_U + _ALICE + "/dotfile", os.path.join(self.dir, "home_link"))
        os.symlink("missing-" + _AWS, os.path.join(self.dir, "broken_key_link"))
        os.symlink("nonexistent_clean_target", os.path.join(self.dir, "broken_clean_link"))

        with patch("builtins.open", side_effect=AssertionError("must never open symlink targets")):
            self.assertEqual(scan.scan_change(self.dir, [("A", "safe_link")]), [])
            self.assertEqual(
                scan.scan_change(self.dir, [("A", "home_link")]),
                ["home-directory path at the symlink target of home_link:1 (use a relative path or an environment variable)"],
            )
            self.assertEqual(
                scan.scan_change(self.dir, [("A", "broken_key_link")]),
                ["key shape at the symlink target of broken_key_link:1"],
            )
            self.assertEqual(scan.scan_change(self.dir, [("A", "broken_clean_link")]), [])

        with patch("os.readlink", side_effect=OSError("unreadable link")):
            self.assertEqual(
                scan.scan_change(self.dir, [("A", "safe_link")]),
                ["could not read symlink target (changed path 1 of 1)"],
            )

    def test_wall_founder_his_never_accessed_and_no_walled_export(self):
        self.assertFalse(hasattr(scan, "walled") or hasattr(scan, "WALLED"))
        self._put("sheets/private.md", f"{_AWS}\n{_U}{_ALICE}\n")
        with (patch("builtins.open", side_effect=AssertionError("must not open his path")),
              patch("os.open", side_effect=AssertionError("must not os.open his path")),
              patch("os.lstat", side_effect=AssertionError("must not lstat his path")),
              patch("os.readlink", side_effect=AssertionError("must not readlink his path"))):
            self.assertEqual(
                scan.scan_change(self.dir, [("M", "sheets/private.md")], his=lambda p: p.startswith("sheets/")),
                [],
            )

    def test_fifo_non_blocking_and_invalid_utf8_binary_handled(self):
        fifo = os.path.join(self.dir, "pipe.fifo")
        os.mkfifo(fifo)
        self.assertTrue(stat.S_ISFIFO(os.lstat(fifo).st_mode))
        self.assertEqual(scan.scan_change(self.dir, [("A", "pipe.fifo")]), [])

        self._put("bin.dat", b"\xff\xfe\x80\x81" + _AWS.encode("ascii") + b"\x80\n")
        self.assertEqual(scan.scan_change(self.dir, [("A", "bin.dat")]), ["key shape at bin.dat:1"])


class WholeRepoAndScaling(unittest.TestCase):
    def test_self_scan_and_whole_repo_zero_false_positives(self):
        for rel in ("road/scan.py", "road/test_scan_762_767.py"):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                self.assertEqual(scan.scan_text(rel, fh.read()), [], rel)

        path_map = tier.load_map()
        tracked = [
            os.fsdecode(p)
            for p in subprocess.check_output(["git", "-C", ROOT, "ls-files", "-z"]).split(b"\0")
            if p
        ]
        self.assertGreater(len(tracked), 500)
        findings = []
        for rel in tracked:
            if tier.classify(rel, path_map)[0] == "WALL-FOUNDER":
                continue
            full = os.path.join(ROOT, rel)
            if os.path.islink(full) or not os.path.isfile(full):
                continue
            with open(full, encoding="utf-8", errors="replace") as fh:
                findings.extend(scan.scan_text(rel, fh.read()))
        self.assertEqual(findings, [])

    def test_64kb_adversarial_inputs_linear_time(self):
        """Each text costs in proportion to its length, whole or in pieces, and little CPU (road/clocks.py)."""
        def of(unit):
            return lambda n: (unit * (n // len(unit) + 1))[:n]

        url = "https://example.edu" + _U + _ALICE
        payloads = {
            "backslashes": of("\\"),
            "slashes": of("/"),
            "urls": of(url + " "),
            "ansi": of("\x1b[31mabc\x1b[0m"),
            "unclosed_osc": of("\x1b]8;;hello"),
            "percent": of("%2f" + "Users" + "%20"),
            "json_esc": of(r"\\" + "Users" + r"\\" + _ALICE + r"\n"),
            "file_slashes": lambda n: _FILE + "/" * (n - len(_FILE)),
            # the same runs in a line that names a home folder: without the word no home-path pattern is searched at all
            "slashes_and_the_word": lambda n: "/" * (n - 5) + " home",
            "file_slashes_and_the_word": lambda n: _FILE + "/" * (n - len(_FILE) - 5) + " home",
            "backslashes_and_the_word": lambda n: "c:" + "\\" * (n - 7) + " home",
            "csi_url_flood": lambda n: "\x1b[34m" * (n // 5 - 20) + url + " " * (n % 5),  # another text for each n
            "ipv6_url_flood": of("https://a@[2001:db8::1]" + _U + _ALICE + " "),
            "userinfo_at_flood": of("https://a@"),
        }

        def clean(text):
            return lambda: self.assertEqual(scan.scan_text("stress", text), [])

        for name, text in payloads.items():
            with self.subTest(name=name):
                self.assertLessEqual(len(text(65536)), 65536)
                clocks.check_growth(self, lambda n: clean(text(n)), 65536, name)


if __name__ == "__main__":
    unittest.main()
