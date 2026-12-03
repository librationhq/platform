#!/usr/bin/env python3
"""road/verify_reviewer_model.py: fail-closed verifier for transcript-attested
independent reviewer attacks on bounded non-wall, non-life-safety changes.

CLI usage:
    verify_reviewer_model.py --transcript PATH --reviewer-id ID --maker-id ID
        --orchestrator-id ID --expected-model MODEL [--expected-model MODEL ...]
        --head SHA40 (--changed-paths PATH... | --changed-paths-file PATH | --base SHA [--repo DIR])
        [--json]

Served-model field discovery (checked on every model-response step; all present
fields on a step must resolve to non-empty strings in the expected allowlist):
  - top-level: `served_model`, `servedModel`, `model`, `modelVersion`, `model_version`
  - nested `response.*`, `metadata.*`, `message.*` (with the same field names)
  - nested `item.model`, `payload.model`

Standard library only; Python 3.12+.
"""
import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tier  # noqa: E402

SCOPE_CLASS = "BOUNDED_NON_WALL_NON_LIFE_SAFETY"
ALLOWED_TIER_CLASSES = frozenset({"PRODUCT", "TEST", "PROSE", "TOOL"})

EXCLUDED_GLOBS = (
    "db/migrations",
    "db/migrations/**",
    "packages/spine/triage",
    "packages/spine/triage/**",
    "packages/spine/notify",
    "packages/spine/notify/**",
    "packages/spine/intake",
    "packages/spine/intake/**",
    "packages/spine/console",
    "packages/spine/console/**",
    "packages/spine/api",
    "packages/spine/api/**",
    "packages/spine/proof",
    "packages/spine/proof/**",
    "packages/spine/store",
    "packages/spine/store/**",
    "packages/spine/appeal.py",
    "packages/spine/appeal.py/**",
    "packages/spine/paging.py",
    "packages/spine/paging.py/**",
    "packages/spine/page_delivery.py",
    "packages/spine/page_delivery.py/**",
    "packages/spine/escalation.py",
    "packages/spine/escalation.py/**",
    "packages/spine/access.py",
    "packages/spine/access.py/**",
    "packages/spine/protect.py",
    "packages/spine/protect.py/**",
    "packages/spine/consent_commands.py",
    "packages/spine/consent_commands.py/**",
    "packages/spine/ride_back.py",
    "packages/spine/ride_back.py/**",
    "packages/spine/worker.py",
    "packages/spine/worker.py/**",
    "web/src/EmergencyHelp.tsx",
    "web/src/EmergencyHelp.tsx/**",
    "web/src/SafetyLine.tsx",
    "web/src/SafetyLine.tsx/**",
    "web/src/ReportPage.tsx",
    "web/src/ReportPage.tsx/**",
    "web/src/console/Holds.tsx",
    "web/src/console/Holds.tsx/**",
    "web/src/console/Dispatch.tsx",
    "web/src/console/Dispatch.tsx/**",
    "web/src/console/Escalations.tsx",
    "web/src/console/Escalations.tsx/**",
    "web/src/console/ConsoleShell.tsx",
    "web/src/console/ConsoleShell.tsx/**",
)
_EXCLUDED_PATTERNS = tuple((g, tier._glob_re(g, True)) for g in EXCLUDED_GLOBS)

MODEL_FIELD_PATHS = (
    ("served_model",),
    ("servedModel",),
    ("model",),
    ("modelVersion",),
    ("model_version",),
    ("response", "served_model"),
    ("response", "servedModel"),
    ("response", "model"),
    ("response", "modelVersion"),
    ("response", "model_version"),
    ("metadata", "served_model"),
    ("metadata", "servedModel"),
    ("metadata", "model"),
    ("metadata", "modelVersion"),
    ("metadata", "model_version"),
    ("message", "served_model"),
    ("message", "model"),
    ("message", "modelVersion"),
    ("item", "model"),
    ("payload", "model"),
)

