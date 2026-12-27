"""Zero-DB tests for tools/prelive_readiness.py (3_Engineering.md §8).

Fail-first behavioral tests driving the CLI through its public entry points
(`main()` and subprocess invocation) against synthetic repositories and the
live repository without any database or network access.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import pathlib
import re
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
CLI_PATH = REPO_ROOT / "tools" / "prelive_readiness.py"
EXPECTED_WALL_1_MSG = "BLOCKED (requires explicit Founder authorization — Wall 1)"

REQUIRED_GATES = (
    "standing_expected_failures",
    "migrations_and_ledgers",
    "wall_and_entry_integrity",
    "fictional_posture_and_no_leaks",
    "dependency_locks_and_digests",
    "security_and_floor_surfaces",
    "founder_go_live_authorization",
)

# Required security/floor surfaces verified by Gate 6.
REQUIRED_SURFACES = (
    "db/apply_harness.py",
    "packages/spine/tests/test_appeal_permanence.py",
    "packages/spine/tests/test_fictional_register.py",
    "packages/spine/tests/test_policy_floors.py",
    "packages/spine/tests/test_schema_immutability.py",
    "packages/spine/tests/test_access_matrix.py",
    "packages/spine/tests/test_appeals.py",
    "packages/spine/tests/test_confession.py",
    "packages/spine/tests/test_consent_carveout.py",
    "packages/spine/tests/test_delivery_receipt_matrix.py",
    "packages/spine/tests/test_member_surface_floor.py",
    "packages/spine/tests/test_pii.py",
    "packages/spine/tests/test_send_policy.py",
    "packages/spine/tests/test_stale_clock.py",
    "packages/spine/tests/test_tenancy_guard.py",
    "packages/spine/tests/test_understand.py",
    "packages/spine/tests/test_proof_export.py",
    "packages/spine/tests/test_proof_verify.py",
    "packages/spine/tests/test_process_export.py",
    "packages/spine/tests/test_third_party_verifier.py",
    "verifier/verify_libration_export.py",
    "packages/spine/tests/test_ac10_crash_replay.py",
    "packages/spine/tests/test_alarm_waiting_holds.py",
    "packages/spine/tests/test_console.py",
    "packages/spine/tests/test_damper.py",
    "packages/spine/tests/test_freeze.py",
    "packages/spine/tests/test_intake.py",
    "packages/spine/tests/test_page_delivery.py",
    "packages/spine/tests/test_restore_reach.py",
    "evals/run_evals.py",
)

_FAKE_SHA256 = "a" * 64
_FAKE_SINCE_SHA = "0" * 40


def _write(root: pathlib.Path, rel: str, content: str | bytes) -> pathlib.Path:
    dest = root / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        dest.write_bytes(content)
    else:
        dest.write_text(content, encoding="utf-8")
    return dest


def _build_clean_repo(root: pathlib.Path) -> pathlib.Path:
    """Create a complete synthetic repository passing technical Gates 1-6."""
    entry_text = "# Libration entry\nFictional campus data only (contact@example.edu, 555-0142).\n"
    _write(root, "AGENTS.md", entry_text)
    _write(root, "CLAUDE.md", entry_text)
    card_block = "\nCard text.\n"
    _write(
        root,
        "3_Engineering.md",
        f"# Engineering law\n<!-- CARD:BEGIN -->{card_block}<!-- CARD:END -->\n",
    )
    card_sha = hashlib.sha256(card_block.encode("utf-8")).hexdigest()
    _write(root, "REVIEW.md", "# Reviewer charge\nAttack the change.\n")

    # Copy canonical path_map.toml & CODEOWNERS from real repo so Gate 3 rules match reality.
    path_map_bytes = (REPO_ROOT / "road" / "path_map.toml").read_bytes()
    _write(root, "road/path_map.toml", path_map_bytes)
    codeowners_bytes = (REPO_ROOT / ".github" / "CODEOWNERS").read_bytes()
    _write(root, ".github/CODEOWNERS", codeowners_bytes)

    # Gate 2: contiguous 0001..0148 migrations + 0148 ledger.
    for n in range(1, 149):
        ver = f"{n:04d}"
        _write(
            root,
            f"db/migrations/{ver}_fictional_step.sql",
            (
                f"-- synthetic migration {ver}\n"
                "BEGIN;\n"
                "INSERT INTO spine.schema_migrations (version, file_sha256)\n"
                f"VALUES ('{ver}', 'synthetic');\n"
                "COMMIT;\n"
            ),
        )
    _write(
        root,
        "db/migrations/0148_fictional_step.ledger.toml",
        "# Synthetic ledger after frozen baseline.\n"
        "weakenings = []\n"
        "always_triggers = 0\n"
        "enable_rls = 0\n",
    )

    # Gate 1: clean Python + Web tests (with comment/string look-alikes that must NOT trigger).
    _write(
        root,
        "packages/spine/tests/test_clean_sample.py",
        (
            "import unittest\n\n"
            "# Comment mentioning expectedFailure and EXPECTED_FAILURE: must not trigger\n"
            "DOC = 'expectedFailure'\n\n"
            "class CleanSample(unittest.TestCase):\n"
            "    def test_ok(self):\n"
            "        self.assertTrue(True)\n"
        ),
    )
    _write(
        root,
        "web/src/CleanSample.test.tsx",
        (
            "// Comment mentioning `it.fails` and `test.fails` must not trigger.\n"
            "const note = 'it.fails(\"not active\") and // EXPECTED_FAILURE: fake';\n"
            "it('runs cleanly', () => {\n"
            "  expect(note).toBeTruthy()\n"
            "})\n"
        ),
    )

    # Gate 4: structural Gate A scaffold intact.
    _write(
        root,
        "infra/gate.tf",
        (
            'variable "gate_a_go" {\n'
            "  type = string\n"
            "  validation {\n"
            "    condition     = var.gate_a_go != var.gate_a_go\n"
            '    error_message = "Gate A closed."\n'
            "  }\n"
            "}\n"
        ),
    )

    # Gate 5: locked wheels, pinned Dockerfile, pinned test DB image.
    _write(
        root,
        "road/requirements.txt",
        (
            "--require-hashes\n"
            "--only-binary=:all:\n"
            f"fictional-pkg==1.0.0 --hash=sha256:{_FAKE_SHA256}\n"
        ),
    )
    _write(
        root,
        "Dockerfile",
        (
            f"FROM node:26-slim@sha256:{_FAKE_SHA256} AS console\n"
            f"FROM python:3.14-slim@sha256:{_FAKE_SHA256}\n"
            'CMD ["python3"]\n'
        ),
    )
    _write(
        root,
        "packages/spine/tests/db_util.py",
        f'IMAGE = "pgvector/pgvector:pg18@sha256:{_FAKE_SHA256}"\n',
    )

    # Gate 6: all required security/floor surfaces present & non-empty.
    for rel in REQUIRED_SURFACES:
        if rel == "evals/run_evals.py":
            _write(
                root,
                rel,
                (
                    f'CARD_SHA256 = "{card_sha}"\n'
                    "GATE_CHECK_WAIVERS = {\n"
                    '    "exit-drill": "WAIVED synthetic",\n'
                    '    "judgment-invariants": "WAIVED synthetic",\n'
                    "}\n"
                ),
            )
        else:
            _write(root, rel, f'"""Synthetic surface for {rel}."""\nSURFACE_PRESENT = True\n')

    return root


def _run_cli(args: list[str]) -> tuple[int, str, str]:
    """Run tools/prelive_readiness.py in-process through main()."""
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from tools import prelive_readiness  # noqa: E402

    out_buf, err_buf = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
        try:
            code = prelive_readiness.main(args)
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 2
    return code, out_buf.getvalue(), err_buf.getvalue()


def _gate_by_id(payload: dict, gate_id: str) -> dict:
    for gate in payload["gates"]:
        if gate["id"] == gate_id:
            return gate
    raise AssertionError(f"gate {gate_id!r} not found in {[g['id'] for g in payload['gates']]}")


class TestModeAndExitCodes(unittest.TestCase):
    def test_go_live_mode_always_blocks_wall_1_even_when_technical_gates_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            code, out, err = _run_cli(["--repo", str(repo), "--format", "json", "--exit-code"])
            self.assertEqual(code, 1, err)
            self.assertEqual(err, "")
            data = json.loads(out)
            self.assertEqual(data["schema_version"], 1)
            self.assertEqual(data["mode"], "go-live")
            self.assertFalse(data["overall_ready"])
            self.assertTrue(data["technical_ready"])
            self.assertFalse(data["go_live_ready"])
            self.assertEqual(data["verdict"], "not_ready")
            self.assertEqual(data["wall_1_go_live"], EXPECTED_WALL_1_MSG)
            self.assertEqual([g["id"] for g in data["gates"]], list(REQUIRED_GATES))
            g7 = _gate_by_id(data, "founder_go_live_authorization")
            self.assertEqual(g7["status"], "blocked")
            self.assertFalse(g7["ready"])
            self.assertTrue(g7["evaluated_in_overall"])

    def test_technical_and_dry_run_modes_pass_on_clean_repo_while_keeping_wall_1_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            for extra in (
                ["--mode", "technical"],
                ["--mode", "dry-run"],
                ["--allow-fictional-dry-run"],
            ):
                with self.subTest(flags=extra):
                    code, out, err = _run_cli(
                        ["--repo", str(repo), "--format", "json", "--exit-code", *extra]
                    )
                    self.assertEqual(code, 0, err + out)
                    data = json.loads(out)
                    self.assertEqual(data["mode"], "technical")
                    self.assertTrue(data["overall_ready"])
                    self.assertTrue(data["technical_ready"])
                    self.assertFalse(data["go_live_ready"])
                    self.assertEqual(data["verdict"], "ready")
                    self.assertEqual(data["wall_1_go_live"], EXPECTED_WALL_1_MSG)
                    g7 = _gate_by_id(data, "founder_go_live_authorization")
                    self.assertEqual(g7["status"], "blocked")
                    self.assertFalse(g7["ready"])
                    self.assertFalse(g7["evaluated_in_overall"])

    def test_contradictory_go_live_and_dry_run_flags_are_refused_with_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            code, _out, err = _run_cli(
                ["--repo", str(repo), "--mode", "go-live", "--allow-fictional-dry-run"]
            )
            self.assertEqual(code, 2)
            self.assertTrue(err)

    def test_without_exit_code_flag_returns_0_even_when_not_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            code, out, err = _run_cli(["--repo", str(repo), "--format", "json"])
            self.assertEqual(code, 0, err)
            data = json.loads(out)
            self.assertFalse(data["overall_ready"])


class TestGate1StandingExpectedFailures(unittest.TestCase):
    def test_detects_python_docstring_and_decorator_expected_failure_marks(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "packages/spine/tests/test_marked_demo.py",
                (
                    "import unittest\n\n"
                    "class DemoCase(unittest.TestCase):\n"
                    "    @unittest.expectedFailure\n"
                    "    def test_doc_and_dec(self):\n"
                    '        """EXPECTED_FAILURE: issue 999 waiting for cure.\n'
                    "        EXPECTED_FAILURE_PATH: packages/spine/demo.py\n"
                    '        """\n'
                    "        self.fail('waiting')\n\n"
                    "    @unittest.expectedFailure\n"
                    "    def test_bare_decorator(self):\n"
                    "        self.fail('undocumented')\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["python_mark_count"], 2)
            self.assertEqual(g1["details"]["web_mark_count"], 0)
            self.assertEqual(g1["details"]["total_marks"], 2)
            self.assertIn("packages/spine/tests/test_marked_demo.py", g1["details"]["files"])

    def test_detects_malformed_python_expected_failure_mark(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "packages/spine/tests/test_bad_mark.py",
                (
                    "import unittest\n\n"
                    "class BadMark(unittest.TestCase):\n"
                    "    def test_missing_path(self):\n"
                    '        """EXPECTED_FAILURE: missing path line."""\n'
                    "        self.assertTrue(True)\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertGreater(g1["details"]["malformed_count"], 0)

    def test_detects_web_it_fails_and_test_fails_and_ignores_comments_and_strings(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "web/src/console/Broken.test.tsx",
                (
                    "// EXPECTED_FAILURE: issue 941 demo\n"
                    "// EXPECTED_FAILURE_PATH: web/src/console/Broken.tsx\n"
                    "it.fails('one', () => { throw new Error('x') })\n"
                    "// EXPECTED_FAILURE: issue 942 demo\n"
                    "// EXPECTED_FAILURE_PATH: web/src/console/Broken.tsx\n"
                    "test.concurrent.fails('two', async () => { throw new Error('y') })\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["python_mark_count"], 0)
            self.assertEqual(g1["details"]["web_mark_count"], 2)
            self.assertEqual(g1["details"]["total_marks"], 2)
            self.assertIn("web/src/console/Broken.test.tsx", g1["details"]["files"])

    def test_detects_aliased_python_xfail_and_vitest_options_fails_true(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "packages/spine/tests/test_alias_xfail.py",
                (
                    "import unittest\n"
                    "from unittest import expectedFailure as xfail\n\n"
                    "class AliasedCase(unittest.TestCase):\n"
                    "    @xfail\n"
                    "    def test_aliased(self):\n"
                    "        self.fail('hidden')\n"
                ),
            )
            _write(
                repo,
                "web/src/OptFails.test.tsx",
                "it('options fails', { fails: true }, () => { throw new Error('x') })\n",
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["python_mark_count"], 1)
            self.assertEqual(g1["details"]["web_mark_count"], 1)

    def test_p1_6_web_lexer_regex_modifiers_generics_options_and_callback_no_false_positive(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            # Callback body containing `{ fails: true }` must NOT false-positive!
            _write(
                repo,
                "web/src/PassingCallback.test.tsx",
                (
                    "it('normal test with fails object in callback', () => {\n"
                    "  const payload = { fails: true }\n"
                    "  expect(payload.fails).toBe(true)\n"
                    "})\n"
                ),
            )
            code_clean, out_clean, err_clean = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code_clean, 0, err_clean + out_clean)

            # Regex literals `/[/*]/` and `/\`/`, generics, skipIf chains, quoted/nested options
            _write(
                repo,
                "web/src/TrickyMarks.test.tsx",
                (
                    "const rx1 = /[/*]/\n"
                    "it.fails('after slash-star regex', () => { throw new Error('a') })\n"
                    "const rx2 = /\\`/\n"
                    "test.fails<MyCtx>('generic fails', () => { throw new Error('b') })\n"
                    "it.skipIf(false).fails('skipIf chain', () => { throw new Error('c') })\n"
                    "test.each([1, 2]).fails('each then fails', () => { throw new Error('d') })\n"
                    "it('quoted key opt', { 'fails': true }, () => { throw new Error('e') })\n"
                    "test('nested opt', { retry: { count: 1 }, fails: true }, () => { throw new Error('f') })\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["web_mark_count"], 6)

    def test_p1_7_python_unittest_case_alias_functional_wrap_nested_and_subdir(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "packages/spine/tests/test_tricky_py.py",
                (
                    "import unittest\n"
                    "from unittest.case import expectedFailure as case_ef\n"
                    "local_ef = unittest.expectedFailure\n\n"
                    "class Outer(unittest.TestCase):\n"
                    "    @case_ef\n"
                    "    def test_from_case(self):\n"
                    "        self.fail('1')\n\n"
                    "    if True:\n"
                    "        @local_ef\n"
                    "        def test_in_if(self):\n"
                    "            self.fail('2')\n\n"
                    "    def test_wrapped(self):\n"
                    "        self.fail('3')\n"
                    "    test_wrapped = unittest.expectedFailure(test_wrapped)\n\n"
                    "    class Inner(unittest.TestCase):\n"
                    "        def test_nested_doc(self):\n"
                    '            """EXPECTED_FAILURE: nested class mark.\n'
                    "            EXPECTED_FAILURE_PATH: packages/spine/demo.py\n"
                    '            """\n'
                    "            self.fail('4')\n"
                ),
            )
            _write(
                repo,
                "packages/spine/tests/sub/test_in_subdir.py",
                (
                    "import unittest\n"
                    "class SubCase(unittest.TestCase):\n"
                    "    @unittest.expectedFailure\n"
                    "    def test_sub(self):\n"
                    "        self.fail('5')\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["python_mark_count"], 5)
            self.assertIn("packages/spine/tests/sub/test_in_subdir.py", g1["details"]["files"])

    def test_r2_4_python_detects_unittest_case_import_module_alias_and_annassign_wrap(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "packages/spine/tests/test_r2_4_py.py",
                (
                    "import unittest\n"
                    "from unittest import case as uc\n"
                    "from typing import Any\n"
                    "c = unittest.case\n\n"
                    "class R24Case(unittest.TestCase):\n"
                    "    @uc.expectedFailure\n"
                    "    def test_uc_import(self):\n"
                    "        self.fail('1')\n\n"
                    "    @c.expectedFailure\n"
                    "    def test_mod_alias(self):\n"
                    "        self.fail('2')\n\n"
                    "    def test_ann_wrapped(self):\n"
                    "        self.fail('3')\n"
                    "    test_ann_wrapped: Any = unittest.expectedFailure(test_ann_wrapped)\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["python_mark_count"], 3)

    def test_r2_6_web_regex_after_block_control_asi_generic_arrow_bracket_and_ts_const_opt(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "web/src/R26Web.test.tsx",
                (
                    "function helper() {}\n"
                    "/[/*]/.test('a')\n"
                    "it.fails('after block regex', () => { throw new Error('1') })\n"
                    "if (true) /[/*]/.test('b')\n"
                    "test.fails('after if regex', () => { throw new Error('2') })\n"
                    "const a = 1\n"
                    "/[/*]/.test('c')\n"
                    "test.fails<(x: number) => void>('generic arrow', () => { throw new Error('3') })\n"
                    "it['fails']('bracket single', () => { throw new Error('4') })\n"
                    'test["fails"](\'bracket double\', () => { throw new Error(\'5\') })\n'
                    "it('computed template key', { [`fails`]: true }, () => { throw new Error('6') })\n"
                    "test('ts as const opt', { ['fails']: true as const }, () => { throw new Error('7') })\n"
                    "it('paren true opt', { fails: (true) }, () => { throw new Error('8') })\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["web_mark_count"], 8)

    def test_sk_r1_p1_1_jsx_closing_tag_and_all_vitest_forms(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            # Positive control: normal passing JSX test with closing tags and comments must NOT false-positive.
            _write(
                repo,
                "web/src/CleanJsx.test.tsx",
                (
                    "it('renders clean jsx', () => {\n"
                    "  render(<div>hello</div>)\n"
                    "  render(<Box x={1}/>)\n"
                    "  expect(true).toBe(true) // trailing comment\n"
                    "})\n"
                ),
            )
            code_ok, out_ok, err_ok = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code_ok, 0, err_ok + out_ok)

            # All Side-Kick Round-1 JSX + Vitest forms MUST be caught.
            _write(
                repo,
                "web/src/SkR1Web.test.tsx",
                (
                    "render(<div>hello</div>); it.fails('after jsx close + comment', () => { throw new Error('1') }); // note\n"
                    "render(<div>a</div>); it.fails('between jsx closes', () => { throw new Error('2') }); render(<span>b</span>);\n"
                    "render(<Box x={1}/>); it.fails('after self-close jsx', () => { throw new Error('3') }); // note\n"
                    "it?.fails('optional chain', () => { throw new Error('4') })\n"
                    "vitest.test.fails('namespace prefix', () => { throw new Error('5') })\n"
                    "globalThis.it.fails('globalThis prefix', () => { throw new Error('6') })\n"
                    "(it).fails('parenthesized root', () => { throw new Error('7') })\n"
                    "const myTest = base.extend({}); myTest.fails('extended alias', () => { throw new Error('8') })\n"
                    "it.each`\n  a | b\n  ${1} | ${2}\n`('tagged template opt', { fails: true }, () => { throw new Error('9') })\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["web_mark_count"], 9)

    def test_sk_r1_p1_2_python_non_test_mixin_module_is_scanned(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "packages/spine/tests/shared_case.py",
                (
                    "import unittest\n"
                    "class SharedMixin:\n"
                    "    @unittest.expectedFailure\n"
                    "    def test_inherited_mark(self):\n"
                    "        self.fail('hidden in mixin')\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["python_mark_count"], 1)
            self.assertIn("packages/spine/tests/shared_case.py", g1["details"]["files"])

    def test_r2_local_p1_1_jsx_text_slashes_and_extended_vitest_aliases_and_destructured_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            # Positive control: clean JSX containing https:// and /* in text must NOT false-positive
            _write(
                repo,
                "web/src/CleanJsxUrl.test.tsx",
                (
                    "it('renders url and glob text cleanly', () => {\n"
                    "  render(<div>https://example.edu and glob: /*</div>)\n"
                    "  expect(true).toBe(true)\n"
                    "})\n"
                ),
            )
            code_ok, out_ok, err_ok = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code_ok, 0, err_ok + out_ok)

            _write(
                repo,
                "web/src/R2LocalWeb.test.tsx",
                (
                    "import { it as spec } from 'vitest'\n"
                    "render(<div>https://example.edu</div>); it.fails('after jsx url', () => { throw new Error('1') })\n"
                    "render(<div>glob: /*</div>); it.fails('after jsx slash-star', () => { throw new Error('2') })\n"
                    "const myTest = test.extend<MyFixtures>({ foo: 1 }); myTest.fails('generic extend', () => { throw new Error('3') })\n"
                    "const typedTest: typeof test = test.extend({ foo: 1 }); typedTest.fails('typed extend', () => { throw new Error('4') })\n"
                    "(vitest.test).fails('paren member chain', () => { throw new Error('5') })\n"
                    "spec.fails('import alias', () => { throw new Error('6') })\n"
                    "const myIt = it; myIt.fails('local alias', () => { throw new Error('7') })\n"
                    "const myNsIt = vitest.it; myNsIt.fails('ns alias', () => { throw new Error('8') })\n"
                    "const { fails } = it; fails('destructured fails', () => { throw new Error('9') })\n"
                    "const { fails: myFails } = vitest.test; myFails('destructured renamed fails', () => { throw new Error('10') })\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["web_mark_count"], 10)

    def test_sk_r2_p0_1_gate1_scans_python_expected_failure_outside_spine_tests(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "road/runner/test_demo_mark.py",
                (
                    "import unittest\n\n"
                    "class RoadRunnerDemo(unittest.TestCase):\n"
                    "    @unittest.expectedFailure\n"
                    "    def test_road_mark(self):\n"
                    "        self.fail('standing road mark')\n"
                ),
            )
            _write(
                repo,
                "tools/test_helper_mark.py",
                (
                    "import unittest\n\n"
                    "class ToolsDemo(unittest.TestCase):\n"
                    "    @unittest.expectedFailure\n"
                    "    def test_tools_mark(self):\n"
                    "        self.fail('standing tools mark')\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["python_mark_count"], 2)
            self.assertIn("road/runner/test_demo_mark.py", g1["details"]["files"])
            self.assertIn("tools/test_helper_mark.py", g1["details"]["files"])

    def test_sk_r2_p1_4_web_tsx_generics_tag_comments_multiline_attrs_and_vitest4_forms(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            # Positive control: clean TSX constructs + normal describe/suite must NOT false-positive.
            _write(
                repo,
                "web/src/CleanTsxR2.test.tsx",
                (
                    "const idExt = <T extends unknown>(x: T) => x\n"
                    "const idDef = <T = string>(x: T) => x\n"
                    "describe('clean suite', () => {\n"
                    "  suite('nested clean', () => {\n"
                    "    it('renders tricky jsx tags cleanly', () => {\n"
                    "      render(<Div /* a > b */ />)\n"
                    "      render(<Div // a > b\n        />)\n"
                    '      render(<Div title="line1\n>line2" />)\n'
                    "      render(<Table<string> data={[]} />)\n"
                    "      expect(idExt(idDef('ok'))).toBe('ok')\n"
                    "    })\n"
                    "  })\n"
                    "})\n"
                ),
            )
            code_ok, out_ok, err_ok = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code_ok, 0, err_ok + out_ok)

            # Every Side-Kick R2 TSX + Vitest 4.1.12 form MUST be caught.
            _write(
                repo,
                "web/src/SkR2Web.test.tsx",
                (
                    "const g1 = <T extends unknown>(x: T) => x; it.fails('after generic extends', () => { throw new Error('1') })\n"
                    "const g2 = <T = string>(x: T) => x; it.fails('after generic default', () => { throw new Error('2') })\n"
                    'const g3 = <const T = "hello">(x: T) => x; it.fails(\'after const generic literal\', () => { throw new Error(\'2b\') })\n'
                    "render(<Div /* a > b */ />); it.fails('after jsx block comment', () => { throw new Error('3') })\n"
                    "render(<Div // a > b\n  />); it.fails('after jsx line comment', () => { throw new Error('4') })\n"
                    'render(<Div title="line1\n>line2" />); it.fails(\'after multiline jsx attr\', () => { throw new Error(\'5\') })\n'
                    "render(<Table<string> data={[]} />); it.fails('after generic jsx tag', () => { throw new Error('6') })\n"
                    "describe('describe opts fails', { fails: true }, () => { it('inner', () => { throw new Error('7') }) })\n"
                    "suite('suite opts fails', { fails: true }, () => { it('inner', () => { throw new Error('8') }) })\n"
                    "const fAlias = it.fails; fAlias('alias of it.fails', () => { throw new Error('9') })\n"
                    "const fConc = test.concurrent.fails; fConc('alias of test.concurrent.fails', () => { throw new Error('10') })\n"
                    "const fParen = (vitest.test).concurrent.fails; fParen('paren alias', () => { throw new Error('10b') })\n"
                    "const { fails } = it.concurrent; fails('destructured from it.concurrent', () => { throw new Error('11') })\n"
                    "const { fails: seqFails } = test.sequential; seqFails('renamed destructured', () => { throw new Error('12') })\n"
                    "const { concurrent: { fails: nestedFails } } = it; nestedFails('nested destructured', () => { throw new Error('12b') })\n"
                    "it.fails.call(undefined, 'fails via call', () => { throw new Error('13') })\n"
                    "it.fails.apply(undefined, ['fails via apply', () => { throw new Error('14') }])\n"
                    "it.fails.bind(undefined)('fails via bind invoke', () => { throw new Error('15') })\n"
                    "const boundFails = it.fails.bind(undefined); boundFails('fails via bound alias', () => { throw new Error('16') })\n"
                    "it.call(undefined, 'opt fails via call', { fails: true }, () => { throw new Error('17') })\n"
                    "describe.concurrent('concurrent describe opts', { fails: true }, () => {})\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["web_mark_count"], 21)

    def test_sk_r2_p1_5_python_helper_alias_tuple_unpack_and_dunder_expecting_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            # Positive control: explicitly setting __unittest_expecting_failure__ = False must NOT trigger.
            _write(
                repo,
                "packages/spine/tests/test_false_flag_clean.py",
                (
                    "import unittest\n\n"
                    "class CleanFlagCase(unittest.TestCase):\n"
                    "    def test_not_failing(self):\n"
                    "        self.assertTrue(True)\n"
                    "    test_not_failing.__unittest_expecting_failure__ = False\n"
                ),
            )
            code_ok, out_ok, err_ok = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code_ok, 0, err_ok + out_ok)

            _write(
                repo,
                "packages/spine/tests/test_sk_r2_py.py",
                (
                    "import unittest\n\n"
                    "@unittest.expectedFailure\n"
                    "def _mod_helper(self):\n"
                    "    self.fail('1')\n\n"
                    "class SkR2PyCase(unittest.TestCase):\n"
                    "    test_from_mod_helper = _mod_helper\n\n"
                    "    @unittest.expectedFailure\n"
                    "    def _cls_helper(self):\n"
                    "        self.fail('2')\n"
                    "    test_from_cls_helper = _cls_helper\n\n"
                    "    def _raw_a(self):\n"
                    "        self.fail('3')\n"
                    "    def _raw_b(self):\n"
                    "        self.assertTrue(True)\n"
                    "    test_tup_a, test_tup_b = unittest.expectedFailure(_raw_a), _raw_b\n\n"
                    "    def _raw_c(self):\n"
                    "        self.fail('4')\n"
                    "    def _raw_d(self):\n"
                    "        self.assertTrue(True)\n"
                    "    [test_lst_a, test_lst_b] = [unittest.expectedFailure(_raw_c), _raw_d]\n\n"
                    "    def test_dunder_fn(self):\n"
                    "        self.fail('5')\n"
                    "    test_dunder_fn.__unittest_expecting_failure__ = True\n\n"
                    "    def test_setattr_fn(self):\n"
                    "        self.fail('6')\n"
                    "    setattr(test_setattr_fn, '__unittest_expecting_failure__', True)\n\n"
                    "    def test_mod_dunder(self):\n"
                    "        self.fail('7')\n\n"
                    "SkR2PyCase.test_mod_dunder.__unittest_expecting_failure__ = True\n"
                    "SkR2PyCase.test_post_cls_helper = SkR2PyCase._cls_helper\n\n"
                    "class ClassFlagCase(unittest.TestCase):\n"
                    "    __unittest_expecting_failure__ = True\n"
                    "    def test_cls_flag(self):\n"
                    "        self.fail('8')\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["python_mark_count"], 9)

    def test_sk_r3_p1_1_python_ast_walk_catches_cross_file_helper_factory_starred_unpack_dict_and_dunder_setattr(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            # 1. Cross-file decorated helper (never bound to a test_* in its own file)
            _write(
                repo,
                "packages/spine/tests/xfail_helper_lib.py",
                (
                    "import unittest\n\n"
                    "@unittest.expectedFailure\n"
                    "def shared_broken_helper(self):\n"
                    "    self.fail('cross-file helper')\n"
                ),
            )
            # 2. Nested-def factory, load_tests call wrap, starred unpack, __dict__ write,
            #    __setattr__ call, and expression-embedded setattr call
            _write(
                repo,
                "packages/spine/tests/test_sk_r3_ast_walk.py",
                (
                    "import unittest\n\n"
                    "def make_case():\n"
                    "    @unittest.expectedFailure\n"
                    "    def inner(self):\n"
                    "        self.fail('nested def')\n"
                    "    return inner\n\n"
                    "def load_tests(loader, standard_tests, pattern):\n"
                    "    def dyn(self):\n"
                    "        self.fail('load_tests')\n"
                    "    return unittest.expectedFailure(dyn)\n\n"
                    "class StarredAndDictCase(unittest.TestCase):\n"
                    "    def _f1(self):\n"
                    "        self.fail('starred')\n"
                    "    *_, test_starred = [1, 2, unittest.expectedFailure(_f1)]\n\n"
                    "    def test_dict_write(self):\n"
                    "        self.fail('dict')\n"
                    "    test_dict_write.__dict__['__unittest_expecting_failure__'] = True\n\n"
                    "    def test_dunder_setattr(self):\n"
                    "        self.fail('dunder_setattr')\n"
                    "    test_dunder_setattr.__setattr__('__unittest_expecting_failure__', True)\n\n"
                    "    def test_expr_setattr(self):\n"
                    "        self.fail('expr_setattr')\n"
                    "    _ = [setattr(test_expr_setattr, '__unittest_expecting_failure__', True)]\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["python_mark_count"], 7)
            self.assertIn("packages/spine/tests/xfail_helper_lib.py", g1["details"]["files"])
            self.assertIn("packages/spine/tests/test_sk_r3_ast_walk.py", g1["details"]["files"])

    def test_sk_r3_p1_2_web_tsx_brace_regex_nested_jsx_and_template_literal_type_args(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            # Positive control: clean TSX with regex in brace attr, nested JSX with apostrophe & /*,
            # and template-literal type arg containing `>` MUST pass.
            _write(
                repo,
                "web/src/CleanTsxR3.test.tsx",
                (
                    "it('renders tricky tsx cleanly', () => {\n"
                    "  render(<Div attr={/}/}>glob /*</Div>)\n"
                    "  render(<Div header={<span>don't</span>}>ok</Div>)\n"
                    "  render(<Div header={<span>a /* b</span>}>ok</Div>)\n"
                    "  render(<Table<`a>b`> data={[]} />)\n"
                    "})\n"
                ),
            )
            code_ok, out_ok, err_ok = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code_ok, 0, err_ok + out_ok)

            _write(
                repo,
                "web/src/SkR3Tsx.test.tsx",
                (
                    "render(<Div attr={/}/}>glob /*</Div>); it.fails('after regex brace attr', () => { throw new Error('1') })\n"
                    "render(<Div header={<span>don't</span>}>ok</Div>); it.fails('after nested jsx apostrophe', () => { throw new Error('2') })\n"
                    "render(<Div header={<span>a /* b</span>}>ok</Div>); it.fails('after nested jsx slash-star', () => { throw new Error('3') })\n"
                    "render(<Table<`a>b`> data={[]} />); it.fails('after template type arg gt', () => { throw new Error('4') })\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["web_mark_count"], 4)

    def test_sk_r3_p1_3_vitest_optional_call_indirect_paren_typed_alias_computed_destruct_and_opts_vars(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            # Positive control: clean vars and opts with fails: false MUST pass.
            _write(
                repo,
                "web/src/CleanOptsR3.test.tsx",
                (
                    "const safeOpts = { fails: false } as const\n"
                    "const fails = false\n"
                    "it('clean opts var', safeOpts, () => { expect(true).toBe(true) })\n"
                    "it('clean shorthand false', { fails }, () => { expect(true).toBe(true) })\n"
                ),
            )
            code_ok, out_ok, err_ok = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code_ok, 0, err_ok + out_ok)

            _write(
                repo,
                "web/src/SkR3Vitest.test.tsx",
                (
                    "it.fails?.('optional call on fails', () => { throw new Error('1') })\n"
                    "it?.('optional call with opts', { fails: true }, () => { throw new Error('2') })\n"
                    "(it.fails)('paren fails callee', () => { throw new Error('3') })\n"
                    "(0, it.fails)('indirect comma fails callee', () => { throw new Error('4') })\n"
                    "it('opts as const', { fails: true } as const, () => { throw new Error('5') })\n"
                    "it('paren opts', ({ fails: true }), () => { throw new Error('6') })\n"
                    "const fails = true; it('shorthand fails var', { fails }, () => { throw new Error('7') })\n"
                    "const opts = { fails: true }; it('opts var ref', opts, () => { throw new Error('8') })\n"
                    "const { ['fails']: compFails } = it; compFails('computed destruct', () => { throw new Error('9') })\n"
                    "let bareFails: any; ({ fails: bareFails } = it); bareFails('paren bare destruct', () => { throw new Error('10') })\n"
                    "const typedFails: (n: string, f: () => void) => void = it.fails; typedFails('fn-typed alias', () => { throw new Error('11') })\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["web_mark_count"], 11)

    def test_sk_r3_hardening_6_does_not_skip_build_or_dist_under_python_source_trees(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "packages/spine/tests/build/test_hidden.py",
                (
                    "import unittest\n\n"
                    "class HiddenInBuild(unittest.TestCase):\n"
                    "    @unittest.expectedFailure\n"
                    "    def test_hidden_in_build_dir(self):\n"
                    "        self.fail('hidden')\n"
                ),
            )
            _write(
                repo,
                "road/dist/test_hidden_dist.py",
                (
                    "import unittest\n\n"
                    "class HiddenInDist(unittest.TestCase):\n"
                    "    @unittest.expectedFailure\n"
                    "    def test_hidden_in_dist_dir(self):\n"
                    "        self.fail('hidden')\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
            self.assertEqual(g1["status"], "fail")
            self.assertEqual(g1["details"]["python_mark_count"], 2)
            self.assertIn("packages/spine/tests/build/test_hidden.py", g1["details"]["files"])
            self.assertIn("road/dist/test_hidden_dist.py", g1["details"]["files"])


class TestGate2MigrationsAndLedgers(unittest.TestCase):
    def test_fails_on_numbering_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            (repo / "db/migrations/0050_fictional_step.sql").unlink()
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
            self.assertEqual(g2["status"], "fail")
            self.assertFalse(g2["details"]["contiguous"])

    def test_fails_on_duplicate_migration_number(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "db/migrations/0148_duplicate_step.sql",
                "INSERT INTO spine.schema_migrations VALUES ('0148', 'dup');\n",
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
            self.assertEqual(g2["status"], "fail")
            self.assertIn("0148", g2["details"]["duplicate_versions"])

    def test_fails_when_post_frozen_migration_lacks_sibling_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            (repo / "db/migrations/0148_fictional_step.ledger.toml").unlink()
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
            self.assertEqual(g2["status"], "fail")
            self.assertIn("0148", g2["details"]["missing_ledgers"])

    def test_fails_on_invalid_ledger_syntax_or_unknown_key_or_inline_comment(self):
        cases = (
            "weakenings = [\n",
            "unknown_key = 1\n",
            "weakenings = []  # inline comment forbidden\n",
            'weakenings = ["""DROP CONSTRAINT"""]\n',
        )
        for bad_toml in cases:
            with self.subTest(bad_toml=bad_toml), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "db/migrations/0148_fictional_step.ledger.toml", bad_toml)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
                self.assertEqual(g2["status"], "fail")
                self.assertTrue(g2["details"]["ledger_errors"])

    def test_fails_when_frozen_baseline_0001_to_0147_is_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            for n in range(10, 149):
                p = repo / f"db/migrations/{n:04d}_fictional_step.sql"
                if p.exists():
                    p.unlink()
            (repo / "db/migrations/0148_fictional_step.ledger.toml").unlink()
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
            self.assertEqual(g2["status"], "fail")
            self.assertFalse(g2["details"]["frozen_baseline_intact"])

    def test_fails_when_self_record_is_only_inside_sql_comment(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "db/migrations/0148_fictional_step.sql",
                "-- INSERT INTO spine.schema_migrations VALUES ('0148', 'commented');\nSELECT 1;\n",
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
            self.assertEqual(g2["status"], "fail")
            self.assertTrue(g2["details"]["self_record_errors"])

    def test_p1_8_fails_when_self_record_is_in_nested_pg_block_comment_or_dollar_quote(self):
        cases = (
            (
                "nested_block_comment",
                "/* outer /* inner */ INSERT INTO spine.schema_migrations VALUES ('0148', 'x'); */\nSELECT 1;\n",
            ),
            (
                "dollar_quoted_string",
                "SELECT $$ INSERT INTO spine.schema_migrations VALUES ('0148', 'x'); $$;\n",
            ),
            (
                "tagged_dollar_quote",
                "SELECT $fn$ INSERT INTO spine.schema_migrations VALUES ('0148', 'x'); $fn$;\n",
            ),
        )
        for label, sql in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "db/migrations/0148_fictional_step.sql", sql)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
                self.assertEqual(g2["status"], "fail")
                self.assertTrue(g2["details"]["self_record_errors"])

    def test_r2_1_sql_rejects_quoted_insert_and_pg_escape_string(self):
        cases = (
            ("quoted_select", "SELECT 'INSERT INTO spine.schema_migrations', '0148';\n"),
            (
                "pg_escape_string",
                "SELECT E'\\'; INSERT INTO spine.schema_migrations VALUES (''0148'', ''x''); --';\n",
            ),
            (
                "pg_escape_lower",
                "SELECT e'\\'; INSERT INTO spine.schema_migrations VALUES (''0148'', ''x''); --';\n",
            ),
        )
        for label, sql in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "db/migrations/0148_fictional_step.sql", sql)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
                self.assertEqual(g2["status"], "fail")
                self.assertTrue(g2["details"]["self_record_errors"])

    def test_sk_r1_p1_2_sql_checks_exact_version_column_index(self):
        bad_cases = (
            (
                "wrong_column_index",
                "INSERT INTO spine.schema_migrations (version, description) VALUES ('0001', '0148');\n",
            ),
            (
                "missing_version_column",
                "INSERT INTO spine.schema_migrations (description) VALUES ('0148');\n",
            ),
            (
                "positional_second_column",
                "INSERT INTO spine.schema_migrations VALUES ('0001', '0148');\n",
            ),
        )
        for label, sql in bad_cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "db/migrations/0148_fictional_step.sql", sql)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
                self.assertEqual(g2["status"], "fail")
                self.assertTrue(g2["details"]["self_record_errors"])

        # Positive control: reversed column order with version at index 1 MUST pass!
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "db/migrations/0148_fictional_step.sql",
                "INSERT INTO spine.schema_migrations (file_sha256, version) VALUES ('synthetic', '0148');\n",
            )
            code, out, err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 0, err + out)

    def test_r2_local_p2_1_sql_quoted_uppercase_VERSION_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "db/migrations/0148_fictional_step.sql",
                'INSERT INTO spine.schema_migrations ("VERSION", file_sha256) VALUES (\'0148\', \'synthetic\');\n',
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
            self.assertEqual(g2["status"], "fail")
            self.assertTrue(g2["details"]["self_record_errors"])

    def test_sk_r2_p1_6_sql_double_quoted_schema_and_table_identifiers_are_case_sensitive(self):
        bad_cases = (
            (
                "quoted_both_upper",
                'INSERT INTO "SPINE"."SCHEMA_MIGRATIONS" (version, file_sha256) VALUES (\'0148\', \'synthetic\');\n',
            ),
            (
                "quoted_schema_upper",
                'INSERT INTO "SPINE".schema_migrations (version, file_sha256) VALUES (\'0148\', \'synthetic\');\n',
            ),
            (
                "quoted_table_upper",
                'INSERT INTO spine."SCHEMA_MIGRATIONS" (version, file_sha256) VALUES (\'0148\', \'synthetic\');\n',
            ),
            (
                "quoted_schema_mixed",
                'INSERT INTO "Spine"."schema_migrations" (version, file_sha256) VALUES (\'0148\', \'synthetic\');\n',
            ),
            (
                "quoted_table_mixed",
                'INSERT INTO "spine"."Schema_Migrations" (version, file_sha256) VALUES (\'0148\', \'synthetic\');\n',
            ),
        )
        for label, sql in bad_cases:
            with self.subTest(bad=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "db/migrations/0148_fictional_step.sql", sql)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
                self.assertEqual(g2["status"], "fail")
                self.assertTrue(g2["details"]["self_record_errors"])

        good_cases = (
            (
                "unquoted_upper",
                "INSERT INTO SPINE.SCHEMA_MIGRATIONS (VERSION, file_sha256) VALUES ('0148', 'synthetic');\n",
            ),
            (
                "quoted_lower",
                'INSERT INTO "spine"."schema_migrations" ("version", file_sha256) VALUES (\'0148\', \'synthetic\');\n',
            ),
            (
                "quoted_schema_unquoted_table_upper",
                'INSERT INTO "spine".SCHEMA_MIGRATIONS (version, file_sha256) VALUES (\'0148\', \'synthetic\');\n',
            ),
            (
                "unquoted_schema_upper_quoted_table_lower",
                'INSERT INTO SPINE."schema_migrations" (version, file_sha256) VALUES (\'0148\', \'synthetic\');\n',
            ),
        )
        for label, sql in good_cases:
            with self.subTest(good=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "db/migrations/0148_fictional_step.sql", sql)
                code, out, err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 0, f"{label}: {err}\n{out}")

    def test_sk_r3_p1_5_sql_double_quoted_comma_in_column_name_cannot_spoof_version_column(self):
        bad_cases = (
            (
                "quoted_comma_spoof",
                'INSERT INTO spine.schema_migrations ("a,version,b") VALUES (\'x\', \'0148\', \'y\');\n',
            ),
            (
                "quoted_comma_and_escaped_quote",
                'INSERT INTO spine.schema_migrations ("a"",version,b") VALUES (\'x\', \'0148\', \'y\');\n',
            ),
        )
        for label, sql in bad_cases:
            with self.subTest(bad=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "db/migrations/0148_fictional_step.sql", sql)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g2 = _gate_by_id(json.loads(out), "migrations_and_ledgers")
                self.assertEqual(g2["status"], "fail")
                self.assertTrue(g2["details"]["self_record_errors"])

        # Positive control: quoted column with comma BEFORE real version column at index 1 MUST pass!
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "db/migrations/0148_fictional_step.sql",
                'INSERT INTO spine.schema_migrations ("a,b", version) VALUES (\'x\', \'0148\');\n',
            )
            code, out, err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 0, err + out)


class TestGate3WallAndEntryIntegrity(unittest.TestCase):
    def test_fails_when_agents_and_claude_differ(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(repo, "CLAUDE.md", "# Different entry text\n")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
            self.assertEqual(g3["status"], "fail")
            self.assertFalse(g3["details"]["entry_files_byte_equal"])

    def test_fails_when_line_cap_exceeded(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            too_long = "# line\n" * 81
            _write(repo, "AGENTS.md", too_long)
            _write(repo, "CLAUDE.md", too_long)
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
            self.assertEqual(g3["status"], "fail")
            self.assertIn("AGENTS.md", g3["details"]["cap_violations"])

    def test_fails_when_required_wall_class_missing_from_path_map(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            minimal_map = (
                "rules = [\n"
                '  { glob = "3_Engineering.md", class = "WALL-LAW" },\n'
                '  { glob = "road/**", class = "WALL-RULE" },\n'
                "]\n\n"
                "[trust]\n"
                "widening = false\n"
                "widen_after = 40\n"
                "narrow_for = 20\n"
                f'since = "{_FAKE_SINCE_SHA}"\n'
            )
            _write(repo, "road/path_map.toml", minimal_map)
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
            self.assertEqual(g3["status"], "fail")
            self.assertIn("WALL-FOUNDER", g3["details"]["missing_wall_classes"])
            self.assertIn("FLOOR-TEST", g3["details"]["missing_wall_classes"])

    def test_fails_when_card_block_hash_disagrees_with_run_evals_pin(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "evals/run_evals.py",
                (
                    f'CARD_SHA256 = "{_FAKE_SHA256}"\n'
                    "GATE_CHECK_WAIVERS = {}\n"
                ),
            )
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
            self.assertEqual(g3["status"], "fail")
            self.assertFalse(g3["details"]["card_hash_ok"])
            self.assertNotIn(_FAKE_SHA256, out)

    def test_p0_3_card_sha256_fails_closed_on_missing_duplicate_dynamic_or_malformed(self):
        cases = (
            ("missing", "GATE_CHECK_WAIVERS = {}\n"),
            (
                "duplicate",
                f'CARD_SHA256 = "{_FAKE_SHA256}"\nCARD_SHA256 = "{_FAKE_SHA256}"\n',
            ),
            ("dynamic", "import os\nCARD_SHA256 = os.environ.get('X')\n"),
            ("short_hex", 'CARD_SHA256 = "abcd"\n'),
            ("syntax_error", "CARD_SHA256 = [\n"),
        )
        for label, src in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "evals/run_evals.py", src)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
                self.assertEqual(g3["status"], "fail")
                self.assertFalse(g3["details"]["card_hash_ok"])

    def test_r2_5_card_sha256_rejects_walrus_and_del_bindings(self):
        card_block = "\nCard text.\n"
        real_sha = hashlib.sha256(card_block.encode("utf-8")).hexdigest()
        cases = (
            ("walrus_overwrite", f'CARD_SHA256 = "{real_sha}"\n_ = (CARD_SHA256 := "bad")\n'),
            ("del_card_sha", f'CARD_SHA256 = "{real_sha}"\ndel CARD_SHA256\n'),
        )
        for label, src in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "evals/run_evals.py", src)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
                self.assertEqual(g3["status"], "fail")
                self.assertFalse(g3["details"]["card_hash_ok"])

    def test_card_sha256_accepts_realistic_run_evals_shape(self):
        card_block = "\nCard text.\n"
        real_sha = hashlib.sha256(card_block.encode("utf-8")).hexdigest()
        realistic_sys_exit = (
            '"""Synthetic run_evals module docstring."""\n'
            "from __future__ import annotations\n"
            "import hashlib, os, re, subprocess, sys, shlex\n\n"
            "GATES: list[tuple[str, str]] = [\n"
            '    ("canon-pins", "python3 evals/check_pins.py"),\n'
            "]\n"
            "GATE_CHECKS: list[tuple[str, str]] = [\n"
            '    ("notice-invariants", "python3 -m unittest packages.spine.tests.test_console_notices"),\n'
            "]\n"
            "GATE_CHECK_WAIVERS: dict[str, str] = {\n"
            '    "exit-drill": "WAIVED synthetic",\n'
            '    "judgment-invariants": "WAIVED synthetic",\n'
            "}\n"
            'CASES: list[tuple[str, "callable"]] = []\n'
            "PASS_THRESHOLD = 1.0\n"
            'CANON = "3_Engineering.md"\n'
            f'CARD_SHA256 = "{real_sha}"\n'
            '_CB = "<!-- CARD:" + "BEGIN -->"\n'
            '_CE = "<!-- CARD:" + "END -->"\n\n'
            "def run_card_guard(flag: bool = True, *, retries: int = -1) -> bool:\n"
            "    return flag and retries < 0\n\n"
            "def main() -> int:\n"
            "    return 0 if run_card_guard() else 1\n\n"
            'if __name__ == "__main__":\n'
            "    sys.exit(main())\n"
        )
        realistic_raise_exit = realistic_sys_exit.replace(
            "    sys.exit(main())\n",
            "    raise SystemExit(main())\n",
        ).replace(
            f'CARD_SHA256 = "{real_sha}"\n',
            f'CARD_SHA256: str = "{real_sha}"\n',
        )
        for label, src in (
            ("sys_exit_main", realistic_sys_exit),
            ("raise_system_exit_annotated", realistic_raise_exit),
        ):
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "evals/run_evals.py", src)
                code, out, err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 0, f"case={label} err={err} out={out}")
                g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
                self.assertEqual(g3["status"], "pass")
                self.assertTrue(g3["details"]["card_hash_ok"])
                self.assertIsNone(g3["details"]["card_error"])

    def test_card_sha256_rejects_closed_positive_evasion_vectors(self):
        card_block = "\nCard text.\n"
        real_sha = hashlib.sha256(card_block.encode("utf-8")).hexdigest()
        cases = (
            (
                "global_card_sha_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef mutate():\n    global CARD_SHA256\n    CARD_SHA256 = "bad"\n',
            ),
            (
                "conditional_if_true",
                f'if True:\n    CARD_SHA256 = "{real_sha}"\n',
            ),
            (
                "star_import",
                f'from os import *\nCARD_SHA256 = "{real_sha}"\n',
            ),
            (
                "globals_mutation_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef mutate():\n    globals()["CARD_SHA256"] = "bad"\n',
            ),
            (
                "sys_modules_in_func",
                f'import sys\nCARD_SHA256 = "{real_sha}"\ndef mutate():\n    sys.modules[__name__].CARD_SHA256 = "bad"\n',
            ),
            (
                "importlib_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef sneaky():\n    import importlib\n    return importlib\n',
            ),
            (
                "from_importlib_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef sneaky():\n    from importlib import import_module\n    return import_module\n',
            ),
            (
                "builtins_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef sneaky():\n    import builtins\n    return builtins\n',
            ),
            (
                "decorated_function",
                f'CARD_SHA256 = "{real_sha}"\n@staticmethod\ndef f():\n    return 1\n',
            ),
            (
                "call_default_side_effect",
                f'CARD_SHA256 = "{real_sha}"\ndef evil():\n    return 1\ndef f(x=evil()):\n    return x\n',
            ),
            (
                "kwonly_call_default",
                f'CARD_SHA256 = "{real_sha}"\ndef evil():\n    return 1\ndef f(*, x=evil()):\n    return x\n',
            ),
            (
                "chained_assignment",
                f'X = CARD_SHA256 = "{real_sha}"\n',
            ),
            (
                "bare_ann_plus_assign",
                f'CARD_SHA256: str\nCARD_SHA256 = "{real_sha}"\n',
            ),
            (
                "bare_ann_only",
                "CARD_SHA256: str\n",
            ),
            (
                "card_sha_binop_concat",
                f'CARD_SHA256 = "{real_sha[:32]}" + "{real_sha[32:]}"\n',
            ),
            (
                "non_trailing_main_guard",
                f'import sys\ndef main() -> int:\n    return 0\nif __name__ == "__main__":\n    sys.exit(main())\nCARD_SHA256 = "{real_sha}"\n',
            ),
            (
                "exec_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef sneaky():\n    exec("pass")\n',
            ),
            (
                "dunder_globals_attr",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    return f.__globals__\n',
            ),
            (
                "relative_import",
                f'from . import foo\nCARD_SHA256 = "{real_sha}"\n',
            ),
            (
                "import_as_card_sha",
                f'import os as CARD_SHA256\nCARD_SHA256 = "{real_sha}"\n',
            ),
            (
                "walrus_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    return (CARD_SHA256 := "bad")\n',
            ),
            (
                "del_card_sha_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    del CARD_SHA256\n',
            ),
            (
                "call_in_annotation",
                f'CARD_SHA256: evil() = "{real_sha}"\n',
            ),
        )
        for label, src in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "evals/run_evals.py", src)
                code, out, err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1, f"case={label} unexpectedly passed")
                self.assertEqual(err, "")
                g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
                self.assertEqual(g3["status"], "fail")
                self.assertFalse(g3["details"]["card_hash_ok"])
                self.assertEqual(
                    g3["details"]["card_error"],
                    "evals/run_evals.py must carry one unique static CARD_SHA256 string literal",
                )

    def test_card_sha256_error_messages_distinguish_syntax_format_and_nul(self):
        cases = (
            ("syntax_error", "CARD_SHA256 = [\n", "evals/run_evals.py has invalid Python syntax"),
            (
                "short_hex",
                'CARD_SHA256 = "abcd"\n',
                "evals/run_evals.py CARD_SHA256 must be a static 64-hex string literal",
            ),
            (
                "uppercase_hex",
                f'CARD_SHA256 = "{"A" * 64}"\n',
                "evals/run_evals.py CARD_SHA256 must be a static 64-hex string literal",
            ),
            (
                "nul_byte",
                b'CARD_SHA256 = "' + _FAKE_SHA256.encode("ascii") + b'"\x00\n',
                None,
            ),
        )
        for label, src, expected_err in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "evals/run_evals.py", src)
                code, out, err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                self.assertEqual(err, "")
                g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
                self.assertEqual(g3["status"], "fail")
                self.assertFalse(g3["details"]["card_hash_ok"])
                if expected_err is not None:
                    self.assertEqual(g3["details"]["card_error"], expected_err)
                else:
                    self.assertIn(
                        g3["details"]["card_error"],
                        (
                            "evals/run_evals.py has invalid Python syntax",
                            "evals/run_evals.py must carry one unique static CARD_SHA256 string literal",
                        ),
                    )

    def test_card_sha256_rejects_shadowing_sidecar_imports_introspection_and_eval_annotations(self):
        card_block = "\nCard text.\n"
        real_sha = hashlib.sha256(card_block.encode("utf-8")).hexdigest()
        cases = (
            # P0-1: dunder / builtin / imported-module shadowing and __name__ = "__main__"
            (
                "dunder_name_override",
                (
                    "import sys\n"
                    f'CARD_SHA256 = "{real_sha}"\n'
                    '__name__ = "__main__"\n'
                    "def main() -> int:\n"
                    "    return 0\n"
                    'if __name__ == "__main__":\n'
                    "    sys.exit(main())\n"
                ),
            ),
            (
                "dunder_func_name",
                f'CARD_SHA256 = "{real_sha}"\ndef __init__():\n    return 0\n',
            ),
            (
                "builtin_shadow_top_level",
                f'CARD_SHA256 = "{real_sha}"\nprint = 1\n',
            ),
            (
                "builtin_shadow_param",
                f'CARD_SHA256 = "{real_sha}"\ndef f(len):\n    return len\n',
            ),
            (
                "builtin_shadow_except",
                (
                    f'CARD_SHA256 = "{real_sha}"\n'
                    "def f():\n"
                    "    try:\n"
                    "        return 0\n"
                    "    except Exception as str:\n"
                    "        return str\n"
                ),
            ),
            (
                "imported_module_shadow_top_level",
                f'import sys\nCARD_SHA256 = "{real_sha}"\nsys = 1\n',
            ),
            (
                "imported_module_shadow_param",
                f'import sys\nCARD_SHA256 = "{real_sha}"\ndef f(sys):\n    return sys\n',
            ),
            # P0-2: closed-positive imports (no sidecars, aliases, or unapproved modules)
            (
                "top_level_sidecar_import",
                f'import _sidecar\nCARD_SHA256 = "{real_sha}"\n',
            ),
            (
                "aliased_allowed_import",
                f'import sys as s\nCARD_SHA256 = "{real_sha}"\n',
            ),
            (
                "from_os_import",
                f'from os import path\nCARD_SHA256 = "{real_sha}"\n',
            ),
            (
                "from_future_aliased",
                f'from __future__ import annotations as ann\nCARD_SHA256 = "{real_sha}"\n',
            ),
            (
                "import_inspect_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    import inspect\n    return inspect\n',
            ),
            (
                "import_operator_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    import operator\n    return operator\n',
            ),
            (
                "import_gc_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    import gc\n    return gc\n',
            ),
            (
                "relative_import_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    from . import sidecar\n    return sidecar\n',
            ),
            # P0-3: closed-positive AST nodes, builtins, scope, module & value attributes
            (
                "sys_getframe",
                f'import sys\nCARD_SHA256 = "{real_sha}"\ndef f():\n    return sys._getframe(0)\n',
            ),
            (
                "sys_module_escape",
                f'import sys\nCARD_SHA256 = "{real_sha}"\ndef f():\n    s = sys\n    return s\n',
            ),
            (
                "os_environ_attr",
                f'import os\nCARD_SHA256 = "{real_sha}"\ndef f():\n    return os.environ\n',
            ),
            (
                "subprocess_popen_attr",
                f'import subprocess\nCARD_SHA256 = "{real_sha}"\ndef f():\n    return subprocess.Popen\n',
            ),
            (
                "getattr_globals",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    return getattr(f, "__globals__")\n',
            ),
            (
                "str_format_globals",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    return "{{0.__globals__.missing}}".format(f)\n',
            ),
            (
                "str_format_map",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    return "{{x}}".format_map({{"x": 1}})\n',
            ),
            (
                "object_builtin_access",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    return object\n',
            ),
            (
                "class_def_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    class C:\n        pass\n    return C\n',
            ),
            (
                "lambda_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    return lambda: 1\n',
            ),
            (
                "unbound_name_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    return unknown_evil_symbol\n',
            ),
            (
                "attr_store_in_func",
                f'CARD_SHA256 = "{real_sha}"\ndef f(x):\n    x.strip = 1\n',
            ),
            # Delta P0-1: ListComp / For / Assign subscript target bypasses
            (
                "listcomp_target_globals_subscript",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    return [1 for globals()["CARD_SHA256"] in ["b" * 64]]\n',
            ),
            (
                "listcomp_target_exec_subscript",
                f'CARD_SHA256 = "{real_sha}"\nD = {{}}\ndef f():\n    return [1 for D[exec("pass")] in [1]]\n',
            ),
            (
                "for_target_globals_subscript",
                f'CARD_SHA256 = "{real_sha}"\ndef f():\n    for globals()["CARD_SHA256"] in ["b" * 64]:\n        pass\n',
            ),
            (
                "subscript_store_in_func",
                f'CARD_SHA256 = "{real_sha}"\nD = {{}}\ndef f():\n    D["k"] = 1\n',
            ),
            # P2-5: top-level annotation expression evaluation
            (
                "annotation_os_environ_subscript",
                f'import os\nCARD_SHA256 = "{real_sha}"\nX: os.environ["HOME"] = 1\n',
            ),
            (
                "annotation_attribute",
                f'import os\nCARD_SHA256 = "{real_sha}"\nX: os.path = 1\n',
            ),
            (
                "annotation_arbitrary_name",
                f'CARD_SHA256 = "{real_sha}"\nX: EvilType = 1\n',
            ),
            (
                "annotation_non_container_subscript",
                f'CARD_SHA256 = "{real_sha}"\nX: int[str] = 1\n',
            ),
        )
        for label, src in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "evals/run_evals.py", src)
                code, out, err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1, f"case={label} unexpectedly returned {code}: err={err}")
                self.assertEqual(err, "")
                g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
                self.assertEqual(g3["status"], "fail")
                self.assertFalse(g3["details"]["card_hash_ok"])
                self.assertEqual(
                    g3["details"]["card_error"],
                    "evals/run_evals.py must carry one unique static CARD_SHA256 string literal",
                )

    def test_p1_4_card_sha256_deep_nesting_fails_gate_3_cleanly_without_recursion_crash(self):
        card_block = "\nCard text.\n"
        real_sha = hashlib.sha256(card_block.encode("utf-8")).hexdigest()
        cases = (
            (
                "deep_add_2000_terms",
                f'CARD_SHA256 = "{real_sha}"\nX = ' + " + ".join(['"a"'] * 2000) + "\n",
            ),
            (
                "deep_bitor_annotation_2000_terms",
                f'CARD_SHA256 = "{real_sha}"\nX: ' + " | ".join(["str"] * 2000) + ' = "a"\n',
            ),
            (
                "deep_add_50000_terms",
                f'CARD_SHA256 = "{real_sha}"\nX = ' + " + ".join(['"a"'] * 50000) + "\n",
            ),
            (
                "deep_add_100000_terms_ast_parse_recursion",
                f'CARD_SHA256 = "{real_sha}"\nX = ' + " + ".join(["1"] * 100000) + "\n",
            ),
            (
                "deep_not_10000_terms_ast_parse_stack_overflow",
                f'CARD_SHA256 = "{real_sha}"\nX = ' + "not " * 10000 + "True\n",
            ),
        )
        for label, src in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "evals/run_evals.py", src)
                code, out, err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1, f"case={label} returned {code} instead of clean Gate 3 fail; err={err}")
                self.assertEqual(err, "")
                payload = json.loads(out)
                g3 = _gate_by_id(payload, "wall_and_entry_integrity")
                self.assertEqual(g3["status"], "fail")
                self.assertFalse(g3["details"]["card_hash_ok"])
                self.assertEqual(
                    g3["details"]["card_error"],
                    "evals/run_evals.py must carry one unique static CARD_SHA256 string literal",
                )

    def test_p1_2_deep_test_file_ast_parse_recursion_fails_gate_1_cleanly(self):
        cases = (
            ("add_2000_depth_bound", "X = " + " + ".join(["1"] * 2000) + "\n"),
            ("add_100000_recursion", "X = " + " + ".join(["1"] * 100000) + "\n"),
            ("not_10000_parser_stack", "X = " + "not " * 10000 + "True\n"),
        )
        for label, src in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "packages/spine/tests/test_deep_ast.py", src)
                code, out, err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1, f"case={label} returned {code} instead of clean Gate 1 fail; err={err}")
                self.assertEqual(err, "")
                payload = json.loads(out)
                g1 = _gate_by_id(payload, "standing_expected_failures")
                self.assertEqual(g1["status"], "fail")
                self.assertGreater(g1["details"]["malformed_count"], 0)

        # Explicitly exercise ast.parse RecursionError & MemoryError handlers on every OS/stack size.
        if str(REPO_ROOT) not in sys.path:
            sys.path.insert(0, str(REPO_ROOT))
        from tools import prelive_readiness  # noqa: E402

        real_ast_parse = prelive_readiness.ast.parse
        for exc_cls in (RecursionError, MemoryError):
            with self.subTest(mock_gate1=exc_cls.__name__), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "packages/spine/tests/test_deep_ast.py", "X = 1\n")

                def _fail_gate1(source, *args, _exc=exc_cls, **kwargs):
                    if str(kwargs.get("filename", "")).endswith("test_deep_ast.py"):
                        raise _exc("simulated ast.parse overflow")
                    return real_ast_parse(source, *args, **kwargs)

                with mock.patch.object(prelive_readiness.ast, "parse", side_effect=_fail_gate1):
                    code, out, err = _run_cli(
                        ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                    )
                self.assertEqual(code, 1, f"mock_gate1={exc_cls.__name__} returned {code}; err={err}")
                self.assertEqual(err, "")
                payload = json.loads(out)
                g1 = _gate_by_id(payload, "standing_expected_failures")
                self.assertEqual(g1["status"], "fail")
                self.assertEqual(g1["details"]["malformed_count"], 1)

            with self.subTest(mock_gate3_and_6=exc_cls.__name__), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                run_evals_text = (repo / "evals/run_evals.py").read_text(encoding="utf-8")

                def _fail_run_evals(source, *args, _exc=exc_cls, _target=run_evals_text, **kwargs):
                    if (
                        isinstance(source, bytes)
                        or str(kwargs.get("filename", "")).endswith("evals/run_evals.py")
                        or source == _target
                    ):
                        raise _exc("simulated ast.parse overflow")
                    return real_ast_parse(source, *args, **kwargs)

                with mock.patch.object(prelive_readiness.ast, "parse", side_effect=_fail_run_evals):
                    code, out, err = _run_cli(
                        ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                    )
                self.assertEqual(code, 1, f"mock_gate3_and_6={exc_cls.__name__} returned {code}; err={err}")
                self.assertEqual(err, "")
                payload = json.loads(out)
                g3 = _gate_by_id(payload, "wall_and_entry_integrity")
                self.assertEqual(g3["status"], "fail")
                self.assertFalse(g3["details"]["card_hash_ok"])
                self.assertEqual(
                    g3["details"]["card_error"],
                    "evals/run_evals.py must carry one unique static CARD_SHA256 string literal",
                )
                g6 = _gate_by_id(payload, "security_and_floor_surfaces")
                self.assertEqual(g6["status"], "fail")

    def test_p0_5_malformed_path_map_types_never_crash_with_traceback(self):
        cases = (
            'trust = 123\nrules = []\n',
            f'rules = "not-a-list"\n[trust]\nwidening = false\nwiden_after = 40\nnarrow_for = 20\nsince = "{_FAKE_SINCE_SHA}"\n',
            f'rules = [123]\n[trust]\nwidening = false\nwiden_after = 40\nnarrow_for = 20\nsince = "{_FAKE_SINCE_SHA}"\n',
        )
        for bad_toml in cases:
            with self.subTest(bad_toml=bad_toml), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "road/path_map.toml", bad_toml)
                code, out, err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1, f"expected clean Gate 3 fail (exit 1), got {code}: {err}")
                self.assertEqual(err, "")
                g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
                self.assertEqual(g3["status"], "fail")
                self.assertFalse(g3["details"]["path_map_valid"])

    def test_p1_9_fails_on_downgraded_critical_path_retired_wall_or_trust_widening(self):
        # 1. Downgrade 3_Engineering.md from WALL-LAW to PROSE
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            orig = (repo / "road/path_map.toml").read_text(encoding="utf-8")
            tampered = orig.replace(
                '{ glob = "3_Engineering.md", class = "WALL-LAW" }',
                '{ glob = "3_Engineering.md", class = "PROSE" }',
            )
            _write(repo, "road/path_map.toml", tampered)
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
            self.assertEqual(g3["status"], "fail")
            self.assertTrue(g3["details"]["misclassified_critical_paths"])

        # 2. Mark a FLOOR-TEST rule as retired = true
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            orig = (repo / "road/path_map.toml").read_text(encoding="utf-8")
            tampered = orig.replace(
                '{ glob = "packages/spine/tests/test_policy_floors.py", class = "FLOOR-TEST" }',
                '{ glob = "packages/spine/tests/test_policy_floors.py", class = "FLOOR-TEST", retired = true }',
            )
            _write(repo, "road/path_map.toml", tampered)
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
            self.assertEqual(g3["status"], "fail")
            self.assertGreater(g3["details"]["retired_wall_rule_count"], 0)

        # 3. Enable trust.widening = true
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            orig = (repo / "road/path_map.toml").read_text(encoding="utf-8")
            _write(repo, "road/path_map.toml", orig.replace("\nwidening = false\n", "\nwidening = true\n"))
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
            self.assertEqual(g3["status"], "fail")
            self.assertTrue(g3["details"]["trust_widening"])

    def test_sk_r1_p0_3_deleted_canonical_wall_founder_rules_fail_gate_3_without_leak(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            orig = (repo / "road/path_map.toml").read_text(encoding="utf-8")
            # Strip all canonical WALL-FOUNDER lines and substitute one dummy WALL-FOUNDER rule.
            kept_lines = [ln for ln in orig.splitlines() if '"WALL-FOUNDER"' not in ln]
            tampered = "\n".join(kept_lines).replace(
                "rules = [",
                'rules = [\n  { glob = "dummy_nonexistent_placeholder/**", class = "WALL-FOUNDER" },',
                1,
            ) + "\n"
            _write(repo, "road/path_map.toml", tampered)
            if str(REPO_ROOT) not in sys.path:
                sys.path.insert(0, str(REPO_ROOT))
            from road import codeowners, tier  # noqa: E402
            _write(
                repo,
                ".github/CODEOWNERS",
                codeowners.render(tier.load_map(str(repo / "road/path_map.toml"))),
            )
            for fmt in ("json", "markdown"):
                with self.subTest(fmt=fmt):
                    code, out, err = _run_cli(
                        ["--repo", str(repo), "--mode", "technical", "--format", fmt, "--exit-code"]
                    )
                    self.assertEqual(code, 1, err)
                    for forbidden in ("sh" + "eets", "foun" + "der-lane", "seal" + "ed-lane", "DOS" + "SIER", "ANS" + "WERS"):
                        self.assertNotIn(forbidden, out + err)
                    if fmt == "json":
                        g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
                        self.assertEqual(g3["status"], "fail")
                        self.assertFalse(g3["details"]["canonical_founder_rules_intact"])

    def test_r2_local_p0_2_shadowing_wall_law_rule_before_wall_founder_fails_gate_3_without_leak(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            orig = (repo / "road/path_map.toml").read_text(encoding="utf-8")
            # Prepend a shadowing WALL-LAW rule for a canonical WALL-FOUNDER glob while keeping all canonical lines!
            wf_glob = "sh" + "eets/**"
            tampered = orig.replace(
                "rules = [\n",
                f'rules = [\n  {{ glob = "{wf_glob}", class = "WALL-LAW" }},\n',
                1,
            )
            _write(repo, "road/path_map.toml", tampered)
            if str(REPO_ROOT) not in sys.path:
                sys.path.insert(0, str(REPO_ROOT))
            from road import codeowners, tier  # noqa: E402
            _write(
                repo,
                ".github/CODEOWNERS",
                codeowners.render(tier.load_map(str(repo / "road/path_map.toml"))),
            )
            for fmt in ("json", "markdown"):
                with self.subTest(fmt=fmt):
                    code, out, err = _run_cli(
                        ["--repo", str(repo), "--mode", "technical", "--format", fmt, "--exit-code"]
                    )
                    self.assertEqual(code, 1, err)
                    for forbidden in ("sh" + "eets", "foun" + "der-lane", "seal" + "ed-lane", "DOS" + "SIER", "ANS" + "WERS"):
                        self.assertNotIn(forbidden, out + err)
                    if fmt == "json":
                        g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
                        self.assertEqual(g3["status"], "fail")
                        self.assertFalse(g3["details"]["canonical_founder_rules_intact"])

    def test_sk_r2_p0_3_narrow_non_founder_rule_prepended_before_wall_founder_fails_gate_3(self):
        narrow_rules = (
            ("narrow_sheets_wall_law", '  { glob = "' + "sh" + 'eets/budget_2026.md", class = "WALL-LAW" },'),
            ("narrow_answers_wall_law", '  { glob = "crucible/ANS' + 'WERS_2026.md", class = "WALL-LAW" },'),
            ("narrow_other_prose", '  { glob = "docs/unrelated_narrow.md", class = "PROSE" },'),
        )
        for label, rule_line in narrow_rules:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                orig = (repo / "road/path_map.toml").read_text(encoding="utf-8")
                tampered = orig.replace("rules = [\n", f"rules = [\n{rule_line}\n", 1)
                _write(repo, "road/path_map.toml", tampered)
                if str(REPO_ROOT) not in sys.path:
                    sys.path.insert(0, str(REPO_ROOT))
                from road import codeowners, tier  # noqa: E402
                _write(
                    repo,
                    ".github/CODEOWNERS",
                    codeowners.render(tier.load_map(str(repo / "road/path_map.toml"))),
                )
                for fmt in ("json", "markdown"):
                    code, out, err = _run_cli(
                        ["--repo", str(repo), "--mode", "technical", "--format", fmt, "--exit-code"]
                    )
                    self.assertEqual(code, 1, err)
                    for forbidden in ("sh" + "eets", "foun" + "der-lane", "seal" + "ed-lane", "DOS" + "SIER", "ANS" + "WERS"):
                        self.assertNotIn(forbidden, out + err)
                    if fmt == "json":
                        g3 = _gate_by_id(json.loads(out), "wall_and_entry_integrity")
                        self.assertEqual(g3["status"], "fail")
                        self.assertFalse(g3["details"]["canonical_founder_rules_intact"])


class TestGate4FictionalPostureAndNoLeaks(unittest.TestCase):
    def test_fails_on_key_shape_secret_without_echoing_secret(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            planted_key = "AKIA" + "0123456789ABCDEF"
            _write(repo, "config/sample.txt", f"token = {planted_key}\n")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            self.assertNotIn(planted_key, out)
            g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
            self.assertEqual(g4["status"], "fail")
            self.assertGreater(g4["details"]["key_shape_count"], 0)

    def test_p1_10_hcl_comments_default_deleted_gate_tf_sha256_key_and_untracked_git_files(self):
        # 1. Commented-out validation or default value or deleted gate.tf while infra/ exists
        hcl_cases = (
            ("hash_commented", 'variable "gate_a_go" {\n  type = string\n  # condition = var.gate_a_go != var.gate_a_go\n}\n'),
            ("slash_commented", 'variable "gate_a_go" {\n  type = string\n  // condition = var.gate_a_go != var.gate_a_go\n}\n'),
            ("block_commented", 'variable "gate_a_go" {\n  type = string\n  /* validation { condition = var.gate_a_go != var.gate_a_go } */\n}\n'),
            (
                "has_default",
                'variable "gate_a_go" {\n  type = string\n  default = "open"\n'
                '  validation {\n    condition = var.gate_a_go != var.gate_a_go\n    error_message = "x"\n  }\n}\n',
            ),
            ("deleted", None),
        )
        for label, tf_text in hcl_cases:
            with self.subTest(hcl=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                if tf_text is None:
                    (repo / "infra/gate.tf").unlink()
                else:
                    _write(repo, "infra/gate.tf", tf_text)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
                self.assertEqual(g4["status"], "fail")
                self.assertFalse(g4["details"]["infra_gate_a_closed"])

        # 2. Key shape inside .sha256 file MUST be caught
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            planted_key = "AKIA" + "9876543210ABCDEF"
            _write(repo, "artifacts/manifest.sha256", f"{planted_key}\n")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            self.assertNotIn(planted_key, out)
            g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
            self.assertEqual(g4["status"], "fail")
            self.assertGreater(g4["details"]["key_shape_count"], 0)

        # 3. Untracked non-ignored secret file inside a git repo MUST be caught
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            clean_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True, env=clean_env)
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, env=clean_env)
            planted_email = "untracked.person" + "@" + "realcampus.org"
            _write(repo, "docs/untracked_leak.md", f"Contact {planted_email}\n")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            self.assertNotIn(planted_email, out)
            g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
            self.assertEqual(g4["status"], "fail")
            self.assertGreater(g4["details"]["non_fictional_pii_count"], 0)

    def test_p0_1_secret_or_pii_filenames_never_leak_across_gates_1_2_and_4(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            key_tok = "AKIA" + "ABCDEF0123456789"
            email_tok = "leak.user" + "@" + "realcampus.org"
            # Gate 1: marked Python test whose filename contains a key shape
            _write(
                repo,
                f"packages/spine/tests/test_{key_tok}.py",
                (
                    "import unittest\n"
                    "class LeakName(unittest.TestCase):\n"
                    "    @unittest.expectedFailure\n"
                    "    def test_x(self):\n"
                    "        self.fail('x')\n"
                ),
            )
            # Gate 2: stray file in db/migrations whose filename contains non-fictional email
            _write(repo, f"db/migrations/{email_tok}.txt", "stray\n")
            for fmt in ("json", "markdown"):
                with self.subTest(fmt=fmt):
                    code, out, err = _run_cli(
                        ["--repo", str(repo), "--mode", "technical", "--format", fmt, "--exit-code"]
                    )
                    self.assertEqual(code, 1, err)
                    self.assertNotIn(key_tok, out + err)
                    self.assertNotIn(email_tok, out + err)

    def test_r2_3_hcl_rejects_or_true_and_string_or_heredoc_spoofed_condition(self):
        cases = (
            (
                "or_true_bypass",
                'variable "gate_a_go" {\n  type = string\n  validation {\n'
                '    condition = var.gate_a_go != var.gate_a_go || true\n'
                '    error_message = "bypassed"\n  }\n}\n',
            ),
            (
                "string_spoof",
                'variable "gate_a_go" {\n  type = string\n  validation {\n'
                '    condition = true\n'
                '    error_message = "condition = var.gate_a_go != var.gate_a_go"\n  }\n}\n',
            ),
            (
                "heredoc_spoof",
                'variable "gate_a_go" {\n  type = string\n  validation {\n'
                '    condition = true\n'
                '    error_message = <<EOF\ncondition = var.gate_a_go != var.gate_a_go\nEOF\n  }\n}\n',
            ),
        )
        for label, tf_text in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "infra/gate.tf", tf_text)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
                self.assertEqual(g4["status"], "fail")
                self.assertFalse(g4["details"]["infra_gate_a_closed"])

    def test_fails_on_non_fictional_email_or_phone_without_echoing_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            planted_email = "real.person" + "@" + "realcampus.org"
            planted_phone = "(" + "202" + ") " + "456" + "-" + "1111"
            _write(repo, "docs/note.md", f"Reach {planted_email} or {planted_phone}\n")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            self.assertNotIn(planted_email, out)
            self.assertNotIn(planted_phone, out)
            g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
            self.assertEqual(g4["status"], "fail")
            self.assertGreaterEqual(g4["details"]["non_fictional_pii_count"], 2)

    def test_fails_if_infra_gate_a_guard_is_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(repo, "infra/gate.tf", 'variable "gate_a_go" { type = string }\n')
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
            self.assertEqual(g4["status"], "fail")
            self.assertFalse(g4["details"]["infra_gate_a_closed"])

    def test_fails_on_key_shape_in_filename_without_echoing_filename(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            bad_name = "AKIA" + "1234567890ABCDEF"
            _write(repo, f"docs/{bad_name}.txt", "fictional\n")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            self.assertNotIn(bad_name, out)
            g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
            self.assertEqual(g4["status"], "fail")
            self.assertGreater(g4["details"]["key_shape_count"], 0)

    def test_sk_r1_p0_1_hcl_multiline_comment_and_override_tf_files(self):
        # 1. Multiline block-comment continuation bypasses
        hcl_bypass_cases = (
            (
                "multiline_comment_or_true",
                'variable "gate_a_go" {\n  type = string\n  validation {\n'
                '    condition = var.gate_a_go != var.gate_a_go /*\n*/ || true\n'
                '    error_message = "bypassed"\n  }\n}\n',
            ),
            (
                "multiline_comment_ternary",
                'variable "gate_a_go" {\n  type = string\n  validation {\n'
                '    condition = var.gate_a_go != var.gate_a_go /*\n*/ ? true : true\n'
                '    error_message = "bypassed"\n  }\n}\n',
            ),
        )
        for label, tf_text in hcl_bypass_cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "infra/gate.tf", tf_text)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
                self.assertEqual(g4["status"], "fail")
                self.assertFalse(g4["details"]["infra_gate_a_closed"])

        # 2. Terraform override files and duplicate gate_a_go declarations in other infra/*.tf*
        override_cases = (
            (
                "gate_override_tf",
                "infra/gate_override.tf",
                'variable "gate_a_go" { default = "open" }\n',
            ),
            (
                "override_tf",
                "infra/override.tf",
                'variable "gate_a_go" { default = "open" }\n',
            ),
            (
                "override_tf_json",
                "infra/override.tf.json",
                '{"variable": {"gate_a_go": {"default": "open"}}}\n',
            ),
            (
                "extra_tf_redeclare",
                "infra/extra.tf",
                'variable "gate_a_go" { type = string }\n',
            ),
        )
        for label, rel, body in override_cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, rel, body)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
                self.assertEqual(g4["status"], "fail")
                self.assertFalse(g4["details"]["infra_gate_a_closed"])

    def test_sk_r1_p0_2_gitignore_matched_secret_and_pii_are_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(repo, ".gitignore", "local_secrets/\n")
            clean_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True, env=clean_env)
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, env=clean_env)
            planted_tok = "ghp_" + ("A1b2C3d4E5f6" * 3)
            planted_email = "ignored.secret" + "@" + "realcampus.org"
            _write(repo, "local_secrets/prod_creds.txt", f"token={planted_tok}\nemail={planted_email}\n")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            self.assertNotIn(planted_tok, out)
            self.assertNotIn(planted_email, out)
            g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
            self.assertEqual(g4["status"], "fail")
            self.assertGreater(g4["details"]["key_shape_count"], 0)
            self.assertGreater(g4["details"]["non_fictional_pii_count"], 0)

    def test_r2_local_p0_1_tofu_files_hcl_template_interp_and_unquoted_var_label(self):
        # 1. OpenTofu .tofu / .tofu.json override and redeclaration files
        tofu_cases = (
            ("gate_override_tofu", "infra/gate_override.tofu", 'variable "gate_a_go" { default = "open" }\n'),
            ("override_tofu", "infra/override.tofu", 'variable "gate_a_go" { default = "open" }\n'),
            ("override_tofu_json", "infra/override.tofu.json", '{"variable": {"gate_a_go": {"default": "open"}}}\n'),
            ("gate_tofu", "infra/gate.tofu", 'variable "gate_a_go" { default = "open" }\n'),
            ("extra_tofu", "infra/extra.tofu", 'variable "gate_a_go" { type = string }\n'),
            ("extra_tofu_json", "infra/extra.tofu.json", '{"variable": {"gate_a_go": {"type": "string"}}}\n'),
            ("unquoted_other_tf", "infra/extra.tf", 'variable gate_a_go { default = "open" }\n'),
        )
        for label, rel, body in tofu_cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, rel, body)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
                self.assertEqual(g4["status"], "fail")
                self.assertFalse(g4["details"]["infra_gate_a_closed"])

        # 2. HCL2 template interpolation quote-desync & unquoted variable label in gate.tf
        gate_tf_cases = (
            (
                "hcl_interp_quote_desync",
                'variable "gate_a_go" {\n'
                '  type = string\n'
                '  description = "${" default = \\"OPEN\\" "}"\n'
                '  validation {\n'
                '    condition = true\n'
                '    error_message = "${" condition = var.gate_a_go != var.gate_a_go /*"}"\n'
                '  }\n'
                '}\n',
            ),
            (
                "hcl_interp_in_error_msg",
                'variable "gate_a_go" {\n'
                '  type = string\n'
                '  validation {\n'
                '    condition = var.gate_a_go != var.gate_a_go\n'
                '    error_message = "${var.gate_a_go}"\n'
                '  }\n'
                '}\n',
            ),
            (
                "unquoted_duplicate_label",
                'variable "gate_a_go" {\n'
                '  type = string\n'
                '  validation {\n'
                '    condition = var.gate_a_go != var.gate_a_go\n'
                '    error_message = "closed"\n'
                '  }\n'
                '}\n'
                'variable gate_a_go {\n'
                '  default = "bypass"\n'
                '}\n',
            ),
        )
        for label, tf_text in gate_tf_cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "infra/gate.tf", tf_text)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
                self.assertEqual(g4["status"], "fail")
                self.assertFalse(g4["details"]["infra_gate_a_closed"])

    def test_sk_r2_p0_2_hcl2_hyphenated_heredoc_and_heredoc_inside_template_interp(self):
        # Positive control: clean non-interpolated hyphenated heredoc error_message with no default MUST pass.
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(
                repo,
                "infra/gate.tf",
                (
                    'variable "gate_a_go" {\n'
                    "  type = string\n"
                    "  validation {\n"
                    "    condition     = var.gate_a_go != var.gate_a_go\n"
                    "    error_message = <<-END-DOC\n"
                    "      Gate A remains closed.\n"
                    "    END-DOC\n"
                    "  }\n"
                    "}\n"
                ),
            )
            code_ok, out_ok, err_ok = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code_ok, 0, err_ok + out_ok)

        attack_cases = (
            (
                "hyphenated_heredoc_spoof_and_swallow",
                'variable "gate_a_go" {\n'
                "  type = string\n"
                "  description = <<END-DOC\n"
                "  validation {\n"
                "    condition = var.gate_a_go != var.gate_a_go\n"
                '    error_message = "spoofed"\n'
                "  }\n"
                '  "\n'
                "END-DOC\n"
                '  default = "WIDE_OPEN"\n'
                "}\n",
            ),
            (
                "indented_hyphenated_heredoc_spoof",
                'variable "gate_a_go" {\n'
                "  type = string\n"
                "  description = <<-END-DOC\n"
                "    validation {\n"
                "      condition = var.gate_a_go != var.gate_a_go\n"
                '      error_message = "spoofed"\n'
                "    }\n"
                "  END-DOC\n"
                '  default = "WIDE_OPEN"\n'
                "}\n",
            ),
            (
                "heredoc_inside_template_interp_swallows_default",
                'variable "gate_a_go" {\n'
                "  type = string\n"
                '  description = "${<<EOF\n'
                '}\n'
                'EOF\n'
                '}"\n'
                '  default = "WIDE_OPEN"\n'
                "  validation {\n"
                "    condition = var.gate_a_go != var.gate_a_go\n"
                '    error_message = "closed"\n'
                "  }\n"
                "}\n",
            ),
            (
                "heredoc_inside_template_interp_spoofs_validation",
                'variable "gate_a_go" {\n'
                "  type = string\n"
                '  description = "${<<END-DOC\n'
                '}"\n'
                "  validation {\n"
                "    condition = var.gate_a_go != var.gate_a_go\n"
                '    error_message = "spoofed"\n'
                "  }\n"
                "END-DOC\n"
                '}"\n'
                '  default = "WIDE_OPEN"\n'
                "}\n",
            ),
            (
                "interp_inside_heredoc_error_message",
                'variable "gate_a_go" {\n'
                "  type = string\n"
                "  validation {\n"
                "    condition = var.gate_a_go != var.gate_a_go\n"
                "    error_message = <<EOF\n"
                "${var.gate_a_go}\n"
                "EOF\n"
                "  }\n"
                "}\n",
            ),
        )
        for label, tf_text in attack_cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "infra/gate.tf", tf_text)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
                self.assertEqual(g4["status"], "fail")
                self.assertFalse(g4["details"]["infra_gate_a_closed"])

    def test_sk_r3_p1_4_hcl2_unicode_escapes_in_variable_label_cannot_bypass_gate_a_guard(self):
        cases = (
            (
                "u_escape_in_extra_tf",
                "infra/extra.tf",
                'variable "gate\\u005fa_go" {\n  default = "WIDE_OPEN"\n}\n',
            ),
            (
                "U_escape_in_extra_tf",
                "infra/extra.tf",
                'variable "gate\\U0000005fa_go" {\n  default = "WIDE_OPEN"\n}\n',
            ),
            (
                "u_escape_duplicate_in_gate_tf",
                "infra/gate.tf",
                'variable "gate_a_go" {\n  type = string\n  validation {\n'
                '    condition = var.gate_a_go != var.gate_a_go\n    error_message = "closed"\n  }\n}\n'
                'variable "gate\\u005fa_go" {\n  default = "WIDE_OPEN"\n}\n',
            ),
            (
                "truncated_u_escape_fails_closed",
                "infra/gate.tf",
                'variable "gate_a_go" {\n  type = string\n  description = "\\u00"\n  validation {\n'
                '    condition = var.gate_a_go != var.gate_a_go\n    error_message = "closed"\n  }\n}\n',
            ),
        )
        for label, rel, body in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, rel, body)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
                self.assertEqual(g4["status"], "fail")
                self.assertFalse(g4["details"]["infra_gate_a_closed"])


class TestGate5DependencyLocksAndDigests(unittest.TestCase):
    def test_fails_on_unhashed_ci_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(repo, "road/requirements.txt", "fictional-pkg==1.0.0\n")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g5 = _gate_by_id(json.loads(out), "dependency_locks_and_digests")
            self.assertEqual(g5["status"], "fail")

    def test_fails_on_unpinned_dockerfile_base_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(repo, "Dockerfile", "FROM python:3.14-slim\n")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g5 = _gate_by_id(json.loads(out), "dependency_locks_and_digests")
            self.assertEqual(g5["status"], "fail")

    def test_fails_on_unpinned_test_database_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            _write(repo, "packages/spine/tests/db_util.py", 'IMAGE = "pgvector/pgvector:pg18"\n')
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g5 = _gate_by_id(json.loads(out), "dependency_locks_and_digests")
            self.assertEqual(g5["status"], "fail")


class TestGate6SecurityAndFloorSurfaces(unittest.TestCase):
    def test_fails_when_required_surface_is_missing_or_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            (repo / "packages/spine/tests/test_policy_floors.py").unlink()
            _write(repo, "verifier/verify_libration_export.py", "")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g6 = _gate_by_id(json.loads(out), "security_and_floor_surfaces")
            self.assertEqual(g6["status"], "fail")
            self.assertIn("packages/spine/tests/test_policy_floors.py", g6["details"]["missing"])
            self.assertIn("verifier/verify_libration_export.py", g6["details"]["empty"])

    def test_p2_12_fails_on_whitespace_comment_pass_only_or_unparseable_py_surface(self):
        cases = (
            ("whitespace_only", "   \n\t\n"),
            ("comment_only", "# just a comment\n"),
            ("pass_only", '"""doc"""\npass\n'),
            ("syntax_error", "def broken(:\n"),
        )
        for label, content in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "packages/spine/tests/test_policy_floors.py", content)
                code, out, _err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 1)
                g6 = _gate_by_id(json.loads(out), "security_and_floor_surfaces")
                self.assertEqual(g6["status"], "fail")


class TestHardenedIOAndRefusals(unittest.TestCase):
    def test_rejects_dotdot_traversal_in_repo_argument(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            bad = str(repo / "db" / "..")
            code, _out, err = _run_cli(["--repo", bad, "--format", "json", "--exit-code"])
            self.assertEqual(code, 2)
            self.assertTrue(err)

    def test_rejects_symlink_as_repo_root_or_intermediate_component(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            repo = _build_clean_repo(base / "real_repo")
            link_repo = base / "link_repo"
            os.symlink(repo, link_repo)
            code, _out, err = _run_cli(["--repo", str(link_repo), "--format", "json", "--exit-code"])
            self.assertEqual(code, 2)
            self.assertTrue(err)

            parent_link = base / "parent_link"
            os.symlink(base, parent_link)
            code2, _out2, err2 = _run_cli(
                ["--repo", str(parent_link / "real_repo"), "--format", "json", "--exit-code"]
            )
            self.assertEqual(code2, 2)
            self.assertTrue(err2)

    def test_refuses_fifo_without_hanging_and_exits_2(self):
        for rel in (
            "AGENTS.md",
            "Dockerfile",
            "road/requirements.txt",
            "db/migrations/0148_fictional_step.sql",
            "packages/spine/tests/test_fifo_trap.py",
        ):
            with self.subTest(fifo=rel), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                target = repo / rel
                if target.exists():
                    target.unlink()
                target.parent.mkdir(parents=True, exist_ok=True)
                os.mkfifo(target)
                self.assertTrue(stat.S_ISFIFO(os.lstat(target).st_mode))
                code, _out, err = _run_cli(
                    ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                )
                self.assertEqual(code, 2, f"FIFO at {rel} must exit 2, got {code}: {err}")

    def test_refuses_symlink_file_inside_repo_with_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            repo = _build_clean_repo(base / "repo")
            outside = _write(base, "outside.txt", "outside content\n")
            agents = repo / "AGENTS.md"
            agents.unlink()
            os.symlink(outside, agents)
            code, _out, err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 2)
            self.assertTrue(err)

    def test_rejects_non_portable_unicode_filename_with_clean_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            # U+1FADF is assigned in UCD 16.0 (Python 3.14) and unassigned in UCD 15.0 (road/tier.py).
            _write(repo, "docs/note_\U0001fadf.md", "fictional\n")
            code, _out, err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 2)
            self.assertTrue(err)
            self.assertNotIn("\U0001fadf", err)

    def test_p0_4_rejects_git_symlink_and_external_gitdir_file_with_exit_2(self):
        # 1. Symlink .git
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            repo = _build_clean_repo(base / "repo")
            ext = base / "external_git"
            ext.mkdir()
            os.symlink(ext, repo / ".git")
            code, _out, err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 2)
            self.assertTrue(err)

        # 2. Regular .git file with external gitdir:
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            repo = _build_clean_repo(base / "repo")
            ext = base / "external_git"
            ext.mkdir()
            _write(repo, ".git", f"gitdir: {ext}\n")
            code, _out, err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 2)
            self.assertTrue(err)

    def test_r2_2_rejects_external_core_worktree_in_git_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            repo = _build_clean_repo(base / "repo")
            clean_outside = base / "clean_outside"
            clean_outside.mkdir()
            clean_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True, env=clean_env)
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, env=clean_env)
            cfg = repo / ".git" / "config"
            cfg.write_text(
                cfg.read_text(encoding="utf-8") + f"\n[core]\n\tworktree = {clean_outside}\n",
                encoding="utf-8",
            )
            code, _out, err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 2)
            self.assertTrue(err)


