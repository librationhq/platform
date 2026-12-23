#!/usr/bin/env python3
"""Tests for road/scan.py (#762 home-directory paths, #767 vendor credentials, #959 shown(), O(N) invariants).

All fixture keys and personal paths are assembled dynamically so this file stays scan-clean.
Standard library only; runs on Python 3.12+ and Python 3.14."""
import os, subprocess, sys, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import scan  # noqa: E402
import tier  # noqa: E402

# Dynamic builders so no literal key or personal path appears in source text.
_U = "Us" + "ers"
_SERS = "se" + "rs"
_H = "ho" + "me"
_ME = "m" + "e"
_ESC = chr(0x1B)
_CSI8 = chr(0x9B)
_TAIL16 = "ABCDEFGH" + "IJKLMNOP"
_AWS = "AK" + "IA" + _TAIL16
_PEM = "-----BE" + "GIN RSA PRI" + "VATE KEY-----"
_GH = "gh" + "p_" + "A" * 36
_SLACK = "xo" + "xb-" + "1234567890-abc"
_SK = "s" + "k-" + "a" * 34
_GAPI = "AI" + "za" + "B" * 35
_OAI_MID = "T3Bl" + "bkFJ"
_ANT_PFX = "sk-" + "ant-"


def _u(name="alice", sep="/", prefix="/"):
    return f"{prefix}{_U}{sep}{name}"


def _h(name="alice", sep="/", prefix="/"):
    return f"{prefix}{_H}{sep}{name}"


def _oai(kind="proj", left=74, right=74):
    return f"sk-{kind}-{'a' * left}{_OAI_MID}{'b' * right}"


def _ant_api(kind="api03", body=93, tail="AA"):
    return f"{_ANT_PFX}{kind}-{'c' * body}{tail}"


def _ant_oat(body=67):
    return f"{_ANT_PFX}oat01-{'d' * body}"


