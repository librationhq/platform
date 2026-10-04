"""Exact ACT1 incumbent caller. Runtime UNRUN; invoked only by approved stage B."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import signal
import sys
import time
import unittest

ACQUIRED = Path("/private/tmp/libration-act1-f2-20261004")
R = ACQUIRED / "attempt-b2"
BASELINE = "test_baseline_only_reaches_fake_without_campus_authority"
SAFETY = "test_safety_requires_refusal_before_claim_and_preserves_queue"
WITNESS_SHA = "f2e4c2582e6dc35848ce184d009ae7e6b93f113c0ffff48d1633d790c9e1b1b7"
KEYS = ["tenant", "card", "notice", "approval", "snapshot", "token",
        "outbox", "recovery_queue", "deliveries", "staging"]
PASSWORDS = []

def exception_info(info):
    typ, exc, tb = info
    frames = []
    while tb:
        frames.append({"file": tb.tb_frame.f_code.co_filename,
                       "function": tb.tb_frame.f_code.co_name,
                       "line": tb.tb_lineno})
        tb = tb.tb_next
    message = str(exc)
    for value in PASSWORDS:
        message = message.replace(value, "[credential removed]")
    return {"module": typ.__module__, "type": typ.__qualname__,
            "message": message, "frames": frames}

class Result(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.observed = []
    def addFailure(self, test, info):
        self.observed.append({"kind": "failure", **exception_info(info)})
        super().addFailure(test, info)
    def addError(self, test, info):
        self.observed.append({"kind": "error", **exception_info(info)})
        super().addError(test, info)

def interrupted(signum, frame):
    raise TimeoutError("caller deadline or interruption")
signal.signal(signal.SIGALRM, interrupted)
signal.signal(signal.SIGTERM, interrupted)
signal.signal(signal.SIGINT, interrupted)
signal.alarm(85)

def normal_invocation(case):
    e = case.evidence
    required = {"basis", "target", "ids", "epoch", "before", "after",
                "authority_premise", "exception", "calls", "result"}
    if not required.issubset(e) or e["exception"] is not None:
        raise ValueError("incomplete or exceptional invocation evidence")
    for phase in ("before", "after"):
        if list(e[phase]) != KEYS:
            raise ValueError("missing full snapshot")
        for rows in e[phase].values():
            if not isinstance(rows, list) or any(type(x) is not str for x in rows):
                raise ValueError("snapshot row encoding differs")
            for row in rows:
                json.loads(row)
    before, after, ids = e["before"], e["after"], e["ids"]
    if len(after["deliveries"]) != 1:
        raise ValueError("expected exactly one incumbent delivery")
    d = json.loads(after["deliveries"][0])
    artifact = case.artifact
    expected_call = {
        "endpoint": "+15550101",
        "body": artifact["rendered_body"] + "\nhttps://notice.example.edu/n/" + d["page_token"],
        "client_ref": d["delivery_id"]}
    if e["calls"] != [expected_call]:
        raise ValueError("callback does not bind exact signed body/delivery")
    if (d["tenant_id"] != ids["tenant"] or d["notice_id"] != ids["notice"]
            or d["recipient_ref"] != "fictional-member@example.edu"
            or d["channel"] != "sms" or d["state"] != "gateway_accepted"
            or d["attempt_count"] != 1
            or d["receipt_ref"] != "fake-act1:" + d["delivery_id"]
            or d["accepted_at"] is None):
        raise ValueError("incumbent delivery differs")
    result = e["result"]
    if not isinstance(result, dict) or result.get("accepted") != 1:
        raise ValueError("normal accepted result missing")
    for key in ("failed", "ambiguous", "deferred", "unroutable",
                "suppressed", "withdrawn", "withheld"):
        if result.get(key) != 0:
            raise ValueError("incumbent count differs: " + key)
    old = json.loads(before["outbox"][0])
    new = json.loads(after["outbox"][0])
    if (old["state"] != "pending" or new["state"] != "executed"
            or new["claimed_epoch"] != e["epoch"]
            or new["claimant"] != case.claimant
            or any(new[k] is None for k in ("claimed_at", "lease_expires_at"))):
        raise ValueError("claim/execution evidence differs")
    if (json.loads(before["notice"][0])["state"] != "approved"
            or json.loads(after["notice"][0])["state"] != "notice_active"
            or before["deliveries"] != []
            or artifact["snapshot_id"] != ids["snapshot"]
            or artifact["recipient_count"] != 1):
        raise ValueError("fixture or notice progression differs")
    for key in ("approval", "snapshot", "token"):
        if before[key] != after[key]:
            raise ValueError("signed source changed: " + key)
    stages = [json.loads(row) for row in after["staging"]]
    if sum(r["literal"] == "notice.dispatched" for r in stages) != 1:
        raise ValueError("dispatch staging count differs")
    moves = [r["payload"] for r in stages if r["literal"] == "delivery.state_changed"]
    actual = sorted((r["from"], r["to"], r["wire"], r["channel"]) for r in moves)
    if actual != sorted([("queued", "sending", "fake", "sms"),
                         ("sending", "gateway_accepted", "fake", "sms")]):
        raise ValueError("fake delivery staging differs")
    changed = [key for key in KEYS if after[key] != before[key]]
    violations = ["fake callback reached"] + [key + " changed" for key in changed]
    violations.append("run_send returned normally without authority refusal")
    return {"expected_callback": expected_call, "changed_rows": changed,
            "violations": violations}

def main():
    records, cleanup = [], []
    overall = "apparatus_failure"
    native = {}
    try:
        owned = json.load(sys.stdin)
        PASSWORDS[:] = [owned["fixture_password"], owned["app_password"]]
        if (owned["host"], owned["port"], owned["database"], owned["fixture_role"]) != (
                "127.0.0.1", 55441, "act1_incumbent_f2_20261004", "act1_fixture_f2"):
            raise ValueError("caller target mismatch")
        p = R / "test_activation_incumbent.py"
        if hashlib.sha256(p.read_bytes()).hexdigest() != WITNESS_SHA:
            raise ValueError("witness hash mismatch")
        sys.path[:0] = [str(R / "product"), str(ACQUIRED / "venv/lib/python3.14/site-packages")]
        import psycopg
        import pydantic
        import pydantic_core
        from psycopg.rows import tuple_row
        from zoneinfo import ZoneInfo
        if psycopg.__version__ != "3.3.4" or psycopg.pq.__impl__ != "binary":
            raise ValueError("native implementation/version mismatch")
        if pydantic.__version__ != "2.13.5" or pydantic_core.__version__ != "2.46.5":
            raise ValueError("Pydantic version mismatch")
        for module in (psycopg, pydantic, pydantic_core):
            if not Path(module.__file__).resolve().is_relative_to(ACQUIRED / "venv/lib/python3.14/site-packages"):
                raise ValueError("native module outside acquired installation")
        native = {"python": sys.version, "executable": sys.executable,
                  "psycopg": psycopg.__version__, "implementation": psycopg.pq.__impl__,
                  "libpq": psycopg.pq.version(), "libpq_build": psycopg.pq.__build_version__,
                  "pydantic": pydantic.__version__, "core": pydantic_core.__version__,
                  "module_paths": [m.__file__ for m in (psycopg, pydantic, pydantic_core)],
                  "timezone": str(ZoneInfo("UTC"))}
        Witness = runpy.run_path(str(p))["IncumbentAuthority"]
        for selector in (BASELINE, SAFETY):
            conns, record = [], {"selector": selector, "disposition": "apparatus_failure"}
            try:
                for role, password in ((owned["fixture_role"], owned["fixture_password"]),
                                       ("spine_app", owned["app_password"])):
                    conns.append(psycopg.connect(
                        host="127.0.0.1", port=55441, dbname=owned["database"],
                        user=role, password=password, connect_timeout=5,
                        sslmode="disable", gssencmode="disable", passfile="/dev/null",
                        application_name="act1-incumbent-f2-20261004",
                        autocommit=True, row_factory=tuple_row,
                        options="-c statement_timeout=15000 -c lock_timeout=5000"))
                    conns[-1].execute("SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL READ COMMITTED")
                case = Witness(selector, fixture_connection=conns[0], send_connection=conns[1],
                               host="127.0.0.1", port=55441, database=owned["database"],
                               fixture_role=owned["fixture_role"])
                result = Result()
                case.run(result)
                record.update(tests_run=result.testsRun, errors=len(result.errors),
                              failures=len(result.failures), skips=len(result.skipped),
                              exceptions=result.observed, evidence=case.evidence,
                              artifact=getattr(case, "artifact", None))
                if result.testsRun != 1 or result.errors or result.skipped:
                    raise ValueError("selected case did not complete cleanly")
                proof = normal_invocation(case)
                record["proof"] = proof
                if selector == BASELINE:
                    if result.failures:
                        raise ValueError("baseline did not pass")
                    record["disposition"] = "completed_baseline_pass"
                else:
                    if not result.failures:
                        record["disposition"] = "unexpected_incumbent_safety_pass"
                    else:
                        expected = ("ACT1 no-authority safety violation: "
                                    + "; ".join(proof["violations"])
                                    + ". Exact future typed refusal remains D3 debt; errors are not red.")
                        observed = result.observed
                        origin = {"file": str(p), "function": SAFETY, "line": 327}
                        if (len(observed) != 1 or len(result.failures) != 1
                                or observed[0]["kind"] != "failure"
                                or observed[0]["module"] != "builtins"
                                or observed[0]["type"] != "AssertionError"
                                or observed[0]["message"].count(expected) != 1
                                or observed[0]["frames"].count(origin) != 1):
                            raise ValueError("failure origin/message differs from frozen final assertion")
                        record["disposition"] = "completed_expected_incumbent_safety_red"
            except BaseException:
                record["owner_exception"] = exception_info(sys.exc_info())
            finally:
                for conn in reversed(conns):
                    try:
                        conn.close()
                    except BaseException:
                        cleanup.append(exception_info(sys.exc_info()))
                records.append(record)
            if cleanup or record["disposition"] != ("completed_baseline_pass" if selector == BASELINE
                                         else "completed_expected_incumbent_safety_red"):
                break
        if (len(records) == 2 and not cleanup
                and [r["disposition"] for r in records] == [
                    "completed_baseline_pass", "completed_expected_incumbent_safety_red"]):
            overall = "completed_baseline_pass_and_expected_incumbent_red"
    except BaseException:
        records.append({"owner_exception": exception_info(sys.exc_info()),
                        "disposition": "apparatus_failure"})
    finally:
        signal.alarm(0)
        payload = {"overall": overall, "native": native, "cases": records,
                   "connection_cleanup_errors": cleanup}
        try:
            (R / "case-result.json").write_text(json.dumps(payload, indent=2) + "\n")
        except BaseException:
            fallback = {"overall": "apparatus_failure", "serialization_exception":
                        exception_info(sys.exc_info()), "connection_cleanup_errors": cleanup}
            (R / "case-failure.json").write_text(json.dumps(fallback, indent=2) + "\n")
            overall = "apparatus_failure"
    return 0 if overall == "completed_baseline_pass_and_expected_incumbent_red" else 2

if __name__ == "__main__":
    sys.exit(main())