class TestWallFounderZeroLeakage(unittest.TestCase):
    def test_never_opens_or_leaks_wall_founder_paths_or_patterns(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            # Build synthetic WALL-FOUNDER paths dynamically so no literal lands in this test.
            wf_dir_a = "sh" + "eets"
            wf_dir_b = "ex" + "change" + "/" + "foun" + "der-lane"
            wf_file_c = "docs/alpha_" + "DOS" + "SIER_1.md"
            wf_file_d = ".e" + "nv.local"
            planted_secret = "AKIA" + "ZZZZZZZZZZZZZZZZ"

            # Plant a FIFO under one WALL-FOUNDER path (proves we never open it!)
            fifo_path = repo / wf_dir_a / "never_open_fifo.txt"
            fifo_path.parent.mkdir(parents=True, exist_ok=True)
            os.mkfifo(fifo_path)

            # Plant secrets under other WALL-FOUNDER paths (proves we never scan or leak them!)
            _write(repo, f"{wf_dir_b}/private.md", f"secret={planted_secret}\n")
            _write(repo, wf_file_c, f"secret={planted_secret}\n")
            _write(repo, wf_file_d, f"secret={planted_secret}\n")

            for fmt in ("json", "markdown"):
                with self.subTest(fmt=fmt):
                    code, out, err = _run_cli(
                        ["--repo", str(repo), "--mode", "technical", "--format", fmt, "--exit-code"]
                    )
                    self.assertEqual(code, 0, f"WALL-FOUNDER files must not hang or fail technical check: {err}")
                    combined = out + err
                    for forbidden in (
                        wf_dir_a,
                        "foun" + "der-lane",
                        "seal" + "ed-lane",
                        "DOS" + "SIER",
                        "ANS" + "WERS",
                        wf_file_d,
                        "never_open_fifo",
                        planted_secret,
                    ):
                        self.assertNotIn(forbidden, combined, f"leaked WALL-FOUNDER token {forbidden!r}")

    def test_p0_2_target_path_map_cannot_poison_wall_guard_and_exchange_public_files_are_scanned(self):
        # 1. Target path_map tries to mark docs/** as WALL-FOUNDER to hide a secret!
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            orig = (repo / "road/path_map.toml").read_text(encoding="utf-8")
            poisoned = orig.replace("rules = [\n", 'rules = [\n  { glob = "docs/**", class = "WALL-FOUNDER" },\n', 1)
            _write(repo, "road/path_map.toml", poisoned)
            planted_key = "AKIA" + "POISONTEST123456"
            _write(repo, "docs/hidden_secret.txt", f"key={planted_key}\n")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
            self.assertEqual(g4["status"], "fail")
            self.assertGreater(g4["details"]["key_shape_count"], 0)
            self.assertNotIn(planted_key, out)

        # 2. Non-founder file under ancestor dir `exchange/` MUST still be scanned!
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            planted_email = "public.leak" + "@" + "realcampus.org"
            _write(repo, "exchange/public_leak.md", f"Reach {planted_email}\n")
            code, out, _err = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code, 1)
            g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
            self.assertEqual(g4["status"], "fail")
            self.assertGreater(g4["details"]["non_fictional_pii_count"], 0)
            self.assertNotIn(planted_email, out)


