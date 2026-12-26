"""Adversarial witness for PR #3825: real Node TAP assertion-id diagnostics and operand stack isolation."""
import io
import pathlib
import shutil
import tempfile
import unittest
from unittest import mock

from packages.spine.tests import accessibility_browser_fixtures as fixtures
from packages.spine.tests import test_accessibility_browser_launch as target

_ROOT = target._ROOT_SUITE
_IN_PROCESS = target._IN_PROCESS[1]
_BEHAVIOR = target._BEHAVIOR_SUITE[2]
_LEAF_DEADLINE = "command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded"
_LEAF_DRAIN = "profile removal waits for an inherited Chromium pipe to drain"

_UNUSED_NPM_IMPORTS = (
    "import axe from 'axe-core'",
    "import { JSDOM } from 'jsdom'",
    "import ts from 'typescript'",
)


def _prepare_real_profile_copy(web_root, mutator):
    """Copy real a11y.chromium.mjs and a11y.profile.test.mjs preserving every line number."""
    src_dir = web_root / "src"
    src_dir.mkdir(parents=True)
    shutil.copy2(fixtures.WEB / "src" / "a11y.chromium.mjs", src_dir / "a11y.chromium.mjs")
    orig_lines = (fixtures.WEB / "src" / "a11y.profile.test.mjs").read_text(encoding="utf-8").splitlines()
    lines = list(orig_lines)
    for idx, line in enumerate(lines):
        if line.strip() in _UNUSED_NPM_IMPORTS:
            lines[idx] = f"// stubbed for zero-node_modules witness: {line.strip()}"
    mutator(lines)
    if len(lines) != len(orig_lines):
        raise AssertionError(f"mutator shifted line count: {len(orig_lines)} -> {len(lines)}")
    (src_dir / "a11y.profile.test.mjs").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _run_cleanup_against_temp_web(setup_fn, *, test_pattern=None):
    """Run real BrowserLaunchDiagnostics.test_chromium_profile_cleanup under real Node."""
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("Node is required to run the PR #3825 witness")
    with tempfile.TemporaryDirectory(prefix="libration-pr3825-witness-") as directory:
        web_root = pathlib.Path(directory) / "web"
        setup_fn(web_root)
        case = target.BrowserLaunchDiagnostics("test_chromium_profile_cleanup")
        case._node = node
        case._results = {}
        stream = io.StringIO()
        real_run = target.subprocess.run

        def scoped_run(cmd, *args, **kwargs):
            if test_pattern is not None and isinstance(cmd, list) and "src/a11y.profile.test.mjs" in cmd:
                cmd = [*cmd[:-1], "--test-name-pattern", test_pattern, cmd[-1]]
            return real_run(cmd, *args, **kwargs)

        with mock.patch.object(fixtures, "WEB", web_root), mock.patch.object(
            target.subprocess, "run", side_effect=scoped_run,
        ):
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(case)
        return result, stream.getvalue()


def _replace_unique(lines, old, new):
    matches = [idx for idx, line in enumerate(lines) if old in line]
    if len(matches) != 1:
        raise AssertionError(f"expected single occurrence of {old!r}, found {len(matches)}")
    if "\n" in new:
        raise AssertionError("replacement must remain single-line to preserve line numbers")
    lines[matches[0]] = lines[matches[0]].replace(old, new, 1)


