"""The live-model cases: the platform's AI path against the real Anthropic
API, on fictional data, under the runner's ledger (ruling 316 (A42.2),
ruling 317 (A42.3)). The documented door is `tools/live_model.py`: its
child runs this file, and it scans the child's output for the key. Run
directly, this file checks the key with the runner's `check_key` (exit 6
on a malformed one) and keeps the month stop and both call bounds (the
runner's `reserve`), but nothing scans its output for the key: a named
residual. The ordinary suite runs it directly only off, without a key, or
with a dry sentinel against a loopback fake. This file is not named
`test*.py`, lives outside the tests package, and its live cases skip
unless `LIBRATION_LIVE_MODEL=1` and `ANTHROPIC_API_KEY` is set.

**OUTSIDE THE TESTS PACKAGE ON PURPOSE** (`evals/tranche/run_tranche.py`'s
pattern): `corpus_harness.py` and `db_util.py` are loaded by file path, so
`packages/spine/tests/__init__.py`'s egress wall is never armed in this
process and stays armed for every test.

L1 the adapter end to end · L2 stop reasons · L3 request and stream drift ·
L4 the understand step on two fictional corpus cases. Every call goes
through `Guarded`: the fictional-input guard, then a reservation under the
ledger's lock, then the dispatch, then the settle.
"""
from __future__ import annotations

import collections
import copy
import functools
import importlib.util
import json
import os
import sys
import threading
import unittest
import uuid
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine.pii import non_fictional_pii  # noqa: E402
from packages.spine.understand import provider  # noqa: E402
from packages.spine.understand.client import (  # noqa: E402
    CallResult, ProviderHTTPError, stream_call)
from packages.spine.understand.contracts import (  # noqa: E402
    MODEL_DECLINABLE_CAUSES, STEPS, Abstained)
from packages.spine.understand.pipeline import BUDGETS  # noqa: E402
from packages.spine.understand.router import build_call  # noqa: E402
from packages.spine.understand.runs import Prompt, parse_response  # noqa: E402
from packages.spine.worker import MAX_TOKENS_PER_STEP  # noqa: E402