class Scan767VendorKeysTests(unittest.TestCase):
    def test_positive_original_and_vendor_key_shapes(self):
        positives = [
            _AWS, _PEM, _GH, _SLACK, _SK, _GAPI,
            _oai("proj", 74, 74), _oai("svcacct", 58, 58), _oai("service", 74, 58), _oai("admin", 58, 74),
            _ant_api("api03", 93, "AA"), _ant_api("admin01", 93, "AA"),
            _ant_oat(67), _ant_oat(85),
        ]
        for token in positives:
            with self.subTest(prefix=token[:12], length=len(token)):
                self.assertIsNotNone(scan.KEYS.search(token))
                self.assertEqual(scan.scan_text("f.txt", f"val = {token}"), ["key shape at f.txt:1"])

    def test_negative_vendor_key_boundaries(self):
        negatives = [
            _oai("proj", 73, 74),
            _oai("proj", 74, 75),  # trailing word char rejected by negative lookahead
            _oai("proj", 57, 58),
            f"sk-proj-{'a' * 74}NOTMARK{'b' * 74}",
            f"sk-other-{'a' * 74}{_OAI_MID}{'b' * 74}",
            _ant_api("api03", 92, "AA"),
            _ant_api("api03", 93, "AAA"),  # trailing char rejected by negative lookahead
            _ant_api("api03", 93, "AB"),
            _ant_api("api02", 93, "AA"),
            _ant_oat(66),
        ]
        for token in negatives:
            with self.subTest(prefix=token[:14], length=len(token)):
                self.assertIsNone(scan.KEYS.search(token))
                self.assertEqual(scan.scan_text("f.txt", token), [])

    def test_obfuscated_keys_detected(self):
        obfuscated = [
            "AK" + _ESC + "[31mIA" + _TAIL16,
            f"{_ANT_PFX}\u200bapi03-{'c' * 93}AA",
            chr(0xFF21) + "K" + "IA" + _TAIL16,
            "AK" + "%49" + "A" + _TAIL16,
            "AK" + "\\x49" + "A" + _TAIL16,
            "AK" + "\\u0049" + "A" + _TAIL16,
            "sk-pr" + "\\x6f" + f"j-{'a' * 58}{_OAI_MID}{'b' * 58}",
        ]
        for sample in obfuscated:
            with self.subTest(sample=repr(sample[:24])):
                self.assertEqual(scan.scan_text("obf.txt", sample), ["key shape at obf.txt:1"])
                self.assertEqual(scan.shown(sample), "[redacted]")

    def test_path_label_redaction_and_combined_home_and_key(self):
        with tempfile.TemporaryDirectory() as td:
            # Plain key in filename -> label replaces key with [redacted]
            p_plain = f"dir/{_AWS}.txt"
            (Path(td) / "dir").mkdir()
            (Path(td) / p_plain).write_text("clean\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", p_plain)])
            self.assertEqual(got, ["key shape at the name of 'dir/[redacted].txt':1"])
            self.assertNotIn(_AWS, " ".join(got))

            # Obfuscated key in filename -> label uses changed path k of N
            p_obf = "dir/" + "AK" + "%49" + "A" + _TAIL16 + ".txt"
            (Path(td) / p_obf).write_text("clean\n", encoding="utf-8")
            got_obf = scan.scan_change(td, [("A", p_obf)])
            self.assertEqual(got_obf, ["key shape at changed path 1 of 1:1"])
            self.assertNotIn(_TAIL16, " ".join(got_obf))

            # Home path + key in filename -> label uses changed path k of N, both findings reported, neither echoed
            p_both = f"C:\\{_U}\\alice\\{_AWS}.txt"
            got_both = scan.scan_change(td, [("A", p_both)])
            self.assertEqual(got_both, [
                "key shape at changed path 1 of 1:1",
                "home-directory path at changed path 1 of 1:1 (use a relative path or an environment variable)",
            ])
            self.assertNotIn(_AWS, " ".join(got_both))
            self.assertNotIn("alice", " ".join(got_both))

            # shown() redacts combined home-path + key without leaking either
            shown_both = scan.shown(f"{_u('alice')} {_AWS}")
            self.assertEqual(shown_both, "[redacted home-directory path]")
            self.assertEqual(scan.shown(f"ok {_AWS} end"), "ok [redacted] end")
            self.assertEqual(scan.shown(f"{_AWS} " + "AK" + "\\x49" + "A" + _TAIL16), "[redacted]")


