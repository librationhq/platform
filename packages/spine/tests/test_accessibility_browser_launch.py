"""Chromium launch diagnostics and profile cleanup checks for the accessibility driver."""
import concurrent.futures
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from packages.spine.tests import accessibility_browser_fixtures as fixtures

_ROOT_SUITE = "a11y profile and driver suite"
_IN_PROCESS = (_ROOT_SUITE, "in-process driver checks")
_CLEANUP_SUITE = (*_IN_PROCESS, "profile cleanup with mocked fs.rm")
_BEHAVIOR_SUITE = (*_IN_PROCESS, "in-process driver behavior")
_PROBE_DRAIN = (*_BEHAVIOR_SUITE, "probeVersion drainTimer reaps non-detached helper children on exit 0 and exit 3")
_PROBE_CLOSE = (
    *_BEHAVIOR_SUITE,
    "probeVersion close reaps non-detached stdio:ignore helpers while leaving detached descendants alive",
)
_CLOSE_PGID = (
    *_BEHAVIOR_SUITE,
    "closeChromium reaps non-detached PGID helpers on exitDrainTimer and stdio:ignore close while leaving detached descendants alive",
)
_SUBPROCESS_SUITE = (_ROOT_SUITE, "isolated driver subprocesses")
_MALFORMED_FRAMES = (
    *_SUBPROCESS_SUITE,
    "malformed DevTools frames, missing ids, and truncated pipe close fail fast without 20s hang",
)
_READ_DOC_BYTES = (
    *_SUBPROCESS_SUITE,
    "readDocumentBytes rethrows timeout and terminal CDP errors on attempt 1 while retrying transient missing-resource errors",
)

# Closed allowlist mapping exact Node TAP hierarchical paths in web/src/a11y.profile.test.mjs
# to fixed safe ASCII subtest identifiers. Any unknown, partial, or ambiguous path stays unclassified.
_PROFILE_SUBTEST_IDS = {
    (_ROOT_SUITE,): "suite_root",
    _IN_PROCESS: "suite_in_process",
    _CLEANUP_SUITE: "suite_profile_cleanup",
    (*_CLEANUP_SUITE, "transient ENOTEMPTY permits success only after the profile is gone"): "cleanup_transient_enotempty",
    (*_CLEANUP_SUITE, "a failed audit survives a transient cleanup error"): "cleanup_failed_audit_transient_error",
    (*_CLEANUP_SUITE, "persistent ENOTEMPTY fails a successful audit after bounded cleanup"): "cleanup_persistent_enotempty",
    (*_CLEANUP_SUITE, "a failed audit and permanent cleanup failure are both reported"): "cleanup_failed_audit_and_permanent_error",
    (*_CLEANUP_SUITE, "profile removal waits for an inherited Chromium pipe to drain"): "cleanup_waits_for_inherited_pipe_drain",
    (*_CLEANUP_SUITE, "a browser that ignores graceful close and TERM is reaped before success"): "cleanup_reaps_stubborn_browser",
    _BEHAVIOR_SUITE: "suite_in_process_behavior",
    (*_BEHAVIOR_SUITE, "runChromium rejects unstringifiable DevTools error with BrowserDiagnostic"): "in_process_unstringifiable_devtools_error",
    (*_BEHAVIOR_SUITE, "StringDecoder reassembles multi-byte UTF-8 frames split across pipe chunks"): "in_process_utf8_split_pipe_chunks",
    (*_BEHAVIOR_SUITE, "visibleAtFocus bounds hit-tests on large obscured controls and finds exposed corners"): "in_process_visible_at_focus_bounds",
    (*_BEHAVIOR_SUITE, "auditDocument enforces form-level missing-focus-targets even when an outside link is visible"): "in_process_audit_form_missing_focus_targets",
    (*_BEHAVIOR_SUITE, "Target.getTargets falls back to Target.createTarget when no initial page target exists"): "in_process_get_targets_create_fallback",
    (*_BEHAVIOR_SUITE, "command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded"): "in_process_cdp_command_deadline",
    (*_BEHAVIOR_SUITE, "pollPage fails fast on renderer exceptionDetails and honors commandTimeoutMs when load stalls"): "in_process_poll_page_exception_and_stall",
    (*_BEHAVIOR_SUITE, "pollPage translates a final-sliver Runtime.evaluate timeout into timeoutMessage and preserves pipe-close diagnostics"): "in_process_poll_page_final_sliver_timeout",
    (*_BEHAVIOR_SUITE, "child exit cancels pipeCloseTimer so delayed stderr drain preserves startup classification"): "in_process_child_exit_cancels_pipe_close_timer",
    _PROBE_DRAIN: "in_process_probe_version_drain_timer",
    (*_PROBE_DRAIN, "exit-0"): "in_process_probe_version_drain_exit_0",
    (*_PROBE_DRAIN, "exit-3"): "in_process_probe_version_drain_exit_3",
    _PROBE_CLOSE: "in_process_probe_version_close",
    (*_PROBE_CLOSE, "non-detached stdio:ignore helper is reaped on close"): "in_process_probe_version_close_reaps_helper",
    (*_PROBE_CLOSE, "detached stdio:ignore descendant survives close"): "in_process_probe_version_close_keeps_detached",
    _CLOSE_PGID: "in_process_close_chromium_pgid_helpers",
    (*_CLOSE_PGID, "startup crash helper holding stderr past exitDrainTimer is reaped"): "in_process_close_chromium_reaps_stderr_helper",
    (*_CLOSE_PGID, "normal rc=0 non-detached stdio:ignore helper is reaped on close"): "in_process_close_chromium_reaps_rc0_helper",
    (*_CLOSE_PGID, "crash exit non-detached stdio:ignore helper is reaped on close"): "in_process_close_chromium_reaps_crash_helper",
    (*_CLOSE_PGID, "detached stdio:ignore descendant survives closeChromium"): "in_process_close_chromium_keeps_detached",
    _SUBPROCESS_SUITE: "suite_isolated_subprocesses",
    (*_SUBPROCESS_SUITE, "server output preserves completed WCAG findings alongside a permanent removal failure"): "subproc_preserves_wcag_with_removal_failure",
    (*_SUBPROCESS_SUITE, "unstringifiable DevTools error.message fails with BrowserDiagnostic and cleans up"): "subproc_unstringifiable_devtools_error",
    _MALFORMED_FRAMES: "subproc_malformed_devtools_frames",
    (*_MALFORMED_FRAMES, "empty-object"): "subproc_malformed_empty_object",
    (*_MALFORMED_FRAMES, "non-integer-id"): "subproc_malformed_non_integer_id",
    (*_MALFORMED_FRAMES, "null-result"): "subproc_malformed_null_result",
    (*_MALFORMED_FRAMES, "array-result"): "subproc_malformed_array_result",
    (*_MALFORMED_FRAMES, "missing-result"): "subproc_malformed_missing_result",
    (*_MALFORMED_FRAMES, "non-array-target-infos"): "subproc_malformed_non_array_target_infos",
    (*_MALFORMED_FRAMES, "missing-target-id"): "subproc_malformed_missing_target_id",
    (*_MALFORMED_FRAMES, "non-string-session-id"): "subproc_malformed_non_string_session_id",
    (*_MALFORMED_FRAMES, "truncated-pipe-close"): "subproc_malformed_truncated_pipe_close",
    (*_SUBPROCESS_SUITE, "invalid LIBRATION_BROWSER_COMMAND_DEADLINE_MS is refused before asking or launching any browser"): "subproc_invalid_command_deadline_refused",
    (*_SUBPROCESS_SUITE, "closeChromium reaps a stubborn process-group helper holding stderr after the leader exits"): "subproc_close_reaps_stubborn_pgid_helper",
    (*_SUBPROCESS_SUITE, "CLI main-module guard executes when invoked through a symlinked path"): "subproc_cli_symlink_main_guard",
    (*_SUBPROCESS_SUITE, "pollPage crash on width 320 exits 1 with preserved width-1280 findings and zero leaked profiles"): "subproc_poll_page_width_320_crash",
    (*_SUBPROCESS_SUITE, "readDocumentBytes crash while awaiting Network.loadingFinished exits 1 fast with zero leaked profiles"): "subproc_read_document_bytes_crash",
    (*_SUBPROCESS_SUITE, "SIGTERM during hanging findChromium candidate 1 reaps PGID, skips candidate 2, and exits with SIGTERM"): "subproc_sigterm_find_chromium_candidate_1",
    (*_SUBPROCESS_SUITE, "SIGTERM during pollPage exits with SIGTERM and leaves zero leaked profiles"): "subproc_sigterm_during_poll_page",
    (*_SUBPROCESS_SUITE, "CLI --server preserves multi-byte UTF-8 codepoints straddling 64 KiB stdin boundaries"): "subproc_cli_utf8_64kib_stdin_boundary",
    (*_SUBPROCESS_SUITE, "CLI --server refuses non-plain-object JSON inputs cleanly without probing any browser"): "subproc_cli_refuses_non_plain_object_json",
    _READ_DOC_BYTES: "subproc_read_document_bytes_retries",
    (*_READ_DOC_BYTES, "timeout on Network.getResponseBody rethrows on attempt 1 without 5x amplification"): "subproc_response_body_timeout_no_retry",
    (*_READ_DOC_BYTES, "terminal non-missing-resource CDP error on Network.getResponseBody rethrows on attempt 1"): "subproc_response_body_terminal_error",
    (*_READ_DOC_BYTES, "transient missing-resource error retries and succeeds on later attempt"): "subproc_response_body_transient_retry",
}