_SHA40_RE = re.compile(r"[0-9a-f]{40}")
_NON_MODEL_ROLES = frozenset({"user", "human", "system", "developer", "tool", "tool_result", "function"})
_MODEL_ROLES = frozenset({"assistant", "model"})
_NON_MODEL_TYPES = frozenset({
    "session_meta", "session_start", "session_init", "metadata", "user", "user_message",
    "human", "system", "tool_result", "tool_output", "tool_execution", "command_result",
    "command_execution", "exec_result", "shell_result", "heartbeat", "ping",
})
_MODEL_TYPES = frozenset({
    "assistant", "assistant_message", "model", "model_response", "model-response",
    "llm_response", "response", "model_turn", "generation", "completion",
    "agent_message", "turn.completed", "response.completed", "message",
})
_FORK_BOOL_KEYS = ("is_fork", "forked", "isFork", "fork")
_FORK_SOURCE_KEYS = (
    "forked_from", "forkedFrom", "fork_of", "forkOf", "fork_source", "forkSource",
    "fork_parent", "parent_session_id", "parentSessionId", "parent_conversation_id",
    "parentConversationId", "source_session_id", "sourceSessionId",
    "source_conversation_id", "sourceConversationId", "origin_session_id",
    "branched_from", "cloned_from",
)
_IDENTITY_KEYS = (
    "session_id", "sessionId", "conversation_id", "conversationId",
    "agent_id", "agentId", "reviewer_id", "reviewerId",
)
_COMMAND_TOOL_NAMES = frozenset({
    "run_command", "bash", "sh", "shell", "exec", "terminal", "command",
    "command_execution", "execute_command", "exec_command", "shell_command",
})
_TEST_CMD_RE = re.compile(
    r"(?:unittest|pytest|vitest|check-fast|suite\.py|test_[A-Za-z0-9_]+\.py|\btests?/|\bnpm\s+(?:run\s+)?test\b)"
)
_TEST_OUT_RE = re.compile(
    r"(?:^|\n)(?:Ran \d+ tests? in |OK\s*$|.*\b\d+\s+passed\b|check-fast:\s*PASS|Test Files\s+\d+\s+passed)"
)
_FAIL_OUT_RE = re.compile(r"(?:^|\n)(?:FAILED\b|check-fast:\s*FAIL|\d+\s+failed\b)")


class VerificationError(ValueError):
    """Fail-closed verification failure with a machine-readable reason code."""

    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


def _norm_id(value):
    text = unicodedata.normalize("NFKC", str(value))
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    return " ".join(text.split()).casefold()


def _lower_str(value):
    return value.strip().casefold() if isinstance(value, str) else ""


def _nested(obj, *keys):
    cur = obj
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            return None
        cur = cur[k]
    return cur


def _extract_text(value):
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "\n".join(_extract_text(item) for item in value if _extract_text(item))
    if isinstance(value, dict):
        parts = []
        for k in ("text", "output", "aggregated_output", "stdout", "stderr", "content", "result", "message"):
            if k in value:
                txt = _extract_text(value[k])
                if txt:
                    parts.append(txt)
        return "\n".join(parts)
    return ""


def _iter_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for item in obj:
            yield from _iter_strings(item)
    elif isinstance(obj, dict):
        for val in obj.values():
            yield from _iter_strings(val)


def _check_distinct_identities(reviewer_id, maker_id, orchestrator_id):
    raw_ids = {"reviewer_id": reviewer_id, "maker_id": maker_id, "orchestrator_id": orchestrator_id}
    for label, val in raw_ids.items():
        if not isinstance(val, str) or not val.strip():
            raise VerificationError("IDENTITY_ERROR", f"{label} must be non-empty")
    normed = {k: _norm_id(v) for k, v in raw_ids.items()}
    if len(set(normed.values())) != 3:
        raise VerificationError(
            "IDENTITY_ERROR",
            "reviewer_id, maker_id, and orchestrator_id must all be pairwise distinct",
        )
    return normed


