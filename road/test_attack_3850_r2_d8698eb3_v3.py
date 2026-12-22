#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 2 (Independent Reviewer V3).

Covers four defects introduced in road/unittest_receipt.py, road/suite.py, and road/scan.py:
  1. timed_group_suite (road/unittest_receipt.py): unconditional teardown in finally on SIGINT /
     BaseException erases POSIX INTERRUPTED test naming, corrupts suite_annotations activity phase,
     and double-invokes tearDownClass on an already-torn-down prior class.
  2. road/scan.py (_FILE_PFX in PATH_START): non-possessive [\\/]{2,} before /++ triggers O(N^2)
     quadratic backtracking when _HOME_HINT matches (missed by test_scan_762_767.py whose payloads
     all omitted users/home).
  3. road/scan.py (_MNT_PFX join): single-slash mount join and case-sensitive Windows-mount paths
     allow /private//Users/..., /System/Volumes/Data//Users/..., /Volumes/<vol>//Users/...,
     /var//home/..., /mnt/c//Users/..., /mnt/c/users/..., and /cygdrive/c/users/... to bypass
     has_home_path(), scan_text(), and shown().
  4. road/suite.py (run_group): reading untrusted worker timing_fd in strict UTF-8 text mode
     before verify_and_finish crashes the supervisor with UnicodeDecodeError and skips receipt
     finalization (exit event never appended).

