"""Standalone synthetic proof suite for browser check failure step preservation on 30e06cb6.

Pure Python standard library only. Exercises strictly synthetic/fictional inputs:
- Zero imports or execution of official repository test modules.
- Zero Chromium, Node, Docker, or PostgreSQL invocations.
- Zero tracked repository file modifications.

Proves both proposed closed-vocabulary step/outcome designs through the exact
road/suite.py:326-327 line-retention predicate:
  line.startswith(("FAIL: ", "ERROR: ", "Ran ", "FAILED", "OK"))
"""
from contextlib import contextmanager
import io
import re
import unittest

# Exact line-retention predicate from road/suite.py:326-327 (blob 895ddd5b).
SUITE_KEPT_PREFIXES = ("FAIL: ", "ERROR: ", "Ran ", "FAILED", "OK")


def filter_suite_kept_lines(runner_output: str) -> list[str]:
    """Apply the exact road/suite.py:326-327 echo=None kept-line filter."""
    return [
        line.rstrip("\n")
        for line in runner_output.splitlines()
        if line.startswith(SUITE_KEPT_PREFIXES)
    ]


# =============================================================================
# Record 1: test_accessibility_pages.py
# MemberAuditRegressionChecks.test_outer_timeout_sends_sigterm_so_driver_cleans_up_browser_and_profile
# =============================================================================

OUTER_TIMEOUT_TEST_METHOD = (
    "test_outer_timeout_sends_sigterm_so_driver_cleans_up_browser_and_profile"
)

# Closed ASCII allowlist for all 10 explicit assertion sites (L972, L1016-1019,
# L1025, L1029, L1041, L1049, L1055) plus all 7 non-assertion operation/cleanup blocks.
OUTER_TIMEOUT_ASSERTION_STEPS = (
    "node_required",                    # L972
    "sigterm_audit_no_errors",          # L1016
    "sigterm_audit_single_failure",     # L1017
    "sigterm_audit_deadline_message",   # L1018
    "sigterm_browser_pid_file_exists",  # L1019
    "sigterm_browser_reaped",           # L1025
    "sigterm_profile_dir_removed",      # L1029
    "sigkill_driver_timeout_raised",    # L1041-1048
    "sigkill_helper_pid_file_exists",   # L1049
    "sigkill_helper_reaped",            # L1055
)

OUTER_TIMEOUT_RUNTIME_STEPS = (
    "sigterm_fixture_setup",            # L973-1007
    "sigterm_audit_run",                # L1008-1014
    "sigterm_browser_pid_read",         # L1020-1023
    "sigterm_browser_fallback_kill",    # L1026-1028 (finally)
    "sigkill_helper_pid_read",          # L1050-1053
    "sigkill_helper_fallback_kill",     # L1056-1058 (finally)
    "tempdir_cleanup",                  # L973 (__exit__)
)

OUTER_TIMEOUT_STEPS = frozenset(OUTER_TIMEOUT_ASSERTION_STEPS) | frozenset(OUTER_TIMEOUT_RUNTIME_STEPS)
OUTER_TIMEOUT_UNKNOWN_STEP = "unknown"

_KEPT_OUTER_TIMEOUT_HEADER = re.compile(
    r"^(FAIL|ERROR): "
    + re.escape(OUTER_TIMEOUT_TEST_METHOD)
    + r" \([A-Za-z0-9_.]+\."
    + re.escape(OUTER_TIMEOUT_TEST_METHOD)
    + r"\)(?: \(step='([a-z0-9_]+)'\))?$"
)


class _StepFailed(Exception):
    """Internal control-flow sentinel to stop after a recorded subTest step failure."""


def extract_outer_timeout_steps(kept_lines: list[str], returncode: int) -> tuple[tuple[str, str], ...]:
    """Extract closed (kind, step_id) pairs for Record 1 from road/suite.py kept lines.

    Any missing, truncated, bare, malformed, unallowlisted, conflicting, or changed-format
    header maps strictly to distinct 'unknown' with zero raw strings reflected.
    """
    if returncode == 0:
        return ()
    if not isinstance(kept_lines, list) or not kept_lines:
        return (("unknown", OUTER_TIMEOUT_UNKNOWN_STEP),)
    findings = []
    saw_failure_header = False
    for line in kept_lines:
        if not isinstance(line, str) or not line.startswith(("FAIL: ", "ERROR: ")):
            continue
        saw_failure_header = True
        kind = "FAIL" if line.startswith("FAIL: ") else "ERROR"
        match = _KEPT_OUTER_TIMEOUT_HEADER.fullmatch(line)
        if match is None:
            findings.append((kind, OUTER_TIMEOUT_UNKNOWN_STEP))
            continue
        step = match.group(2)
        if step in OUTER_TIMEOUT_STEPS:
            findings.append((kind, step))
        else:
            findings.append((kind, OUTER_TIMEOUT_UNKNOWN_STEP))
    if not saw_failure_header:
        return (("unknown", OUTER_TIMEOUT_UNKNOWN_STEP),)
    return tuple(findings)


def _make_outer_timeout_case(
    scenario: str,
    *,
    custom_step_name=None,
    also_fail_browser_fallback_kill: bool = False,
    also_fail_helper_fallback_kill: bool = False,
    also_fail_tempdir_cleanup: bool = False,
):
    """Build a synthetic unittest.TestCase implementing the exact Record 1 closed-step wrapper."""
    class _SyntheticOuterTimeoutCase(unittest.TestCase):
        @contextmanager
        def _outer_timeout_step(self, step: str):
            token = step if isinstance(step, str) and step in OUTER_TIMEOUT_STEPS else OUTER_TIMEOUT_UNKNOWN_STEP
            failed = False
            with self.subTest(step=token):
                try:
                    yield
                except unittest.SkipTest:
                    raise
                except Exception:
                    failed = True
                    raise
            if failed:
                raise _StepFailed()

        def test_outer_timeout_sends_sigterm_so_driver_cleans_up_browser_and_profile(self):
            self.executed_steps = []
            sc = scenario
            secret = "FICTIONAL_RAW_SECRET_PAYLOAD /fictional-private/browser.pid step='node_required'"
            folder_created = False
            try:
                if sc == "unhandled_outside_before_steps":
                    raise RuntimeError(f"outside runtime error: {secret}")
                if sc == "bare_assertion_outside_steps":
                    self.fail(f"outside bare assertion: {secret}")
                if sc == "unallowlisted_step_fail":
                    with self._outer_timeout_step(custom_step_name):
                        self.fail(f"unallowlisted fail: {secret}")
                if sc == "unallowlisted_step_error":
                    with self._outer_timeout_step(custom_step_name):
                        raise ValueError(f"unallowlisted error: {secret}")

                with self._outer_timeout_step("node_required"):
                    self.executed_steps.append("node_required")
                    if sc == "node_required_error":
                        raise OSError(f"which failed: {secret}")
                    node = None if sc == "node_required" else "/fictional/bin/node"
                    self.assertIsNotNone(node, f"Node missing: {secret}")

                with self._outer_timeout_step("sigterm_fixture_setup"):
                    self.executed_steps.append("sigterm_fixture_setup")
                    if sc == "sigterm_fixture_setup":
                        raise OSError(f"mkdtemp failed: {secret}")
                    folder_created = True

                with self._outer_timeout_step("sigterm_audit_run"):
                    self.executed_steps.append("sigterm_audit_run")
                    if sc == "sigterm_audit_run":
                        raise RuntimeError(f"HangingAudit.run crashed: {secret}")

                with self._outer_timeout_step("sigterm_audit_no_errors"):
                    self.executed_steps.append("sigterm_audit_no_errors")
                    errors = [("fake", secret)] if sc == "sigterm_audit_no_errors" else []
                    self.assertEqual(errors, [], secret)

                with self._outer_timeout_step("sigterm_audit_single_failure"):
                    self.executed_steps.append("sigterm_audit_single_failure")
                    failures = [] if sc == "sigterm_audit_single_failure" else [("fake", "exceeded its deadline")]
                    self.assertEqual(len(failures), 1, secret)

                with self._outer_timeout_step("sigterm_audit_deadline_message"):
                    self.executed_steps.append("sigterm_audit_deadline_message")
                    msg = f"early exit: {secret}" if sc == "sigterm_audit_deadline_message" else "exceeded its deadline"
                    self.assertIn("exceeded its deadline", msg)

                with self._outer_timeout_step("sigterm_browser_pid_file_exists"):
                    self.executed_steps.append("sigterm_browser_pid_file_exists")
                    self.assertTrue(sc != "sigterm_browser_pid_file_exists", secret)

                browser_pid = None
                try:
                    with self._outer_timeout_step("sigterm_browser_pid_read"):
                        self.executed_steps.append("sigterm_browser_pid_read")
                        if sc == "sigterm_browser_pid_read":
                            int(f"not-a-pid-{secret}")
                        browser_pid = 424242
                        if sc == "sigterm_browser_pid_read_after_parse":
                            raise OSError(f"alive poll failed: {secret}")

                    with self._outer_timeout_step("sigterm_browser_reaped"):
                        self.executed_steps.append("sigterm_browser_reaped")
                        self.assertFalse(sc == "sigterm_browser_reaped", secret)
                finally:
                    if browser_pid is not None:
                        with self._outer_timeout_step("sigterm_browser_fallback_kill"):
                            self.executed_steps.append("sigterm_browser_fallback_kill")
                            if sc == "sigterm_browser_fallback_kill" or also_fail_browser_fallback_kill:
                                raise PermissionError(f"os.kill failed: {secret}")

                with self._outer_timeout_step("sigterm_profile_dir_removed"):
                    self.executed_steps.append("sigterm_profile_dir_removed")
                    leftovers = [f"libration-wcag-{secret}"] if sc == "sigterm_profile_dir_removed" else []
                    self.assertEqual(leftovers, [], secret)

                with self._outer_timeout_step("sigkill_driver_timeout_raised"):
                    self.executed_steps.append("sigkill_driver_timeout_raised")
                    with self.assertRaises(TimeoutError):
                        if sc == "sigkill_driver_timeout_raised_error":
                            raise OSError(f"spawn failed: {secret}")
                        if sc != "sigkill_driver_timeout_raised":
                            raise TimeoutError("expected synthetic timeout")

                with self._outer_timeout_step("sigkill_helper_pid_file_exists"):
                    self.executed_steps.append("sigkill_helper_pid_file_exists")
                    self.assertTrue(sc != "sigkill_helper_pid_file_exists", secret)

                helper_pid = None
                try:
                    with self._outer_timeout_step("sigkill_helper_pid_read"):
                        self.executed_steps.append("sigkill_helper_pid_read")
                        if sc == "sigkill_helper_pid_read":
                            int(f"empty-pid-{secret}")
                        helper_pid = 525252

                    with self._outer_timeout_step("sigkill_helper_reaped"):
                        self.executed_steps.append("sigkill_helper_reaped")
                        self.assertFalse(sc == "sigkill_helper_reaped", secret)
                finally:
                    if helper_pid is not None:
                        with self._outer_timeout_step("sigkill_helper_fallback_kill"):
                            self.executed_steps.append("sigkill_helper_fallback_kill")
                            if sc == "sigkill_helper_fallback_kill" or also_fail_helper_fallback_kill:
                                raise ProcessLookupError(f"os.kill helper failed: {secret}")
            except _StepFailed:
                return
            except Exception:
                with self.subTest(step=OUTER_TIMEOUT_UNKNOWN_STEP):
                    raise
            finally:
                if folder_created:
                    try:
                        with self._outer_timeout_step("tempdir_cleanup"):
                            self.executed_steps.append("tempdir_cleanup")
                            if sc == "tempdir_cleanup" or also_fail_tempdir_cleanup:
                                raise OSError(f"rmtree failed: {secret}")
                    except _StepFailed:
                        pass

    _SyntheticOuterTimeoutCase.__qualname__ = "_SyntheticOuterTimeoutCase"
    return _SyntheticOuterTimeoutCase(OUTER_TIMEOUT_TEST_METHOD)


