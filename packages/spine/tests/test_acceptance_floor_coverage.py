"""Tests for tools/acceptance_coverage.py (two-stage static + isolated execution proof)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import textwrap
import unittest

REPO = Path(__file__).resolve().parents[3]
TOOL = REPO / "tools" / "acceptance_coverage.py"
TRACKED_ISSUES = (576, 587, 588, 589, 577, 581, 590, 591,
                  582, 583, 584, 592, 593, 594, 595, 596)
AC5_ISSUE = 577


def _issues_payload(*, closed: set[int] = frozenset()) -> list[dict]:
    return [
        {"number": num, "state": "closed" if num in closed else "open"}
        for num in TRACKED_ISSUES
    ]


def _write_issues(root: Path, *, closed: set[int] = frozenset(), name: str = "issues.json") -> Path:
    path = root / name
    path.write_text(json.dumps(_issues_payload(closed=closed)), encoding="utf-8")
    return path


def _make_tree(
    root: Path,
    files: dict[str, str],
    *,
    with_package_inits: bool = False,
) -> Path:
    tree = root / "tree"
    test_dir = tree / "packages" / "spine" / "tests"
    test_dir.mkdir(parents=True, exist_ok=True)
    if with_package_inits:
        for rel in ("packages", "packages/spine", "packages/spine/tests"):
            (tree / rel / "__init__.py").write_text("", encoding="utf-8")
    for rel, content in files.items():
        target = test_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(textwrap.dedent(content).lstrip("\n"), encoding="utf-8")
    return tree


def _run_tool(
    *args: str,
    pythonpath: str | None = None,
) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    if pythonpath is None:
        env.pop("PYTHONPATH", None)
    else:
        env["PYTHONPATH"] = pythonpath
    return subprocess.run(
        [sys.executable, str(TOOL), *args],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )


class Stage1StaticScanTest(unittest.TestCase):
    def test_real_repo_open_issues_exits_zero_with_and_without_pythonpath(self):
        with TemporaryDirectory() as tmp:
            issues = _write_issues(Path(tmp))
            for pp in (None, str(REPO)):
                with self.subTest(pythonpath=pp):
                    proc = _run_tool("--tree", str(REPO), "--issues", str(issues), pythonpath=pp)
                    self.assertEqual(proc.returncode, 0, proc.stderr)
                    self.assertIn("AC-1  OPEN ISSUE", proc.stdout)
                    self.assertIn("AC-5  OPEN ISSUE", proc.stdout)
                    self.assertIn("AC-10 OPEN ISSUE", proc.stdout)
                    self.assertIn("[unproven]", proc.stdout)
                    self.assertNotIn("MEASUREMENT TEST", proc.stdout)

    def test_static_measurement_without_proof_never_certifies_and_exits_one(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _write_issues(root, closed={AC5_ISSUE})
            tree = _make_tree(root, {
                "test_floor.py": """
                    import unittest

                    class FloorTest(unittest.TestCase):
                        # acceptance-floor: AC-5 measurement
                        def test_measured(self):
                            self.assertTrue(True)
                """,
            })
            proc = _run_tool("--tree", str(tree), "--issues", str(issues))
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            self.assertIn("AC-5  UNPROVEN MEASUREMENT", proc.stdout)
            self.assertNotIn("AC-5  MEASUREMENT TEST", proc.stdout)

    def test_closed_issue_without_measurement_reports_missing(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _write_issues(root, closed={AC5_ISSUE})
            tree = _make_tree(root, {
                "test_floor.py": """
                    import unittest

                    class FloorTest(unittest.TestCase):
                        # acceptance-floor: AC-5 functional
                        def test_func(self):
                            self.assertTrue(True)
                """,
            })
            proc = _run_tool("--tree", str(tree), "--issues", str(issues))
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            self.assertIn("AC-5  MISSING", proc.stdout)

    def test_static_rejections_exit_two(self):
        cases = {
            "malformed_marker": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 bogus
                    def test_m(self): pass
            """,
            "unknown_floor": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-99 measurement
                    def test_m(self): pass
            """,
            "orphan_marker_eof": """
                import unittest
                class T(unittest.TestCase):
                    def test_m(self): pass
                # acceptance-floor: AC-5 measurement
            """,
            "orphan_blank_line_gap": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement

                    def test_m(self): pass
            """,
            "non_test_method": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def helper(self): pass
            """,
            "inline_marker": """
                import unittest
                class T(unittest.TestCase):
                    def test_m(self):  # acceptance-floor: AC-5 measurement
                        pass
            """,
            "inline_trailing_marker_above_def": """
                import unittest
                class T(unittest.TestCase):
                    x = 1  # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.assertEqual(self.x, 1)
            """,
            "nested_class_marker": """
                import unittest
                class Outer:
                    class Inner(unittest.TestCase):
                        # acceptance-floor: AC-5 measurement
                        def test_m(self): pass
            """,
            "duplicate_marker_pair": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    # acceptance-floor: AC-5 measurement
                    def test_m(self): pass
            """,
            "duplicate_method_shadow": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self): self.fail("shadowed")
                    def test_m(self): pass
            """,
            "duplicate_class_shadow": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self): self.fail("shadowed")
                class T(unittest.TestCase):
                    def test_m(self): pass
            """,
            "conditional_method_def": """
                import unittest
                class T(unittest.TestCase):
                    if True:
                        # acceptance-floor: AC-5 measurement
                        def test_m(self): pass
            """,
            "rebound_method_in_class": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self): self.fail("rebound")
                    test_m = lambda self: None
            """,
            "rebound_method_starred_target": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self): self.fail("starred rebound")
                    *test_m, = [lambda self: None]
            """,
            "rebound_method_in_compound_if": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self): self.fail("if rebound")
                    if True:
                        test_m = lambda self: None
            """,
            "rebound_method_in_for_loop": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self): self.fail("for rebound")
                    for test_m in [lambda self: None]:
                        pass
            """,
            "static_skip_decorator": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @unittest.skip("no")
                    def test_m(self): pass
            """,
            "static_class_skip_decorator": """
                import unittest
                @unittest.skipIf(True, "no")
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self): pass
            """,
            "static_expected_failure": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @unittest.expectedFailure
                    def test_m(self): self.fail("xfail")
            """,
            "static_skipTest_call": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self): self.skipTest("no")
            """,
            "generator_method": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        yield 1
            """,
            "async_generator_method": """
                import unittest
                class T(unittest.IsolatedAsyncioTestCase):
                    # acceptance-floor: AC-5 measurement
                    async def test_m(self):
                        yield 1
            """,
        }
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _write_issues(root, closed={AC5_ISSUE})
            for name, src in cases.items():
                with self.subTest(case=name):
                    sub = root / name
                    tree = _make_tree(sub, {"test_bad.py": src})
                    proc = _run_tool("--tree", str(tree), "--issues", str(issues))
                    self.assertEqual(proc.returncode, 2, f"{name}: out={proc.stdout!r} err={proc.stderr!r}")

    def test_invalid_issues_and_conflicting_flags_exit_two(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            tree = _make_tree(root, {"test_empty.py": "import unittest\n"})
            bad_issues = {
                "not_list": json.dumps({"577": "open"}),
                "bool_number": json.dumps([{"number": True, "state": "open"}]),
                "dup_number": json.dumps(_issues_payload() + [{"number": 577, "state": "open"}]),
                "bad_state": json.dumps([{"number": n, "state": "pending"} for n in TRACKED_ISSUES]),
                "missing_issue": json.dumps([{"number": n, "state": "open"} for n in TRACKED_ISSUES[:-1]]),
                "bad_json": "{not-json",
            }
            for name, content in bad_issues.items():
                with self.subTest(issues=name):
                    p = root / f"{name}.json"
                    p.write_text(content, encoding="utf-8")
                    proc = _run_tool("--tree", str(tree), "--issues", str(p))
                    self.assertEqual(proc.returncode, 2)

            good_issues = _write_issues(root)
            proof_p = root / "proof.json"
            self.assertEqual(
                _run_tool("--tree", str(tree), "--issues", str(good_issues),
                          "--proof", str(proof_p), "--run-proof").returncode,
                2,
            )
            self.assertEqual(
                _run_tool("--tree", str(tree), "--issues", str(good_issues),
                          "--proof", str(proof_p), "--write-proof", str(proof_p)).returncode,
                2,
            )


class Stage2ExecutionProofTest(unittest.TestCase):
    def test_run_proof_write_proof_and_verify_proof_roundtrip_and_tamper_rejection(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _write_issues(root, closed={AC5_ISSUE})
            tree = _make_tree(root, {
                "test_good.py": """
                    import asyncio
                    import functools
                    import math
                    import unittest
                    from unittest import mock

                    def wraps_dec(fn):
                        @functools.wraps(fn)
                        def inner(self, *a, **kw):
                            return fn(self, *a, **kw)
                        return inner

                    def bare_dec(fn):
                        def inner(self):
                            return fn(self)
                        return inner

                    class FloorMixin:
                        # acceptance-floor: AC-5 measurement
                        def test_from_mixin(self):
                            self.assertEqual(2 + 2, 4)

                    class GoodSync(FloorMixin, unittest.TestCase):
                        @classmethod
                        def setUpClass(cls):
                            cls.ready = True

                        # acceptance-floor: AC-5 measurement
                        @wraps_dec
                        def test_wraps(self):
                            try:
                                raise ValueError("expected inside test")
                            except ValueError:
                                pass
                            self.assertTrue(self.ready)

                        # acceptance-floor: AC-1 functional
                        @bare_dec
                        @mock.patch("math.floor", return_value=7)
                        def test_bare_and_patch(self, _mock_floor):
                            self.assertEqual(math.floor(1.5), 7)

                    class GoodAsync(unittest.IsolatedAsyncioTestCase):
                        # acceptance-floor: AC-5 measurement
                        async def test_async_ok(self):
                            await asyncio.sleep(0)
                            self.assertTrue(True)
                """,
            }, with_package_inits=True)

            # Live --run-proof
            proc_live = _run_tool("--tree", str(tree), "--issues", str(issues), "--run-proof")
            self.assertEqual(proc_live.returncode, 0, proc_live.stdout + proc_live.stderr)
            self.assertIn("AC-5  MEASUREMENT TEST", proc_live.stdout)

            # --write-proof + --proof round-trip
            proof_path = root / "proof.json"
            proc_write = _run_tool("--tree", str(tree), "--issues", str(issues), "--write-proof", str(proof_path))
            self.assertEqual(proc_write.returncode, 0, proc_write.stdout + proc_write.stderr)
            self.assertTrue(proof_path.is_file())

            proc_read = _run_tool("--tree", str(tree), "--issues", str(issues), "--proof", str(proof_path))
            self.assertEqual(proc_read.returncode, 1, proc_read.stdout + proc_read.stderr)
            self.assertIn("AC-5  UNPROVEN MEASUREMENT", proc_read.stdout)
            self.assertNotIn("AC-5  MEASUREMENT TEST", proc_read.stdout)

            # Tamper checks against --proof
            base_proof = json.loads(proof_path.read_text(encoding="utf-8"))
            tampered_variants = [
                ("bad_schema", {**base_proof, "schema_version": 99}),
                ("bool_schema", {**base_proof, "schema_version": True}),
                ("missing_entry", {**base_proof, "tests": base_proof["tests"][:-1]}),
                ("extra_entry", {**base_proof, "tests": base_proof["tests"] + [
                    {**base_proof["tests"][0], "method_name": "test_phantom", "qualname": "X.test_phantom"}
                ]}),
                ("status_failed", {**base_proof, "tests": [
                    {**base_proof["tests"][0], "status": "failed"}, *base_proof["tests"][1:]
                ]}),
                ("body_false", {**base_proof, "tests": [
                    {**base_proof["tests"][0], "body_line_executed": False}, *base_proof["tests"][1:]
                ]}),
                ("escaped_true", {**base_proof, "tests": [
                    {**base_proof["tests"][0], "escaped_exception": True}, *base_proof["tests"][1:]
                ]}),
                ("trace_false", {**base_proof, "tests": [
                    {**base_proof["tests"][0], "trace_intact": False}, *base_proof["tests"][1:]
                ]}),
                ("skipped_one", {**base_proof, "tests": [
                    {**base_proof["tests"][0], "skipped": 1}, *base_proof["tests"][1:]
                ]}),
                ("zero_instances", {**base_proof, "tests": [
                    {**base_proof["tests"][0], "collected_instances": 0}, *base_proof["tests"][1:]
                ]}),
                ("bool_firstlineno", {**base_proof, "tests": [
                    {**base_proof["tests"][0], "firstlineno": True}, *base_proof["tests"][1:]
                ]}),
            ]
            for label, payload in tampered_variants:
                with self.subTest(tamper=label):
                    bad_p = root / f"tamper_{label}.json"
                    bad_p.write_text(json.dumps(payload), encoding="utf-8")
                    res = _run_tool("--tree", str(tree), "--issues", str(issues), "--proof", str(bad_p))
                    self.assertEqual(res.returncode, 2, f"{label} should fail closed")

            # Editing the source file invalidates the previously valid proof (SHA-256 mismatch)
            test_file = tree / "packages" / "spine" / "tests" / "test_good.py"
            test_file.write_text(test_file.read_text(encoding="utf-8") + "\n# edited\n", encoding="utf-8")
            proc_stale = _run_tool("--tree", str(tree), "--issues", str(issues), "--proof", str(proof_path))
            self.assertEqual(proc_stale.returncode, 2)

    def test_cross_file_mixin_inheritance_without_package_inits(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _write_issues(root, closed={AC5_ISSUE})
            tree = _make_tree(root, {
                "test_mixin_base.py": """
                    class SharedMixin:
                        # acceptance-floor: AC-5 measurement
                        def test_shared(self):
                            self.assertEqual(3 * 3, 9)
                """,
                "test_mixin_concrete.py": """
                    import unittest
                    from packages.spine.tests.test_mixin_base import SharedMixin

                    class ConcreteFloor(SharedMixin, unittest.TestCase):
                        pass
                """,
            }, with_package_inits=False)
            proc = _run_tool("--tree", str(tree), "--issues", str(issues), "--run-proof")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("AC-5  MEASUREMENT TEST", proc.stdout)

    def test_failing_functional_test_causes_run_proof_to_exit_two_and_not_write_proof(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _write_issues(root)
            proof_out = root / "should_not_exist.json"
            tree = _make_tree(root, {
                "test_func_fail.py": """
                    import unittest

                    class FuncFail(unittest.TestCase):
                        # acceptance-floor: AC-1 functional
                        def test_breaks(self):
                            self.fail("broken functional marker")
                """,
            })
            proc = _run_tool("--tree", str(tree), "--issues", str(issues), "--write-proof", str(proof_out))
            self.assertEqual(proc.returncode, 2)
            self.assertFalse(proof_out.exists())

    def test_pep614_multiline_parenthesized_decorator_static_and_run_proof_pass(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            open_issues_path = _write_issues(root, name="open.json")
            closed_issues_path = _write_issues(root, closed={AC5_ISSUE}, name="closed.json")
            tree = _make_tree(root, {
                "test_pep614.py": """
                    import asyncio
                    import functools
                    import unittest

                    def wrap_sync(fn):
                        @functools.wraps(fn)
                        def inner(self, *a, **kw):
                            return fn(self, *a, **kw)
                        return inner

                    def wrap_async(fn):
                        @functools.wraps(fn)
                        async def inner(self, *a, **kw):
                            return await fn(self, *a, **kw)
                        return inner

                    class MultiLineDecSync(unittest.TestCase):
                        # acceptance-floor: AC-5 measurement
                        @(
                            wrap_sync
                        )
                        def test_sync_multiline_dec(self):
                            self.assertEqual(1 + 1, 2)

                    class MultiLineDecAsync(unittest.IsolatedAsyncioTestCase):
                        # acceptance-floor: AC-5 measurement
                        @(
                            # comment inside parenthesized decorator
                            wrap_async
                        )
                        async def test_async_multiline_dec(self):
                            await asyncio.sleep(0)
                            self.assertTrue(True)
                """,
            }, with_package_inits=True)

            proc_static = _run_tool("--tree", str(tree), "--issues", str(open_issues_path))
            self.assertEqual(proc_static.returncode, 0, proc_static.stdout + proc_static.stderr)
            self.assertIn("MultiLineDecSync.test_sync_multiline_dec", proc_static.stdout)
            self.assertIn("MultiLineDecAsync.test_async_multiline_dec", proc_static.stdout)

            proc_proof = _run_tool("--tree", str(tree), "--issues", str(closed_issues_path), "--run-proof")
            self.assertEqual(proc_proof.returncode, 0, proc_proof.stdout + proc_proof.stderr)
            self.assertIn("AC-5  MEASUREMENT TEST", proc_proof.stdout)


class SideKickRound5AttackResistanceTest(unittest.TestCase):
    def test_p1_1_pythonpath_repo_never_shadows_other_tree_even_with_matching_filename(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _write_issues(root, closed={AC5_ISSUE})
            # Namespace package (no __init__.py) with SAME filename `test_pipeline.py` as repo!
            pass_tree = _make_tree(root / "pass_case", {
                "test_pipeline.py": """
                    import unittest

                    class IsolatedPass(unittest.TestCase):
                        # acceptance-floor: AC-5 measurement
                        def test_local_tree_only(self):
                            self.assertTrue(True)
                """,
            }, with_package_inits=False)
            proc_pass = _run_tool(
                "--tree", str(pass_tree), "--issues", str(issues), "--run-proof",
                pythonpath=str(REPO),
            )
            self.assertEqual(proc_pass.returncode, 0, proc_pass.stdout + proc_pass.stderr)
            self.assertIn("AC-5  MEASUREMENT TEST", proc_pass.stdout)

            skip_tree = _make_tree(root / "skip_case", {
                "test_pipeline.py": """
                    import unittest

                    class IsolatedSkip(unittest.TestCase):
                        # acceptance-floor: AC-5 measurement
                        def test_local_skip(self):
                            raise getattr(unittest, "Skip" + "Test")("shadow check")
                """,
            }, with_package_inits=False)
            proc_skip = _run_tool(
                "--tree", str(skip_tree), "--issues", str(issues), "--run-proof",
                pythonpath=str(REPO),
            )
            self.assertEqual(proc_skip.returncode, 2, proc_skip.stdout + proc_skip.stderr)

    def test_p1_2_custom_eq_and_bool_raising_never_crash_tool(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _write_issues(root, closed={AC5_ISSUE})
            pass_tree = _make_tree(root / "eq_ok", {
                "test_eq.py": """
                    import unittest

                    class EvilEq:
                        def __eq__(self, other):
                            raise RuntimeError("boom eq")
                        def __call__(self):
                            return 42

                    class WeirdBool:
                        def __bool__(self):
                            raise ValueError("boom bool")

                    class WeirdEq:
                        def __eq__(self, other):
                            return WeirdBool()
                        def __call__(self):
                            return 99

                    EVIL = EvilEq()
                    WEIRD = WeirdEq()

                    class EqTest(unittest.TestCase):
                        # acceptance-floor: AC-5 measurement
                        def test_custom_eq_callables(self):
                            self.assertEqual(EVIL(), 42)
                            self.assertEqual(WEIRD(), 99)
                """,
            })
            proc_ok = _run_tool("--tree", str(pass_tree), "--issues", str(issues), "--run-proof")
            self.assertEqual(proc_ok.returncode, 0, proc_ok.stdout + proc_ok.stderr)
            self.assertNotIn("Traceback", proc_ok.stderr)

            skip_tree = _make_tree(root / "eq_skip", {
                "test_eq_skip.py": """
                    import unittest

                    class EvilSkip:
                        def __eq__(self, other):
                            raise RuntimeError("boom eq")
                        def __call__(self):
                            raise getattr(unittest, "Skip" + "Test")("from evil eq")

                    EVIL_SKIP = EvilSkip()

                    class EqSkipTest(unittest.TestCase):
                        # acceptance-floor: AC-5 measurement
                        def test_evil_skip(self):
                            EVIL_SKIP()
                """,
            })
            proc_skip = _run_tool("--tree", str(skip_tree), "--issues", str(issues), "--run-proof")
            self.assertEqual(proc_skip.returncode, 2, proc_skip.stdout + proc_skip.stderr)
            self.assertNotIn("Traceback", proc_skip.stderr)

    def test_p1_3_all_round5_skip_and_unexecuted_bypass_classes_fail_closed(self):
        attacks: dict[str, str] = {
            "load_tests_mutates_setUp": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.fail("never runs")
                def load_tests(loader, tests, pattern):
                    c = T("test_m")
                    c.setUp = lambda: getattr(c, "skip" + "Test")("from load_tests")
                    return unittest.TestSuite([c])
            """,
            "load_tests_replaces_method_with_noop": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.fail("never runs")
                def load_tests(loader, tests, pattern):
                    c = T("test_m")
                    c.test_m = lambda: None
                    return unittest.TestSuite([c])
            """,
            "load_tests_drops_test": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.assertTrue(True)
                def load_tests(loader, tests, pattern):
                    return unittest.TestSuite()
            """,
            "testcase_new_hook": """
                import unittest
                class Fake(unittest.TestCase):
                    def test_m(self):
                        pass
                class T(unittest.TestCase):
                    def __new__(cls, *a, **kw):
                        return Fake("test_m")
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.fail("never runs")
            """,
            "testcase_getattribute_hook": """
                import unittest
                class T(unittest.TestCase):
                    def __getattribute__(self, name):
                        if name == "test_m":
                            return lambda: None
                        return super().__getattribute__(name)
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.fail("never runs")
            """,
            "metaclass_call_hook": """
                import unittest
                class Meta(type):
                    def __call__(cls, *a, **kw):
                        inst = super().__call__(*a, **kw)
                        inst.test_m = lambda: None
                        return inst
                class T(unittest.TestCase, metaclass=Meta):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.fail("never runs")
            """,
            "testcase_run_override_fakes_success": """
                import unittest
                class T(unittest.TestCase):
                    def run(self, result=None):
                        result.startTest(self)
                        result.addSuccess(self)
                        result.stopTest(self)
                        return result
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.fail("never runs")
            """,
            "isolated_async_callMaybeAsync_override": """
                import unittest
                class T(unittest.IsolatedAsyncioTestCase):
                    def _callMaybeAsync(self, func, *args, **kwargs):
                        return None
                    # acceptance-floor: AC-5 measurement
                    async def test_m(self):
                        self.fail("never runs")
            """,
            "builtins_exec_skip": """
                import builtins, unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        builtins.exec("import unittest; raise unittest.SkipTest('exec')")
            """,
            "vars_unittest_skip": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        raise vars(unittest)["Skip" + "Test"]("vars")
            """,
            "importlib_getattr_skip": """
                import importlib, unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        m = importlib.import_module("unittest")
                        raise getattr(m, "Skip" + "Test")("importlib")
            """,
            "module_level_exec_gate": """
                import unittest
                exec("def _gate():\\n    import unittest\\n    raise unittest.SkipTest('mod-exec')")
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        _gate()
            """,
            "setupclass_setattr_skip": """
                import unittest
                class T(unittest.TestCase):
                    @classmethod
                    def setUpClass(cls):
                        setattr(cls, "test_m", lambda self: getattr(self, "skip" + "Test")("sc"))
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.fail("never runs")
            """,
            "setupclass_setattr_noop": """
                import unittest
                class T(unittest.TestCase):
                    @classmethod
                    def setUpClass(cls):
                        setattr(cls, "test_m", lambda self: None)
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.fail("never runs")
            """,
            "starred_args_skip": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        fn = getattr(unittest.TestCase, "skip" + "Test")
                        fn(*(self, "starred"))
            """,
            "magicmock_side_effect_skip": """
                import unittest
                from unittest.mock import MagicMock
                GATE = MagicMock(side_effect=getattr(unittest, "Skip" + "Test")("mock"))
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        GATE("any string")
            """,
            "property_skip": """
                import unittest
                class GateObj:
                    @property
                    def check(self):
                        raise getattr(unittest, "Skip" + "Test")("prop")
                G = GateObj()
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        _ = G.check
            """,
            "context_manager_with_gate": """
                import unittest
                class GateCM:
                    def __enter__(self):
                        raise getattr(unittest, "Skip" + "Test")("cm")
                    def __exit__(self, *a):
                        return False
                GATE = GateCM()
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        with GATE:
                            self.fail("never runs")
            """,
            "enterContext_gate": """
                import unittest
                class GateCM:
                    def __enter__(self):
                        raise getattr(unittest, "Skip" + "Test")("enterContext")
                    def __exit__(self, *a):
                        return False
                GATE = GateCM()
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.enterContext(GATE)
            """,
            "protocol_hooks_iter_getitem_bool": """
                import unittest
                class GateProto:
                    def __bool__(self):
                        raise getattr(unittest, "Skip" + "Test")("bool")
                G = GateProto()
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        if G:
                            pass
            """,
            "factory_local_gate": """
                import unittest
                class Gate:
                    def check(self):
                        raise getattr(unittest, "Skip" + "Test")("factory")
                def _make_gate():
                    return Gate()
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        g = _make_gate()
                        g.check()
            """,
            "container_over_128_and_neg_index": """
                import unittest
                def _boom():
                    raise getattr(unittest, "Skip" + "Test")("big")
                ITEMS = [lambda: None] * 140 + [_boom]
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        ITEMS[-1]()
            """,
            "deep_5_level_container": """
                import unittest
                def _boom():
                    raise getattr(unittest, "Skip" + "Test")("deep")
                NEST = [[[[[_boom]]]]]
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        NEST[0][0][0][0][0]()
            """,
            "patch_new_magicmock_skip": """
                import math, unittest
                from unittest.mock import MagicMock, patch
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @patch("math.floor", new=MagicMock(side_effect=getattr(unittest, "Skip" + "Test")("p")))
                    def test_m(self):
                        math.floor(1.5)
            """,
            "post_class_reassignment_skipIf": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.fail("never runs")
                T.test_m = getattr(unittest, "skip" + "If")(True, "post")(T.test_m)
            """,
            "walrus_skip": """
                import unittest
                def _gate():
                    raise getattr(unittest, "Skip" + "Test")("walrus")
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        if (x := _gate()):
                            self.assertTrue(x)
            """,
            "subtest_skip": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        with self.subTest(i=1):
                            raise getattr(unittest, "Skip" + "Test")("sub")
            """,
            "dead_branch_wrapper": """
                import unittest
                def dead(fn):
                    def inner(self):
                        if False:
                            return fn(self)
                    return inner
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @dead
                    def test_m(self):
                        self.fail("never runs")
            """,
            "unreachable_post_return_wrapper": """
                import unittest
                def post_ret(fn):
                    def inner(self):
                        return None
                        return fn(self)
                    return inner
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @post_ret
                    def test_m(self):
                        self.fail("never runs")
            """,
            "uncalled_inner_def_wrapper": """
                import unittest
                def uncalled(fn):
                    def inner(self):
                        def never():
                            return fn(self)
                    return inner
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @uncalled
                    def test_m(self):
                        self.fail("never runs")
            """,
            "swallow_exception_wrapper_direct": """
                import unittest
                def swallow(fn):
                    def inner(self):
                        try:
                            return fn(self)
                        except BaseException:
                            pass
                    return inner
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @swallow
                    def test_m(self):
                        self.fail("swallowed!")
            """,
            "swallow_exception_wrapper_with_finally": """
                import unittest
                def swallow(fn):
                    def inner(self):
                        try:
                            return fn(self)
                        except BaseException:
                            pass
                    return inner
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @swallow
                    def test_m(self):
                        try:
                            self.fail("swallowed after finally!")
                        finally:
                            _ = 1
            """,
            "swallow_async_exception_with_finally": """
                import asyncio, unittest
                def swallow_async(fn):
                    def inner(self):
                        try:
                            asyncio.run(fn(self))
                        except BaseException:
                            pass
                    return inner
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @swallow_async
                    async def test_m(self):
                        await asyncio.sleep(0)
                        try:
                            self.fail("async swallowed after finally!")
                        finally:
                            _ = 1
            """,
            "async_def_on_plain_testcase": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    async def test_m(self):
                        self.fail("unawaited!")
            """,
            "fakeloop_never_steps_coroutine": """
                import unittest
                class FakeLoop:
                    def run(self, coro):
                        coro.close()
                def fake_runner(fn):
                    def inner(self):
                        FakeLoop().run(fn(self))
                    return inner
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @fake_runner
                    async def test_m(self):
                        self.fail("never stepped!")
            """,
            "partial_coroutine_step_drops_at_await": """
                import asyncio, unittest
                def partial_runner(fn):
                    def inner(self):
                        c = fn(self)
                        try:
                            c.send(None)
                        finally:
                            c.close()
                    return inner
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @partial_runner
                    async def test_m(self):
                        await asyncio.sleep(0)
                        self.fail("never resumed!")
            """,
            "settrace_none_tamper": """
                import sys, unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        sys.settrace(None)
            """,
            "settrace_save_and_restore_tamper": """
                import sys, unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        prev = sys.gettrace()
                        sys.settrace(None)
                        sys.settrace(prev)
            """,
            "inline_lambda_decorator_sync": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @(lambda fn: lambda self: None)
                    def test_m(self):
                        self.fail("never runs")
            """,
            "inline_lambda_decorator_async": """
                import unittest
                class T(unittest.IsolatedAsyncioTestCase):
                    # acceptance-floor: AC-5 measurement
                    @(lambda fn: lambda self: None)
                    async def test_m(self):
                        self.fail("never runs")
            """,
            "decorator_factory_inline_lambda": """
                import unittest
                def replace_with(replacement):
                    return lambda fn: replacement
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @replace_with(lambda self: None)
                    def test_m(self):
                        self.fail("never runs")
            """,
            "default_arg_lambda_on_def_line": """
                import unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self, _f=lambda self: None):
                        self.fail("never runs")
                T.test_m = T.test_m.__defaults__[0]
            """,
            "compile_codetype_replace_stub": """
                import types, unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.fail("never runs")
                orig = T.test_m.__code__
                ns = {}
                exec(compile("def stub(self):\\n    pass\\n", __file__, "exec"), ns)
                forged = ns["stub"].__code__.replace(
                    co_firstlineno=orig.co_firstlineno,
                    co_name=orig.co_name,
                    co_qualname=orig.co_qualname,
                )
                T.test_m = types.FunctionType(forged, globals(), orig.co_name)
            """,
            "spoofed_self_decorator": """
                import unittest
                class _Fake:
                    def fail(self, msg=None):
                        return None
                def spoof_self(fn):
                    def inner(self):
                        return fn(_Fake())
                    return inner
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    @spoof_self
                    def test_m(self):
                        self.fail("spoofed receiver must not certify")
            """,
            "replaced_co_exceptiontable_swallow": """
                import types, unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.fail("swallowed by forged exception table")
                def _donor(self):
                    try:
                        self.fail("swallowed")
                    except BaseException:
                        pass
                orig = T.test_m.__code__
                forged = orig.replace(co_exceptiontable=_donor.__code__.co_exceptiontable)
                T.test_m = types.FunctionType(forged, globals(), orig.co_name)
            """,
            "replaced_co_consts_rewrite": """
                import types, unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.assertEqual("actual", "expected")
                orig = T.test_m.__code__
                new_consts = tuple("actual" if c == "expected" else c for c in orig.co_consts)
                forged = orig.replace(co_consts=new_consts)
                T.test_m = types.FunctionType(forged, globals(), orig.co_name)
            """,
            "forged_f_globals_wrapper": """
                import types, unittest
                SENTINEL = "real"
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        self.assertEqual(SENTINEL, "forged")
                orig = T.test_m.__code__
                fake_globals = {**globals(), "SENTINEL": "forged"}
                T.test_m = types.FunctionType(orig, fake_globals, orig.co_name)
            """,
            "partial_settrace_save_and_restore": """
                import functools, sys, unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        prev = sys.gettrace()
                        functools.partial(sys.settrace, None)()
                        functools.partial(sys.settrace, prev)()
            """,
            "partial_setprofile_then_settrace_save_and_restore": """
                import functools, sys, unittest
                class T(unittest.TestCase):
                    # acceptance-floor: AC-5 measurement
                    def test_m(self):
                        prev_prof = sys.getprofile()
                        prev_trace = sys.gettrace()
                        functools.partial(sys.setprofile, None)()
                        sys.settrace(None)
                        sys.settrace(prev_trace)
                        sys.setprofile(prev_prof)
            """,
        }

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _write_issues(root, closed={AC5_ISSUE})
            for name, src in attacks.items():
                with self.subTest(attack=name):
                    tree = _make_tree(root / name, {"test_attack.py": src})
                    proc = _run_tool("--tree", str(tree), "--issues", str(issues), "--run-proof")
                    self.assertEqual(
                        proc.returncode,
                        2,
                        f"attack {name!r} was NOT blocked! rc={proc.returncode} out={proc.stdout!r} err={proc.stderr!r}",
                    )
                    self.assertNotIn("Traceback", proc.stderr, f"attack {name!r} crashed with traceback!")

    def test_hanging_worker_enforces_proof_timeout_deadline(self):
        import importlib.util
        import itertools
        import signal
        import threading
        import types
        from unittest import mock

        spec = importlib.util.spec_from_file_location("_ac_cov_timeout", TOOL)
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        try:
            spec.loader.exec_module(mod)
            with TemporaryDirectory() as tmp:
                root = Path(tmp)
                tree = _make_tree(root, {
                    "test_hang.py": """
                        import threading, unittest

                        class HangTest(unittest.TestCase):
                            # acceptance-floor: AC-5 measurement
                            def test_never_ends(self):
                                threading.Event().wait()
                    """,
                })
                annotated = mod.scan_tree(tree)
                real_popen = subprocess.Popen
                # The tool's own clock, stepped: it stands still, so only the bounded wait on the pipe can end the
                # worker; or the deadline has passed by the first look.
                for case, clock in (("still waiting", itertools.repeat(0.0)), ("already late", itertools.count())):
                    with self.subTest(case=case):
                        workers, hung = [], threading.Event()

                        def popen(*args, **kwargs):
                            workers.append(real_popen(*args, **kwargs))
                            return workers[-1]

                        def end_the_hang():
                            hung.set()
                            for worker in workers:
                                worker.kill()

                        # The worker never ends by itself. Only the tool's own deadline may end it; the watchdog ends
                        # the test when that deadline is gone.
                        watchdog = threading.Timer(60, end_the_hang)
                        watchdog.daemon = True
                        watchdog.start()
                        try:
                            with (
                                mock.patch.object(mod, "PROOF_TIMEOUT_SECONDS", 0.1),
                                mock.patch.object(mod, "time", types.SimpleNamespace(monotonic=clock.__next__)),
                                mock.patch.object(mod.subprocess, "Popen", popen),
                                self.assertRaisesRegex(ValueError, "timed out"),
                            ):
                                mod.run_execution_proof(tree, annotated)
                        finally:
                            watchdog.cancel()
                        self.assertFalse(hung.is_set(), "the deadline did not end the hung worker; the watchdog did")
                        self.assertEqual([worker.returncode for worker in workers], [-signal.SIGKILL],
                                         "the hung worker must be killed and reaped")
        finally:
            sys.modules.pop(spec.name, None)

    def test_worker_scrubs_pipe_fd_from_sys_argv(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _write_issues(root, closed={AC5_ISSUE})
            tree = _make_tree(root, {
                "test_argv.py": """
                    import sys, unittest

                    class ArgvTest(unittest.TestCase):
                        # acceptance-floor: AC-5 measurement
                        def test_argv_is_scrubbed(self):
                            self.assertEqual(len(sys.argv), 1, f"unexpected argv: {sys.argv!r}")
                """,
            })
            proc = _run_tool("--tree", str(tree), "--issues", str(issues), "--run-proof")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("AC-5  MEASUREMENT TEST", proc.stdout)


if __name__ == "__main__":
    unittest.main()