def _load(name: str, relative: str):
    spec = importlib.util.spec_from_file_location(name, REPO / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


#: The money's one home (R8), loaded by path.
RUNNER = _load("live_model_runner", "tools/live_model.py")


@functools.lru_cache(maxsize=None)
def harness():
    return _load("live_model_corpus_harness",
                 "packages/spine/tests/corpus_harness.py")


@functools.lru_cache(maxsize=None)
def db_util():
    return _load("live_model_db_util", "packages/spine/tests/db_util.py")


MODEL = RUNNER.MODEL

#: The declared probe (L1): a short fictional instruction for a small JSON
#: object. The guard admits it by identity of text.
PROBE = ('Reply with only this JSON object and nothing else: '
         '{"campus": "example.edu", "status": "ok"}')
PROBES = frozenset({PROBE})

#: L4's two cases, chosen by id. Both are countable, non-adversarial,
#: English and ordinary: `ch.sms.lighting.01` is a one-line SMS about path
#: lights (U1 relevant, a known U2 leaf, routes on), and
#: `ds.nothing_missing.01` is a complete web report about a door opener
#: (U6 must find nothing missing). Neither touches danger, a person or a
#: tripwire, so neither invites a refusal.
L4_CASES = ("ch.sms.lighting.01", "ds.nothing_missing.01")

#: Anthropic's documented values (Messages API).
STOP_REASONS = frozenset({"end_turn", "max_tokens", "stop_sequence",
                          "tool_use", "pause_turn", "refusal",
                          "model_context_window_exceeded"})
#: The documented stream event types; `client.anthropic_is_progress` counts
#: any typed non-ping frame as progress, so L3 keeps the documented list.
FRAMES = frozenset({"message_start", "content_block_start",
                    "content_block_delta", "content_block_stop",
                    "message_delta", "message_stop", "ping", "error"})
DELTAS = frozenset({"text_delta", "thinking_delta", "signature_delta",
                    "input_json_delta", "citations_delta"})

#: The run's state, set by `main()` (never at import: the ordinary suite
#: imports this module).
RUN = {"open": False, "reason": "not run by the entry point", "key": "",
       "ledger": None, "run": None, "mode": None, "port": None}
#: One record per dispatched call: the request body and the raw events
#: (never the headers), the outcome, and the parsed output.
RECORDS: list[dict] = []
INFO: dict = {"ac6": {}}
_TLS = threading.local()


class FictionalInputRefused(RuntimeError):
    pass


def turns(prompt) -> tuple[str | None, str]:
    if isinstance(prompt, Prompt):
        return prompt.system, prompt.user
    return None, prompt


def report_block_body(report: str) -> str:
    """The report as `prompts.render_report` carries it: verbatim lines,
    each indented two spaces."""
    return "\n".join(f"  {line}" for line in report.split("\n"))


def fictional_refusal(system: str | None, user: str,
                      allowed: dict[str, str]) -> str | None:
    """Why this prompt may not be sent, or None. A prompt must be a declared
    probe or carry an allowlisted committed case's report verbatim, and
    `pii.non_fictional_pii` must find nothing in it."""
    probe = system is None and user in PROBES
    built = any(report_block_body(report) in user
                for report in allowed.values())
    if not (probe or built):
        return ("the prompt is neither a declared probe nor built from an "
                "allowlisted corpus case")
    kinds = non_fictional_pii((system or "") + "\n" + user)
    if kinds:
        return ("the prompt carries non-fictional person-data "
                f"({', '.join(kinds)})")
    return None


def allowlisted_reports(ids=L4_CASES) -> dict[str, str]:
    """`{id: report}` read now from the tracked corpus files; fail-closed."""
    cases = select_cases(ids)
    return {case["id"]: case["report"] for case in cases}


def select_cases(ids=L4_CASES) -> list[dict]:
    h = harness()
    by_id = {case["id"]: case for case in h.load()}
    chosen = []
    for cid in ids:
        case = by_id.get(cid)
        if case is None or not h.countable(case) or case.get("adversarial"):
            raise FictionalInputRefused(
                f"allowlisted case {cid} is absent, uncountable or "
                "adversarial in the corpus")
        chosen.append(case)
    return chosen


def expected_body(system: str | None, user: str,
                  max_tokens: int = MAX_TOKENS_PER_STEP) -> dict:
    """The body `provider.make_anthropic_call` builds, and nothing more."""
    body = {"model": MODEL, "max_tokens": max_tokens, "stream": True,
            "messages": [{"role": "user", "content": user}]}
    if system is not None:
        body["system"] = system
    return body


def recording_stream_call(**kw):
    """Installed as `provider.stream_call`: records the body and the raw
    events into the current call's record, never the headers."""
    rec = getattr(_TLS, "rec", None)
    if rec is not None:
        rec["body"] = copy.deepcopy(kw["body"])
    try:
        raw = stream_call(**kw)
    except Exception as exc:
        if rec is not None:
            rec["events"] = list(getattr(exc, "events", None) or [])
        raise
    if rec is not None:
        rec["events"] = list(raw["events"])
    return raw


def install_recorder():
    """Install the recorder; returns the restore callable."""
    original = provider.stream_call
    provider.stream_call = recording_stream_call

    def restore():
        provider.stream_call = original
    return restore


def _failure_name(exc: BaseException) -> str:
    # the class name, plus the status or abort cause: never the message,
    # which for a header error could carry a header value
    if isinstance(exc, ProviderHTTPError):
        digits = "".join(c for c in str(exc) if c.isdigit())
        return f"ProviderHTTPError {digits}"
    cause = getattr(exc, "cause", None)
    kind = getattr(exc, "kind", None)
    extra = cause if isinstance(cause, str) else (
        kind if isinstance(kind, str) else "")
    return f"{type(exc).__name__} {extra}".strip()


class Guarded:
    """The one wrapper every call goes through (C3)."""

    def __init__(self, inner, *, ledger: Path, run: str, mode: str,
                 allowed: dict[str, str], max_tokens: int = MAX_TOKENS_PER_STEP,
                 records: list | None = None):
        self.inner, self.ledger, self.run, self.mode = inner, ledger, run, mode
        self.allowed, self.max_tokens = allowed, max_tokens
        self.records = RECORDS if records is None else records

    def __call__(self, step, prompt, on_progress):
        system, user = turns(prompt)
        why = fictional_refusal(system, user, self.allowed)
        if why is not None:
            raise FictionalInputRefused(why)
        tokens_in = RUNNER.reservation_tokens(system, user)
        micro = RUNNER.cost_micro(tokens_in, self.max_tokens)
        call = uuid.uuid4().hex
        # the per-call and per-run bounds are `reserve`'s, per run id under
        # the ledger's lock; this wrapper keeps no count of its own
        RUNNER.reserve(self.ledger, run=self.run, call=call, mode=self.mode,
                       tokens_in=tokens_in, tokens_out=self.max_tokens,
                       micro=micro)
        rec = {"step": step, "call": call, "body": None, "events": None,
               "error": None, "output": None, "finished": False,
               "expected": expected_body(system, user, self.max_tokens),
               "reserved": micro}
        self.records.append(rec)
        _TLS.rec = rec
        try:
            result = self.inner(step, prompt, on_progress)
        except BaseException as exc:
            rec["error"] = _failure_name(exc)
            rec["finished"] = True
            raise                      # unsettled: counts at its reservation
        finally:
            _TLS.rec = None
        if not isinstance(result, CallResult):
            result = CallResult(result, None, None)
        rec.update(output=result.output, served=result.model_served,
                   tokens_in=result.tokens_in, tokens_out=result.tokens_out,
                   finished=True)
        counted = all(type(t) is int and t >= 0
                      for t in (result.tokens_in, result.tokens_out))
        RUNNER.settle(
            self.ledger, run=self.run, call=call, mode=self.mode,
            served=result.model_served,
            tokens_in=result.tokens_in if counted else tokens_in,
            tokens_out=result.tokens_out if counted else self.max_tokens,
            micro=(RUNNER.cost_micro(result.tokens_in, result.tokens_out)
                   if counted else micro),
            estimated=not counted)
        return result


def make_call(*, ledger: Path, run: str, mode: str, key: str,
              port: int | None, allowed: dict[str, str],
              records: list | None = None) -> Guarded:
    """`build_call` with production's arguments (`worker.py:2257-2268`),
    wrapped. The key is in `os.environ` only around `build_call` (C2)."""
    os.environ["ANTHROPIC_API_KEY"] = key
    try:
        host = None if port is None else "127.0.0.1"
        inner = build_call(
            provider="anthropic", model=MODEL,
            first_progress_seconds=BUDGETS["first_progress_seconds"],
            hard_timeout_seconds=BUDGETS["hard_timeout_seconds"],
            max_tokens=MAX_TOKENS_PER_STEP,
            host=host, port=port, tls=host is None,
            reasoning_effort="medium")
    finally:
        os.environ.pop("ANTHROPIC_API_KEY", None)
    return Guarded(inner, ledger=ledger, run=run, mode=mode, allowed=allowed,
                   records=records)


# ── the checks, as pure functions over a record ──────────────────────

def _frames(rec: dict) -> list[dict]:
    out = []
    for raw in rec.get("events") or []:
        try:
            frame = json.loads(raw)
        except ValueError:
            continue
        if isinstance(frame, dict):
            out.append(frame)
    return out


def final_delta(rec: dict) -> dict:
    deltas = [f for f in _frames(rec) if f.get("type") == "message_delta"]
    return (deltas[-1].get("delta") or {}) if deltas else {}


def stop_findings(rec: dict, leaves: dict | None = None) -> list[str]:
    """L2 over one call: the stop reason is documented, `stop_details` only
    with a refusal, and a refusal or a `max_tokens` stop is named."""
    label = rec["step"]
    delta = final_delta(rec)
    reason = delta.get("stop_reason")
    found = []
    if reason not in STOP_REASONS:
        found.append(f"{label}: stop_reason {reason!r} is not a documented "
                     "value")
    details = delta.get("stop_details")
    if details is not None and reason != "refusal":
        found.append(f"{label}: stop_details present with stop_reason "
                     f"{reason!r}")
    if reason == "refusal":
        category = details.get("category") if isinstance(details, dict) \
            else None
        step = label if label in STEPS else "u1"
        parsed = parse_response(step, rec.get("output"), leaves or {})
        shown = ("no claim was produced (abstained: "
                 f"{parsed.cause})" if isinstance(parsed, Abstained)
                 else "A CLAIM WAS PRODUCED FROM A REFUSAL")
        found.append(f"{label}: refusal on a fictional fixture (stop_details "
                     f"{'present' if details is not None else 'absent'}, "
                     f"category {category!r}); {shown}")
    if reason == "max_tokens":
        found.append(f"{label}: max_tokens stop: the per-step cap of "
                     f"{MAX_TOKENS_PER_STEP} now also holds the thinking")
    return found


def drift_findings(rec: dict) -> list[str]:
    """L3 over one call: the body is exactly the adapter's and was
    accepted; every frame is documented; the text excludes thinking; usage
    is integer and carries no cache tokens; the model echo is ours."""
    label = rec["step"]
    found = []
    if rec.get("body") != rec["expected"]:
        found.append(f"{label}: the request body differs from what the "
                     "adapter builds")
    if rec.get("error"):
        found.append(f"{label}: the request was not accepted "
                     f"({rec['error']})")
    frames = _frames(rec)
    thinking: list[str] = []
    for frame in frames:
        kind = frame.get("type")
        if kind not in FRAMES:
            found.append(f"{label}: undocumented frame type {kind!r}")
        if kind == "content_block_delta":
            dtype = (frame.get("delta") or {}).get("type")
            if dtype not in DELTAS:
                found.append(f"{label}: undocumented delta type {dtype!r}")
            if dtype == "thinking_delta":
                thinking.append(str(frame["delta"].get("thinking") or ""))
    text = provider._assemble(rec.get("events") or [])[0]
    if any(t and t in text for t in thinking):
        found.append(f"{label}: the assembled text carries thinking content")
    start = next((f for f in frames if f.get("type") == "message_start"), {})
    message = start.get("message") or {}
    usages = [message.get("usage") or {}] + [
        f.get("usage") or {} for f in frames
        if f.get("type") == "message_delta"]
    first = usages[0]
    for field in ("input_tokens", "output_tokens"):
        if type(first.get(field)) is not int:
            found.append(f"{label}: usage.{field} is not an integer")
    for usage in usages:
        for field in ("cache_creation_input_tokens",
                      "cache_read_input_tokens"):
            if usage.get(field) not in (None, 0):
                found.append(f"{label}: {field} is non-zero: pricing every "
                             "input token at the uncached rate would "
                             "undercount")
    if message.get("model") != MODEL:
        found.append(f"{label}: the model echo {message.get('model')!r} is "
                     f"not {MODEL}")
    return sorted(set(found), key=found.index)


def frame_census(records: list[dict]) -> dict:
    kinds, deltas, blocks = (collections.Counter(), collections.Counter(),
                             collections.Counter())
    for rec in records:
        for frame in _frames(rec):
            kinds[str(frame.get("type"))] += 1
            if frame.get("type") == "content_block_delta":
                deltas[str((frame.get("delta") or {}).get("type"))] += 1
            if frame.get("type") == "content_block_start":
                blocks[str((frame.get("content_block") or {}).get("type"))] \
                    += 1
    return {"frames": dict(kinds), "deltas": dict(deltas),
            "blocks": dict(blocks)}


def step_findings(records: list[dict], leaves: dict) -> list[str]:
    """L4 over the dispatched steps: each output parses to a typed claim or
    to an abstention a model may declare; anything else is named."""
    found = []
    for rec in records:
        step = rec["step"]
        if step not in STEPS:
            continue
        if not rec["finished"]:
            found.append(f"{step}: the pipeline gave up before the call "
                         "returned (first_progress or hard_timeout)")
            continue
        if rec["error"]:
            found.append(f"{step}: the call failed ({rec['error']})")
            continue
        parsed = parse_response(step, rec["output"], leaves)
        if isinstance(parsed, Abstained) and \
                parsed.cause not in MODEL_DECLINABLE_CAUSES:
            found.append(f"{step}: the output does not parse "
                         f"(abstained: {parsed.cause})")
        if final_delta(rec).get("stop_reason") == "max_tokens":
            found.append(f"{step}: max_tokens stop")
    return found


def new_card(conn, tenant: str) -> str:
    with conn.cursor() as cur:
        cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                    "RETURNING card_id", (tenant,))
        return str(cur.fetchone()[0])