_PROFILE_FAILURE_CATEGORIES = frozenset({
    "assertion_failure",
    "test_timeout",
    "hook_failure",
    "cancelled",
    "runtime_error",
    "runner_timeout",
    "runner_signal",
    "unclassified",
})
# Closed allowlist mapping (case_id, line_no) in web/src/a11y.profile.test.mjs to fixed safe
# ASCII assertion identifiers for all 4 #3675 failing cases (including shared profileCase helper
# assertions reachable from cleanup_waits_for_inherited_pipe_drain). Pinned by unit test directly
# against web/src/a11y.profile.test.mjs so any line drift or added assertion fails immediately.
_PROFILE_ASSERTION_SPECS = {
    ("cleanup_waits_for_inherited_pipe_drain", 113): (
        "cleanup_drain_trace_drained",
        "assert.match(await fs.readFile(command + '.trace', 'utf8'), /drained/)",
    ),
    ("cleanup_waits_for_inherited_pipe_drain", 135): (
        "cleanup_drain_trace_get_targets_count",
        "assert.equal(trace.filter(method => method === 'Target.getTargets').length, 1)",
    ),
    ("cleanup_waits_for_inherited_pipe_drain", 136): (
        "cleanup_drain_trace_create_target_count",
        "assert.equal(trace.filter(method => method === 'Target.createTarget').length, 0)",
    ),
    ("cleanup_waits_for_inherited_pipe_drain", 137): (
        "cleanup_drain_trace_page_navigate_count",
        "assert.equal(trace.filter(method => method === 'Page.navigate').length, 1)",
    ),
    ("cleanup_waits_for_inherited_pipe_drain", 138): (
        "cleanup_drain_trace_runtime_evaluate_count",
        "assert.equal(trace.filter(method => method === 'Runtime.evaluate').length, 2)",
    ),
    ("cleanup_waits_for_inherited_pipe_drain", 139): (
        "cleanup_drain_rm_error_codes_enotempty",
        "assert.deepEqual(codes, Array(codes.length).fill('ENOTEMPTY'))",
    ),
    ("cleanup_waits_for_inherited_pipe_drain", 279): (
        "cleanup_drain_no_error",
        "assert.ifError(error)",
    ),
    ("cleanup_waits_for_inherited_pipe_drain", 280): (
        "cleanup_drain_rm_call_count",
        "assert.equal(calls, 1)",
    ),
    ("cleanup_waits_for_inherited_pipe_drain", 281): (
        "cleanup_drain_profile_removed",
        "await assert.rejects(fs.stat(profile), { code: 'ENOENT' })",
    ),
    ("in_process_cdp_command_deadline", 503): (
        "cdp_deadline_exceeded_rejects",
        "assert.rejects(",
    ),
    ("in_process_cdp_command_deadline", 509): (
        "cdp_deadline_slow_ok_result",
        "assert.deepEqual(ok, { slowOk: true })",
    ),
    ("in_process_cdp_command_deadline", 510): (
        "cdp_deadline_fast_fail_elapsed",
        "assert.ok(performance.now() - started < 5000, 'expected fast fail under 600 ms command deadline')",
    ),
    ("in_process_poll_page_exception_and_stall", 550): (
        "poll_page_renderer_exception_rejects",
        "assert.rejects(",
    ),
    ("in_process_poll_page_exception_and_stall", 555): (
        "poll_page_renderer_exception_fast_fail",
        "assert.ok(performance.now() - startedThrow < 2000, 'renderer exception during poll must fail immediately')",
    ),
    ("in_process_poll_page_exception_and_stall", 557): (
        "poll_page_stall_timeout_rejects",
        "assert.rejects(",
    ),
    ("in_process_poll_page_exception_and_stall", 562): (
        "poll_page_stall_timeout_elapsed",
        "assert.ok(performance.now() - startedStall < 5000, 'stalled load must respect commandTimeoutMs')",
    ),
    ("in_process_poll_page_final_sliver_timeout", 631): (
        "poll_page_final_sliver_timeout_rejects",
        "assert.rejects(",
    ),
    ("in_process_poll_page_final_sliver_timeout", 636): (
        "poll_page_pipe_close_diagnostic_rejects",
        "assert.rejects(",
    ),
}
_PROFILE_ASSERTION_IDS = {key: spec[0] for key, spec in _PROFILE_ASSERTION_SPECS.items()}
# Node's V8 async stack trace reports `async Promise.all (index N)` followed by the `await Promise.all([`
# line when a branch inside Promise.all rejects (including assert.rejects and runChromium).
_PROFILE_PROMISE_ALL_ASSERTION_IDS = {
    ("in_process_cdp_command_deadline", 501, 0): "cdp_deadline_budgeted_run",
    ("in_process_cdp_command_deadline", 501, 1): "cdp_deadline_exceeded_rejects",
    ("in_process_poll_page_exception_and_stall", 549, 0): "poll_page_renderer_exception_rejects",
    ("in_process_poll_page_exception_and_stall", 549, 1): "poll_page_stall_timeout_rejects",
    ("in_process_poll_page_final_sliver_timeout", 630, 0): "poll_page_final_sliver_timeout_rejects",
    ("in_process_poll_page_final_sliver_timeout", 630, 1): "poll_page_pipe_close_diagnostic_rejects",
}
_PROFILE_TARGET_ASSERTION_CASES = frozenset(case_id for case_id, _line in _PROFILE_ASSERTION_IDS)
_UNCLASSIFIED_DIAGNOSTIC = (("unclassified", "unclassified", "unclassified"),)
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
_CHROMIUM_PATH_PATTERN = (
    r"(?:file:///(?:[^\s()]*?/)?|/(?:[^\s()]*?/)?|\./)?"
    r"web/src/a11y\.chromium\.mjs:([1-9][0-9]*)(?::[1-9][0-9]*)?"
)
_CHROMIUM_FRAME_PARENS = re.compile(rf"(?:^|\s)\({_CHROMIUM_PATH_PATTERN}\)\s*$")
_CHROMIUM_FRAME_BARE = re.compile(rf"(?:^|\s){_CHROMIUM_PATH_PATTERN}\s*$")
_CHROMIUM_REMOVE_PROFILE_LINE = 561
_CHROMIUM_REMOVE_PROFILE_FRAME = re.compile(
    rf"(?:^|\s)removeProfile\s+\({_CHROMIUM_PATH_PATTERN}\)\s*$"
)
_UNKNOWN_REMOVAL_ERROR_NEEDLE = "Chromium profile removal failed (unknown error)."
_SHORT_CDP_OUTCOMES = {
    "cdp_deadline_listing_timeout": "cdp_deadline_listing_timeout",
    "cdp_deadline_attach_pipe_closed": "cdp_deadline_attach_pipe_closed",
    "cdp_deadline_before_attach": "cdp_deadline_before_attach",
    "cdp_deadline_wrong_diagnostic": "cdp_deadline_wrong_diagnostic",
    "cdp_deadline_other_rejection": "cdp_deadline_other_rejection",
    "Missing expected rejection (expectAttachTimeout).": "cdp_deadline_unexpected_fulfillment",
}
_PROMISE_ALL_INDEX = re.compile(r"^\s*(?:at\s+)?async Promise\.all \(index ([0-9]+)\)\s*$")
_MAX_REPORTED_PROFILE_FAILURES = 16