class Scan762HomePathsAndContractTests(unittest.TestCase):
    def test_core_home_paths_macos_linux_windows_json_and_uris(self):
        positives = [
            _u("alice"),
            _u("alice", prefix="//"),
            _u(".hidden"),
            "/private" + _u("alice"),
            "/System/Volumes/Data" + _u("alice"),
            "/Volumes/MacintoshHD" + _u("alice"),
            _h("alice"),
            "/var" + _h("alice"),
            "/mnt/c" + _u("alice"),
            "/cygdrive/c" + _u("alice"),
            _u("alice", sep="\\", prefix="C:\\"),
            _u("alice", sep="/", prefix="c:/"),
            _u("alice", sep="\\", prefix="C:"),
            _u("alice", sep="\\", prefix="C|"),
            _u("alice", sep="\\", prefix="C:.\\"),
            _u("alice", sep="\\", prefix="\\\\?\\C:\\"),
            _u("alice", sep="\\", prefix="\\\\.\\C:\\"),
            f'"path": "C:\\\\{_U}\\\\alice\\\\proj"',
            f'"path": "C:\\\\\\\\{_U}\\\\\\\\alice"',
            "file://" + _u("alice"),
            "FILE://localhost" + _u("alice"),
            "file://host.local" + _h("alice"),
            "file:///C:" + _u("alice"),
            "file:///mnt/c" + _u("alice"),
            # Public runner lookalikes MUST be refused (zero CI-runner masking)
            _u("runner") + "/work",
            _h("runner") + "/work/repo",
            _u("libration-ci2") + "/work",
            _u("libration-ci", sep="\\", prefix="C:\\"),
        ]
        for sample in positives:
            with self.subTest(sample=sample):
                self.assertTrue(scan.has_home_path(sample), sample)

    def test_allowed_near_neighbors(self):
        allowed = [
            _u("libration-ci") + "/work",
            f"/{_U}/$account",
            "~/example.txt",
            "(~prompt/4 tokens)",
            "file:///etc/hosts",
            "file://{repo}",
            "zz-" + _h("notes", prefix=""),
            "https://example.com" + _u("alice"),
            "http://example.com" + _h("bob"),
            "prefix" + _u("alice"),
            f"C:\\{_U}\\$USER",
        ]
        for sample in allowed:
            with self.subTest(sample=sample):
                self.assertFalse(scan.has_home_path(sample), sample)

    def test_symlinks_readlink_only_and_never_followed(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "secret.txt").write_text(_AWS + "\n" + _u("alice") + "\n", encoding="utf-8")
            os.symlink("secret.txt", root / "rel_link")
            os.symlink(_u("alice") + "/doc.txt", root / "home_link")
            os.symlink(f"../{_AWS}", root / "key_link")
            os.symlink("bad\x07target", root / "ctrl_link")

            self.assertEqual(scan.scan_change(td, [("A", "rel_link")]), [])
            self.assertEqual(
                scan.scan_change(td, [("A", "home_link")]),
                ["home-directory path at symlink target of home_link:1 (use a relative path or an environment variable)"],
            )
            self.assertEqual(
                scan.scan_change(td, [("A", "key_link")]),
                ["key shape at symlink target of key_link:1"],
            )
            self.assertEqual(
                scan.scan_change(td, [("A", "ctrl_link")]),
                ["control character in symlink target of ctrl_link"],
            )
            # Deleted symlink is not readlinked
            self.assertEqual(scan.scan_change(td, [("D", "home_link")]), [])

    def test_wall_founder_his_never_opened_readlinked_or_stated(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "sheets").mkdir()
            (root / "sheets" / "private.md").write_text(_AWS + "\n" + _u("alice") + "\n", encoding="utf-8")
            os.symlink(_u("alice"), root / "sheets" / "link")
            with patch("builtins.open", side_effect=AssertionError("must not open his path")), \
                 patch("os.readlink", side_effect=AssertionError("must not readlink his path")), \
                 patch("os.path.islink", side_effect=AssertionError("must not stat his path")), \
                 patch("os.path.isfile", side_effect=AssertionError("must not stat his path")):
                self.assertEqual(
                    scan.scan_change(td, [("M", "sheets/private.md"), ("A", "sheets/link")], his=lambda p: True),
                    [],
                )

    def test_959_shown_regression_and_no_walled_exports(self):
        self.assertFalse(hasattr(scan, "walled") or hasattr(scan, "WALLED"))
        self.assertNotIn("<", scan.shown("<a href='x'>founder</a>", ""))
        self.assertNotIn(">", scan.shown("x>y", ""))
        self.assertEqual(scan.shown("a##[cmd]b"), "a#\\x23[cmd]b")
        self.assertEqual(scan.shown("a##[cmd]b", ""), "a#\\x23[cmd]b")
        self.assertEqual(scan.shown("\u2028\udcff\x85é ok"), "\\u2028\\udcff\\x85é ok")
        self.assertEqual(scan.shown(_u("alice")), "[redacted home-directory path]")


