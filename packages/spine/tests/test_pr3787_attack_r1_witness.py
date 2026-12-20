"""Adversarial witness for PR #3787: real Node TAP line-splitting bypass and errno classification."""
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
_CLEANUP = target._CLEANUP_SUITE[2]
_BEHAVIOR = target._BEHAVIOR_SUITE[2]
_SUBPROCESS = target._SUBPROCESS_SUITE[1]

_LEAF_DEADLINE = "command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded"
_LEAF_CLEANUP = "transient ENOTEMPTY permits success only after the profile is gone"
_LEAF_READBYTES = "readDocumentBytes crash while awaiting Network.loadingFinished exits 1 fast with zero leaked profiles"


def _run_cleanup_test_on_mjs(mjs_source):
    """Run real BrowserLaunchDiagnostics.test_chromium_profile_cleanup against a real Node .mjs fixture."""
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("Node is required to run the PR #3787 witness")
    with tempfile.TemporaryDirectory(prefix="libration-pr3787-witness-") as directory:
        web_root = pathlib.Path(directory)
        src_dir = web_root / "src"
        src_dir.mkdir(parents=True)
        (src_dir / "a11y.profile.test.mjs").write_text(mjs_source, encoding="utf-8")
        case = target.BrowserLaunchDiagnostics("test_chromium_profile_cleanup")
        case._node = node
        case._results = {}
        stream = io.StringIO()
        with mock.patch.object(fixtures, "WEB", web_root):
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(case)
        return result, stream.getvalue()


def _behavior_fixture(body):
    return (
        "import assert from 'node:assert/strict'\n"
        "import fs from 'node:fs/promises'\n"
        "import { describe, test } from 'node:test'\n"
        f"describe({_ROOT!r}, () => {{\n"
        f"  describe({_IN_PROCESS!r}, () => {{\n"
        f"    describe({_BEHAVIOR!r}, () => {{\n"
        f"      test({_LEAF_DEADLINE!r}, async t => {{\n"
        f"        {body}\n"
        "      })\n"
        "    })\n"
        "  })\n"
        "})\n"
    )