def _unquote_tap_scalar(raw):
    match = _TAP_SCALAR_VALUE.match(raw.strip())
    if not match:
        return None
    return match.group(1) if match.group(1) is not None else match.group(2)


def _unquote_tap_text(raw):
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


def _extract_profile_frame_line(frame):
    if not isinstance(frame, str):
        return None
    match = _PROFILE_FRAME_PARENS.search(frame) or _PROFILE_FRAME_BARE.search(frame)
    if not match:
        return None
    return int(match.group(1))


def _extract_chromium_frame_line(frame):
    if not isinstance(frame, str):
        return None
    match = _CHROMIUM_FRAME_PARENS.search(frame) or _CHROMIUM_FRAME_BARE.search(frame)
    if not match:
        return None
    return int(match.group(1))


def _classify_profile_assertion(
    case_id,
    category,
    stack_lines,
    location=None,
    outer_error_is_unknown_removal=False,
):
    """Map a known profile failure's stack/location frame to a closed safe ASCII assertion ID."""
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
                mapped = _PROFILE_ASSERTION_IDS.get((case_id, line_no), "unclassified")
                if (
                    case_id == "cleanup_waits_for_inherited_pipe_drain"
                    and category == "assertion_failure"
                    and mapped == "cleanup_drain_no_error"
                    and outer_error_is_unknown_removal
                    and any(
                        isinstance(f, str)
                        and (m := _CHROMIUM_REMOVE_PROFILE_FRAME.search(f)) is not None
                        and int(m.group(1)) == _CHROMIUM_REMOVE_PROFILE_LINE
                        for f in stack_lines
                    )
                ):
                    return "cleanup_drain_trace_drained"
                return mapped
            promise_match = _PROMISE_ALL_INDEX.match(frame) if isinstance(frame, str) else None
            prev_promise_all = int(promise_match.group(1)) if promise_match else None
        if (
            case_id == "in_process_cdp_command_deadline"
            and category == "runtime_error"
            and any(_extract_chromium_frame_line(f) is not None for f in stack_lines)
        ):
            return "cdp_deadline_budgeted_run"
        return "unclassified"
    if location:
        line_no = _extract_profile_frame_line(location)
        if line_no is not None:
            return _PROFILE_ASSERTION_IDS.get((case_id, line_no), "unclassified")
    return "unclassified"


def _split_lines_strict(text):
    """Split strictly on LF (stripping a single trailing CR on CRLF); never split on bare CR or U+2028/U+2029."""
    if not text:
        return []
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [line[:-1] if line.endswith("\r") else line for line in lines]


def _classify_tap_category(failure_type, code, name):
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


def _parse_profile_tap(stdout):
    """Parse complete Node TAP v13 stdout strictly; return None on partial or malformed streams."""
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
            if indent % 4 != 0:
                return None
            depth = indent // 4
            if depth != len(stack):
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
            title = match.group(4)
            if is_ok:
                title = _TAP_OK_DIRECTIVE.sub("", title)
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
            short_outcome = None
            stack_lines = ()
            current_stack = None
            stop_metadata = False
            in_operand_fields = False
            outer_error_is_unknown_removal = False
            in_outer_error_block = False
            in_block_scalar = False
            closed = False
            while j < total:
                yline = lines[j]
                if in_block_scalar:
                    if yline.strip() == "" or yline.startswith(block_indent):
                        if current_stack is not None and yline.startswith(block_indent):
                            current_stack.append(yline[len(block_indent):])
                        if (
                            in_outer_error_block
                            and yline.startswith(block_indent)
                            and _UNKNOWN_REMOVAL_ERROR_NEEDLE in yline[len(block_indent):]
                        ):
                            outer_error_is_unknown_removal = True
                        j += 1
                        continue
                    if current_stack is not None:
                        stack_lines = tuple(current_stack)
                        current_stack = None
                    in_outer_error_block = False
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
                            if not stop_metadata and key == "error":
                                in_outer_error_block = True
                        elif not stop_metadata and key == "error":
                            err_text = _unquote_tap_text(val)
                            short_outcome = _SHORT_CDP_OUTCOMES.get(err_text)
                            if err_text and _UNKNOWN_REMOVAL_ERROR_NEEDLE in err_text:
                                outer_error_is_unknown_removal = True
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
            # Node's subprocess reporter omits the operator for a missing rejection
            # with a function validator. Only its exact, named message qualifies.
            if ambiguous or not (
                fields.get("operator") == "rejects"
                or (short_outcome == "cdp_deadline_unexpected_fulfillment" and "operator" not in fields)
            ):
                short_outcome = None
            records.append((
                path,
                node_type,
                is_ok,
                fields.get("failureType"),
                fields.get("code"),
                fields.get("name"),
                stack_lines,
                fields.get("location"),
                outer_error_is_unknown_removal,
                short_outcome,
            ))
            i = j + 1
            continue

        if match := _TAP_PLAN.match(line):
            indent = len(match.group(1))
            if indent % 4 != 0:
                return None
            depth = indent // 4
            if depth != len(stack):
                return None
            planned = int(match.group(2))
            if planned != siblings.get(depth, 0):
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


def _classify_profile_tap_failure(stdout, returncode):
    """Map a failed a11y.profile.test.mjs run to closed (case_id, category, assertion_id) triples."""
    if returncode == 0:
        return ()
    if returncode < 0:
        return (("unclassified", "runner_signal", "unclassified"),)
    records = _parse_profile_tap(stdout)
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
    for record in primaries:
        (path, node_type, _is_ok, failure_type, code, name, stack_lines, location,
         outer_error_is_unknown_removal, short_outcome) = record
        case_id = _PROFILE_SUBTEST_IDS.get(path)
        if case_id is None:
            triple = ("unclassified", "unclassified", "unclassified")
        else:
            category = _classify_tap_category(failure_type, code, name)
            assertion_id = _classify_profile_assertion(
                case_id,
                category,
                stack_lines,
                location,
                outer_error_is_unknown_removal=outer_error_is_unknown_removal,
            )
            if (
                node_type == "test" and case_id == "in_process_cdp_command_deadline"
                and category == "assertion_failure" and name == "AssertionError"
                and assertion_id == "cdp_deadline_exceeded_rejects" and short_outcome
            ):
                assertion_id = short_outcome
            triple = (case_id, category, assertion_id)
        if triple not in seen:
            seen.add(triple)
            diagnostics.append(triple)
            if len(diagnostics) >= _MAX_REPORTED_PROFILE_FAILURES:
                break
    return tuple(diagnostics) or _UNCLASSIFIED_DIAGNOSTIC

_STARTUP_CASES = (
    ("No usable sandbox!", "sandbox unavailable"),
    ("Remote debugging pipe file descriptors are not open.", "DevTools pipe unavailable"),
    ("error while loading shared libraries: fictional.so", "browser library unavailable"),
    ("unexpected startup detail", "unclassified startup failure"),
)

_DISCONNECT_BODY = r'''
const { createReadStream, writeSync } = require("node:fs");
const commands = createReadStream(null, { fd: 3, encoding: "utf8" });
let input = "";
commands.on("data", chunk => {
  input += chunk;
  const end = input.indexOf("\0");
  if (end === -1) return;
  const command = JSON.parse(input.slice(0, end));
  input = input.slice(end + 1);
  if (command.method === "Target.getTargets") {
    writeSync(4, JSON.stringify({
      id: command.id,
      result: { targetInfos: [{ targetId: "fictional-target", type: "page", url: "about:blank" }] },
    }) + "\0");
  } else {
    process.exit(24);
  }
});
'''