def _check_record_identity_and_fork(rec, line_no, normed_ids):
    containers = [rec]
    for sub in ("metadata", "session", "header"):
        if isinstance(rec.get(sub), dict):
            containers.append(rec[sub])
    rtype = _lower_str(rec.get("type") or rec.get("event") or rec.get("kind") or rec.get("record_type"))
    if "fork" in rtype:
        raise VerificationError("FORKED_TRANSCRIPT", f"line {line_no}: record type {rtype!r} indicates a fork")

    found_ids = []
    for box in containers:
        mode = _lower_str(box.get("transcript_mode") or box.get("mode"))
        if mode in ("fork", "forked"):
            raise VerificationError("FORKED_TRANSCRIPT", f"line {line_no}: transcript mode {mode!r} indicates a fork")
        for key in _FORK_BOOL_KEYS:
            val = box.get(key)
            if val is True or (isinstance(val, str) and val.strip().casefold() in ("true", "1", "yes")) or isinstance(val, dict) and val:
                raise VerificationError("FORKED_TRANSCRIPT", f"line {line_no}: fork indicator {key!r} is set")
        for key in _FORK_SOURCE_KEYS:
            val = box.get(key)
            if isinstance(val, str) and val.strip():
                raise VerificationError("FORKED_TRANSCRIPT", f"line {line_no}: fork source {key!r} is present")
            if isinstance(val, (dict, list)) and val:
                raise VerificationError("FORKED_TRANSCRIPT", f"line {line_no}: fork source {key!r} is present")

        for key in _IDENTITY_KEYS:
            val = box.get(key)
            if isinstance(val, str) and val.strip():
                nval = _norm_id(val)
                found_ids.append((key, nval))
                if nval in (normed_ids["maker_id"], normed_ids["orchestrator_id"]):
                    raise VerificationError(
                        "FORKED_TRANSCRIPT",
                        f"line {line_no}: {key!r} matches maker or orchestrator identity",
                    )
                if key in ("conversation_id", "conversationId", "reviewer_id", "reviewerId") and nval != normed_ids["reviewer_id"]:
                    raise VerificationError(
                        "TRANSCRIPT_IDENTITY_MISMATCH",
                        f"line {line_no}: {key!r} does not match reviewer_id",
                    )

    if found_ids and normed_ids["reviewer_id"] not in {nval for _k, nval in found_ids}:
        raise VerificationError(
            "TRANSCRIPT_IDENTITY_MISMATCH",
            f"line {line_no}: session identity does not match reviewer_id",
        )


def _is_model_response_step(rec):
    role = _lower_str(
        rec.get("role")
        or _nested(rec, "message", "role")
        or _nested(rec, "author", "role")
        or rec.get("author")
        or rec.get("sender")
        or _nested(rec, "item", "role")
        or _nested(rec, "payload", "role")
    )
    rtype = _lower_str(
        rec.get("type")
        or rec.get("event")
        or rec.get("kind")
        or rec.get("record_type")
        or _nested(rec, "item", "type")
    )
    if role in _NON_MODEL_ROLES and rtype not in (
        "model_response", "model-response", "llm_response", "assistant_message", "assistant", "model_turn"
    ):
        return False
    if rtype in _NON_MODEL_TYPES and role not in _MODEL_ROLES:
        return False
    if role in _MODEL_ROLES or rtype in _MODEL_TYPES:
        return True
    if "choices" in rec or "candidates" in rec or isinstance(rec.get("response"), dict):
        return True
    if any(k in rec for k in ("stop_reason", "finish_reason", "tool_calls", "output_tokens",
                              "served_model", "servedModel", "modelVersion", "model_version", "model")):
        return True
    return False


def _discover_models(rec):
    present_values = []
    saw_invalid = False
    for path in MODEL_FIELD_PATHS:
        cur = rec
        found = True
        for seg in path[:-1]:
            if not isinstance(cur, dict) or seg not in cur:
                found = False
                break
            cur = cur[seg]
        if not found or not isinstance(cur, dict) or path[-1] not in cur:
            continue
        val = cur[path[-1]]
        if isinstance(val, str) and val.strip():
            present_values.append(val.strip())
        elif val is not None and not isinstance(val, str):
            saw_invalid = True
    return present_values, saw_invalid


def _collect_tool_calls(rec, calls_by_id, ordered_calls):
    for container in (rec, rec.get("message"), rec.get("item")):
        if not isinstance(container, dict):
            continue
        tcs = container.get("tool_calls") or container.get("function_calls")
        if isinstance(tcs, list):
            for call in tcs:
                if not isinstance(call, dict):
                    continue
                name = _lower_str(call.get("name") or _nested(call, "function", "name") or call.get("tool"))
                args = call.get("arguments") or _nested(call, "function", "arguments") or call.get("input") or ""
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except json.JSONDecodeError:
                        pass
                cmd = args.get("command") or args.get("cmd") or "" if isinstance(args, dict) else ""
                entry = (name, str(cmd))
                call_id = call.get("id") or call.get("call_id")
                if isinstance(call_id, str) and call_id:
                    calls_by_id[call_id] = entry
                ordered_calls.append(entry)