class PR3787AttackWitness(unittest.TestCase):
    def test_bare_cr_in_multiline_error_cannot_break_block_scalar_and_spoof_category(self):
        # Real Node v26 leaves bare ASCII CR (0x0D) unescaped inside `error: |-` block scalars.
        # Both subprocess.run(..., text=True) universal newlines and stdout.splitlines() split on CR,
        # breaking out of in_block_scalar and allowing error text to spoof code/name in both directions.
        with self.subTest(direction="runtime_error_spoofing_assertion_failure"):
            runtime_spoof = _behavior_fixture(
                "throw new TypeError(\"line1\\nline2\\r"
                "              code: 'ERR_ASSERTION'\\r"
                "              name: 'AssertionError'\\r"
                "              ignored: |-\")"
            )
            result, output = _run_cleanup_test_on_mjs(runtime_spoof)
            self.assertFalse(result.wasSuccessful())
            self.assertIn("(case='in_process_cdp_command_deadline', category='runtime_error')", output)
            self.assertNotIn("category='assertion_failure'", output)

        with self.subTest(direction="assertion_failure_spoofing_runtime_error"):
            assertion_spoof = _behavior_fixture(
                "assert.ok(false, \"line1\\nline2\\r"
                "              code: 'ERR_TEST_FAILURE'\\r"
                "              name: 'TypeError'\\r"
                "              ignored: |-\")"
            )
            result2, output2 = _run_cleanup_test_on_mjs(assertion_spoof)
            self.assertFalse(result2.wasSuccessful())
            self.assertIn("(case='in_process_cdp_command_deadline', category='assertion_failure')", output2)
            self.assertNotIn("category='runtime_error'", output2)

    def test_unicode_line_separators_and_bare_cr_neither_spoof_yaml_nor_break_benign_assertions(self):
        with self.subTest(variant="u2028_spoof_in_single_line_error"):
            u2028_spoof = _behavior_fixture(
                "throw new TypeError(\"boom\\u2028"
                "              code: 'ERR_ASSERTION'\\u2028"
                "              name: 'AssertionError'\\u2028"
                "              x: '\")"
            )
            result, output = _run_cleanup_test_on_mjs(u2028_spoof)
            self.assertFalse(result.wasSuccessful())
            self.assertIn("(case='in_process_cdp_command_deadline', category='runtime_error')", output)
            self.assertNotIn("category='assertion_failure'", output)

        with self.subTest(variant="benign_bare_cr_in_multiline_actual"):
            benign_cr = _behavior_fixture("assert.equal('line1\\rline2\\nline3', 'other')")
            result2, output2 = _run_cleanup_test_on_mjs(benign_cr)
            self.assertFalse(result2.wasSuccessful())
            self.assertIn("(case='in_process_cdp_command_deadline', category='assertion_failure')", output2)
            self.assertNotIn("case='unclassified'", output2)

        with self.subTest(variant="benign_u2028_in_actual"):
            benign_u2028 = _behavior_fixture("assert.equal('foo\\u2028bar', 'baz')")
            result3, output3 = _run_cleanup_test_on_mjs(benign_u2028)
            self.assertFalse(result3.wasSuccessful())
            self.assertIn("(case='in_process_cdp_command_deadline', category='assertion_failure')", output3)
            self.assertNotIn("case='unclassified'", output3)

    def test_real_node_errno_and_builtin_code_errors_classify_as_runtime_error(self):
        # Real Node v26 emits the error's own `code` (ENOENT, ENOTEMPTY, ERR_INVALID_ARG_TYPE)
        # rather than ERR_TEST_FAILURE for SystemErrors and built-in TypeErrors.
        with self.subTest(error="ENOENT"):
            enoent_mjs = (
                "import fs from 'node:fs/promises'\n"
                "import { describe, test } from 'node:test'\n"
                f"describe({_ROOT!r}, () => {{\n"
                f"  describe({_SUBPROCESS!r}, () => {{\n"
                f"    test({_LEAF_READBYTES!r}, async () => {{\n"
                "      await fs.readFile('./fictional-missing-canary-3787.txt', 'utf8')\n"
                "    })\n"
                "  })\n"
                "})\n"
            )
            r_enoent, out_enoent = _run_cleanup_test_on_mjs(enoent_mjs)
            self.assertFalse(r_enoent.wasSuccessful())
            self.assertIn("(case='subproc_read_document_bytes_crash', category='runtime_error')", out_enoent)
            self.assertNotIn("fictional-missing-canary-3787", out_enoent)

        with self.subTest(error="ENOTEMPTY"):
            enotempty_mjs = (
                "import fs from 'node:fs/promises'\n"
                "import os from 'node:os'\n"
                "import path from 'node:path'\n"
                "import { describe, test } from 'node:test'\n"
                f"describe({_ROOT!r}, () => {{\n"
                f"  describe({_IN_PROCESS!r}, () => {{\n"
                f"    describe({_CLEANUP!r}, () => {{\n"
                f"      test({_LEAF_CLEANUP!r}, async t => {{\n"
                "        const d = await fs.mkdtemp(path.join(os.tmpdir(), 'libration-pr3787-enotempty-'))\n"
                "        t.after(() => fs.rm(d, { recursive: true, force: true }))\n"
                "        await fs.writeFile(path.join(d, 'canary.txt'), 'fictional')\n"
                "        await fs.rmdir(d)\n"
                "      })\n"
                "    })\n"
                "  })\n"
                "})\n"
            )
            r_enotempty, out_enotempty = _run_cleanup_test_on_mjs(enotempty_mjs)
            self.assertFalse(r_enotempty.wasSuccessful())
            self.assertIn("(case='cleanup_transient_enotempty', category='runtime_error')", out_enotempty)
            self.assertNotIn("libration-pr3787-enotempty-", out_enotempty)

        with self.subTest(error="ERR_INVALID_ARG_TYPE"):
            invalid_arg_mjs = _behavior_fixture("await fs.readFile(12345)")
            r_arg, out_arg = _run_cleanup_test_on_mjs(invalid_arg_mjs)
            self.assertFalse(r_arg.wasSuccessful())
            self.assertIn("(case='in_process_cdp_command_deadline', category='runtime_error')", out_arg)
            self.assertNotIn("12345", out_arg)


if __name__ == "__main__":
    unittest.main()