class ScanAdversarialWitnessesTests(unittest.TestCase):
    def test_redos_linear_scaling_under_50ms_at_n6000(self):
        n = 6000
        payloads = [
            "/." * (n // 2),
            "/?a" * (n // 3),
            "/??a" * (n // 4),
            "\t\\t" * (n // 3),
            "\x07\\a" * (n // 3),
            "https://" + "a" * n + "\\",
            "file://" + "a" * n + "/etc/hosts",
            "\x1b[" * (n // 2),
            "\x1b]" * (n // 2),
            "\x1bP" * (n // 2),
            "\\x" * (n // 2),
            "\\N{" + "A" * n,
            "\\\\" * (n // 2) + "a",
            "\\/" * (n // 2),
            "-----BEGIN " * (n // 11),
            "sk-proj-" + "a" * n,
        ]
        for idx, p in enumerate(payloads):
            t0 = time.process_time()
            scan.scan_text("redos.txt", p)
            elapsed = time.process_time() - t0
            self.assertLess(elapsed, 0.05, f"payload {idx} took {elapsed:.4f}s CPU (possible non-linear scaling)")

    def test_windows_backslash_usernames_and_non_destructive_boundary_escapes(self):
        for user in ("alice", "bob", "nick", "tom", "007", "r\\file", "n\\file", "t\\file"):
            sample = f"C:\\{_U}\\{user}"
            with self.subTest(user=user):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertTrue(scan.has_home_path(sample.replace("\\", "\\\\")), sample)
        for esc in ("\\n", "\\r", "\\t", "\\f", "\\v"):
            for target in (_u("alice"), _u("alice", sep="\\", prefix="C:\\"), "file://" + _u("alice")):
                sample = f"msg{esc}{target}"
                with self.subTest(sample=sample):
                    self.assertTrue(scan.has_home_path(sample), sample)
        self.assertTrue(scan.has_home_path(f"msg\\\\n{_u('alice')}"))

    def test_encoded_file_userinfo_double_percent_and_hex_unicode_escapes(self):
        samples = [
            "file://user@localhost" + _u("alice"),
            "file://user:pass@localhost" + _u("alice"),
            "file://user%2fpass@localhost" + _u("alice"),
            "file://user%40localhost" + _u("alice"),
            "file://a@b@localhost" + _u("alice"),
            f"%252f{_U}%252falice",
            f"file://%252f{_U}%252falice",
            f"\\x2f{_U}\\x2falice",
            f"\\u002f{_U}\\u002falice",
            f"\\u{{2f}}{_U}\\u{{2f}}alice",
            f"\\U0000002f{_U}\\U0000002falice",
            f"\\N{{SOLIDUS}}{_U}\\N{{SOLIDUS}}alice",
            f"\\\\u002f{_U}\\\\u002falice",
            "\\u002fU" + "\\u200b" + _SERS + "\\u002f" + "alice",
        ]
        for sample in samples:
            with self.subTest(sample=sample):
                self.assertTrue(scan.has_home_path(sample), sample)

    def test_url_backslash_colon_unc_nt_wsl_and_homoglyphs(self):
        samples = [
            f"https://example.com/foo\\{_U}\\alice",
            f"https://example.com{_u('alice')}\\sub",
            f"/usr/bin://{_U}/alice",
            f"foo:42://{_U}/alice",
            f"\\\\server\\{_U}\\alice",
            f"\\\\server\\{_H}\\bob",
            f"\\??\\UNC\\server\\{_U}\\alice",
            f"\\\\?\\GLOBALROOT\\Device\\HarddiskVolume1\\{_U}\\alice",
            f"\\\\wsl.localhost\\Ubuntu\\{_H}\\alice",
            f"\\\\wsl$\\Debian\\{_H}\\bob",
            f"\u2044{_U}\u2044alice",
            f"\u2215{_U}\u2215alice",
            f"\uff0f{_U}\uff0falice",
            f"\u29f8{_U}\u29f8alice",
            f"C\uff1a\u2216{_U}\u2216alice",
            f"C:\u29f9{_U}\u29f9alice",
            f"C:\uff3c{_U}\uff3calice",
            "/" + chr(0xFF35) + _SERS + "/alice",
        ]
        for sample in samples:
            with self.subTest(sample=repr(sample)):
                self.assertTrue(scan.has_home_path(sample), sample)

    def test_ansi_vt500_nested_csi_osc_bare_esc_and_f5_anti_starvation(self):
        nested_14 = "/U" + (_ESC + "[3") * 14 + "1" + ("m" * 14) + _SERS + "/alice"
        decoy_f5 = ("https://example.com/%2e%2e/a \\x41\\u0042 " * 200) + f"%252f{_U}%252falice"
        samples = [
            nested_14,
            "/U" + _ESC + "[31" + _ESC + "[0m" + _SERS + "/alice",         # VT500 CSI-restart abort
            "/U" + _ESC + "]0;a" + _ESC + "[31mb\x07" + _SERS + "/alice",  # OSC+CSI-BEL
            _ESC + "]0;decoy\x07" + _u("alice") + _ESC + "\\",             # BEL terminates OSC locally
            _ESC + "[1" + _ESC + "]0;x\x07m" + _u("alice"),                # OSC inside nested CSI
            "/U" + _ESC + "[31\x18" + _SERS + "/alice",                    # VT500 CAN abort
            "/U" + _ESC + "]0;title\x1a" + _SERS + "/alice",               # VT500 SUB abort
            "prefix\x85" + _u("alice"),                                    # VT500 NEL whitespace boundary
            "/" + _ESC + "(B" + _U + "/alice",                             # ISO-2022 charset designation
            "/" + _ESC + "(/" + _U + "/alice",                             # Bare ESC before (/ must not eat /
            "/" + _ESC + _U + "/alice",                                    # Bare ESC before U-root
            "/" + _CSI8 + _U + "/alice",                                   # Bare 8-bit CSI before U-root
            _CSI8 + _u("alice"),                                           # Bare 8-bit CSI before slash U-root
            "/ho" + _CSI8 + _ME + "/alice",                                # Bare 8-bit CSI before 'm' in h-root
            "/U" + _ESC + "[31ms" + _CSI8 + "ers/alice",                   # Real CSI + bare 8-bit CSI combined
            "/U" + _CSI8 + "31m" + _SERS + "/alice",                       # Parameterized 8-bit CSI
            "/U" + _CSI8 + "m" + _SERS + "/alice",                         # 0-param 8-bit CSI SGR reset
            "prefix" + _ESC + "[31m" + _u("alice"),                        # Space boundary preserved after ANSI
            "prefix" + _ESC + f"[31m%2f{_U}%2falice",                      # Space boundary before %2f
            "prefix\u200b" + _u("alice"),                                  # Space boundary after Cf ZWSP
            "/" + _U + _ESC + "[31m/alice",                                # No bogus space inserted after U-root
            "/" + _H + _ESC + "[31m/alice",                                # No bogus space inserted after h-root
            decoy_f5,                                                      # F5 decoy anti-starvation (zero BFS)
        ]
        for sample in samples:
            with self.subTest(sample=repr(sample[:48])):
                self.assertTrue(scan.has_home_path(sample), repr(sample[:80]))

    def test_json_escaped_forward_slashes_detected_and_redacted(self):
        js = "\\/"
        samples = [
            f"{js}{_U}{js}alice{js}work",
            f"{js}{_H}{js}alice{js}work",
            f"{js}System{js}Volumes{js}Data{js}{_U}{js}alice{js}repo",
            f"file:{js}{js}{js}{_U}{js}alice{js}repo",
            f"file:{js}{js}bob@localhost{js}{_U}{js}alice{js}repo",
            f"\\n{js}{_U}{js}alice{js}work",
            f"\\{js}{_U}\\{js}alice\\{js}work",
            f"%5C/{_U}%5C/alice",
        ]
        for sample in samples:
            with self.subTest(sample=repr(sample)):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)
                findings = scan.scan_text("payload.json", sample)
                self.assertEqual(len(findings), 1, findings)
                self.assertIn("home-directory path at payload.json:1", findings[0])
                self.assertNotIn("alice", " ".join(findings))
        # Windows backslash paths remain detected alongside JSON-escaped paths.
        win = f"C:\\{_U}\\alice\\work"
        self.assertTrue(scan.has_home_path(win))
        self.assertEqual(scan.shown(win), "[redacted home-directory path]")

    def test_unreadable_changed_paths_fail_closed_privacy_safe(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            secret_file = root / "private_notes.txt"
            secret_file.write_text(f"token = {_AWS}\npath = {_u('alice')}\n", encoding="utf-8")
            tail_file = root / "second.txt"
            tail_file.write_text(f"leak = {_AWS}\n", encoding="utf-8")
            sub_dir = root / "submodule_dir"
            sub_dir.mkdir()
            locked_dir = root / "locked_dir"
            locked_dir.mkdir()
            locked_child = locked_dir / "nested.txt"
            locked_child.write_text("hidden\n", encoding="utf-8")
            link_path = root / "bad_link"
            os.symlink("rel_target", link_path)

            # Directories/gitlinks are skipped cleanly without false positives.
            self.assertEqual(scan.scan_change(td, [("M", "submodule_dir")]), [])

            # Unreadable regular file fails closed with position-only message and keeps scanning.
            if os.geteuid() != 0:
                os.chmod(secret_file, 0)
                os.chmod(locked_dir, 0)
                try:
                    got = scan.scan_change(
                        td,
                        [("M", "private_notes.txt"), ("M", "locked_dir/nested.txt"), ("M", "second.txt")],
                        messages=[f"msg {_AWS}"],
                    )
                finally:
                    os.chmod(secret_file, 0o600)
                    os.chmod(locked_dir, 0o700)
                self.assertEqual(
                    got,
                    [
                        "unreadable changed path 1 of 3",
                        "unreadable changed path 2 of 3",
                        "key shape at second.txt:1",
                        "key shape at commit message 1:1",
                    ],
                )
                joined = " ".join(got)
                self.assertNotIn("private_notes", joined)
                self.assertNotIn("locked_dir", joined)
                self.assertNotIn("Permission", joined)

            # Unreadable symlink target also fails closed with position-only finding.
            with patch.object(os, "readlink", side_effect=PermissionError("denied")):
                got_link = scan.scan_change(td, [("A", "bad_link"), ("M", "second.txt")])
            self.assertEqual(got_link, ["unreadable changed path 1 of 2", "key shape at second.txt:1"])
            self.assertNotIn("bad_link", " ".join(got_link))

    def test_p1_doubly_escaped_json_urls_and_diff_deletion_home_paths(self):
        bs2 = "\\" * 2
        benign_urls = [
            f'{{"msg": "line1{bs2}nhttps://example.com/{_U}/alice"}}',
            f"msg{bs2}nhttps://example.com/{_U}/alice",
            f"a{bs2}thttps://example.com/{_U}/alice",
            f"a{bs2}rhttps://example.com/{_U}/alice",
            f"a{bs2}https://example.com/{_U}/alice",
            f'{{"u": "https://example.com/{_U}/alice{bs2}n"}}',
        ]
        for sample in benign_urls:
            with self.subTest(benign_url=sample):
                self.assertEqual(scan.scan_text("payload.json", sample), [], sample)
                self.assertFalse(scan.has_home_path(sample), sample)

        real_homes = [
            f"msg{bs2}nfile:///{_U}/alice",
            f"a{bs2}n/{_U}/alice",
            f"-/{_U}/alice/foo",
            f"{_ESC}[31m-/{_U}/alice/foo{_ESC}[0m",
            f"-/{_H}/alice/foo",
            f"-/mnt/c/{_U}/alice/foo",
            f"-/private/{_U}/alice/foo",
            f"-/Volumes/Disk/{_U}/alice/foo",
            f"-//server/{_U}/alice/foo",
        ]
        for sample in real_homes:
            with self.subTest(real_home=repr(sample)):
                self.assertTrue(scan.has_home_path(sample), repr(sample))
                got = scan.scan_text("diff.patch", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at diff.patch:1", got[0])
                self.assertNotIn("alice", " ".join(got))

        self.assertEqual(scan.scan_text("diff.patch", f"my-dir/{_U}/alice"), [])
        self.assertFalse(scan.has_home_path(f"my-dir/{_U}/alice"))

    def test_r17_sentinel_partial_prefix_go_escapes_and_system_firmlink(self):
        # Long plain padding before a split exact-length key preserves trailing partial sk- prefix.
        pad = "a" * 220
        split_key = f"{pad}{_ANT_PFX}api03-" + ("c" * 93) + f"A%4\u200b1{_ESC}[0mnext"
        self.assertEqual(scan.scan_text("k.log", split_key), ["key shape at k.log:1"])
        self.assertEqual(scan.shown(split_key), "[redacted]")

        # Literal object-replacement sentinel before a plain AWS key does not suppress scanning.
        self.assertEqual(scan.scan_text("k.log", f"\ufffc{_AWS}"), ["key shape at k.log:1"])

        # /System continues only into /Volumes/Data; other /Volumes/<name> splits cleanly.
        self.assertTrue(scan.has_home_path(f"/System{_ESC}[31m/Volumes/Data/{_U}/alice"))
        self.assertTrue(scan.has_home_path(f"/System{_ESC}[31m/Volumes/Other/{_U}/alice"))
        self.assertFalse(scan.has_home_path(f"/System/Volumes/Other/{_U}/alice"))

        # Go HTML-safe \u0026 after benign URL stays clean; \u0026 before home path stays caught.
        bs = "\\"
        self.assertEqual(scan.scan_text("u.json", rf'{{"u":"https://example.com/{_U}/alice{bs}u0026a=1"}}'), [])
        self.assertTrue(scan.has_home_path(rf"https://example.com/{_U}/alice{bs}u0026{bs}{_U}{bs}bob"))

    def test_r17_e2_url_continuation_escapes_and_linear_bs_and_zwsp_fast_reject(self):
        bs = "\\"
        benign_urls = [
            rf"https://example.com/a?x=1{bs}u0026next=/{_U}/bob",
            rf"https://example.com/{_U}/alice{bs}u0026/{_U}/bob",
            rf"https://example.com/{_U}/alice{bs}u002fsub",
            rf"https://example.com/{_U}/alice{bs}x2fsub",
            rf"https://example.com/{_U}/alice{bs}u003d1",
            rf"https://example.com/{_U}/alice{bs}u003f1",
            rf"https://example.com/{_U}/alice{bs}u0023x",
            rf"https://example.com/a{bs}u003d/{_U}/bob",
            rf"https://example.com/a?k{bs}u003dv{bs}u0026p{bs}u003d/{_U}/bob",
        ]
        for sample in benign_urls:
            with self.subTest(benign_url=sample):
                self.assertEqual(scan.scan_text("u.json", sample), [], sample)
                self.assertFalse(scan.has_home_path(sample), sample)

        real_homes = [
            rf"https://example.com{bs}{_U}{bs}alice",
            rf"https://example.com{bs}nC:{bs}{_U}{bs}alice",
            rf"https://example.com{bs}u000aC:{bs}{_U}{bs}alice",
            rf"https://example.com{bs}u0020/{_U}/alice",
            rf"https://example.com{bs}x5c{_U}{bs}x5calice",
            rf"https://example.com{bs}u005c{_U}{bs}u005calice",
        ]
        for sample in real_homes:
            with self.subTest(real_home=sample):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)

        bs_24k = bs * 24000 + "x"
        t0 = time.process_time()
        self.assertEqual(scan.scan_text("bs.txt", bs_24k), [])
        self.assertLess(time.process_time() - t0, 0.05)

        dos_bs = f"{_ANT_PFX}AA%1b]0;" + ("\u200b\\\u200ba" * 3500) + "%07"
        t1 = time.process_time()
        self.assertEqual(scan.scan_text("zw.txt", dos_bs), [])
        self.assertLess(time.process_time() - t1, 0.15)

    def test_line_budget_and_whole_repo_zero_false_positives(self):
        path_map = tier.load_map()
        raw = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"])
        tracked = [os.fsdecode(p) for p in raw.split(b"\0") if p]
        changes = []
        for rel in tracked:
            if tier.classify(rel, path_map)[0] == "WALL-FOUNDER":
                continue
            if (ROOT / rel).exists() or (ROOT / rel).is_symlink():
                changes.append(("M", rel))
        self.assertGreater(len(changes), 500)
        findings = scan.scan_change(str(ROOT), changes, his=lambda p: tier.classify(p, path_map)[0] == "WALL-FOUNDER")
        self.assertEqual(findings, [], f"unexpected findings in repo: {findings[:20]}")


if __name__ == "__main__":
    unittest.main()