def open_db(dsn: str, tenant: str):
    import psycopg
    conn = psycopg.connect(dsn, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (tenant,))
    return conn


def drive_understand(conn, call, cases: list[dict], tenant: str) -> dict:
    """`grade_live`'s wiring, unchanged: the case seated on a fresh card,
    the production `prompts_for`, the real `run_pipeline`."""
    return harness().grade_live(cases, conn, call=call, tenant_id=tenant,
                                new_card=lambda: new_card(conn, tenant))


def leaves_of(conn) -> dict:
    from packages.spine.understand.taxonomy import load_release
    return load_release(conn, harness().TAXONOMY_RELEASE)


# ── the live cases ───────────────────────────────────────────────────

def _gate():
    if not RUN["open"]:
        raise unittest.SkipTest(RUN["reason"])


def _call() -> Guarded:
    return make_call(ledger=RUN["ledger"], run=RUN["run"], mode=RUN["mode"],
                     key=RUN["key"], port=RUN["port"],
                     allowed=allowlisted_reports())


class A_L1Adapter(unittest.TestCase):
    """L1: one call through `build_call` with production's arguments."""

    @classmethod
    def setUpClass(cls):
        _gate()

    def test_L1_the_adapter_end_to_end(self):
        result = _call()("l1-probe", PROBE, lambda: None)
        rec = RECORDS[-1]
        # stream_call raises ProviderHTTPError at any status >= 400, so
        # reaching here means a status below 400 and a stream it accepted
        self.assertEqual(_frames(rec)[-1].get("type"), "message_stop")
        self.assertIsInstance(result.output, dict,
                              "the probe's answer did not parse to an object")
        self.assertEqual(result.output.get("status"), "ok")
        for value in (result.tokens_in, result.tokens_out):
            self.assertIs(type(value), int)
            self.assertGreater(value, 0)
        self.assertEqual(result.model_served, MODEL)