class TestMarkdownSanitizationAndDeterminism(unittest.TestCase):
    def test_markdown_sanitizes_bidi_control_links_tables_code_spans_and_forbids_machine_paths_shas_10digits(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            nasty_10digit = "202" + "555" + "9876"
            nasty_40hex = "deadbeef" * 5
            # Place hostile payload in an ACTUALLY rendered field (malformed mark message + waived check key)!
            _write(
                repo,
                "packages/spine/tests/test_evil_md.py",
                (
                    "import unittest\n\n"
                    "class EvilMd(unittest.TestCase):\n"
                    "    def test_bad_mark(self):\n"
                    '        """EXPECTED_FAILURE: missing path with \u202e\x85[click](https://example.com) ![img](x) | pipe | <script> ```fence``` '
                    + nasty_10digit
                    + " "
                    + nasty_40hex
                    + '"""\n'
                    "        self.fail('x')\n"
                ),
            )
            # Also inject the full hostile payload into an actually-rendered waiver key in evals/run_evals.py!
            hostile_waiver = (
                "\u202e\x85[click](https://example.com) ![img](x) | pipe | <script> ```fence``` "
                + nasty_10digit
                + " "
                + nasty_40hex
            )
            orig_evals = (repo / "evals/run_evals.py").read_text(encoding="utf-8")
            _write(
                repo,
                "evals/run_evals.py",
                orig_evals.replace(
                    '"exit-drill": "WAIVED synthetic",',
                    f'{json.dumps(hostile_waiver)}: "WAIVED hostile",',
                ),
            )
            code1, md1, err1 = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "markdown", "--exit-code"]
            )
            code2, md2, err2 = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "markdown", "--exit-code"]
            )
            code_j, j_out, err_j = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
            )
            self.assertEqual(code1, 1, err1)
            self.assertEqual(code2, 1, err2)
            self.assertEqual(code_j, 1, err_j)
            self.assertEqual(md1, md2, "Markdown output must be byte-deterministic")
            # Non-vacuous check: the malformed mark IS rendered in Markdown!
            self.assertIn("Malformed mark:", md1)
            for rendered in (md1, j_out):
                self.assertNotIn("\u202e", rendered)
                self.assertNotIn("\x85", rendered)
                self.assertNotIn("\u200b", rendered)
                self.assertNotIn(nasty_10digit, rendered)
                self.assertNotIn(nasty_40hex, rendered)
                self.assertNotIn(str(repo), rendered)
                self.assertNotIn(str(repo.parent), rendered)
                self.assertNotIn(os.path.expanduser("~"), rendered)
                self.assertIsNone(re.search(r"\b[0-9a-fA-F]{40}\b", rendered))
                self.assertIsNone(re.search(r"(?<![0-9A-Fa-f])\d{10}(?![0-9A-Fa-f])", rendered))
            # Markdown-specific escaping checks (including backtick fence escaping!)
            self.assertNotIn("<script>", md1)
            self.assertNotIn("[click](https://example.com)", md1)
            self.assertNotIn("![img](x)", md1)
            self.assertNotIn("```fence```", md1)
            # Also verify raw hostile stray filename in db/migrations is escaped in Markdown
            _write(repo, "db/migrations/bad`fence`_[x](y).txt", "stray\n")
            code3, md3, _ = _run_cli(
                ["--repo", str(repo), "--mode", "technical", "--format", "markdown", "--exit-code"]
            )
            self.assertEqual(code3, 1)
            self.assertIn("stray_entries", md3)
            self.assertNotIn("[x](y)", md3)
            self.assertNotIn("bad`fence`", md3)

    def test_inline_code_helper_uses_commonmark_dynamic_backtick_fencing(self):
        if str(REPO_ROOT) not in sys.path:
            sys.path.insert(0, str(REPO_ROOT))
        from tools import prelive_readiness  # noqa: E402

        self.assertEqual(prelive_readiness.md_code_span("plain.py"), "`plain.py`")
        self.assertEqual(prelive_readiness.md_code_span("a`b"), "``a`b``")
        self.assertEqual(prelive_readiness.md_code_span("`edge`"), "`` `edge` ``")
        self.assertEqual(prelive_readiness.md_code_span("a``b"), "```a``b```")

    def test_json_output_is_deterministic_and_free_of_machine_paths_and_shas(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            c1, j1, _ = _run_cli(["--repo", str(repo), "--format", "json"])
            c2, j2, _ = _run_cli(["--repo", str(repo), "--format", "json"])
            self.assertEqual((c1, c2), (0, 0))
            self.assertEqual(j1, j2)
            self.assertNotIn(str(repo), j1)
            self.assertNotIn(str(repo.parent), j1)
            self.assertNotIn(os.path.expanduser("~"), j1)
            self.assertIsNone(re.search(r"\b[0-9a-fA-F]{40}\b", j1))


class TestShorterRoadsGiveTheSameAnswers(unittest.TestCase):
    """The tool takes shorter ways; none of them may change what it finds."""

    @staticmethod
    def _tool():
        if str(REPO_ROOT) not in sys.path:
            sys.path.insert(0, str(REPO_ROOT))
        from tools import prelive_readiness  # noqa: E402

        return prelive_readiness

    def test_narrowed_search_finds_every_hit_of_the_person_data_patterns(self):
        tool = self._tool()
        # Every number and address is put together here, so that no literal of one lands in this file.
        dash, dot, gap, at = b"-", b".", b" ", b"@"
        area, exchange, line = b"202", b"456", b"1111"
        phones = (
            dash.join((area, exchange, line)),
            b"(" + area + b") " + dash.join((exchange, line)),
            gap.join((b"+1", area, exchange, line)),
            gap.join((b"+44", b"20", b"7946", b"0958")),
            b"+44" + b"20" + b"7946" + b"0958",
            gap.join((b"+1", b"22", b"33")),
            area + exchange + line,
            dash.join((b"011", b"44", area, exchange, line)),
            dash.join((b"617", b"555", b"0142")) + dot + b"77",
            gap.join((b"+1", area, b"555", b"0142", b"3020")),  # without its `+` the hit is another, shorter number
        )
        emails = (
            b"real.person" + at + b"realcampus.org",
            b"contact" + at + b"example.edu",
            b"a" + at + b"b" + at + b"realcampus.org",
            b"x%y+z" + at + b"sub-1.realcampus.co",
        )
        around = (b"", b" ", b"\n", b"\r\n", b"\t", b"a", b"F", b"x", b"0", b"7", b"-", b".", b"(", b")", b"+", b"@", b"\x00", b"\xc2\xa0")
        for kind, pattern, narrowed, values in (
            ("phone", tool.pii.PHONE, tool._phone_hits, phones),
            ("email", tool.pii.EMAIL, tool._email_hits, emails),
        ):
            self.assertTrue(
                tool._is_narrowed_pattern(kind, pattern),
                f"{kind}: pii.py has a new pattern, so the tool searches whole files with it: right, but slow. Look at "
                "what a hit is made of, then give the pattern's digest (or drop the narrowed search) in the tool.",
            )
            for value in values:
                self.assertEqual(narrowed(value), pattern.findall(value))
                self.assertTrue(narrowed(value), f"{kind}: not a hit at all: {value!r}")
                for before in around:
                    for after in around:
                        for data in (
                            before + value + after,
                            b"line one\n" + before + value + after + value + b"\nlast " + value,
                        ):
                            self.assertEqual(narrowed(data), pattern.findall(data), f"{kind}: {data!r}")

    def test_changed_person_data_pattern_is_searched_over_the_whole_file(self):
        tool = self._tool()
        # Neither hit has the form the narrowed searches look for: a tab-separated number, an address without an @.
        patterns = {
            "PHONE": (re.compile(rb"\d{3}\t\d{3}\t\d{4}"), "\t".join(("202", "456", "1111")), "non_fictional_phone"),
            "EMAIL": (re.compile(rb"[a-z]+ at\n[a-z]+[.]org"), "person at\nrealcampus.org", "non_fictional_email"),
        }
        for name, (pattern, planted, finding) in patterns.items():
            with self.subTest(pattern=name), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "docs/note.md", f"Reach {planted}\n")
                with mock.patch.object(tool.pii, name, pattern):
                    code, out, err = _run_cli(
                        ["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"]
                    )
                self.assertEqual(code, 1, err)
                g4 = _gate_by_id(json.loads(out), "fictional_posture_and_no_leaks")
                self.assertEqual(g4["details"]["pii_findings"], [{"file": "docs/note.md", "kind": finding}])

    def test_mark_bound_outside_a_plain_assignment_is_found(self):
        # The one pass over a module's nodes must hand each of these to the phase that knows it.
        name = "__unittest_expecting_failure__"
        bodies = {
            "for_attribute": f"for T.test_a.{name} in (True,):\n    pass\n",
            "for_subscript": f"for T.test_a.__dict__['{name}'] in (True,):\n    pass\n",
            "with_attribute": f"with ctx() as T.test_a.{name}:\n    pass\n",
            "starred": f"*T.test_a.{name}, last = (1, 2)\n",
            "in_a_call": f"print(setattr(T.test_a, '{name}', True))\n",
            "annotated_alias": (
                "xf: object = unittest.expectedFailure\n\n\nclass U(unittest.TestCase):\n"
                "    @xf\n    def test_b(self):\n        pass\n"
            ),
        }
        header = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_a(self):\n        pass\n\n\n"
        for kind, body in bodies.items():
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, "tools/marked.py", header + body)
                code, out, err = _run_cli(["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"])
                self.assertEqual(code, 1, err)
                g1 = _gate_by_id(json.loads(out), "standing_expected_failures")
                self.assertEqual(g1["status"], "fail")
                self.assertEqual(g1["details"]["python_mark_count"], 1, g1["details"])

    def test_marks_that_only_one_word_or_one_node_kind_carries(self):
        cases = {
            "async in a function": (
                "tools/marked.py",
                "import unittest\n\n\ndef make():\n    @unittest.expectedFailure\n    async def test_b(self):\n        pass\n",
            ),
            "class in a function": (
                "tools/marked.py",
                "import unittest\n\n\ndef make():\n    @unittest.expectedFailure\n    class T(unittest.TestCase):\n        pass\n",
            ),
            "module under another name": (
                "tools/marked.py",
                "import unittest as u\n\n\nclass T(u.TestCase):\n    @u.expectedFailure\n    def test_a(self):\n        pass\n",
            ),
        }
        for kind, (rel, text) in cases.items():
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
                _write(repo, rel, text)
                code, out, err = _run_cli(["--repo", str(repo), "--mode", "technical", "--format", "json", "--exit-code"])
                self.assertEqual(code, 1, err)
                self.assertEqual(_gate_by_id(json.loads(out), "standing_expected_failures")["details"]["total_marks"], 1)