# =============================================================================
# Record 2: test_accessibility_browser_launch.py + web/src/a11y.profile.test.mjs
# (in_process_poll_page_final_sliver_timeout + coordinated #3892 delta on
#  in_process_cdp_command_deadline)
# =============================================================================

_ROOT_SUITE = "a11y profile and driver suite"
_IN_PROCESS = (_ROOT_SUITE, "in-process driver checks")
_BEHAVIOR_SUITE = (*_IN_PROCESS, "in-process driver behavior")

_POLL_SLIVER_TITLE = (
    "pollPage translates a final-sliver Runtime.evaluate timeout into "
    "timeoutMessage and preserves pipe-close diagnostics"
)
_CDP_DEADLINE_TITLE = (
    "command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded"
)

_PROFILE_SUBTEST_IDS = {
    (_ROOT_SUITE,): "suite_root",
    _IN_PROCESS: "suite_in_process",
    _BEHAVIOR_SUITE: "suite_in_process_behavior",
    (*_BEHAVIOR_SUITE, _CDP_DEADLINE_TITLE): "in_process_cdp_command_deadline",
    (*_BEHAVIOR_SUITE, _POLL_SLIVER_TITLE): "in_process_poll_page_final_sliver_timeout",
}

_PROFILE_ASSERTION_IDS = {
    ("in_process_cdp_command_deadline", 503): "cdp_deadline_exceeded_rejects",
    ("in_process_cdp_command_deadline", 509): "cdp_deadline_slow_ok_result",
    ("in_process_cdp_command_deadline", 510): "cdp_deadline_fast_fail_elapsed",
    ("in_process_poll_page_final_sliver_timeout", 631): "poll_page_final_sliver_timeout_rejects",
    ("in_process_poll_page_final_sliver_timeout", 636): "poll_page_pipe_close_diagnostic_rejects",
}

_PROFILE_PROMISE_ALL_ASSERTION_IDS = {
    ("in_process_cdp_command_deadline", 501, 0): "cdp_deadline_budgeted_run",
    ("in_process_cdp_command_deadline", 501, 1): "cdp_deadline_exceeded_rejects",
    ("in_process_poll_page_final_sliver_timeout", 630, 0): "poll_page_final_sliver_timeout_rejects",
    ("in_process_poll_page_final_sliver_timeout", 630, 1): "poll_page_pipe_close_diagnostic_rejects",
}

_PROFILE_TARGET_ASSERTION_CASES = frozenset(case_id for case_id, _line in _PROFILE_ASSERTION_IDS)
_UNCLASSIFIED_DIAGNOSTIC = (("unclassified", "unclassified", "unclassified"),)

# Per-(case_id, assertion_id) closed rejects-outcome specs:
#   (exact_error_text_to_outcome_id, unexpected_fulfillment_id, distinct_unknown_outcome_id)
_REJECTS_OUTCOMES = {
    ("in_process_cdp_command_deadline", "cdp_deadline_exceeded_rejects"): (
        {
            "cdp_deadline_listing_timeout": "cdp_deadline_listing_timeout",
            "cdp_deadline_attach_pipe_closed": "cdp_deadline_attach_pipe_closed",
            "cdp_deadline_before_attach": "cdp_deadline_before_attach",
            "cdp_deadline_shutdown_aggregate": "cdp_deadline_shutdown_aggregate",
            "cdp_deadline_cleanup_failure": "cdp_deadline_cleanup_failure",
            "cdp_deadline_wrong_diagnostic": "cdp_deadline_wrong_diagnostic",
            "cdp_deadline_other_rejection": "cdp_deadline_other_rejection",
            "Missing expected rejection (expectAttachTimeout).": "cdp_deadline_unexpected_fulfillment",
        },
        "cdp_deadline_unexpected_fulfillment",
        "cdp_deadline_outcome_unknown",
    ),
    ("in_process_poll_page_final_sliver_timeout", "poll_page_final_sliver_timeout_rejects"): (
        {
            "poll_sliver_listing_timeout": "poll_sliver_listing_timeout",
            "poll_sliver_setup_attach_timeout": "poll_sliver_setup_attach_timeout",
            "poll_sliver_setup_network_timeout": "poll_sliver_setup_network_timeout",
            "poll_sliver_setup_emulation_timeout": "poll_sliver_setup_emulation_timeout",
            "poll_sliver_setup_navigate_timeout": "poll_sliver_setup_navigate_timeout",
            "poll_sliver_eval_timeout_untranslated": "poll_sliver_eval_timeout_untranslated",
            "poll_sliver_wrong_diagnostic": "poll_sliver_wrong_diagnostic",
            "poll_sliver_shutdown_aggregate": "poll_sliver_shutdown_aggregate",
            "poll_sliver_cleanup_failure": "poll_sliver_cleanup_failure",
            "poll_sliver_pipe_or_exit": "poll_sliver_pipe_or_exit",
            "poll_sliver_other_rejection": "poll_sliver_other_rejection",
            "Missing expected rejection (expectPollSliverTimeout).": "poll_sliver_unexpected_fulfillment",
        },
        "poll_sliver_unexpected_fulfillment",
        "poll_sliver_outcome_unknown",
    ),
}

_ALL_REJECTS_ERROR_KEYS = frozenset(
    key for outcomes_map, _missing_id, _unknown_id in _REJECTS_OUTCOMES.values() for key in outcomes_map
)

_TAP_SUBTEST = re.compile(r"^( *)# Subtest: (.+)$")
_TAP_RESULT = re.compile(r"^( *)(ok|not ok) (\d+) - (.+)$")
_TAP_OK_DIRECTIVE = re.compile(r" # (?:SKIP|TODO)(?:\b.*)?$")
_TAP_PLAN = re.compile(r"^( *)1\.\.(\d+)$")
_TAP_SUMMARY_COUNT = re.compile(r"^# (tests|suites|pass|fail|cancelled|skipped|todo) (\d+)$")
_TAP_SUMMARY_DURATION = re.compile(r"^# duration_ms \d+(?:\.\d+)?$")
_TAP_SCALAR_VALUE = re.compile(r"^'([^'\r\n]+)'$|^([A-Za-z0-9_.-]+)$")
_TAP_BLOCK_SCALAR = re.compile(r"^[|>][1-9]?[-+]?$")
_PROFILE_PATH_PATTERN = (
    r"(?:file:///(?:[^\s()]*?/)?|/(?:[^\s()]*?/)?|\./)?"
    r"web/src/a11y\.profile\.test\.mjs:([1-9][0-9]*)(?::[1-9][0-9]*)?"
)
_PROFILE_FRAME_PARENS = re.compile(rf"(?:^|\s)\({_PROFILE_PATH_PATTERN}\)\s*$")
_PROFILE_FRAME_BARE = re.compile(rf"(?:^|\s){_PROFILE_PATH_PATTERN}\s*$")
_PROMISE_ALL_INDEX = re.compile(r"^\s*(?:at\s+)?async Promise\.all \(index ([0-9]+)\)\s*$")
_MAX_REPORTED_PROFILE_FAILURES = 16


# --- Faithful Python mirror of the proposed JS validators in a11y.profile.test.mjs ---