def _extract_command_results(rec, calls_by_id, ordered_calls):
    entries = []
    role = _lower_str(rec.get("role") or _nested(rec, "message", "role"))
    rtype = _lower_str(rec.get("type") or rec.get("event") or rec.get("kind") or rec.get("record_type"))

    def add_entry(name, cmd, out, exit_code):
        call_id = rec.get("tool_call_id") or rec.get("call_id")
        if (not cmd or not name) and isinstance(call_id, str) and call_id in calls_by_id:
            p_name, p_cmd = calls_by_id[call_id]
            name = name or p_name
            cmd = cmd or p_cmd
        elif (not cmd) and ordered_calls and name in _COMMAND_TOOL_NAMES:
            for p_name, p_cmd in reversed(ordered_calls):
                if p_name == name and p_cmd:
                    cmd = p_cmd
                    break
        entries.append((name, cmd, out, exit_code))

    if role in ("tool", "tool_result", "function") or rtype in (
        "tool_result", "tool_output", "tool_execution", "command_result",
        "command_execution", "exec_result", "shell_result", "function_response", "tool_response",
    ):
        name = _lower_str(rec.get("name") or rec.get("tool_name") or rec.get("tool") or rtype)
        cmd = str(rec.get("command") or rec.get("cmd") or "")
        out = _extract_text(rec)
        exit_code = rec.get("exit_code") if "exit_code" in rec else rec.get("returncode")
        add_entry(name, cmd, out, exit_code)

    item = rec.get("item")
    if isinstance(item, dict) and _lower_str(item.get("type")) in ("command_execution", "tool_result", "tool_execution"):
        name = _lower_str(item.get("name") or item.get("type"))
        cmd = str(item.get("command") or item.get("cmd") or "")
        out = _extract_text(item)
        exit_code = item.get("exit_code") if "exit_code" in item else item.get("returncode")
        add_entry(name, cmd, out, exit_code)

    for list_key in ("tool_results", "tool_outputs", "commands"):
        sub = rec.get(list_key)
        if isinstance(sub, list):
            for entry in sub:
                if isinstance(entry, dict):
                    name = _lower_str(entry.get("name") or entry.get("tool_name") or entry.get("tool") or list_key)
                    cmd = str(entry.get("command") or entry.get("cmd") or "")
                    out = _extract_text(entry)
                    exit_code = entry.get("exit_code") if "exit_code" in entry else entry.get("returncode")
                    add_entry(name, cmd, out, exit_code)
    return entries


def _is_qualifying_test_evidence(name, cmd, out, exit_code):
    if not out.strip():
        return False
    if exit_code is not None and (isinstance(exit_code, bool) or str(exit_code).strip() != "0"):
        return False
    if not cmd.strip() and name not in _COMMAND_TOOL_NAMES:
        return False
    if exit_code is None and _FAIL_OUT_RE.search(out):
        return False
    return bool(_TEST_CMD_RE.search(cmd) or _TEST_OUT_RE.search(out))


def check_bounded_scope(changed_paths, path_map=None):
    """Enforce bounded non-wall, non-life-safety scope on every changed path."""
    if not changed_paths:
        raise VerificationError("OUT_OF_SCOPE", "changed_paths must be non-empty")
    m = path_map or tier.load_map()
    for raw in changed_paths:
        if not isinstance(raw, str) or not raw.strip():
            raise VerificationError("OUT_OF_SCOPE", "empty changed path entry")
        try:
            klass, _rule, _needs = tier.measure(raw, m)
        except tier.PortableNameError:
            raise VerificationError(
                "OUT_OF_SCOPE",
                "changed path refused by portable-name or wall guard",
            ) from None
        if klass == "WALL-FOUNDER":
            raise VerificationError("OUT_OF_SCOPE", "changed path is a protected walled path (WALL-FOUNDER)")
        normed = tier._norm(raw)
        if not normed:
            raise VerificationError("OUT_OF_SCOPE", f"changed path {raw!r} normalizes outside repository tree")
        if klass not in ALLOWED_TIER_CLASSES:
            raise VerificationError("OUT_OF_SCOPE", f"changed path {normed!r} has excluded tier class {klass}")
        folded = tier.fold(normed)
        for glob, pat in _EXCLUDED_PATTERNS:
            if pat.fullmatch(folded):
                raise VerificationError(
                    "OUT_OF_SCOPE",
                    f"changed path {normed!r} matches excluded life-safety or migration surface {glob!r}",
                )
    return SCOPE_CLASS