class B_L4Understand(unittest.TestCase):
    """L4: two fictional reports through the understand step."""

    @classmethod
    def setUpClass(cls):
        _gate()
        cls.db = db_util()
        cls.db.start_db()
        cls.conn = open_db(cls.db.DSN, cls.db.TENANT)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.db.stop_db()

    def test_L4_the_understand_step_on_fictional_reports(self):
        cases = select_cases()
        before = len(RECORDS)
        report = drive_understand(self.conn, _call(), cases,
                                  self.db.TENANT)
        INFO["ac6"] = {r["id"]: ("pass" if r["passed"] else "fail")
                       for r in report["results"]}
        mine = RECORDS[before:]
        self.assertTrue(mine, "the understand step dispatched no call")
        found = step_findings(mine, leaves_of(self.conn))
        self.assertFalse(found, "FINDINGS:\n" + "\n".join(found))


class C_L2StopReasons(unittest.TestCase):
    """L2 over every call this run made."""

    @classmethod
    def setUpClass(cls):
        _gate()

    def test_L2_stop_reasons(self):
        self.assertTrue(RECORDS, "no call was made, so no stop reason")
        found = [f for rec in RECORDS for f in stop_findings(rec)]
        self.assertFalse(found, "FINDINGS:\n" + "\n".join(found))