class SyntheticBrowserDiagnostic(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class SyntheticAggregateError(Exception):
    def __init__(self, errors, message: str = ""):
        super().__init__(message)
        self.errors = errors
        self.message = message


class HostileGetterDiagnostic(SyntheticBrowserDiagnostic):
    def __init__(self):
        super().__init__("")

    @property
    def message(self):
        raise RuntimeError("FICTIONAL_RAW_GETTER_TRAP")

    @message.setter
    def message(self, _value):
        pass


class HostileErrorsAggregate(SyntheticAggregateError):
    def __init__(self):
        super().__init__([], "")

    @property
    def errors(self):
        raise RuntimeError("FICTIONAL_RAW_AGGREGATE_GETTER_TRAP")

    @errors.setter
    def errors(self, _value):
        pass


_STARTUP_REASONS = (
    "sandbox unavailable",
    "DevTools pipe unavailable",
    "browser library unavailable",
    "unclassified startup failure",
)
_LAUNCH_CODES = ("ENOENT", "EACCES", "EPERM", "ENOEXEC", "unknown error")
_PIPE_CLOSED_SUFFIX = " (DevTools pipe closed before the process exited)."
_SHUTDOWN_DEADLINE_MSG = "Chromium did not close before the shutdown deadline. Its profile was retained."
_PROFILE_REMOVAL_RE = re.compile(
    r"^Chromium profile removal failed \((?:[A-Z][A-Z0-9_]*|unknown error)\)\.$"
)
_STARTUP_EXIT_GET_TARGETS_RE = re.compile(
    r"^Chromium startup failed at Target\.getTargets \((?:exit \d{1,3}|signal SIG[A-Z0-9]+)\): (.+)\.$"
)
_POLL_SLIVER_STARTUP_EXIT_RE = re.compile(
    r"^Chromium startup failed at (?:launch|Target\.getTargets) "
    r"\((?:exit \d{1,3}|signal SIG[A-Z0-9]+)\): (.+)\.$"
)
_POLL_SLIVER_AUDIT_EXIT_RE = re.compile(
    r"^Chromium audit failed at "
    r"(?:Target\.getTargets|Target\.createTarget|Target\.attachToTarget|"
    r"Network\.enable|Network\.setBlockedURLs|"
    r"Emulation\.setDeviceMetricsOverride|Emulation\.setEmulatedMedia|"
    r"Page\.navigate|Runtime\.evaluate) "
    r"\((?:exit \d{1,3}|signal SIG[A-Z0-9]+)\): DevTools connection closed\.$"
)
_POLL_SLIVER_PIPE_CLOSED_METHODS = frozenset({
    "Target.getTargets",
    "Target.createTarget",
    "Target.attachToTarget",
    "Network.enable",
    "Network.setBlockedURLs",
    "Emulation.setDeviceMetricsOverride",
    "Emulation.setEmulatedMedia",
    "Page.navigate",
    "Runtime.evaluate",
})
_POLL_SLIVER_TIMED_PIPE_CLOSED_RE = re.compile(
    r"^Chromium did not answer "
    r"(Target\.getTargets|Target\.createTarget|Target\.attachToTarget|"
    r"Network\.enable|Network\.setBlockedURLs|"
    r"Emulation\.setDeviceMetricsOverride|Emulation\.setEmulatedMedia|"
    r"Page\.navigate|Runtime\.evaluate) "
    r"within ([1-9][0-9]*) ms \(DevTools pipe closed before the process exited\)\.$"
)
_POLL_SLIVER_EVAL_UNTRANSLATED_RE = re.compile(
    r"^Chromium did not answer Runtime\.evaluate within ([1-9][0-9]*) ms\.$"
)


def _is_cleanup_diagnostic(error) -> bool:
    if not isinstance(error, SyntheticBrowserDiagnostic):
        return False
    msg = error.message
    if not isinstance(msg, str):
        return False
    return msg == _SHUTDOWN_DEADLINE_MSG or bool(_PROFILE_REMOVAL_RE.fullmatch(msg))


def classify_attach_deadline_error(error) -> str | None:
    """Proposed expectAttachTimeout classifier (fixes #3892 AggregateError/cleanup gap).

    Returns None when the expected attach timeout occurred (test passes), otherwise a
    fixed closed-vocabulary ASCII outcome token. Never exposes raw error content.
    """
    outcome = "cdp_deadline_other_rejection"
    try:
        if isinstance(error, SyntheticAggregateError):
            errs = error.errors
            if isinstance(errs, (list, tuple)) and len(errs) == 2 and _is_cleanup_diagnostic(errs[1]):
                return "cdp_deadline_shutdown_aggregate"
            return "cdp_deadline_other_rejection"
        if isinstance(error, SyntheticBrowserDiagnostic):
            message = error.message
            if message == "Chromium did not answer Target.attachToTarget within 600 ms.":
                return None
            if _is_cleanup_diagnostic(error):
                return "cdp_deadline_cleanup_failure"
            listing = "Chromium did not answer Target.getTargets"
            attach = "Chromium did not answer Target.attachToTarget"
            if (
                message == f"{listing} within 600 ms."
                or message == f"{listing} within 600 ms{_PIPE_CLOSED_SUFFIX}"
                or any(message == f"{listing} within 600 ms ({reason})." for reason in _STARTUP_REASONS)
            ):
                return "cdp_deadline_listing_timeout"
            if (
                message == f"{attach}{_PIPE_CLOSED_SUFFIX}"
                or message == f"{attach} within 600 ms{_PIPE_CLOSED_SUFFIX}"
            ):
                return "cdp_deadline_attach_pipe_closed"
            exit_match = _STARTUP_EXIT_GET_TARGETS_RE.fullmatch(message) if isinstance(message, str) else None
            if (
                (exit_match is not None and exit_match.group(1) in _STARTUP_REASONS)
                or message == f"{listing}{_PIPE_CLOSED_SUFFIX}"
                or message == "Chromium first reply did not identify a target."
                or any(message == f"Chromium could not launch ({code})." for code in _LAUNCH_CODES)
            ):
                return "cdp_deadline_before_attach"
            return "cdp_deadline_wrong_diagnostic"
    except Exception:
        return "cdp_deadline_other_rejection"
    return outcome


def classify_poll_sliver_error(error) -> str | None:
    """Proposed expectPollSliverTimeout classifier for in_process_poll_page_final_sliver_timeout.

    Returns None when the expected pollPage timeoutMessage occurred (test passes), otherwise
    a fixed closed-vocabulary ASCII outcome token. Never exposes raw error content.
    """
    outcome = "poll_sliver_other_rejection"
    try:
        if isinstance(error, SyntheticAggregateError):
            errs = error.errors
            if isinstance(errs, (list, tuple)) and len(errs) == 2 and _is_cleanup_diagnostic(errs[1]):
                return "poll_sliver_shutdown_aggregate"
            return "poll_sliver_other_rejection"
        if isinstance(error, SyntheticBrowserDiagnostic):
            message = error.message
            if message == "Chromium did not finish loading the audit page.":
                return None
            if _is_cleanup_diagnostic(error):
                return "poll_sliver_cleanup_failure"
            if not isinstance(message, str):
                return "poll_sliver_wrong_diagnostic"
            listing = "Chromium did not answer Target.getTargets"
            if message == f"{listing} within 600 ms." or any(
                message == f"{listing} within 600 ms ({reason})." for reason in _STARTUP_REASONS
            ):
                return "poll_sliver_listing_timeout"
            if message in (
                "Chromium did not answer Target.attachToTarget within 600 ms.",
                "Chromium did not answer Target.createTarget within 600 ms.",
            ):
                return "poll_sliver_setup_attach_timeout"
            if message in (
                "Chromium did not answer Network.enable within 600 ms.",
                "Chromium did not answer Network.setBlockedURLs within 600 ms.",
            ):
                return "poll_sliver_setup_network_timeout"
            if message in (
                "Chromium did not answer Emulation.setDeviceMetricsOverride within 600 ms.",
                "Chromium did not answer Emulation.setEmulatedMedia within 600 ms.",
            ):
                return "poll_sliver_setup_emulation_timeout"
            if message == "Chromium did not answer Page.navigate within 600 ms.":
                return "poll_sliver_setup_navigate_timeout"
            if (
                any(message == f"Chromium could not launch ({code})." for code in _LAUNCH_CODES)
                or any(
                    message == f"Chromium did not answer {method}{_PIPE_CLOSED_SUFFIX}"
                    for method in _POLL_SLIVER_PIPE_CLOSED_METHODS
                )
                or bool(_POLL_SLIVER_AUDIT_EXIT_RE.fullmatch(message))
            ):
                return "poll_sliver_pipe_or_exit"
            startup_exit = _POLL_SLIVER_STARTUP_EXIT_RE.fullmatch(message)
            if startup_exit is not None and startup_exit.group(1) in _STARTUP_REASONS:
                return "poll_sliver_pipe_or_exit"
            timed_pipe = _POLL_SLIVER_TIMED_PIPE_CLOSED_RE.fullmatch(message)
            if timed_pipe is not None:
                method, ms_val = timed_pipe.group(1), int(timed_pipe.group(2))
                if (method == "Runtime.evaluate" and 1 <= ms_val <= 600) or (
                    method != "Runtime.evaluate" and ms_val == 600
                ):
                    return "poll_sliver_pipe_or_exit"
            untranslated = _POLL_SLIVER_EVAL_UNTRANSLATED_RE.fullmatch(message)
            if untranslated is not None and 1 <= int(untranslated.group(1)) <= 600:
                return "poll_sliver_eval_timeout_untranslated"
            return "poll_sliver_wrong_diagnostic"
    except Exception:
        return "poll_sliver_other_rejection"
    return outcome


# --- Strict Node TAP v13 parser & closed-vocabulary classifier ---

def _unquote_tap_scalar(raw: str) -> str | None:
    match = _TAP_SCALAR_VALUE.match(raw.strip())
    if not match:
        return None
    return match.group(1) if match.group(1) is not None else match.group(2)


def _unquote_tap_text(raw: str) -> str | None:
    text = raw.strip()
    if not text or "\r" in text or "\n" in text:
        return None
    if len(text) >= 2 and text[0] == "'" and text[-1] == "'":
        inner = text[1:-1]
        if "'" in inner.replace("''", ""):
            return None
        return inner.replace("''", "'")
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        inner = text[1:-1]
        if '"' in inner:
            return None
        return inner
    return text


def _split_lines_strict(text: str) -> list[str]:
    if not text:
        return []
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [line[:-1] if line.endswith("\r") else line for line in lines]


def _extract_profile_frame_line(frame) -> int | None:
    if not isinstance(frame, str):
        return None
    match = _PROFILE_FRAME_PARENS.search(frame) or _PROFILE_FRAME_BARE.search(frame)
    return int(match.group(1)) if match else None


def _classify_tap_category(failure_type, code, name) -> str:
    if failure_type == "testTimeoutFailure":
        return "test_timeout"
    if failure_type == "cancelledByParent":
        return "cancelled"
    if failure_type == "hookFailed":
        return "hook_failure"
    if failure_type == "testCodeFailure":
        if code == "ERR_ASSERTION" and name in (None, "AssertionError"):
            return "assertion_failure"
        if code is not None and code != "ERR_ASSERTION" and name != "AssertionError":
            return "runtime_error"
        return "unclassified"
    if failure_type in ("uncaughtException", "unhandledRejection"):
        return "runtime_error"
    return "unclassified"


def _classify_profile_assertion(case_id, category, stack_lines, location=None) -> str:
    if case_id not in _PROFILE_TARGET_ASSERTION_CASES or category not in ("assertion_failure", "runtime_error"):
        return "unclassified"
    if stack_lines:
        prev_promise_all = None
        for frame in stack_lines:
            line_no = _extract_profile_frame_line(frame)
            if line_no is not None:
                if prev_promise_all is not None:
                    mapped = _PROFILE_PROMISE_ALL_ASSERTION_IDS.get((case_id, line_no, prev_promise_all))
                    if mapped is not None:
                        return mapped
                return _PROFILE_ASSERTION_IDS.get((case_id, line_no), "unclassified")
            promise_match = _PROMISE_ALL_INDEX.match(frame) if isinstance(frame, str) else None
            prev_promise_all = int(promise_match.group(1)) if promise_match else None
        return "unclassified"
    if location:
        line_no = _extract_profile_frame_line(location)
        if line_no is not None:
            return _PROFILE_ASSERTION_IDS.get((case_id, line_no), "unclassified")
    return "unclassified"


def parse_profile_tap(stdout: str):
    """Strict TAP v13 parser (extends 30e06cb6 / #3892 with closed key extraction)."""
    if not isinstance(stdout, str):
        return None
    lines = _split_lines_strict(stdout)
    if not lines or lines[0] != "TAP version 13":
        return None

    stack = []
    siblings = {}
    records = []
    summary = {}
    saw_root_plan = False
    i = 1
    total = len(lines)

    while i < total:
        line = lines[i]
        if saw_root_plan:
            if match := _TAP_SUMMARY_COUNT.match(line):
                key = match.group(1)
                if key in summary:
                    return None
                summary[key] = int(match.group(2))
                i += 1
                continue
            if _TAP_SUMMARY_DURATION.match(line):
                i += 1
                continue
            return None

        if match := _TAP_SUBTEST.match(line):
            indent = len(match.group(1))
            if indent % 4 != 0 or indent // 4 != len(stack):
                return None
            stack.append(match.group(2))
            i += 1
            continue

        if match := _TAP_RESULT.match(line):
            indent = len(match.group(1))
            if indent % 4 != 0:
                return None
            depth = indent // 4
            is_ok = match.group(2) == "ok"
            seq = int(match.group(3))
            title = _TAP_OK_DIRECTIVE.sub("", match.group(4)) if is_ok else match.group(4)
            if depth + 1 != len(stack) or stack[depth] != title:
                return None
            siblings[depth] = siblings.get(depth, 0) + 1
            if seq != siblings[depth]:
                return None
            path = tuple(stack)
            stack.pop()

            prefix = " " * (indent + 2)
            block_indent = " " * (indent + 4)
            if i + 1 >= total or lines[i + 1] != prefix + "---":
                return None
            j = i + 2
            fields = {}
            seen_keys = set()
            ambiguous = False
            outcome_key = None
            has_operator = False
            stack_lines = ()
            current_stack = None
            stop_metadata = False
            in_operand_fields = False
            in_block_scalar = False
            closed = False
            while j < total:
                yline = lines[j]
                if in_block_scalar:
                    if yline.strip() == "" or yline.startswith(block_indent):
                        if current_stack is not None and yline.startswith(block_indent):
                            current_stack.append(yline[len(block_indent):])
                        j += 1
                        continue
                    if current_stack is not None:
                        stack_lines = tuple(current_stack)
                        current_stack = None
                    in_block_scalar = False
                if yline == prefix + "...":
                    closed = True
                    break
                if not yline.startswith(prefix):
                    return None
                if not yline.startswith(prefix + " "):
                    body = yline[len(prefix):]
                    key, sep, rest = body.partition(":")
                    if not sep:
                        return None
                    val = rest.strip()
                    if key in seen_keys or key in ("actual", "expected"):
                        ambiguous = True
                    seen_keys.add(key)
                    if key in ("expected", "actual"):
                        stop_metadata = True
                        in_operand_fields = True
                        if _TAP_BLOCK_SCALAR.match(val):
                            in_block_scalar = True
                    elif key == "operator":
                        has_operator = True
                        fields["operator"] = _unquote_tap_scalar(val)
                        stop_metadata = True
                        in_operand_fields = False
                        stack_lines = ()
                        if _TAP_BLOCK_SCALAR.match(val):
                            in_block_scalar = True
                    elif key == "stack":
                        stop_metadata = True
                        if _TAP_BLOCK_SCALAR.match(val):
                            in_block_scalar = True
                            if not in_operand_fields:
                                current_stack = []
                        elif not in_operand_fields:
                            scalar_stack = _unquote_tap_text(val)
                            stack_lines = (scalar_stack,) if scalar_stack else ()
                    else:
                        if _TAP_BLOCK_SCALAR.match(val):
                            in_block_scalar = True
                        elif not stop_metadata and key == "error":
                            err_text = _unquote_tap_text(val)
                            if err_text in _ALL_REJECTS_ERROR_KEYS:
                                outcome_key = err_text
                        elif not stop_metadata and key in ("type", "failureType", "code", "name") and key not in fields:
                            fields[key] = _unquote_tap_scalar(val)
                        elif not stop_metadata and key == "location" and key not in fields:
                            fields["location"] = _unquote_tap_text(val)
                j += 1
            if not closed:
                return None
            node_type = fields.get("type")
            if node_type not in ("test", "suite"):
                return None
            records.append((
                path,
                node_type,
                is_ok,
                fields.get("failureType"),
                fields.get("code"),
                fields.get("name"),
                stack_lines,
                fields.get("location"),
                outcome_key,
                fields.get("operator"),
                has_operator,
                ambiguous,
            ))
            i = j + 1
            continue

        if match := _TAP_PLAN.match(line):
            indent = len(match.group(1))
            if indent % 4 != 0 or indent // 4 != len(stack):
                return None
            depth = indent // 4
            if int(match.group(2)) != siblings.get(depth, 0):
                return None
            if depth == 0:
                saw_root_plan = True
            else:
                siblings[depth] = 0
            i += 1
            continue

        if line.startswith("# "):
            i += 1
            continue

        return None

    if not saw_root_plan or stack:
        return None
    if any(count != 0 for depth, count in siblings.items() if depth > 0):
        return None
    if any(key not in summary for key in ("tests", "suites", "pass", "fail", "cancelled")):
        return None
    test_records = [rec for rec in records if rec[1] == "test"]
    suite_records = [rec for rec in records if rec[1] == "suite"]
    if len(test_records) != summary["tests"] or len(suite_records) != summary["suites"]:
        return None
    if (
        summary["pass"] + summary["fail"] + summary["cancelled"]
        + summary.get("skipped", 0) + summary.get("todo", 0)
        != summary["tests"]
    ):
        return None
    failed_tests = [rec for rec in test_records if not rec[2]]
    if len(failed_tests) != summary["fail"] + summary["cancelled"]:
        return None
    return records


def classify_profile_tap_failure(stdout: str, returncode: int) -> tuple[tuple[str, str, str], ...]:
    """Classify a failed synthetic Node TAP payload into closed (case, category, assertion) triples."""
    if returncode == 0:
        return ()
    if returncode < 0:
        return (("unclassified", "runner_signal", "unclassified"),)
    records = parse_profile_tap(stdout)
    if records is None:
        return _UNCLASSIFIED_DIAGNOSTIC
    failed = [rec for rec in records if not rec[2]]
    if not failed:
        return _UNCLASSIFIED_DIAGNOSTIC

    containers = [rec for rec in failed if rec[3] == "subtestsFailed"]
    primaries = [rec for rec in failed if rec[3] != "subtestsFailed"]
    if not primaries:
        return _UNCLASSIFIED_DIAGNOSTIC
    for container in containers:
        cpath = container[0]
        if not any(len(p[0]) > len(cpath) and p[0][:len(cpath)] == cpath for p in primaries):
            return _UNCLASSIFIED_DIAGNOSTIC

    diagnostics = []
    seen = set()
    for (
        path, node_type, _is_ok, failure_type, code, name,
        stack_lines, location, outcome_key, operator, has_operator, ambiguous,
    ) in primaries:
        case_id = _PROFILE_SUBTEST_IDS.get(path)
        if case_id is None:
            triple = ("unclassified", "unclassified", "unclassified")
        else:
            category = _classify_tap_category(failure_type, code, name)
            assertion_id = _classify_profile_assertion(case_id, category, stack_lines, location)
            spec = _REJECTS_OUTCOMES.get((case_id, assertion_id))
            if spec is not None and node_type == "test" and category == "assertion_failure":
                outcomes_map, missing_rejection_id, unknown_outcome_id = spec
                mapped = outcomes_map.get(outcome_key)
                valid_operator = (
                    operator == "rejects"
                    or (mapped == missing_rejection_id and (not has_operator or operator == "rejects"))
                )
                if not ambiguous and name == "AssertionError" and mapped is not None and valid_operator:
                    assertion_id = mapped
                else:
                    assertion_id = unknown_outcome_id
            triple = (case_id, category, assertion_id)
        if triple not in seen:
            seen.add(triple)
            diagnostics.append(triple)
            if len(diagnostics) >= _MAX_REPORTED_PROFILE_FAILURES:
                break
    return tuple(diagnostics) or _UNCLASSIFIED_DIAGNOSTIC


def build_synthetic_tap(
    leaf_title: str,
    *,
    error_inline: str | None = None,
    error_block: str | None = None,
    failure_type: str = "testCodeFailure",
    code: str | None = "ERR_ASSERTION",
    name: str | None = "AssertionError",
    operator: str | None = "rejects",
    extra_yaml: str = "",
    parent_suite: tuple[str, ...] = _BEHAVIOR_SUITE,
    location: str = "/fictional-workspace/web/src/a11y.profile.test.mjs:1:1",
    stack_frames: tuple[str, ...] | None = None,
    tap_header: str = "TAP version 13",
) -> str:
    indent_step = "    "
    lines = [tap_header]
    for depth, title in enumerate(parent_suite):
        lines.append(f"{indent_step * depth}# Subtest: {title}")
    leaf_depth = len(parent_suite)
    pad = indent_step * leaf_depth
    ypad = pad + "  "
    bpad = pad + "    "
    lines.extend([
        f"{pad}# Subtest: {leaf_title}",
        f"{pad}not ok 1 - {leaf_title}",
        f"{ypad}---",
        f"{ypad}duration_ms: 1.5",
        f"{ypad}type: 'test'",
        f"{ypad}location: '{location}'",
        f"{ypad}failureType: '{failure_type}'",
    ])
    if error_inline is not None:
        lines.append(f"{ypad}error: '{error_inline}'")
    elif error_block is not None:
        lines.append(f"{ypad}error: |-")
        lines.extend(f"{bpad}{entry}" if entry else "" for entry in error_block.splitlines())
    if code is not None:
        lines.append(f"{ypad}code: '{code}'")
    if name is not None:
        lines.append(f"{ypad}name: '{name}'")
    if extra_yaml:
        lines.extend(f"{ypad}{entry}" for entry in extra_yaml.splitlines())
    if operator is not None:
        lines.append(f"{ypad}operator: '{operator}'")
    if stack_frames is not None:
        lines.append(f"{ypad}stack: |-")
        lines.extend(f"{bpad}{frame}" if frame else "" for frame in stack_frames)
    lines.extend([
        f"{ypad}...",
        f"{pad}1..1",
    ])
    for depth in range(len(parent_suite) - 1, -1, -1):
        spad = indent_step * depth
        sypad = spad + "  "
        lines.extend([
            f"{spad}not ok 1 - {parent_suite[depth]}",
            f"{sypad}---",
            f"{sypad}duration_ms: 2.0",
            f"{sypad}type: 'suite'",
            f"{sypad}failureType: 'subtestsFailed'",
            f"{sypad}error: '1 subtest failed'",
            f"{sypad}code: 'ERR_TEST_FAILURE'",
            f"{sypad}...",
            f"{spad}1..1",
        ])
    lines.extend([
        "# tests 1",
        f"# suites {len(parent_suite)}",
        "# pass 0",
        "# fail 1",
        "# cancelled 0",
        "# skipped 0",
        "# todo 0",
        "# duration_ms 10.0",
    ])
    return "\n".join(lines) + "\n"


def run_profile_subtest_through_suite_filter(tap_stdout: str, returncode: int) -> list[str]:
    """Run synthetic Record 2 classification through unittest subTest + road/suite.py kept filter."""
    class _SyntheticProfileRunner(unittest.TestCase):
        def test_chromium_profile_cleanup(self):
            if returncode == 0:
                return
            for case_id, category, assertion_id in classify_profile_tap_failure(tap_stdout, returncode):
                subtest_kwargs = {"case": case_id, "category": category}
                if assertion_id != "unclassified":
                    subtest_kwargs["assertion"] = assertion_id
                with self.subTest(**subtest_kwargs):
                    self.fail(f"a11y.profile.test.mjs failed: {case_id} ({category}, assertion={assertion_id})")

    stream = io.StringIO()
    unittest.TextTestRunner(stream=stream, verbosity=2).run(
        _SyntheticProfileRunner("test_chromium_profile_cleanup")
    )
    return filter_suite_kept_lines(stream.getvalue())


# =============================================================================
# Proof Tests
# =============================================================================

class ClosedVocabularyInvariantsTest(unittest.TestCase):
    def test_all_tokens_are_unique_safe_ascii_and_distinct_from_unknown(self):
        self.assertEqual(len(OUTER_TIMEOUT_ASSERTION_STEPS), 10)
        self.assertEqual(len(OUTER_TIMEOUT_RUNTIME_STEPS), 7)
        self.assertEqual(len(OUTER_TIMEOUT_STEPS), 17)
        for step in OUTER_TIMEOUT_STEPS:
            self.assertRegex(step, r"^[a-z0-9_]+$")
            self.assertNotEqual(step, OUTER_TIMEOUT_UNKNOWN_STEP)
            self.assertNotEqual(step, "unclassified")

        all_outcome_tokens = set()
        for (_case_id, _assertion_id), (outcomes_map, missing_id, unknown_id) in _REJECTS_OUTCOMES.items():
            self.assertIn(missing_id, outcomes_map.values())
            self.assertNotIn(unknown_id, outcomes_map.values())
            for token in (*outcomes_map.values(), unknown_id):
                self.assertRegex(token, r"^[a-z0-9_]+$")
                self.assertNotEqual(token, "unclassified")
                self.assertNotIn(token, all_outcome_tokens)
                all_outcome_tokens.add(token)


class Record1OuterTimeoutStepPreservationTest(unittest.TestCase):
    def _run_scenario(
        self,
        scenario: str,
        *,
        custom_step_name=None,
        also_fail_browser_fallback_kill: bool = False,
        also_fail_helper_fallback_kill: bool = False,
        also_fail_tempdir_cleanup: bool = False,
    ):
        case = _make_outer_timeout_case(
            scenario,
            custom_step_name=custom_step_name,
            also_fail_browser_fallback_kill=also_fail_browser_fallback_kill,
            also_fail_helper_fallback_kill=also_fail_helper_fallback_kill,
            also_fail_tempdir_cleanup=also_fail_tempdir_cleanup,
        )
        stream = io.StringIO()
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(case)
        kept = filter_suite_kept_lines(stream.getvalue())
        return result, kept, case.executed_steps

    def test_passing_run_emits_ok_and_zero_failure_headers(self):
        result, kept, executed = self._run_scenario("pass")
        self.assertTrue(result.wasSuccessful())
        self.assertEqual(result.testsRun, 1)
        self.assertEqual(len(executed), 17)
        self.assertTrue(any(line.startswith("Ran 1 test ") for line in kept))
        self.assertIn("OK", kept)
        self.assertEqual(extract_outer_timeout_steps(kept, 0), ())

    def test_every_explicit_assertion_site_preserves_exact_fail_step_without_leaks_or_cascade(self):
        for idx, step in enumerate(OUTER_TIMEOUT_ASSERTION_STEPS):
            with self.subTest(assertion_step=step):
                result, kept, executed = self._run_scenario(step)
                self.assertFalse(result.wasSuccessful())
                self.assertEqual(result.testsRun, 1)
                self.assertEqual(extract_outer_timeout_steps(kept, 1), (("FAIL", step),))
                joined = "\n".join(kept)
                self.assertIn(f"FAIL: {OUTER_TIMEOUT_TEST_METHOD}", joined)
                self.assertIn(f"(step='{step}')", joined)
                self.assertNotIn("FICTIONAL_RAW_SECRET_PAYLOAD", joined)
                self.assertNotIn("/fictional-private/browser.pid", joined)
                # Confirm fail-fast: later assertion steps did not cascade.
                for later in OUTER_TIMEOUT_ASSERTION_STEPS[idx + 1:]:
                    self.assertNotIn(later, executed)
                # Confirm tempdir cleanup still ran whenever setup succeeded.
                if step != "node_required":
                    self.assertIn("tempdir_cleanup", executed)

    def test_every_runtime_and_cleanup_exception_preserves_exact_error_step_without_leaks(self):
        runtime_scenarios = (
            ("node_required_error", "node_required"),
            ("sigterm_fixture_setup", "sigterm_fixture_setup"),
            ("sigterm_audit_run", "sigterm_audit_run"),
            ("sigterm_browser_pid_read", "sigterm_browser_pid_read"),
            ("sigterm_browser_fallback_kill", "sigterm_browser_fallback_kill"),
            ("sigkill_driver_timeout_raised_error", "sigkill_driver_timeout_raised"),
            ("sigkill_helper_pid_read", "sigkill_helper_pid_read"),
            ("sigkill_helper_fallback_kill", "sigkill_helper_fallback_kill"),
            ("tempdir_cleanup", "tempdir_cleanup"),
        )
        for scenario, expected_step in runtime_scenarios:
            with self.subTest(scenario=scenario):
                result, kept, _executed = self._run_scenario(scenario)
                self.assertFalse(result.wasSuccessful())
                self.assertEqual(extract_outer_timeout_steps(kept, 1), (("ERROR", expected_step),))
                joined = "\n".join(kept)
                self.assertIn(f"ERROR: {OUTER_TIMEOUT_TEST_METHOD}", joined)
                self.assertIn(f"(step='{expected_step}')", joined)
                self.assertNotIn("FICTIONAL_RAW_SECRET_PAYLOAD", joined)
                self.assertNotIn("/fictional-private/browser.pid", joined)

    def test_dual_failure_preserves_both_primary_fail_and_finally_error_steps(self):
        result, kept, _executed = self._run_scenario(
            "sigterm_browser_reaped",
            also_fail_browser_fallback_kill=True,
            also_fail_tempdir_cleanup=True,
        )
        self.assertFalse(result.wasSuccessful())
        extracted = extract_outer_timeout_steps(kept, 1)
        # unittest prints ERROR entries before FAIL entries.
        self.assertEqual(
            extracted,
            (
                ("ERROR", "sigterm_browser_fallback_kill"),
                ("ERROR", "tempdir_cleanup"),
                ("FAIL", "sigterm_browser_reaped"),
            ),
        )
        self.assertNotIn("FICTIONAL_RAW_SECRET_PAYLOAD", "\n".join(kept))

    def test_browser_pid_read_poll_loop_error_still_runs_fallback_kill_and_tempdir_cleanup(self):
        result, kept, executed = self._run_scenario("sigterm_browser_pid_read_after_parse")
        self.assertFalse(result.wasSuccessful())
        self.assertEqual(extract_outer_timeout_steps(kept, 1), (("ERROR", "sigterm_browser_pid_read"),))
        self.assertIn("sigterm_browser_fallback_kill", executed)
        self.assertIn("tempdir_cleanup", executed)
        self.assertNotIn("sigterm_browser_reaped", executed)
        self.assertNotIn("FICTIONAL_RAW_SECRET_PAYLOAD", "\n".join(kept))

    def test_unhandled_outside_and_unallowlisted_steps_map_to_distinct_unknown_without_leaks(self):
        cases = (
            ("unhandled_outside_before_steps", None, "ERROR"),
            ("bare_assertion_outside_steps", None, "FAIL"),
            ("unallowlisted_step_fail", "spoofed_dynamic_FICTIONAL_RAW_STEP", "FAIL"),
            ("unallowlisted_step_error", "not_in_allowlist_FICTIONAL_SECRET", "ERROR"),
            ("unallowlisted_step_fail", "", "FAIL"),
            ("unallowlisted_step_error", None, "ERROR"),
        )
        for scenario, custom_name, expected_kind in cases:
            with self.subTest(scenario=scenario, custom_name=custom_name):
                result, kept, _executed = self._run_scenario(scenario, custom_step_name=custom_name)
                self.assertFalse(result.wasSuccessful())
                self.assertEqual(
                    extract_outer_timeout_steps(kept, 1),
                    ((expected_kind, OUTER_TIMEOUT_UNKNOWN_STEP),),
                )
                joined = "\n".join(kept)
                self.assertIn(f"{expected_kind}: {OUTER_TIMEOUT_TEST_METHOD}", joined)
                self.assertIn("(step='unknown')", joined)
                self.assertNotIn("FICTIONAL_RAW", joined)
                self.assertNotIn("FICTIONAL_SECRET", joined)

    def test_degraded_truncated_malformed_or_changed_kept_headers_map_to_distinct_unknown(self):
        qual = f"packages.spine.tests.test_accessibility_pages.MemberAuditRegressionChecks.{OUTER_TIMEOUT_TEST_METHOD}"
        degraded_inputs = (
            # Missing / empty kept lines on non-zero exit
            ([], (("unknown", "unknown"),)),
            # Summary only, failure header dropped or truncated
            (["Ran 1 test in 0.010s", "FAILED (failures=1)"], (("unknown", "unknown"),)),
            # Bare pre-fix header without (step=...)
            ([f"FAIL: {OUTER_TIMEOUT_TEST_METHOD} ({qual})"], (("FAIL", "unknown"),)),
            ([f"ERROR: {OUTER_TIMEOUT_TEST_METHOD} ({qual})"], (("ERROR", "unknown"),)),
            # Truncated header mid-token
            ([f"FAIL: {OUTER_TIMEOUT_TEST_METHOD} ({qual}) (step='sigterm_aud"], (("FAIL", "unknown"),)),
            # Unknown / future / spoofed token not in allowlist
            ([f"FAIL: {OUTER_TIMEOUT_TEST_METHOD} ({qual}) (step='future_unmapped_step')"], (("FAIL", "unknown"),)),
            # Conflicting extra subTest parameters
            (
                [f"FAIL: {OUTER_TIMEOUT_TEST_METHOD} ({qual}) (step='node_required', extra='spoof')"],
                (("FAIL", "unknown"),),
            ),
            # Changed unittest formatting (e.g. brackets instead of parens)
            ([f"FAIL: {OUTER_TIMEOUT_TEST_METHOD} [{qual}] [step='node_required']"], (("FAIL", "unknown"),)),
            # Spoofed step embedded in unexpected suffix
            ([f"FAIL: {OUTER_TIMEOUT_TEST_METHOD} ({qual}) raw (step='node_required')"], (("FAIL", "unknown"),)),
        )
        for kept_lines, expected in degraded_inputs:
            with self.subTest(kept_lines=kept_lines):
                self.assertEqual(extract_outer_timeout_steps(kept_lines, 1), expected)


class Record2PollSliverAndPr3892ClassificationTest(unittest.TestCase):
    def test_poll_sliver_validator_distinguishes_every_diagnostic_and_never_leaks(self):
        # Expected timeoutMessage passes (returns None).
        self.assertIsNone(
            classify_poll_sliver_error(
                SyntheticBrowserDiagnostic("Chromium did not finish loading the audit page.")
            )
        )

        expected_poll_err = SyntheticBrowserDiagnostic("Chromium did not finish loading the audit page.")
        listing_err = SyntheticBrowserDiagnostic(
            "Chromium did not answer Target.getTargets within 600 ms (unclassified startup failure)."
        )
        close_deadline_err = SyntheticBrowserDiagnostic(_SHUTDOWN_DEADLINE_MSG)
        rm_enotempty_err = SyntheticBrowserDiagnostic("Chromium profile removal failed (ENOTEMPTY).")
        rm_unknown_err = SyntheticBrowserDiagnostic("Chromium profile removal failed (unknown error).")

        cases = (
            # Target.getTargets startup/listing timeouts
            (
                SyntheticBrowserDiagnostic("Chromium did not answer Target.getTargets within 600 ms."),
                "poll_sliver_listing_timeout",
            ),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium did not answer Target.getTargets within 600 ms (sandbox unavailable)."
                ),
                "poll_sliver_listing_timeout",
            ),
            (listing_err, "poll_sliver_listing_timeout"),
            # Pre-pollPage setup command timeouts
            (
                SyntheticBrowserDiagnostic("Chromium did not answer Target.createTarget within 600 ms."),
                "poll_sliver_setup_attach_timeout",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium did not answer Target.attachToTarget within 600 ms."),
                "poll_sliver_setup_attach_timeout",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium did not answer Network.enable within 600 ms."),
                "poll_sliver_setup_network_timeout",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium did not answer Network.setBlockedURLs within 600 ms."),
                "poll_sliver_setup_network_timeout",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium did not answer Emulation.setDeviceMetricsOverride within 600 ms."),
                "poll_sliver_setup_emulation_timeout",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium did not answer Emulation.setEmulatedMedia within 600 ms."),
                "poll_sliver_setup_emulation_timeout",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium did not answer Page.navigate within 600 ms."),
                "poll_sliver_setup_navigate_timeout",
            ),
            # Untranslated Runtime.evaluate sliver timeout (1..600 ms)
            (
                SyntheticBrowserDiagnostic("Chromium did not answer Runtime.evaluate within 6 ms."),
                "poll_sliver_eval_timeout_untranslated",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium did not answer Runtime.evaluate within 600 ms."),
                "poll_sliver_eval_timeout_untranslated",
            ),
            # Wrong diagnostic (second pollPage, renderer exception, protocol corruption, out-of-range ms)
            (
                SyntheticBrowserDiagnostic("Chromium did not return a completed accessibility audit."),
                "poll_sliver_wrong_diagnostic",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium renderer threw while waiting for the audit page."),
                "poll_sliver_wrong_diagnostic",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium returned an unreadable DevTools message."),
                "poll_sliver_wrong_diagnostic",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium did not answer Runtime.evaluate within 601 ms."),
                "poll_sliver_wrong_diagnostic",
            ),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium did not answer Target.getTargets within 600 ms. FICTIONAL_RAW_SUFFIX"
                ),
                "poll_sliver_wrong_diagnostic",
            ),
            # withChromium finally AggregateError (driver shutdown / profile cleanup failure)
            (
                SyntheticAggregateError([expected_poll_err, close_deadline_err], "FICTIONAL_RAW"),
                "poll_sliver_shutdown_aggregate",
            ),
            (
                SyntheticAggregateError([expected_poll_err, rm_enotempty_err], "FICTIONAL_RAW"),
                "poll_sliver_shutdown_aggregate",
            ),
            (
                SyntheticAggregateError([listing_err, rm_unknown_err], "FICTIONAL_RAW"),
                "poll_sliver_shutdown_aggregate",
            ),
            # Direct cleanup failure without auditError
            (close_deadline_err, "poll_sliver_cleanup_failure"),
            (rm_enotempty_err, "poll_sliver_cleanup_failure"),
            # Pipe-close, child-exit, and launch faults
            (
                SyntheticBrowserDiagnostic("Chromium could not launch (ENOENT)."),
                "poll_sliver_pipe_or_exit",
            ),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium did not answer Target.getTargets within 600 ms" + _PIPE_CLOSED_SUFFIX
                ),
                "poll_sliver_pipe_or_exit",
            ),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium did not answer Page.navigate" + _PIPE_CLOSED_SUFFIX
                ),
                "poll_sliver_pipe_or_exit",
            ),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium did not answer Runtime.evaluate within 6 ms" + _PIPE_CLOSED_SUFFIX
                ),
                "poll_sliver_pipe_or_exit",
            ),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium startup failed at Target.getTargets (exit 23): sandbox unavailable."
                ),
                "poll_sliver_pipe_or_exit",
            ),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium audit failed at Runtime.evaluate (signal SIGSEGV): DevTools connection closed."
                ),
                "poll_sliver_pipe_or_exit",
            ),
            # Non-BrowserDiagnostic, arbitrary AggregateError, hostile getters
            (RuntimeError("poll_sliver_listing_timeout"), "poll_sliver_other_rejection"),
            (SyntheticAggregateError([expected_poll_err, RuntimeError("non-cleanup")]), "poll_sliver_other_rejection"),
            (SyntheticAggregateError([close_deadline_err]), "poll_sliver_other_rejection"),
            (None, "poll_sliver_other_rejection"),
            (HostileGetterDiagnostic(), "poll_sliver_other_rejection"),
            (HostileErrorsAggregate(), "poll_sliver_other_rejection"),
        )
        for error_obj, expected_token in cases:
            with self.subTest(expected=expected_token, err_type=type(error_obj).__name__):
                self.assertEqual(classify_poll_sliver_error(error_obj), expected_token)

    def test_pr3892_attach_deadline_validator_closes_aggregate_error_and_cleanup_gap(self):
        expected_attach_err = SyntheticBrowserDiagnostic(
            "Chromium did not answer Target.attachToTarget within 600 ms."
        )
        self.assertIsNone(classify_attach_deadline_error(expected_attach_err))

        close_deadline_err = SyntheticBrowserDiagnostic(_SHUTDOWN_DEADLINE_MSG)
        rm_enotempty_err = SyntheticBrowserDiagnostic("Chromium profile removal failed (ENOTEMPTY).")
        listing_err = SyntheticBrowserDiagnostic(
            "Chromium did not answer Target.getTargets within 600 ms (unclassified startup failure)."
        )

        cases = (
            # Preserved #3892 outcomes
            (listing_err, "cdp_deadline_listing_timeout"),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium did not answer Target.getTargets within 600 ms" + _PIPE_CLOSED_SUFFIX
                ),
                "cdp_deadline_listing_timeout",
            ),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium did not answer Target.attachToTarget" + _PIPE_CLOSED_SUFFIX
                ),
                "cdp_deadline_attach_pipe_closed",
            ),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium did not answer Target.attachToTarget within 600 ms" + _PIPE_CLOSED_SUFFIX
                ),
                "cdp_deadline_attach_pipe_closed",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium first reply did not identify a target."),
                "cdp_deadline_before_attach",
            ),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium startup failed at Target.getTargets (exit 23): unclassified startup failure."
                ),
                "cdp_deadline_before_attach",
            ),
            (
                SyntheticBrowserDiagnostic("Chromium could not launch (EACCES)."),
                "cdp_deadline_before_attach",
            ),
            (
                SyntheticBrowserDiagnostic(
                    "Chromium startup failed at Target.attachToTarget (exit 23): unclassified startup failure."
                ),
                "cdp_deadline_wrong_diagnostic",
            ),
            # #3892 Gap 1 CLOSED: withChromium finally AggregateError no longer collapses into other_rejection
            (
                SyntheticAggregateError([expected_attach_err, close_deadline_err], "FICTIONAL_RAW"),
                "cdp_deadline_shutdown_aggregate",
            ),
            (
                SyntheticAggregateError([expected_attach_err, rm_enotempty_err], "FICTIONAL_RAW"),
                "cdp_deadline_shutdown_aggregate",
            ),
            (
                SyntheticAggregateError([listing_err, rm_enotempty_err], "FICTIONAL_RAW"),
                "cdp_deadline_shutdown_aggregate",
            ),
            # Direct cleanup diagnostic no longer collapses into wrong_diagnostic
            (close_deadline_err, "cdp_deadline_cleanup_failure"),
            (rm_enotempty_err, "cdp_deadline_cleanup_failure"),
            # Genuine non-BrowserDiagnostic rejections & hostile getters
            (RuntimeError("Chromium did not answer Target.attachToTarget within 600 ms."), "cdp_deadline_other_rejection"),
            (SyntheticAggregateError([expected_attach_err, RuntimeError("non-cleanup")]), "cdp_deadline_other_rejection"),
            (None, "cdp_deadline_other_rejection"),
            (HostileGetterDiagnostic(), "cdp_deadline_other_rejection"),
            (HostileErrorsAggregate(), "cdp_deadline_other_rejection"),
        )
        for error_obj, expected_token in cases:
            with self.subTest(expected=expected_token, err_type=type(error_obj).__name__):
                self.assertEqual(classify_attach_deadline_error(error_obj), expected_token)

    def test_every_recognized_poll_sliver_and_cdp_deadline_tap_outcome_survives_suite_filter(self):
        test_specs = (
            (
                "in_process_poll_page_final_sliver_timeout",
                "poll_page_final_sliver_timeout_rejects",
                _POLL_SLIVER_TITLE,
                (
                    "async Promise.all (index 0)",
                    "async TestContext.<anonymous> (file:///fictional-secret/web/src/a11y.profile.test.mjs:630:9)",
                ),
            ),
            (
                "in_process_cdp_command_deadline",
                "cdp_deadline_exceeded_rejects",
                _CDP_DEADLINE_TITLE,
                (
                    "async Promise.all (index 1)",
                    "async TestContext.<anonymous> (file:///fictional-secret/web/src/a11y.profile.test.mjs:501:9)",
                ),
            ),
        )
        for case_id, base_assertion, title, frames in test_specs:
            outcomes_map, missing_id, _unknown_id = _REJECTS_OUTCOMES[(case_id, base_assertion)]
            for error_text, expected_outcome in outcomes_map.items():
                operator_variants = (None, "rejects") if expected_outcome == missing_id else ("rejects",)
                for op in operator_variants:
                    with self.subTest(case_id=case_id, expected=expected_outcome, operator=op):
                        tap = build_synthetic_tap(
                            title,
                            error_inline=error_text,
                            operator=op,
                            stack_frames=frames,
                        )
                        self.assertEqual(
                            classify_profile_tap_failure(tap, 1),
                            ((case_id, "assertion_failure", expected_outcome),),
                        )
                        kept = run_profile_subtest_through_suite_filter(tap, 1)
                        joined = "\n".join(kept)
                        self.assertIn(
                            f"(case='{case_id}', category='assertion_failure', assertion='{expected_outcome}')",
                            joined,
                        )
                        self.assertNotIn("/fictional-secret/", joined)

    def test_degraded_spoofed_conflicting_cross_case_and_changed_node_tap_map_to_distinct_unknown(self):
        poll_frames = (
            "async Promise.all (index 0)",
            "async TestContext.<anonymous> (file:///fictional-secret/web/src/a11y.profile.test.mjs:630:9)",
        )
        cdp_frames = (
            "async Promise.all (index 1)",
            "async TestContext.<anonymous> (file:///fictional-secret/web/src/a11y.profile.test.mjs:501:9)",
        )

        # 1. Known assertion at L630[0] / L501[1] with degraded/spoofed/changed TAP -> distinct *_outcome_unknown
        for case_id, title, frames, valid_token, foreign_token, missing_text, unknown_token in (
            (
                "in_process_poll_page_final_sliver_timeout",
                _POLL_SLIVER_TITLE,
                poll_frames,
                "poll_sliver_listing_timeout",
                "cdp_deadline_listing_timeout",
                "Missing expected rejection (expectPollSliverTimeout).",
                "poll_sliver_outcome_unknown",
            ),
            (
                "in_process_cdp_command_deadline",
                _CDP_DEADLINE_TITLE,
                cdp_frames,
                "cdp_deadline_listing_timeout",
                "poll_sliver_listing_timeout",
                "Missing expected rejection (expectAttachTimeout).",
                "cdp_deadline_outcome_unknown",
            ),
        ):
            degraded_taps = (
                # Missing error field
                ("missing_error", build_synthetic_tap(title, operator="rejects", stack_frames=frames)),
                # Block scalar error (e.g. changed Node reporter or multi-line spoof)
                (
                    "block_scalar_error",
                    build_synthetic_tap(title, error_block=valid_token, operator="rejects", stack_frames=frames),
                ),
                # Spoofed token inside fictional message
                (
                    "spoofed_in_message",
                    build_synthetic_tap(
                        title,
                        error_inline=f"FICTIONAL_RAW_MSG {valid_token}",
                        operator="rejects",
                        stack_frames=frames,
                    ),
                ),
                # Cross-case token spoofing
                (
                    "cross_case_token",
                    build_synthetic_tap(title, error_inline=foreign_token, operator="rejects", stack_frames=frames),
                ),
                # Missing operator on validator throw
                (
                    "missing_operator",
                    build_synthetic_tap(title, error_inline=valid_token, operator=None, stack_frames=frames),
                ),
                # Wrong operator (or changed Node operator name)
                (
                    "wrong_operator",
                    build_synthetic_tap(title, error_inline=valid_token, operator="ifError", stack_frames=frames),
                ),
                (
                    "changed_node_operator",
                    build_synthetic_tap(title, error_inline=valid_token, operator="asyncRejects", stack_frames=frames),
                ),
                # Ambiguous: actual / expected operand present
                (
                    "has_actual_operand",
                    build_synthetic_tap(
                        title,
                        error_inline=valid_token,
                        operator="rejects",
                        extra_yaml="actual: 'FICTIONAL_RAW_ACTUAL'",
                        stack_frames=frames,
                    ),
                ),
                (
                    "has_expected_operand",
                    build_synthetic_tap(
                        title,
                        error_inline=valid_token,
                        operator="rejects",
                        extra_yaml="expected: 'FICTIONAL_RAW_EXPECTED'",
                        stack_frames=frames,
                    ),
                ),
                # Conflicting / duplicate YAML keys
                (
                    "duplicate_error_key",
                    build_synthetic_tap(
                        title,
                        error_inline=valid_token,
                        operator="rejects",
                        extra_yaml=f"error: '{valid_token}'",
                        stack_frames=frames,
                    ),
                ),
                (
                    "duplicate_operator_key",
                    build_synthetic_tap(
                        title,
                        error_inline=valid_token,
                        operator="rejects",
                        extra_yaml="operator: 'rejects'",
                        stack_frames=frames,
                    ),
                ),
                # Missing AssertionError name (Node reporter format drift)
                (
                    "missing_name",
                    build_synthetic_tap(
                        title,
                        error_inline=valid_token,
                        name=None,
                        operator="rejects",
                        stack_frames=frames,
                    ),
                ),
                # Changed Node missing-rejection wording
                (
                    "reworded_missing_rejection",
                    build_synthetic_tap(
                        title,
                        error_inline="Missing expected rejection.",
                        operator=None,
                        stack_frames=frames,
                    ),
                ),
                # Missing rejection with wrong operator
                (
                    "missing_rejection_wrong_operator",
                    build_synthetic_tap(
                        title,
                        error_inline=missing_text,
                        operator="strictEqual",
                        stack_frames=frames,
                    ),
                ),
                # Missing rejection with actual operand leaked alongside operator:'rejects' -> outcome_unknown
                (
                    "missing_rejection_with_actual_and_operator",
                    build_synthetic_tap(
                        title,
                        error_inline=missing_text,
                        operator="rejects",
                        extra_yaml="actual: 'FICTIONAL_RAW_FULFILLED_VALUE'",
                        stack_frames=frames,
                    ),
                ),
                # Operator appearing before error (spoofing error after stop_metadata)
                (
                    "operator_before_error",
                    build_synthetic_tap(
                        title,
                        error_inline=None,
                        operator=None,
                        extra_yaml=f"operator: 'rejects'\nerror: '{valid_token}'",
                        stack_frames=frames,
                    ),
                ),
            )
            for label, tap in degraded_taps:
                with self.subTest(case_id=case_id, degraded=label):
                    self.assertEqual(
                        classify_profile_tap_failure(tap, 1),
                        ((case_id, "assertion_failure", unknown_token),),
                    )
                    kept = run_profile_subtest_through_suite_filter(tap, 1)
                    joined = "\n".join(kept)
                    self.assertIn(
                        f"(case='{case_id}', category='assertion_failure', assertion='{unknown_token}')",
                        joined,
                    )
                    self.assertNotIn("FICTIONAL_RAW", joined)
                    self.assertNotIn("/fictional-secret/", joined)

            # Without operator:, an actual: block leaves in_operand_fields=True so stack is untrusted
            # (anti-spoofing guard against inner operand stacks) -> assertion='unclassified'.
            actual_no_op_tap = build_synthetic_tap(
                title,
                error_inline=missing_text,
                operator=None,
                extra_yaml="actual: 'FICTIONAL_RAW_FULFILLED_VALUE'",
                stack_frames=frames,
            )
            with self.subTest(case_id=case_id, degraded="missing_rejection_with_actual_no_operator"):
                self.assertEqual(
                    classify_profile_tap_failure(actual_no_op_tap, 1),
                    ((case_id, "assertion_failure", "unclassified"),),
                )
                kept = run_profile_subtest_through_suite_filter(actual_no_op_tap, 1)
                joined = "\n".join(kept)
                self.assertIn(f"(case='{case_id}', category='assertion_failure')", joined)
                self.assertNotIn("FICTIONAL_RAW", joined)

        # 2. Entirely missing, truncated, malformed, or TAP-version-changed payloads -> unclassified
        valid_poll_tap = build_synthetic_tap(
            _POLL_SLIVER_TITLE,
            error_inline="poll_sliver_listing_timeout",
            operator="rejects",
            stack_frames=poll_frames,
        )
        broken_streams = (
            ("empty", ""),
            ("non_tap_raw", "FICTIONAL_RAW_CRASH_OUTPUT\n"),
            ("truncated_mid_stream", "\n".join(valid_poll_tap.splitlines()[:-8])),
            ("unclosed_yaml", valid_poll_tap.replace("              ...", "")),
            ("mismatched_summary", valid_poll_tap.replace("# fail 1", "# fail 2")),
            ("changed_tap_version_14", build_synthetic_tap(_POLL_SLIVER_TITLE, error_inline="poll_sliver_listing_timeout", tap_header="TAP version 14", stack_frames=poll_frames)),
            ("stray_prefix", "FICTIONAL_RAW_LOG\n" + valid_poll_tap),
            ("unknown_case_title", build_synthetic_tap("/fictional-secret/unknown_test.mjs", error_inline="poll_sliver_listing_timeout", stack_frames=poll_frames)),
        )
        for label, tap in broken_streams:
            with self.subTest(broken_stream=label):
                self.assertEqual(classify_profile_tap_failure(tap, 1), _UNCLASSIFIED_DIAGNOSTIC)
                kept = run_profile_subtest_through_suite_filter(tap, 1)
                joined = "\n".join(kept)
                self.assertIn("(case='unclassified', category='unclassified')", joined)
                self.assertNotIn("FICTIONAL_RAW", joined)
                self.assertNotIn("/fictional-secret/", joined)

        # 3. Changed Node stack frame format (ambiguous bare Promise.all or shifted line) -> assertion='unclassified'
        shifted_stack_tap = build_synthetic_tap(
            _POLL_SLIVER_TITLE,
            error_inline="poll_sliver_listing_timeout",
            operator="rejects",
            stack_frames=("async TestContext.<anonymous> (file:///fictional-secret/web/src/a11y.profile.test.mjs:630:9)",),
        )
        self.assertEqual(
            classify_profile_tap_failure(shifted_stack_tap, 1),
            (("in_process_poll_page_final_sliver_timeout", "assertion_failure", "unclassified"),),
        )
        self.assertEqual(
            classify_profile_tap_failure(valid_poll_tap, -15),
            (("unclassified", "runner_signal", "unclassified"),),
        )
        self.assertEqual(classify_profile_tap_failure(valid_poll_tap, 0), ())

    def test_sibling_branch_on_poll_sliver_is_unaffected_by_branch_0_outcomes(self):
        # Branch 1 (L630 index 1 -> L636 poll_page_pipe_close_diagnostic_rejects) keeps its exact ID.
        tap = build_synthetic_tap(
            _POLL_SLIVER_TITLE,
            error_inline="poll_sliver_listing_timeout",
            operator="rejects",
            stack_frames=(
                "async Promise.all (index 1)",
                "async TestContext.<anonymous> (file:///fictional-secret/web/src/a11y.profile.test.mjs:630:9)",
            ),
        )
        self.assertEqual(
            classify_profile_tap_failure(tap, 1),
            (("in_process_poll_page_final_sliver_timeout", "assertion_failure", "poll_page_pipe_close_diagnostic_rejects"),),
        )

    def test_direct_line_frames_and_non_assertion_categories_behave_cleanly(self):
        # Direct assertion-line stack frames (L631 and L503) also map to exact outcomes and unknown.
        for case_id, title, line_no, token, unknown_token in (
            (
                "in_process_poll_page_final_sliver_timeout",
                _POLL_SLIVER_TITLE,
                631,
                "poll_sliver_setup_navigate_timeout",
                "poll_sliver_outcome_unknown",
            ),
            (
                "in_process_cdp_command_deadline",
                _CDP_DEADLINE_TITLE,
                503,
                "cdp_deadline_shutdown_aggregate",
                "cdp_deadline_outcome_unknown",
            ),
        ):
            direct_frame = (
                f"TestContext.<anonymous> (file:///fictional-secret/web/src/a11y.profile.test.mjs:{line_no}:11)",
            )
            with self.subTest(case_id=case_id, mode="direct_recognized"):
                tap = build_synthetic_tap(title, error_inline=token, operator="rejects", stack_frames=direct_frame)
                self.assertEqual(classify_profile_tap_failure(tap, 1), ((case_id, "assertion_failure", token),))
            with self.subTest(case_id=case_id, mode="direct_degraded"):
                tap = build_synthetic_tap(title, error_block=token, operator="rejects", stack_frames=direct_frame)
                self.assertEqual(classify_profile_tap_failure(tap, 1), ((case_id, "assertion_failure", unknown_token),))

        # Non-assertion failure categories never get overwritten by rejects outcome mapping.
        non_assert_cases = (
            ("testTimeoutFailure", "ERR_TEST_FAILURE", None, "test_timeout"),
            ("hookFailed", "ERR_TEST_FAILURE", None, "hook_failure"),
            ("testCodeFailure", "ERR_TEST_FAILURE", "TypeError", "runtime_error"),
        )
        direct_631 = ("TestContext.<anonymous> (file:///fictional-secret/web/src/a11y.profile.test.mjs:631:11)",)
        for ftype, code, name, expected_cat in non_assert_cases:
            with self.subTest(failure_type=ftype, expected_cat=expected_cat):
                tap = build_synthetic_tap(
                    _POLL_SLIVER_TITLE,
                    error_inline="poll_sliver_listing_timeout",
                    failure_type=ftype,
                    code=code,
                    name=name,
                    operator="rejects",
                    stack_frames=direct_631,
                )
                expected_aid = "poll_page_final_sliver_timeout_rejects" if expected_cat == "runtime_error" else "unclassified"
                self.assertEqual(
                    classify_profile_tap_failure(tap, 1),
                    (("in_process_poll_page_final_sliver_timeout", expected_cat, expected_aid),),
                )


if __name__ == "__main__":
    unittest.main()