class PR3825AttackWitness(unittest.TestCase):
    def test_cdp_command_deadline_budgeted_run_timeout_classifies_as_cdp_deadline_budgeted_run(self):
        # In web/src/a11y.profile.test.mjs, in_process_cdp_command_deadline runs Branch 0
        # (runChromium with commandTimeoutMs: 2500) alongside Branch 1 (assert.rejects).
        # When Branch 0 deterministically times out on Target.attachToTarget, chromiumPipe
        # rejects via setTimeout (Timeout._onTimeout in web/src/a11y.chromium.mjs), so V8
        # omits any async Promise.all / a11y.profile.test.mjs frame. The diagnostic must still
        # pinpoint assertion='cdp_deadline_budgeted_run' rather than degrading to unclassified.
        def mutate(lines):
            _replace_unique(
                lines,
                "setTimeout(() => reply({ sessionId: 'fictional-session' }), 900)",
                "/* deterministic hang for witness: never reply to Target.attachToTarget */",
            )
            _replace_unique(
                lines,
                "runChromium(command, '<title>Fictional slow</title>', 320, false, { commandTimeoutMs: 2500 }),",
                "runChromium(command, '<title>Fictional slow</title>', 320, false, { commandTimeoutMs: 120 }),",
            )
            _replace_unique(
                lines,
                "runChromium(command, '<title>Fictional slow</title>', 320, false, { commandTimeoutMs: 600 }),",
                "Promise.reject(new BrowserDiagnostic('Chromium did not answer Target.attachToTarget within 600 ms.')),",
            )

        result, output = _run_cleanup_against_temp_web(
            lambda web_root: _prepare_real_profile_copy(web_root, mutate),
            test_pattern=_LEAF_DEADLINE,
        )
        self.assertFalse(result.wasSuccessful())
        self.assertIn(
            "(case='in_process_cdp_command_deadline', category='runtime_error', assertion='cdp_deadline_budgeted_run')",
            output,
        )
        self.assertIn("assertion=cdp_deadline_budgeted_run", output)
        self.assertNotIn("assertion=unclassified", output)

    def test_cleanup_drain_line113_real_failure_classifies_as_cleanup_drain_trace_drained(self):
        # When the inherited Chromium pipe fails to write 'drained' before fs.rm runs,
        # web/src/a11y.profile.test.mjs:113 throws AssertionError inside the fs.rm mock.
        # Real removeProfile wraps it in BrowserDiagnostic('Chromium profile removal failed (unknown error).')
        # and profileCase catches it for line 279 assert.ifError(error). The diagnostic must
        # report cleanup_drain_trace_drained rather than misattributing to cleanup_drain_no_error.
        def mutate(lines):
            _replace_unique(
                lines,
                "['-e', \"require('node:fs').appendFileSync(process.argv[1], 'drained' + String.fromCharCode(10))\",",
                "['-e', \"require('node:fs').appendFileSync(process.argv[1], 'still_open' + String.fromCharCode(10))\",",
            )

        result, output = _run_cleanup_against_temp_web(
            lambda web_root: _prepare_real_profile_copy(web_root, mutate),
            test_pattern=_LEAF_DRAIN,
        )
        self.assertFalse(result.wasSuccessful())
        self.assertIn(
            "(case='cleanup_waits_for_inherited_pipe_drain', category='assertion_failure', assertion='cleanup_drain_trace_drained')",
            output,
        )
        self.assertIn("assertion=cleanup_drain_trace_drained", output)
        self.assertNotIn("assertion='cleanup_drain_no_error'", output)

    def test_unindented_actual_and_expected_error_stacks_cannot_spoof_assertion_id(self):
        # Real Node TAP serializes Error objects inside `actual:` and `expected:` with
        # unindented `error:` and `stack: |-` keys before `operator:`. When the outer
        # AssertionError has no stack (e.g. Error.stackTraceLimit = 0), operand stacks must
        # never bypass stop_metadata to spoof a mapped assertion_id.
        scenarios = (
            (
                "actual_error_operand",
                "const inner = new Error('fictional'); "
                "inner.stack = 'Error: fictional\\n    at fake (file:///repo/web/src/a11y.profile.test.mjs:509:1)'; "
                "const prev = Error.stackTraceLimit; Error.stackTraceLimit = 0; "
                "try { assert.equal(inner, null) } finally { Error.stackTraceLimit = prev }",
            ),
            (
                "expected_error_operand",
                "const expectedErr = new Error('fictional'); "
                "expectedErr.stack = 'Error: fictional\\n    at fake (file:///repo/web/src/a11y.profile.test.mjs:509:1)'; "
                "const prev = Error.stackTraceLimit; Error.stackTraceLimit = 0; "
                "try { assert.deepEqual(null, expectedErr) } finally { Error.stackTraceLimit = prev }",
            ),
        )
        for label, body in scenarios:
            with self.subTest(operand=label):
                mjs = (
                    "import assert from 'node:assert/strict'\n"
                    "import { describe, test } from 'node:test'\n"
                    f"describe({_ROOT!r}, () => {{\n"
                    f"  describe({_IN_PROCESS!r}, () => {{\n"
                    f"    describe({_BEHAVIOR!r}, () => {{\n"
                    f"      test({_LEAF_DEADLINE!r}, () => {{\n"
                    f"        {body}\n"
                    "      })\n"
                    "    })\n"
                    "  })\n"
                    "})\n"
                )

                def write_fixture(web_root, text=mjs):
                    src_dir = web_root / "src"
                    src_dir.mkdir(parents=True)
                    (src_dir / "a11y.profile.test.mjs").write_text(text, encoding="utf-8")

                result, output = _run_cleanup_against_temp_web(write_fixture)
                self.assertFalse(result.wasSuccessful())
                self.assertIn("(case='in_process_cdp_command_deadline', category='assertion_failure')", output)
                self.assertIn("assertion=unclassified", output)
                self.assertNotIn("cdp_deadline_slow_ok_result", output)


if __name__ == "__main__":
    unittest.main()