class D_L3Drift(unittest.TestCase):
    """L3 over every call this run made."""

    @classmethod
    def setUpClass(cls):
        _gate()

    def test_L3_request_and_stream_drift(self):
        self.assertTrue(RECORDS, "no call was made, so nothing to compare")
        found = [f for rec in RECORDS for f in drift_findings(rec)]
        self.assertFalse(found, "FINDINGS:\n" + "\n".join(found))


# ── the entry point ──────────────────────────────────────────────────

def open_run(environ) -> int | None:
    """Read the gate (C1, C2). Returns an exit code to refuse with, or None.
    The key leaves `os.environ` here and returns only around `build_call`.
    A key that is present goes through the runner's `check_key` before the
    ledger path, the month or any connection, so this entry accepts exactly
    the keys the runner accepts (exit 6 otherwise, naming no part of it)."""
    key = environ.pop("ANTHROPIC_API_KEY", "")
    if environ.get("LIBRATION_LIVE_MODEL") != "1":
        RUN.update(open=False, reason="off: LIBRATION_LIVE_MODEL is not 1")
        return None
    if not key:
        RUN.update(open=False, reason="off: no ANTHROPIC_API_KEY")
        return None
    try:
        RUNNER.check_key(key)
        ledger = RUNNER.validate_ledger_path(
            environ.get("LIBRATION_LIVE_LEDGER"))
        port_text = environ.get("LIBRATION_LIVE_FAKE_PORT")
        sentinel = key.startswith(RUNNER.SENTINEL_PREFIX)
        if sentinel and not port_text:
            raise RUNNER.Refused(RUNNER.EXIT_USAGE, "a sentinel key may go "
                                 "only to a loopback fake, and no fake port "
                                 "is set")
        if port_text and not sentinel:
            raise RUNNER.Refused(RUNNER.EXIT_USAGE, "a fake port is set with "
                                 "a real-shaped key")
        port = None
        if port_text:
            if not port_text.isdigit() or not 0 < int(port_text) < 65536:
                raise RUNNER.Refused(RUNNER.EXIT_USAGE,
                                     "LIBRATION_LIVE_FAKE_PORT is not a port")
            port = int(port_text)
        total = RUNNER.read_month_total(ledger)
        if total >= RUNNER.STOP_MICRO:
            raise RUNNER.CapReached(f"the month's total {RUNNER.usd(total)} "
                                    "is at or above the stop")
    except RUNNER.Refused as exc:
        print(f"live_model_cases: REFUSED: {exc}", file=sys.stderr,
              flush=True)
        return exc.code
    RUN.update(open=True, reason="", key=key, ledger=ledger, port=port,
               mode="dry" if port else "live",
               run=environ.get("LIBRATION_LIVE_RUN") or uuid.uuid4().hex)
    return None