_RENDERER_EXCEPTION_BODY = r'''
const { createReadStream, writeSync } = require("node:fs");
let input = "";
createReadStream(null, { fd: 3, encoding: "utf8" }).on("data", chunk => {
  input += chunk;
  let end;
  while ((end = input.indexOf("\0")) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end));
    input = input.slice(end + 1);
    let result = {};
    if (method === "Target.getTargets") {
      result = { targetInfos: [{ targetId: "fictional-target", type: "page", url: "about:blank" }] };
    }
    if (method === "Target.attachToTarget") result = { sessionId: "fictional-session" };
    if (method === "Page.getResourceContent") result = { content: "<title>Fictional page</title>" };
    if (method === "Runtime.evaluate") {
      result = params.expression.startsWith("window.auditServerPage")
        ? { result: {}, exceptionDetails: { exception: { description: "Error: Fictional rendering note." } } }
        : { result: { value: true } };
    }
    writeSync(4, JSON.stringify({ id, result }) + "\0");
    if (method === "Browser.close") process.exit(0);
  }
});
'''


class BrowserLaunchDiagnostics(unittest.TestCase):
    @staticmethod
    def _run_required_browser(node, body, *, member_report=False):
        with tempfile.TemporaryDirectory(prefix="libration-browser-fixture-") as directory:
            executable = pathlib.Path(directory) / "fictional-chromium"
            executable.write_text(
                "#!/usr/bin/env node\n"
                'if (process.argv.includes("--version")) {\n'
                '  console.log("Google Chrome for Testing 159.0.0.0");\n'
                '  process.exit(0);\n'
                '}\n' + body,
                encoding="utf-8",
            )
            executable.chmod(0o700)
            return subprocess.run(
                [node, "src/a11y.chromium.mjs", "--server", *(["--member-report"] if member_report else [])],
                cwd=fixtures.WEB, input=json.dumps({"fixture": "<!doctype html><title>Fictional page</title>"}),
                env={
                    "PATH": os.environ.get("PATH", ""),
                    "TMPDIR": directory,
                    "LIBRATION_BROWSER_SHELL": str(executable),
                    "LIBRATION_REQUIRE_BROWSER": "1",
                    **fixtures.COLD_RUNNER_BROWSER_DEADLINES,
                },
                encoding="utf-8", capture_output=True, timeout=60,
            )

    @classmethod
    def setUpClass(cls):
        node = shutil.which("node")
        cls._node = node
        if node is None:
            cls._results = {}
            return
        jobs = [
            *(
                (
                    f"startup:{category}",
                    lambda d=diagnostic: cls._run_required_browser(
                        node,
                        f"process.stderr.write({json.dumps(d + chr(10) + 'Fictional fixture path /not-for-output' + chr(10))}, "
                        "() => process.exit(23));",
                    ),
                )
                for diagnostic, category in _STARTUP_CASES
            ),
            ("disconnect", lambda: cls._run_required_browser(node, _DISCONNECT_BODY)),
            ("renderer", lambda: cls._run_required_browser(node, _RENDERER_EXCEPTION_BODY, member_report=True)),
            (
                "platform",
                lambda: subprocess.run(
                    [node, "--input-type=module", "-e",
                     "import {chromiumPlatformArguments} from './src/a11y.chromium.mjs';"
                     "console.log(JSON.stringify(['linux','darwin'].map(chromiumPlatformArguments)));"],
                    cwd=fixtures.WEB, text=True, capture_output=True, timeout=10,
                ),
            ),
        ]
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(jobs)) as pool:
            futures = {name: pool.submit(fn) for name, fn in jobs}
            cls._results = {name: fut.result() for name, fut in futures.items()}

    def _check_required_browser(self, key, *, member_report=False):
        self.assertIsNotNone(self._node, "Node is required to run the accessibility audit")
        result = self._results[key]
        self.assertEqual(result.returncode, 1, result.stderr)
        if member_report:
            self.assertEqual(result.stderr, "")
            return json.loads(result.stdout)
        self.assertEqual(result.stdout, "")
        return result.stderr

    def test_chromium_profile_cleanup(self):
        self.assertIsNotNone(self._node, "Node is required to check Chromium profile cleanup")
        timed_out = False
        result = None
        try:
            # Capture raw bytes (no universal newlines) so bare CR inside Node TAP
            # block scalars cannot split lines before strict LF parsing.
            result = subprocess.run(
                [self._node, "--test", "--test-reporter=tap", "src/a11y.profile.test.mjs"],
                cwd=fixtures.WEB,
                capture_output=True, timeout=120,
            )
        except subprocess.TimeoutExpired:
            timed_out = True
        if timed_out:
            with self.subTest(case="unclassified", category="runner_timeout"):
                self.fail("a11y.profile.test.mjs failed: unclassified (runner_timeout, assertion=unclassified)")
            return
        if result.returncode == 0:
            return
        raw_stdout = result.stdout
        stdout = raw_stdout.decode("utf-8", errors="replace") if isinstance(raw_stdout, (bytes, bytearray)) else raw_stdout
        for case_id, category, assertion_id in _classify_profile_tap_failure(stdout, result.returncode):
            subtest_kwargs = {"case": case_id, "category": category}
            if assertion_id != "unclassified":
                subtest_kwargs["assertion"] = assertion_id
            with self.subTest(**subtest_kwargs):
                self.fail(f"a11y.profile.test.mjs failed: {case_id} ({category}, assertion={assertion_id})")

    def test_required_chromium_classifies_startup_failure_without_raw_stderr(self):
        for _diagnostic, category in _STARTUP_CASES:
            with self.subTest(category=category):
                observed = self._check_required_browser(f"startup:{category}")
                self.assertIn(
                    f"Chromium startup failed at Target.getTargets (exit 23): {category}.", observed
                )
                self.assertNotIn("/not-for-output", observed)

    def test_required_chromium_distinguishes_a_disconnect_after_its_first_reply(self):
        observed = self._check_required_browser("disconnect")
        self.assertIn(
            "Chromium audit failed at Target.attachToTarget (exit 24): DevTools connection closed.",
            observed,
        )

    def test_unclassified_renderer_exception_preserves_only_requested_location(self):
        report = self._check_required_browser("renderer", member_report=True)
        self.assertEqual(report, {
            "browserErrors": [{"pageIndex": 0, "width": 1280, "message": "Native Chromium audit failed."}],
            "failures": [],
        })

    def test_linux_uses_the_normal_process_model_and_browser_sandbox(self):
        self.assertIsNotNone(self._node, "Node is required to check the Chromium arguments")
        result = self._results["platform"]
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout), [[], ["--single-process", "--no-zygote", "--no-sandbox"]]
        )


def _synthetic_profile_tap(leaf_title, *, failure_type="testCodeFailure", code="ERR_ASSERTION",
                           name="AssertionError", error_block="fictional failure", extra_yaml="",
                           parent_suite=_BEHAVIOR_SUITE, summary_fail=1, summary_cancelled=0,
                           location="/fictional-not-for-output/a11y.profile.test.mjs:1:1",
                           stack_frames=None):
    indent_step = "    "
    lines = ["TAP version 13"]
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
        f"{ypad}error: |-",
        *[f"{bpad}{entry}" if entry else "" for entry in error_block.splitlines()],
    ])
    if code is not None:
        lines.append(f"{ypad}code: '{code}'")
    if name is not None:
        lines.append(f"{ypad}name: '{name}'")
    if extra_yaml:
        lines.extend(f"{ypad}{entry}" for entry in extra_yaml.splitlines())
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
        f"# fail {summary_fail}",
        f"# cancelled {summary_cancelled}",
        "# skipped 0",
        "# todo 0",
        "# duration_ms 10.0",
    ])
    return "\n".join(lines) + "\n"