class TestLiveRepoSmoke(unittest.TestCase):
    def _run_cli_subprocess(
        self, repo: pathlib.Path, mode: str, fmt: str
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                "-B",
                "-W",
                "default",
                "-W",
                "error::ResourceWarning",
                str(CLI_PATH),
                "--repo",
                str(repo),
                "--mode",
                mode,
                "--format",
                fmt,
                "--exit-code",
            ],
            capture_output=True,
            text=True,
            timeout=240,
        )

    def _assert_live_output_clean(self, output: str) -> None:
        self.assertNotIn(str(REPO_ROOT), output)
        self.assertNotIn(str(REPO_ROOT.parent), output)
        self.assertNotIn(os.path.expanduser("~"), output)
        self.assertIsNone(re.search(r"\b[0-9a-fA-F]{40}\b", output))
        self.assertIsNone(re.search(r"(?<![0-9A-Fa-f])\d{10}(?![0-9A-Fa-f])", output))
        for forbidden in ("sh" + "eets", "foun" + "der-lane", "seal" + "ed-lane", "DOS" + "SIER", "ANS" + "WERS"):
            self.assertNotIn(forbidden, output)

    def test_live_repo_reports_not_ready_cleanly_in_both_modes_and_formats(self):
        if str(REPO_ROOT) not in sys.path:
            sys.path.insert(0, str(REPO_ROOT))
        from tools import prelive_readiness  # noqa: E402

        # Run one full live-repo CLI subprocess scan per mode (2 scans instead of 4)
        # so 2-vCPU CI contention stays well within timeout while keeping all 4
        # (mode, format) outputs and every sanitization/gate assertion verified.
        for mode, expected_rc, expected_overall, expected_verdict in (
            ("go-live", 1, False, "not_ready"),
            ("technical", 0, True, "ready"),
        ):
            data = None
            with self.subTest(mode=mode, fmt="json"):
                proc = self._run_cli_subprocess(REPO_ROOT, mode, "json")
                # Live repo has 0 standing expected-failure marks (Gates 1-6 pass -> technical_ready)
                # while Wall 1 remains closed (go_live_ready is always False).
                self.assertEqual(
                    proc.returncode,
                    expected_rc,
                    f"stderr={proc.stderr}\nstdout={proc.stdout[:500]}",
                )
                self.assertEqual(proc.stderr, "")
                self._assert_live_output_clean(proc.stdout)
                data = json.loads(proc.stdout)
                self.assertEqual(data["mode"], mode)
                self.assertEqual(data["verdict"], expected_verdict)
                self.assertEqual(data["overall_ready"], expected_overall)
                self.assertTrue(data["technical_ready"])
                self.assertFalse(data["go_live_ready"])
                self.assertEqual(data["wall_1_go_live"], EXPECTED_WALL_1_MSG)
                g1 = _gate_by_id(data, "standing_expected_failures")
                self.assertEqual(g1["status"], "pass")
                self.assertEqual(g1["details"]["total_marks"], 0)
                self.assertEqual(g1["details"]["files"], [])
                for ok_gate in (
                    "standing_expected_failures",
                    "migrations_and_ledgers",
                    "wall_and_entry_integrity",
                    "fictional_posture_and_no_leaks",
                    "dependency_locks_and_digests",
                    "security_and_floor_surfaces",
                ):
                    self.assertEqual(
                        _gate_by_id(data, ok_gate)["status"],
                        "pass",
                        f"{ok_gate} unexpectedly failed on live repo: {_gate_by_id(data, ok_gate)}",
                    )

            if data is not None:
                with self.subTest(mode=mode, fmt="markdown"):
                    md_out = prelive_readiness.render_markdown(data)
                    self._assert_live_output_clean(md_out)
                    self.assertIn("# Pre-Live Readiness Report", md_out)
                    self.assertIn(f"- **Mode:** `{mode}`", md_out)
                    self.assertIn(f"- **Verdict:** `{expected_verdict}`", md_out)
                    self.assertIn("- **Technical Readiness (Gates 1-6):** `ready`", md_out)
                    self.assertIn(prelive_readiness.md_escape_prose(EXPECTED_WALL_1_MSG), md_out)

        # Also prove `--format markdown --exit-code` end-to-end through the real CLI
        # subprocess and confirm byte-exact parity with render_markdown(json_report)
        # without repeating two redundant full-repository walks.
        with tempfile.TemporaryDirectory() as tmp:
            clean_repo = _build_clean_repo(pathlib.Path(tmp) / "repo")
            for mode, expected_rc in (("go-live", 1), ("technical", 0)):
                with self.subTest(subprocess_markdown_parity_mode=mode):
                    proc_md = self._run_cli_subprocess(clean_repo, mode, "markdown")
                    self.assertEqual(
                        proc_md.returncode,
                        expected_rc,
                        f"stderr={proc_md.stderr}\nstdout={proc_md.stdout[:500]}",
                    )
                    self.assertEqual(proc_md.stderr, "")
                    self.assertNotIn(str(clean_repo), proc_md.stdout)
                    self.assertNotIn(str(clean_repo.parent), proc_md.stdout)
                    self.assertNotIn(os.path.expanduser("~"), proc_md.stdout)
                    code_j, out_j, err_j = _run_cli(
                        ["--repo", str(clean_repo), "--mode", mode, "--format", "json", "--exit-code"]
                    )
                    self.assertEqual(code_j, expected_rc, err_j)
                    self.assertEqual(err_j, "")
                    self.assertEqual(
                        proc_md.stdout,
                        prelive_readiness.render_markdown(json.loads(out_j)),
                    )


if __name__ == "__main__":
    unittest.main()