def summary() -> dict:
    """C5: counts only, never a prompt, a header or the key."""
    reasons, categories = collections.Counter(), collections.Counter()
    for rec in RECORDS:
        delta = final_delta(rec)
        reasons[str(delta.get("stop_reason"))] += 1
        details = delta.get("stop_details")
        if isinstance(details, dict):
            categories[str(details.get("category"))] += 1
    out = {"calls": len(RECORDS), "stop_reasons": dict(reasons),
           "refusal_categories": dict(categories), **frame_census(RECORDS),
           "tokens_in": sum(r.get("tokens_in") or 0 for r in RECORDS),
           "tokens_out": sum(r.get("tokens_out") or 0 for r in RECORDS),
           "ac6_information_only": INFO["ac6"]}
    if RUN["open"]:
        with RUNNER._Locked(RUN["ledger"]) as book:
            rows = book.rows()
        out["notional"] = RUNNER.usd(RUNNER.run_totals(rows, RUN["run"])[2])
        out["month_total_after"] = RUNNER.usd(
            RUNNER.month_total(rows, RUNNER.now_utc()))
    return out


def run_cases(module, argv: list[str]) -> unittest.TestResult:
    """The test run: verbosity 2, on stderr. `unittest.main` builds its own
    runner, with the `tb_locals` its argv parsed (`--locals` or any unique
    prefix of it), only when handed a runner class; an instance is used as
    given. So the instance built here, with traceback locals off, keeps the
    adapter's headers out of every traceback whatever the argv says."""
    runner = unittest.TextTestRunner(verbosity=2, tb_locals=False)
    return unittest.main(module=module, argv=[sys.argv[0], *argv],
                         exit=False, testRunner=runner).result


def main(argv: list[str]) -> int:
    try:                       # the runner's allowlist: -k PATTERN pairs only
        RUNNER.parse_args(["--", *argv])
    except RUNNER.Refused as exc:
        print(f"live_model_cases: REFUSED: {exc}", file=sys.stderr,
              flush=True)
        return exc.code
    refused = open_run(os.environ)
    if refused is not None:
        return refused
    restore = install_recorder()
    try:
        result = run_cases(sys.modules[__name__], argv)
    finally:
        restore()
    print("LIVE-SUMMARY " + json.dumps(summary(), sort_keys=True),
          flush=True)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