class ProfileFailureDiagnosticClassification(unittest.TestCase):
    def test_short_cdp_deadline_distinguishes_observed_outcomes_in_real_node_tap(self):
        # Inject settled promises in a temporary copy, preserving source positions, the real
        # validator and Promise.all. No browser, clock race or external packages are needed.
        title = "command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded"
        source = (fixtures.WEB / "src/a11y.profile.test.mjs").read_text(encoding="utf-8")
        for unused in ("import axe from 'axe-core'", "import { JSDOM } from 'jsdom'", "import ts from 'typescript'"):
            source = source.replace(unused, "")
        call = "runChromium(command, '<title>Fictional slow</title>', 320, false, { commandTimeoutMs: %d })"
        self.assertEqual(source.count(call % 2500), 1)
        self.assertEqual(source.count(call % 600), 1)
        source = source.replace(call % 2500, "Promise.resolve({ slowOk: true })")
        attach = "Chromium did not answer Target.attachToTarget within 600 ms"
        listing = "Chromium did not answer Target.getTargets within 600 ms"
        closed = " (DevTools pipe closed before the process exited)."
        cases = (
            (f"Promise.reject(new BrowserDiagnostic('{attach}.'))", None),
            (f"Promise.reject(new BrowserDiagnostic('{listing} (unclassified startup failure).'))",
             "cdp_deadline_listing_timeout"),
            (f"Promise.reject(new BrowserDiagnostic('{listing}{closed}'))", "cdp_deadline_listing_timeout"),
            ("Promise.reject(new BrowserDiagnostic('Chromium first reply did not identify a target.'))",
             "cdp_deadline_before_attach"),
            ("Promise.reject(new BrowserDiagnostic('Chromium startup failed at Target.getTargets (exit 23): "
             "unclassified startup failure.'))", "cdp_deadline_before_attach"),
            ("Promise.reject(new BrowserDiagnostic('Chromium startup failed at Target.attachToTarget (exit 23): "
             "unclassified startup failure.'))", "cdp_deadline_wrong_diagnostic"),
            (f"Promise.reject(new BrowserDiagnostic('{attach}{closed}'))", "cdp_deadline_attach_pipe_closed"),
            (f"Promise.reject(new BrowserDiagnostic('{listing}. FICTIONAL_RAW'))", "cdp_deadline_wrong_diagnostic"),
            (f"Promise.reject(new Error('{attach}.'))", "cdp_deadline_other_rejection"),
            ("Promise.reject(undefined)", "cdp_deadline_other_rejection"),
            ("Promise.reject(Object.defineProperty(new BrowserDiagnostic(), 'message', "
             "{ get() { throw new Error('FICTIONAL_RAW') } }))", "cdp_deadline_other_rejection"),
            ("Promise.resolve('FICTIONAL_RAW')", "cdp_deadline_unexpected_fulfillment"),
        )
        with tempfile.TemporaryDirectory(prefix="libration-short-cdp-") as directory:
            web = pathlib.Path(directory) / "web"
            (web / "src").mkdir(parents=True)
            shutil.copy2(fixtures.WEB / "src/a11y.chromium.mjs", web / "src")
            for outcome, expected in cases:
                with self.subTest(expected=expected):
                    (web / "src/a11y.profile.test.mjs").write_text(
                        source.replace(call % 600, outcome), encoding="utf-8",
                    )
                    result = subprocess.run(
                        ["node", "--test", "--test-reporter=tap", "--test-name-pattern", title,
                         "src/a11y.profile.test.mjs"],
                        cwd=web, capture_output=True, timeout=15,
                    )
                    self.assertEqual(result.returncode, int(expected is not None))
                    tap = result.stdout.decode("utf-8", errors="replace")
                    wanted = (("in_process_cdp_command_deadline", "assertion_failure", expected),) if expected else ()
                    self.assertEqual(_classify_profile_tap_failure(tap, result.returncode), wanted)
                    self.assertFalse(b"FICTIONAL_RAW" in result.stdout + result.stderr)
                    if expected:
                        case = BrowserLaunchDiagnostics("test_chromium_profile_cleanup")
                        case._node = "node"
                        stream = io.StringIO()
                        with mock.patch.object(subprocess, "run", return_value=result):
                            run = unittest.TextTestRunner(stream=stream).run(case)
                        self.assertFalse(run.wasSuccessful())
                        self.assertTrue(f"assertion='{expected}'" in stream.getvalue())
                        self.assertFalse("FICTIONAL_RAW" in stream.getvalue())

    def test_short_cdp_outcome_requires_the_outer_rejects_assertion_on_the_short_leg(self):
        title = "command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded"
        marker = "cdp_deadline_listing_timeout"
        short = "cdp_deadline_exceeded_rejects"
        frames = ("async Promise.all (index 1)", "web/src/a11y.profile.test.mjs:501:9")
        for stack, outer, extra, expected in (
            (frames, True, "operator: 'rejects'", marker),
            (frames, True, "", short),
            (frames, False, "operator: 'rejects'", short),
            (frames, True, "operator: 'ifError'", short),
            (frames, True, "actual: 'fictional'\noperator: 'rejects'", short),
            (frames, True, "error: 'duplicate'\noperator: 'rejects'", short),
            (frames, True, "operator: 'rejects'\noperator: 'rejects'", short),
            (("async Promise.all (index 0)", frames[1]), True, "operator: 'rejects'", "cdp_deadline_budgeted_run"),
            ((frames[1],), True, "operator: 'rejects'", "unclassified"),
            (("web/src/a11y.profile.test.mjs:509:12",), True, "operator: 'rejects'", "cdp_deadline_slow_ok_result"),
        ):
            with self.subTest(expected=expected, extra=extra):
                tap = _synthetic_profile_tap(title, stack_frames=stack, extra_yaml=extra, error_block=marker)
                if outer:
                    tap = tap.replace(f"error: |-\n{' ' * 16}{marker}", f"error: '{marker}'")
                self.assertEqual(
                    _classify_profile_tap_failure(tap, 1),
                    (("in_process_cdp_command_deadline", "assertion_failure", expected),),
                )

    def test_allowlist_uses_unique_safe_ascii_identifiers(self):
        self.assertEqual(len(_PROFILE_SUBTEST_IDS), 56)
        self.assertEqual(len(set(_PROFILE_SUBTEST_IDS.values())), len(_PROFILE_SUBTEST_IDS))
        known_case_ids = set(_PROFILE_SUBTEST_IDS.values())
        for case_id in known_case_ids:
            self.assertRegex(case_id, r"^[a-z0-9_]+$")
            self.assertNotEqual(case_id, "unclassified")
        for category in _PROFILE_FAILURE_CATEGORIES:
            self.assertRegex(category, r"^[a-z0-9_]+$")
        self.assertEqual(len(set(_PROFILE_ASSERTION_IDS.values())), len(_PROFILE_ASSERTION_IDS))
        for (case_id, line_no), assertion_id in _PROFILE_ASSERTION_IDS.items():
            self.assertIn(case_id, known_case_ids)
            self.assertGreater(line_no, 0)
            self.assertRegex(assertion_id, r"^[a-z0-9_]+$")
            self.assertNotEqual(assertion_id, "unclassified")
        for (case_id, line_no, branch_index), assertion_id in _PROFILE_PROMISE_ALL_ASSERTION_IDS.items():
            self.assertIn(case_id, known_case_ids)
            self.assertGreater(line_no, 0)
            self.assertGreaterEqual(branch_index, 0)
            self.assertRegex(assertion_id, r"^[a-z0-9_]+$")
            self.assertNotEqual(assertion_id, "unclassified")

    def test_profile_assertion_line_map_matches_source_file(self):
        source_path = fixtures.WEB / "src" / "a11y.profile.test.mjs"
        lines = source_path.read_text(encoding="utf-8").splitlines()
        assert_call = re.compile(r"\bassert\.[A-Za-z_]+\(")

        def block_lines(start_marker, end_line_text):
            starts = [idx for idx, text in enumerate(lines, 1) if start_marker in text]
            self.assertEqual(len(starts), 1, f"expected single match for {start_marker!r}")
            start = starts[0]
            for end in range(start + 1, len(lines) + 1):
                if lines[end - 1] == end_line_text:
                    return range(start, end + 1)
            self.fail(f"missing closing delimiter {end_line_text!r} for {start_marker!r}")

        profile_case_range = block_lines("async function profileCase(", "}")
        profile_case_asserts = {
            ln for ln in profile_case_range if assert_call.search(lines[ln - 1])
        }
        self.assertTrue(profile_case_asserts)

        case_to_path = {case_id: path for path, case_id in _PROFILE_SUBTEST_IDS.items()}
        expected_targets = {
            "cleanup_waits_for_inherited_pipe_drain",
            "in_process_cdp_command_deadline",
            "in_process_poll_page_exception_and_stall",
            "in_process_poll_page_final_sliver_timeout",
        }
        self.assertEqual(_PROFILE_TARGET_ASSERTION_CASES, expected_targets)

        for case_id in sorted(expected_targets):
            title = case_to_path[case_id][-1]
            marker = f"test('{title}',"
            starts = [idx for idx, text in enumerate(lines, 1) if marker in text]
            self.assertEqual(len(starts), 1, f"expected single test block for {case_id}")
            start = starts[0]
            indent = lines[start - 1][:len(lines[start - 1]) - len(lines[start - 1].lstrip(" "))]
            test_range = block_lines(marker, f"{indent}}})")
            observed_asserts = {
                ln for ln in test_range if assert_call.search(lines[ln - 1])
            }
            if case_id == "cleanup_waits_for_inherited_pipe_drain":
                self.assertTrue(any("profileCase(" in lines[ln - 1] for ln in test_range))
                observed_asserts |= profile_case_asserts
            mapped_lines = {
                ln for (mapped_case, ln) in _PROFILE_ASSERTION_IDS if mapped_case == case_id
            }
            self.assertEqual(
                mapped_lines,
                observed_asserts,
                f"assertion line drift detected in {case_id}: mapped={sorted(mapped_lines)} actual={sorted(observed_asserts)}",
            )
            for ln in mapped_lines:
                _assertion_id, expected_snippet = _PROFILE_ASSERTION_SPECS[(case_id, ln)]
                self.assertIn(
                    expected_snippet,
                    lines[ln - 1],
                    f"source text drift at a11y.profile.test.mjs:{ln} for {case_id}",
                )
            for (mapped_case, promise_line, _idx), _aid in _PROFILE_PROMISE_ALL_ASSERTION_IDS.items():
                if mapped_case == case_id:
                    self.assertIn(promise_line, test_range)
                    self.assertIn("await Promise.all([", lines[promise_line - 1])

        chromium_lines = (fixtures.WEB / "src" / "a11y.chromium.mjs").read_text(encoding="utf-8").splitlines()
        rp_starts = [idx for idx, text in enumerate(chromium_lines, 1) if "async function removeProfile(" in text]
        self.assertEqual(len(rp_starts), 1)
        rp_start = rp_starts[0]
        rp_end = next(
            end for end in range(rp_start + 1, len(chromium_lines) + 1) if chromium_lines[end - 1] == "}"
        )
        self.assertIn(_CHROMIUM_REMOVE_PROFILE_LINE, range(rp_start, rp_end + 1))
        self.assertIn(
            "Chromium profile removal failed (${code}).",
            chromium_lines[_CHROMIUM_REMOVE_PROFILE_LINE - 1],
        )

    def test_maps_every_target_case_assertion_from_file_url_relative_and_multiframe_stacks(self):
        case_to_path = {case_id: path for path, case_id in _PROFILE_SUBTEST_IDS.items()}
        for (case_id, line_no), expected_assertion in _PROFILE_ASSERTION_SPECS.items():
            assertion_id = expected_assertion[0]
            path = case_to_path[case_id]
            parent_suite, leaf_title = path[:-1], path[-1]
            other_line = next(
                ln for (cid, ln) in _PROFILE_ASSERTION_IDS if cid == case_id and ln != line_no
            )
            stack_variants = (
                (
                    f"TestContext.<anonymous> (file:///fictional-workspace/repo/web/src/a11y.profile.test.mjs:{line_no}:12)",
                    "Test.run (node:internal/test_runner/test:1402:25)",
                ),
                (
                    f"file:///fictional-workspace/repo/web/src/a11y.profile.test.mjs:{line_no}:12",
                    "async Promise.all (index 0)",
                ),
                (
                    f"TestContext.<anonymous> (web/src/a11y.profile.test.mjs:{line_no}:12)",
                ),
                (
                    f"web/src/a11y.profile.test.mjs:{line_no}:12",
                ),
                (
                    "waitFor (file:///fictional-workspace/repo/web/src/a11y.chromium.mjs:400:10)",
                    "node:internal/assert/utils:100:5",
                    f"helperFrame (file:///fictional-workspace/repo/web/src/a11y.profile.test.mjs:{line_no}:9)",
                    f"TestContext.<anonymous> (file:///fictional-workspace/repo/web/src/a11y.profile.test.mjs:{other_line}:9)",
                ),
            )
            for frames in stack_variants:
                with self.subTest(case=case_id, line=line_no, first_frame=frames[0]):
                    tap = _synthetic_profile_tap(
                        leaf_title,
                        parent_suite=parent_suite,
                        stack_frames=frames,
                    )
                    self.assertEqual(
                        _classify_profile_tap_failure(tap, 1),
                        ((case_id, "assertion_failure", assertion_id),),
                    )
            for loc in (
                f"/fictional-workspace/repo/web/src/a11y.profile.test.mjs:{line_no}:9",
                f"web/src/a11y.profile.test.mjs:{line_no}:9",
            ):
                with self.subTest(case=case_id, line=line_no, location=loc):
                    tap = _synthetic_profile_tap(
                        leaf_title,
                        parent_suite=parent_suite,
                        location=loc,
                    )
                    self.assertEqual(
                        _classify_profile_tap_failure(tap, 1),
                        ((case_id, "assertion_failure", assertion_id),),
                    )

        for (case_id, promise_line, branch_index), assertion_id in _PROFILE_PROMISE_ALL_ASSERTION_IDS.items():
            path = case_to_path[case_id]
            parent_suite, leaf_title = path[:-1], path[-1]
            is_budgeted_run = assertion_id == "cdp_deadline_budgeted_run"
            frames = (
                "runChromium (file:///fictional-workspace/repo/web/src/a11y.chromium.mjs:792:10)",
                f"async Promise.all (index {branch_index})",
                f"async TestContext.<anonymous> (file:///fictional-workspace/repo/web/src/a11y.profile.test.mjs:{promise_line}:9)",
            )
            tap = _synthetic_profile_tap(
                leaf_title,
                parent_suite=parent_suite,
                code="ERR_TEST_FAILURE" if is_budgeted_run else "ERR_ASSERTION",
                name=None if is_budgeted_run else "AssertionError",
                stack_frames=frames,
            )
            expected_category = "runtime_error" if is_budgeted_run else "assertion_failure"
            with self.subTest(case=case_id, promise_line=promise_line, branch_index=branch_index):
                self.assertEqual(
                    _classify_profile_tap_failure(tap, 1),
                    ((case_id, expected_category, assertion_id),),
                )

        # Node serializes assert.ifError with an inner actual-error stack before operator:'ifError'
        # and the outer AssertionError stack last; verify the outer AssertionError stack wins.
        drain_path = case_to_path["cleanup_waits_for_inherited_pipe_drain"]
        if_error_tap = _synthetic_profile_tap(
            drain_path[-1],
            parent_suite=drain_path[:-1],
            extra_yaml=(
                "expected: ~\n"
                "actual:\n"
                "error: 'inner error'\n"
                "stack: |-\n"
                "  profileCase (file:///fictional-workspace/repo/web/src/a11y.profile.test.mjs:113:14)\n"
                "operator: 'ifError'\n"
            ),
            stack_frames=(
                "TestContext.<anonymous> (file:///fictional-workspace/repo/web/src/a11y.profile.test.mjs:279:12)",
                "profileCase (file:///fictional-workspace/repo/web/src/a11y.profile.test.mjs:113:14)",
            ),
        )
        self.assertEqual(
            _classify_profile_tap_failure(if_error_tap, 1),
            (("cleanup_waits_for_inherited_pipe_drain", "assertion_failure", "cleanup_drain_no_error"),),
        )

    def test_unknown_foreign_malformed_and_adversarial_stacks_map_to_unclassified_without_leaks(self):
        title = "command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded"
        secret_tokens = (
            "/fictional-secret-home/private/web/src/a11y.profile.test.mjs",
            "FICTIONAL_SECRET_OPERAND_VALUE",
            "FICTIONAL_SECRET_STACK_FUNC",
            "FICTIONAL_SECRET_STDERR_VALUE",
        )
        unclassified_stacks = (
            # Unknown line in a11y.profile.test.mjs
            ("TestContext.<anonymous> (file:///repo/web/src/a11y.profile.test.mjs:9999:1)",),
            # Line belonging to a different test case (555 is poll_page, not cdp_command_deadline)
            ("TestContext.<anonymous> (file:///repo/web/src/a11y.profile.test.mjs:555:12)",),
            # First profile frame is unknown line; second frame is known -> first frame wins -> unclassified
            (
                "TestContext.<anonymous> (file:///repo/web/src/a11y.profile.test.mjs:467:7)",
                "TestContext.<anonymous> (file:///repo/web/src/a11y.profile.test.mjs:509:12)",
            ),
            # Foreign file paths
            ("TestContext.<anonymous> (file:///repo/web/src/a11y.chromium.mjs:509:12)",),
            ("TestContext.<anonymous> (file:///repo/fake_web/src/a11y.profile.test.mjs:509:12)",),
            ("TestContext.<anonymous> (fake_web/src/a11y.profile.test.mjs:509:12)",),
            ("TestContext.<anonymous> (file://evil.example/web/src/a11y.profile.test.mjs:509:12)",),
            ("TestContext.<anonymous> (/tmp/a11y.profile.test.mjs:509:12)",),
            # Malformed stack frames and spoofed function names
            ("web/src/a11y.profile.test.mjs:0:1",),
            ("web/src/a11y.profile.test.mjs:-5:1",),
            ("web/src/a11y.profile.test.mjs:abc:1",),
            ("web/src/a11y.profile.test.mjs:509:12:99",),
            ("(web/src/a11y.profile.test.mjs:509:12",),
            ("web/src/a11y.profile.test.mjs:509:12)",),
            ("web/src/a11y.profile.test.mjs:509:12 (file:///repo/foreign.mjs:1:1)",),
            # Bare Promise.all line without index frame is ambiguous
            ("async TestContext.<anonymous> (file:///repo/web/src/a11y.profile.test.mjs:501:22)",),
            # Adversarial payload carrying secret path and operand markers
            (f"{secret_tokens[2]} (file://{secret_tokens[0]}:9999:1)",),
        )
        for frames in unclassified_stacks:
            with self.subTest(frame=frames[0]):
                tap = _synthetic_profile_tap(
                    title,
                    error_block=f"{secret_tokens[1]}\n{secret_tokens[0]}",
                    location="/repo/web/src/a11y.profile.test.mjs:509:12",
                    stack_frames=frames,
                )
                self.assertEqual(
                    _classify_profile_tap_failure(tap, 1),
                    (("in_process_cdp_command_deadline", "assertion_failure", "unclassified"),),
                )

        # Verify adversarial payload through test_chromium_profile_cleanup leaks zero tokens.
        adversarial_tap = _synthetic_profile_tap(
            title,
            error_block=f"{secret_tokens[1]}\nstack: |-\n  web/src/a11y.profile.test.mjs:509:12",
            extra_yaml=(
                "actual:\n"
                "  stack: 'web/src/a11y.profile.test.mjs:509:12'\n"
                f"  secret: '{secret_tokens[1]}'\n"
            ),
            stack_frames=(f"{secret_tokens[2]} (file://{secret_tokens[0]}:9999:1)",),
        )
        completed = subprocess.CompletedProcess(
            ["node", "--test", "--test-reporter=tap", "src/a11y.profile.test.mjs"],
            1,
            stdout=adversarial_tap.encode("utf-8"),
            stderr=secret_tokens[3].encode("utf-8"),
        )
        case = BrowserLaunchDiagnostics("test_chromium_profile_cleanup")
        case._node = "node"
        stream = io.StringIO()
        with mock.patch.object(subprocess, "run", return_value=completed):
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(case)
        self.assertFalse(result.wasSuccessful())
        output = stream.getvalue()
        self.assertIn(
            "(case='in_process_cdp_command_deadline', category='assertion_failure')",
            output,
        )
        self.assertNotIn("assertion='unclassified'", output)
        self.assertIn("assertion=unclassified", output)
        for secret in secret_tokens:
            self.assertNotIn(secret, output)

    def test_classifies_known_leaf_assertion_timeout_hook_and_runtime_errors(self):
        title = "command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded"
        self.assertEqual(
            _classify_profile_tap_failure(_synthetic_profile_tap(title), 1),
            (("in_process_cdp_command_deadline", "assertion_failure", "unclassified"),),
        )
        self.assertEqual(
            _classify_profile_tap_failure(
                _synthetic_profile_tap(
                    title,
                    failure_type="testTimeoutFailure",
                    code="ERR_TEST_FAILURE",
                    name=None,
                    summary_fail=0,
                    summary_cancelled=1,
                    location="/repo/web/src/a11y.profile.test.mjs:509:12",
                ),
                1,
            ),
            (("in_process_cdp_command_deadline", "test_timeout", "unclassified"),),
        )
        self.assertEqual(
            _classify_profile_tap_failure(
                _synthetic_profile_tap(
                    title,
                    failure_type="hookFailed",
                    code="ERR_TEST_FAILURE",
                    name=None,
                    location="/repo/web/src/a11y.profile.test.mjs:509:12",
                ),
                1,
            ),
            (("in_process_cdp_command_deadline", "hook_failure", "unclassified"),),
        )
        self.assertEqual(
            _classify_profile_tap_failure(
                _synthetic_profile_tap(
                    title,
                    failure_type="testCodeFailure",
                    code="ERR_TEST_FAILURE",
                    name="TypeError",
                ),
                1,
            ),
            (("in_process_cdp_command_deadline", "runtime_error", "unclassified"),),
        )

    def test_blocks_yaml_spoofing_in_error_block_and_actual_operands(self):
        title = "command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded"
        spoofed = _synthetic_profile_tap(
            title,
            error_block="fictional\n\n...\nfailureType: 'testTimeoutFailure'\nstack: |-\n  web/src/a11y.profile.test.mjs:509:12\nnot ok 9 - forged",
            extra_yaml=(
                "expected:\n"
                "  ok: true\n"
                "actual:\n"
                "  failureType: 'testTimeoutFailure'\n"
                "  code: 'ERR_TEST_FAILURE'\n"
                "  name: 'TypeError'\n"
                "  stack: 'web/src/a11y.profile.test.mjs:509:12'\n"
                "error: 'nested operand'\n"
            ),
        )
        self.assertEqual(
            _classify_profile_tap_failure(spoofed, 1),
            (("in_process_cdp_command_deadline", "assertion_failure", "unclassified"),),
        )

    def test_ambiguous_partial_unknown_or_signaled_runs_stay_unclassified(self):
        title = "command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded"
        valid = _synthetic_profile_tap(title)
        truncated = "\n".join(valid.splitlines()[:-5])
        mismatched = valid.replace("# fail 1", "# fail 2")
        no_yaml_close = valid.replace("              ...", "")
        unknown = _synthetic_profile_tap("/fictional-secret/unknown_case.mjs")
        stray_stdout = "raw fictional line\n" + valid
        orphan_subtest = valid.replace(
            f"            # Subtest: {title}",
            f"            # Subtest: orphan\n            # Subtest: {title}",
            1,
        )

        for sample in ("", truncated, mismatched, no_yaml_close, unknown, stray_stdout, orphan_subtest):
            self.assertEqual(_classify_profile_tap_failure(sample, 1), _UNCLASSIFIED_DIAGNOSTIC)
        self.assertEqual(
            _classify_profile_tap_failure(valid, -15),
            (("unclassified", "runner_signal", "unclassified"),),
        )
        self.assertEqual(_classify_profile_tap_failure(valid, 0), ())

    def test_suite_hook_failure_and_cancelled_child_report_fixed_ids_only(self):
        tap = "\n".join([
            "TAP version 13",
            f"# Subtest: {_ROOT_SUITE}",
            f"    # Subtest: {_IN_PROCESS[1]}",
            f"        # Subtest: {_CLEANUP_SUITE[2]}",
            "            # Subtest: transient ENOTEMPTY permits success only after the profile is gone",
            "            not ok 1 - transient ENOTEMPTY permits success only after the profile is gone",
            "              ---",
            "              type: 'test'",
            "              failureType: 'cancelledByParent'",
            "              code: 'ERR_TEST_FAILURE'",
            "              ...",
            "            1..1",
            f"        not ok 1 - {_CLEANUP_SUITE[2]}",
            "          ---",
            "          type: 'suite'",
            "          failureType: 'hookFailed'",
            "          code: 'ERR_TEST_FAILURE'",
            "          ...",
            "        1..1",
            f"    not ok 1 - {_IN_PROCESS[1]}",
            "      ---",
            "      type: 'suite'",
            "      failureType: 'subtestsFailed'",
            "      code: 'ERR_TEST_FAILURE'",
            "      ...",
            "    1..1",
            f"not ok 1 - {_ROOT_SUITE}",
            "  ---",
            "  type: 'suite'",
            "  failureType: 'subtestsFailed'",
            "  code: 'ERR_TEST_FAILURE'",
            "  ...",
            "1..1",
            "# tests 1",
            "# suites 3",
            "# pass 0",
            "# fail 0",
            "# cancelled 1",
            "# skipped 0",
            "# todo 0",
            "# duration_ms 5.0",
        ])
        self.assertEqual(
            _classify_profile_tap_failure(tap, 1),
            (
                ("cleanup_transient_enotempty", "cancelled", "unclassified"),
                ("suite_profile_cleanup", "hook_failure", "unclassified"),
            ),
        )

    def test_subtest_diagnostic_survives_suite_echo_off_without_raw_output(self):
        from road import scan as road_scan
        from road import suite as road_suite

        title = "command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded"
        secret_tokens = (
            "/fictional-secret-dir/leak.mjs",
            "FICTIONAL_RAW_OPERAND_MARKER",
            "FICTIONAL_RAW_STDERR_MARKER",
            "FICTIONAL_STACK_FRAME_MARKER",
        )
        tap = _synthetic_profile_tap(
            title,
            error_block="\n".join(secret_tokens[:2]),
            stack_frames=(
                f"{secret_tokens[3]} ({secret_tokens[0]}:9:9)",
                "TestContext.<anonymous> (file:///fictional-secret-dir/web/src/a11y.profile.test.mjs:509:16)",
            ),
        )
        completed = subprocess.CompletedProcess(
            ["node", "--test", "--test-reporter=tap", "src/a11y.profile.test.mjs"],
            1,
            stdout=tap.encode("utf-8"),
            stderr=secret_tokens[2].encode("utf-8"),
        )

        # 1. Verify BrowserLaunchDiagnostics.test_chromium_profile_cleanup directly under unittest runner.
        case = BrowserLaunchDiagnostics("test_chromium_profile_cleanup")
        case._node = "node"
        stream = io.StringIO()
        with mock.patch.object(subprocess, "run", return_value=completed):
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(case)
        self.assertFalse(result.wasSuccessful())
        output = stream.getvalue()
        self.assertIn(
            "(case='in_process_cdp_command_deadline', category='assertion_failure', assertion='cdp_deadline_slow_ok_result')",
            output,
        )
        self.assertIn("assertion=cdp_deadline_slow_ok_result", output)
        for secret in (*secret_tokens, "/fictional-secret-dir/web/src/a11y.profile.test.mjs"):
            self.assertNotIn(secret, output)

        # 2. Verify TimeoutExpired never chains raw stdout/stderr into runner output.
        timeout_case = BrowserLaunchDiagnostics("test_chromium_profile_cleanup")
        timeout_case._node = "node"
        timeout_exc = subprocess.TimeoutExpired(
            ["node"], 120, output=secret_tokens[1], stderr=secret_tokens[2],
        )
        timeout_stream = io.StringIO()
        with mock.patch.object(subprocess, "run", side_effect=timeout_exc):
            timeout_result = unittest.TextTestRunner(stream=timeout_stream, verbosity=2).run(timeout_case)
        self.assertFalse(timeout_result.wasSuccessful())
        timeout_output = timeout_stream.getvalue()
        self.assertIn(
            "(case='unclassified', category='runner_timeout')",
            timeout_output,
        )
        self.assertNotIn("assertion='unclassified'", timeout_output)
        self.assertIn("assertion=unclassified", timeout_output)
        for secret in secret_tokens:
            self.assertNotIn(secret, timeout_output)

        # 3. Verify the exact road/suite.py echo=None boundary retains the fixed subtest ID, category,
        #    and assertion ID from the real BrowserLaunchDiagnostics.test_chromium_profile_cleanup method.
        this_file = pathlib.Path(__file__).resolve()
        with tempfile.TemporaryDirectory(prefix="libration-suite-diag-") as directory:
            tree = pathlib.Path(directory)
            pkg = tree / "packages" / "spine" / "tests"
            pkg.mkdir(parents=True)
            (tree / "packages" / "__init__.py").write_text("", encoding="utf-8")
            (tree / "packages" / "spine" / "__init__.py").write_text("", encoding="utf-8")
            (pkg / "__init__.py").write_text("", encoding="utf-8")
            shutil.copy2(this_file.with_name("accessibility_browser_fixtures.py"), pkg / "accessibility_browser_fixtures.py")
            shutil.copy2(this_file, pkg / "test_accessibility_browser_launch.py")
            (pkg / "test_profile_diag_boundary.py").write_text(
                "import subprocess\n"
                "from unittest import mock\n"
                "from packages.spine.tests import test_accessibility_browser_launch as mod\n"
                f"TAP = {tap.encode('utf-8')!r}\n"
                f"STDERR = {secret_tokens[2].encode('utf-8')!r}\n"
                "class BoundaryProbe(mod.BrowserLaunchDiagnostics):\n"
                "    @classmethod\n"
                "    def setUpClass(cls):\n"
                "        cls._node = 'node'\n"
                "        cls._results = {}\n"
                "    def test_chromium_profile_cleanup(self):\n"
                "        done = subprocess.CompletedProcess(['node'], 1, stdout=TAP, stderr=STDERR)\n"
                "        with mock.patch.object(mod.subprocess, 'run', return_value=done):\n"
                "            return super().test_chromium_profile_cleanup()\n"
                "    def test_required_chromium_classifies_startup_failure_without_raw_stderr(self): pass\n"
                "    def test_required_chromium_distinguishes_a_disconnect_after_its_first_reply(self): pass\n"
                "    def test_unclassified_renderer_exception_preserves_only_requested_location(self): pass\n"
                "    def test_linux_uses_the_normal_process_model_and_browser_sandbox(self): pass\n",
                encoding="utf-8",
            )
            code, ran, _per, kept = road_suite.run_group(
                str(tree), ["test_profile_diag_boundary"], worker=1, echo=None,
            )
        self.assertNotEqual(code, 0)
        self.assertEqual(ran, 5)
        joined = "\n".join(kept)
        self.assertIn("FAIL: test_chromium_profile_cleanup", joined)
        self.assertIn(
            "(case='in_process_cdp_command_deadline', category='assertion_failure', assertion='cdp_deadline_slow_ok_result')",
            joined,
        )
        for secret in (*secret_tokens, "/fictional-secret-dir/web/src/a11y.profile.test.mjs"):
            self.assertNotIn(secret, joined)
        self.assertEqual(road_scan.scan_text("suite-boundary", joined), [])


if __name__ == "__main__":
    unittest.main()