def verify_transcript(transcript_path, reviewer_id, maker_id, orchestrator_id, expected_models, head):
    """Verify transcript JSONL structure, identity distinctness, model pinning, head SHA, and test evidence."""
    normed_ids = _check_distinct_identities(reviewer_id, maker_id, orchestrator_id)
    if not isinstance(head, str) or not _SHA40_RE.fullmatch(head):
        raise VerificationError("INVALID_HEAD", "--head must be a 40-character lowercase hex commit SHA")
    expected_set = {m.strip() for m in expected_models if isinstance(m, str) and m.strip()}
    if not expected_set:
        raise VerificationError("INVALID_EXPECTED_MODEL", "--expected-model allowlist must be non-empty")

    try:
        st = os.lstat(transcript_path)
        if stat.S_ISLNK(st.st_mode):
            raise VerificationError("TRANSCRIPT_UNREADABLE", "transcript path must not be a symbolic link")
        if not stat.S_ISREG(st.st_mode):
            raise VerificationError("TRANSCRIPT_UNREADABLE", "transcript path must be a regular file")
        with open(transcript_path, "rb") as fh:
            raw_bytes = fh.read()
    except OSError as exc:
        raise VerificationError("TRANSCRIPT_UNREADABLE", f"cannot read transcript: {exc}") from None

    transcript_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    try:
        text = raw_bytes.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise VerificationError("MALFORMED_JSONL", f"transcript is not valid UTF-8: {exc}") from None

    raw_lines = text.splitlines()
    if not raw_lines:
        raise VerificationError("NO_MODEL_STEPS", "transcript is empty")

    model_steps = 0
    observed_models = set()
    calls_by_id = {}
    ordered_calls = []
    test_evidence_steps = 0
    head_token_re = re.compile(rf"(?<![0-9a-fA-F]){re.escape(head)}(?![0-9a-fA-F])", re.IGNORECASE)
    saw_head = False

    for line_no, raw_line in enumerate(raw_lines, 1):
        if not raw_line.strip():
            raise VerificationError("MALFORMED_JSONL", f"line {line_no}: empty line in JSONL transcript")
        try:
            rec = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            raise VerificationError("MALFORMED_JSONL", f"line {line_no}: invalid JSON: {exc.msg}") from None
        if not isinstance(rec, dict):
            raise VerificationError("MALFORMED_JSONL", f"line {line_no}: JSONL record must be an object")

        _check_record_identity_and_fork(rec, line_no, normed_ids)

        for meta_container in (rec, rec.get("metadata"), rec.get("session")):
            if isinstance(meta_container, dict):
                for sha_key in ("head", "head_sha", "commit_sha"):
                    val = meta_container.get(sha_key)
                    if isinstance(val, str) and val.strip() and val.strip().lower() != head:
                        raise VerificationError("HEAD_SHA_MISMATCH", f"line {line_no}: {sha_key} does not match --head")

        if not saw_head and any(head_token_re.search(s) for s in _iter_strings(rec)):
            saw_head = True

        _collect_tool_calls(rec, calls_by_id, ordered_calls)
        for name, cmd, out, exit_code in _extract_command_results(rec, calls_by_id, ordered_calls):
            if _is_qualifying_test_evidence(name, cmd, out, exit_code):
                test_evidence_steps += 1

        if _is_model_response_step(rec):
            model_steps += 1
            models, saw_invalid = _discover_models(rec)
            if not models or saw_invalid:
                raise VerificationError(
                    "MISSING_SERVED_MODEL",
                    f"line {line_no}: model-response step lacks a valid served model field",
                )
            for model_name in models:
                if model_name not in expected_set:
                    raise VerificationError(
                        "MODEL_MISMATCH",
                        f"line {line_no}: served model {model_name!r} is not in expected {sorted(expected_set)}",
                    )
                observed_models.add(model_name)

    if model_steps < 1:
        raise VerificationError("NO_MODEL_STEPS", "transcript contains zero model-response steps")
    if not saw_head:
        raise VerificationError("HEAD_SHA_MISMATCH", f"transcript does not reference exact head SHA {head}")
    if test_evidence_steps < 1:
        raise VerificationError(
            "MISSING_TEST_EVIDENCE",
            "transcript contains no structured non-empty test execution evidence",
        )

    return {
        "head": head,
        "model_steps": model_steps,
        "observed_model": next(iter(observed_models)) if len(observed_models) == 1 else ", ".join(sorted(observed_models)),
        "reviewer_id": reviewer_id.strip(),
        "test_evidence_steps": test_evidence_steps,
        "transcript_sha256": transcript_sha256,
    }