All fixture home paths are assembled dynamically so this file stays scan-clean.
Standard library only; zero database; runs on Python 3.12 and Python 3.14.
"""
import contextlib
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import scan  # noqa: E402
import suite  # noqa: E402
import suite_annotations  # noqa: E402
import unittest_receipt  # noqa: E402

_U = "Us" + "ers"
_H = "ho" + "me"


def _make_git_tree(root: Path, modules: dict[str, str]) -> tuple[Path, str]:
    tree = root / "tree"
    tdir = tree / "packages" / "spine" / "tests"
    tdir.mkdir(parents=True)
    (tree / "packages" / "__init__.py").write_text("", encoding="ascii")
    (tree / "packages" / "spine" / "__init__.py").write_text("", encoding="ascii")
    (tdir / "__init__.py").write_text("", encoding="ascii")
    for name, body in modules.items():
        (tdir / f"{name}.py").write_text(textwrap.dedent(body), encoding="ascii")
    git = ["git", "-C", str(tree)]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "add", "."], check=True)
    subprocess.run(
        [*git, "-c", "user.name=Example", "-c", "user.email=example@example.edu",
         "commit", "-q", "-m", "fictional witness tree"],
        check=True,
    )
    sha = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    return tree, sha


class Attack3850R2SuiteAndReceipt(unittest.TestCase):
    def test_sigint_preserves_interrupted_test_report_and_activity_phase(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            td_log = root / "teardown.log"
            tree, sha = _make_git_tree(
                root,
                {
                    "test_sigint_case": f"""\
                        import os, pathlib, signal, unittest
                        LOG = pathlib.Path({str(td_log)!r})
                        def tearDownModule():
                            with LOG.open("a", encoding="ascii") as fh:
                                fh.write("tearDownModule\\n")
                        class InterruptedCase(unittest.TestCase):
                            @classmethod
                            def tearDownClass(cls):
                                with LOG.open("a", encoding="ascii") as fh:
                                    fh.write("tearDownClass\\n")
                            def test_interrupted_by_sigint(self):
                                os.kill(os.getpid(), signal.SIGINT)
                    """,
                    suite.HANDOFF: f"""\
                        import os, signal, unittest
                        class {suite.LADDER_CLASS}(unittest.TestCase):
                            def {suite.LADDER_METHOD}(self):
                                pass
                            def test_remainder_sigint(self):
                                os.kill(os.getpid(), signal.SIGINT)
                    """,
                },
            )
            # Plain worker with receipt_dir + echo
            rdir = root / "r_plain"
            out = io.StringIO()
            mod = f"{suite.PKG}.test_sigint_case"
            with unittest_receipt.prepare(rdir, [(1, [mod])], 1000) as pinned:
                with contextlib.redirect_stdout(out):
                    code, ran, _per, _kept = suite.run_group(
                        str(tree), ["test_sigint_case"], worker=1, echo="[1] ", receipt_dir=pinned
                    )
            self.assertEqual(code, -signal.SIGINT)
            self.assertEqual(ran, 0)
            self.assertIn(
                f"INTERRUPTED: test_interrupted_by_sigint ({mod}.InterruptedCase.test_interrupted_by_sigint)",
                out.getvalue(),
                f"SIGINT interruption line lost; stdout={out.getvalue()!r}",
            )
            self.assertFalse(td_log.exists(), "teardown must not execute during SIGINT unwind")
            receipt, _ = suite_annotations.collect(tree, rdir, sha, None)
            lane = receipt["lanes"][0]
            self.assertEqual(lane["state"], "interrupted")
            self.assertEqual(lane["activity"]["phase"], "test", lane)

            # Split REMAINDER worker with receipt_dir + echo
            rdir_rem = root / "r_rem"
            out_rem = io.StringIO()
            handoff_mod = f"{suite.PKG}.{suite.HANDOFF}"
            with unittest_receipt.prepare(rdir_rem, [(1, [handoff_mod])], 1001) as pinned:
                with contextlib.redirect_stdout(out_rem):
                    code_r, ran_r, _per, _kept = suite.run_group(
                        str(tree), [suite.REMAINDER], worker=1, echo="[1] ", receipt_dir=pinned
                    )
            self.assertEqual(code_r, -signal.SIGINT)
            self.assertEqual(ran_r, 0)
            self.assertIn(
                f"INTERRUPTED: test_remainder_sigint ({handoff_mod}.{suite.LADDER_CLASS}.test_remainder_sigint)",
                out_rem.getvalue(),
                f"REMAINDER SIGINT interruption line lost; stdout={out_rem.getvalue()!r}",
            )

    def test_sigint_or_sysexit_in_second_class_setup_does_not_double_teardown_first_class(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            sig_log = root / "sig_lifecycle.log"
            exit_log = root / "exit_lifecycle.log"
            tree, _sha = _make_git_tree(
                root,
                {
                    "test_double_td_sigint": f"""\
                        import os, pathlib, signal, unittest
                        LOG = pathlib.Path({str(sig_log)!r})
                        def _w(msg):
                            with LOG.open("a", encoding="ascii") as fh:
                                fh.write(msg + "\\n")
                        class ClassA(unittest.TestCase):
                            @classmethod
                            def setUpClass(cls): _w("A:setUpClass")
                            @classmethod
                            def tearDownClass(cls): _w("A:tearDownClass")
                            def test_a(self): _w("A:test_a")
                        class ClassB(unittest.TestCase):
                            @classmethod
                            def setUpClass(cls):
                                _w("B:setUpClass")
                                os.kill(os.getpid(), signal.SIGINT)
                            def test_b(self): _w("B:test_b")
                    """,
                    "test_double_td_sysexit": f"""\
                        import pathlib, sys, unittest
                        LOG = pathlib.Path({str(exit_log)!r})
                        def _w(msg):
                            with LOG.open("a", encoding="ascii") as fh:
                                fh.write(msg + "\\n")
                        class ClassA(unittest.TestCase):
                            @classmethod
                            def setUpClass(cls): _w("A:setUpClass")
                            @classmethod
                            def tearDownClass(cls): _w("A:tearDownClass")
                            def test_a(self): _w("A:test_a")
                        class ClassB(unittest.TestCase):
                            @classmethod
                            def setUpClass(cls):
                                _w("B:setUpClass")
                                sys.exit(0)
                            def test_b(self): _w("B:test_b")
                    """,
                },
            )
            rdir1 = root / "r1"
            with unittest_receipt.prepare(rdir1, [(1, [f"{suite.PKG}.test_double_td_sigint"])], 1000) as pinned:
                suite.run_group(str(tree), ["test_double_td_sigint"], worker=1, echo=None, receipt_dir=pinned)
            events1 = sig_log.read_text(encoding="ascii").splitlines()
            self.assertEqual(events1.count("A:tearDownClass"), 1, f"ClassA torn down twice on SIGINT: {events1}")

            rdir2 = root / "r2"
            with unittest_receipt.prepare(rdir2, [(1, [f"{suite.PKG}.test_double_td_sysexit"])], 1001) as pinned:
                code2, ran2, _per, _kept = suite.run_group(
                    str(tree), ["test_double_td_sysexit"], worker=1, echo=None, receipt_dir=pinned
                )
            self.assertEqual((code2, ran2), (1, 0))
            events2 = exit_log.read_text(encoding="ascii").splitlines()
            self.assertEqual(events2.count("A:tearDownClass"), 1, f"ClassA torn down twice on SystemExit: {events2}")

    def test_malformed_binary_timing_fd_does_not_crash_supervisor_or_skip_receipt_finish(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tree, _sha = _make_git_tree(
                root,
                {
                    "test_corrupt_timing": """\
                        import os, stat, unittest
                        class CorruptTiming(unittest.TestCase):
                            def test_writes_invalid_utf8_to_timing_fd(self):
                                for fd in range(3, 32):
                                    try:
                                        st = os.fstat(fd)
                                    except OSError:
                                        continue
                                    if stat.S_ISREG(st.st_mode) and st.st_nlink == 0:
                                        try:
                                            os.write(fd, b"\\xff\\xfe\\n")
                                        except OSError:
                                            pass
                    """,
                },
            )
            # Without receipt_dir: supervisor must not crash with UnicodeDecodeError
            code, ran, per, _kept = suite.run_group(str(tree), ["test_corrupt_timing"], worker=1, echo=None)
            self.assertEqual((code, ran), (0, 1))
            self.assertEqual(per["test_corrupt_timing"][1], 1)

            # With receipt_dir: supervisor must not crash before verify_and_finish appends exit event
            rdir = root / "r_corrupt_timing"
            mod = f"{suite.PKG}.test_corrupt_timing"
            with unittest_receipt.prepare(rdir, [(1, [mod])], 1002) as pinned:
                code_r, ran_r, per_r, _kept = suite.run_group(
                    str(tree), ["test_corrupt_timing"], worker=1, echo=None, receipt_dir=pinned
                )
            self.assertEqual((code_r, ran_r), (0, 1))
            self.assertEqual(per_r["test_corrupt_timing"][1], 1)
            rows = [json.loads(line) for line in (rdir / "worker-1.jsonl").read_text(encoding="ascii").splitlines()]
            self.assertEqual(rows[-1], {"event": "exit", "code": 0})


class Attack3850R2Scan(unittest.TestCase):
    def test_file_uri_slash_run_with_home_hint_stays_linear_time(self):
        payloads = [
            "file:" + "/" * 32000 + " " + _U.lower(),
            "file:" + "/" * 24000 + "a@b " + _U.lower(),
            "file:" + "/" * 32000 + " " + _H,
        ]
        for idx, payload in enumerate(payloads):
            with self.subTest(payload=idx, length=len(payload)):
                t0 = time.process_time()
                findings = scan.scan_text("f.txt", payload)
                elapsed_scan = time.process_time() - t0
                self.assertEqual(findings, [])
                self.assertLess(
                    elapsed_scan, 0.05,
                    f"scan_text payload {idx} took {elapsed_scan:.4f}s CPU (quadratic backtracking in _FILE_PFX)",
                )
                t1 = time.process_time()
                out = scan.shown(payload)
                elapsed_shown = time.process_time() - t1
                self.assertEqual(out, payload)
                self.assertLess(
                    elapsed_shown, 0.05,
                    f"shown payload {idx} took {elapsed_shown:.4f}s CPU (quadratic backtracking in _FILE_PFX)",
                )

    def test_mount_prefix_double_slash_and_wsl_lowercase_home_paths_are_caught(self):
        bypasses = [
            f"/private//{_U}/alice",
            f"/System/Volumes/Data//{_U}/alice",
            f"/Volumes/MacintoshHD//{_U}/alice",
            f"/var//{_H}/alice",
            f"/mnt/c//{_U}/alice",
            f"/mnt/c/{_U.lower()}/alice",
            f"/cygdrive/c/{_U.lower()}/alice",
            f"file:///mnt/c/{_U.lower()}/alice",
            f"file:///mnt/c//{_U}/alice",
            f"file://localhost/private//{_U}/alice",
        ]
        for sample in bypasses:
            with self.subTest(sample=sample):
                self.assertTrue(scan.has_home_path(sample), f"home path bypassed has_home_path: {sample}")
                findings = scan.scan_text("f.txt", sample)
                self.assertEqual(len(findings), 1, findings)
                self.assertIn("home-directory path at f.txt:1", findings[0])
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")


if __name__ == "__main__":
    unittest.main()