def verify_reviewer_model(
    transcript_path,
    reviewer_id,
    maker_id,
    orchestrator_id,
    expected_models,
    head,
    changed_paths,
    path_map=None,
):
    """Run all fail-closed checks and return deterministic attestation receipt."""
    scope_class = check_bounded_scope(changed_paths, path_map=path_map)
    receipt = verify_transcript(
        transcript_path=transcript_path,
        reviewer_id=reviewer_id,
        maker_id=maker_id,
        orchestrator_id=orchestrator_id,
        expected_models=expected_models,
        head=head,
    )
    receipt.update({
        "changed_paths_count": len(changed_paths),
        "scope_class": scope_class,
        "verdict": "ATTESTED",
    })
    return receipt


def _read_paths_file(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return [line.strip() for line in fh.read().splitlines() if line.strip()]
    except OSError as exc:
        raise VerificationError("PATHS_UNREADABLE", f"cannot read changed-paths file: {exc}") from None


def _is_git_tracked(repo, rel_path):
    done = subprocess.run(
        ["git", "-C", repo, "ls-files", "--error-unmatch", "--", rel_path],
        capture_output=True,
    )
    return done.returncode == 0


def _resolve_changed_paths(args):
    if args.changed_paths_file:
        return _read_paths_file(args.changed_paths_file)
    if args.base:
        for ref_name, sha in (("base", args.base), ("head", args.head)):
            res = subprocess.run(
                ["git", "-C", args.repo, "rev-parse", "--verify", "--quiet", "--end-of-options", f"{sha}^{{commit}}"],
                capture_output=True, text=True,
            )
            if res.returncode != 0:
                raise VerificationError("GIT_DIFF_ERROR", f"--{ref_name} is not a valid commit in {args.repo}")
        diff = subprocess.run(
            ["git", "-C", args.repo, "diff", "--name-only", "--no-renames", "-z", args.base, args.head],
            capture_output=True,
        )
        if diff.returncode != 0:
            raise VerificationError("GIT_DIFF_ERROR", "git diff --name-only failed")
        return [os.fsdecode(p) for p in diff.stdout.split(b"\0") if p]
    raw_args = args.changed_paths or []
    if len(raw_args) == 1:
        token = raw_args[0]
        if token.startswith("@"):
            return _read_paths_file(token[1:])
        if os.path.isabs(token):
            return _read_paths_file(token)
        try:
            klass = tier.classify(token, tier.load_map())[0]
        except tier.PortableNameError:
            return list(raw_args)
        if klass == "WALL-FOUNDER":
            return list(raw_args)
        if os.path.isfile(token) and not _is_git_tracked(args.repo, token):
            ext = os.path.splitext(token)[1].lower()
            if ext in (".txt", ".paths", ".lst", ".list", ".changes", "") or klass == "UNKNOWN":
                return _read_paths_file(token)
    return list(raw_args)


def _expand_expected_models(values):
    models = []
    for item in values or ():
        for part in item.split(","):
            stripped = part.strip()
            if not stripped:
                raise VerificationError("INVALID_EXPECTED_MODEL", "empty entry in --expected-model")
            models.append(stripped)
    return models


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--reviewer-id", required=True)
    ap.add_argument("--maker-id", required=True)
    ap.add_argument("--orchestrator-id", required=True)
    ap.add_argument("--expected-model", action="append", required=True)
    ap.add_argument("--head", required=True)
    source = ap.add_mutually_exclusive_group(required=True)
    source.add_argument("--changed-paths", nargs="+")
    source.add_argument("--changed-paths-file")
    source.add_argument("--base")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    try:
        expected = _expand_expected_models(args.expected_model)
        changed = _resolve_changed_paths(args)
        receipt = verify_reviewer_model(
            transcript_path=args.transcript,
            reviewer_id=args.reviewer_id,
            maker_id=args.maker_id,
            orchestrator_id=args.orchestrator_id,
            expected_models=expected,
            head=args.head,
            changed_paths=changed,
        )
    except VerificationError as exc:
        if args.json:
            print(json.dumps({"verdict": "REJECTED", "reason_code": exc.code, "reason": exc.message}, sort_keys=True, indent=2))
        print(f"REJECTED: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(receipt, sort_keys=True, indent=2))
    else:
        for key in ("verdict", "head", "observed_model", "model_steps", "transcript_sha256", "reviewer_id", "scope_class"):
            print(f"{key}: {receipt[key]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
