"""OpenAI-compatible native safety refusals (#2080): wire -> adapter -> provider -> pipeline.

Verifies end-to-end over real HTTP/1.1 chunked SSE streams (socketpair) that
OpenAI-compatible safety refusals (`choices[*].delta.refusal`,
`choices[*].message.refusal`, `finish_reason="content_filter"`,
`finish_reason="refusal"`) produce the exact same native-refusal semantics as
Anthropic's `stop_reason="refusal"`:
  - bare `Abstained(cause="refusal")` (`detail=None`, `failure_kind=None`);
  - untrusted refusal prose never leaks into sealed `ai_runs` envelopes;
  - `pipeline.run_pipeline` engages `overlay="engaged"` and `base="triage_review"`;
  - `understand.abstained` / `causes` carries `"refusal"` (for §5.1a(iii) rank-1 triage);
  - provider circuit breaker (`ProviderHealth`) treats native refusals as healthy
    answers rather than transport/output failures;
  - malformed wire values and empty/whitespace refusal fields never crash or
    false-positive, and untrusted model JSON cannot self-promote into `"refusal"`.

Fictional data only.
"""
from __future__ import annotations

from contextlib import ExitStack, contextmanager, nullcontext
from http.client import HTTPConnection
import json
import socket
import threading
import unittest
from unittest.mock import patch

from evals.tranche.pipeline_observation import reconcile_observation
from evals.tranche.refusal_attribution import refusal_attribution
from packages.spine.tests.own_work import noted_sleeps
from packages.spine.understand import client, pipeline, provider
from packages.spine.understand.client import (
    OPENAI_COMPAT, ProviderStreamError, StreamTruncated,
    openai_error_of, openai_is_progress,
)
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES
from packages.spine.understand.runs import _withhold_and_keep_prose

#: No test here is about a deadline: every stream ends by its own frames or by the server's close, so these seconds
#: only end a hang. The runner's are longer, so that the client ends a stuck call.
PATIENT = {"first_progress_seconds": 60.0, "hard_timeout_seconds": 60.0}
_RUNNER = {"first_progress_seconds": 120.0, "card_landing_seconds": 120.0, "hard_timeout_seconds": 120.0}

_HEAD = (
    b"HTTP/1.1 200 OK\r\n"
    b"Content-Type: text/event-stream\r\n"
    b"Transfer-Encoding: chunked\r\n\r\n"
)

_COMMON = {"rationale": "The example gallery latch sticks.", "confidence": 0.94}
_LAWFUL = {
    "u1": {**_COMMON, "campus_relevant": True, "emergency_like": False,
           "person_implicating": False},
    "u2": {**_COMMON, "leaf": "access.entrance"},
    "u3": {**_COMMON, "graph_release_ref": "example-graph",
           "candidates": [{"entity_ref": "example-gallery-door", "rank": 1,
                           "score": 0.96}]},
    "u4": {**_COMMON, "urgency": "routine", "safety_adjacent": False,
           "person_implicating": False},
    "u6": {**_COMMON, "drafted_question": None},
    "u7": {**_COMMON, "issue_description": "A gallery latch sticks."},
    "u8": {**_COMMON, "affected_entities": ["example-gallery-door"]},
}


def _chunk(payload: bytes) -> bytes:
    return b"%x\r\n%s\r\n" % (len(payload), payload)


def _sse_data(item: dict | str) -> bytes:
    body = item.encode("utf-8") if isinstance(item, str) else json.dumps(item).encode("utf-8")
    return _chunk(b"data: " + body + b"\n\n")


def _drain_http_request(peer: socket.socket) -> bytes:
    buf = b""
    while b"\r\n\r\n" not in buf:
        part = peer.recv(65536)
        if not part:
            return buf
        buf += part
    head, _, body = buf.partition(b"\r\n\r\n")
    want = 0
    for line in head.split(b"\r\n"):
        if line.lower().startswith(b"content-length:"):
            want = int(line.split(b":", 1)[1])
    while len(body) < want:
        part = peer.recv(65536)
        if not part:
            break
        body += part
    return body


@contextmanager
def _socketpair_http_server(respond):
    """Route HTTPConnection.connect over real POSIX socketpairs (sandbox-safe).

    `respond(peer, request_body)` writes raw HTTP/1.1 bytes to `peer`. Supports
    concurrent requests across parallel pipeline rounds.
    """
    threads: list[threading.Thread] = []
    lock = threading.Lock()
    previous_connect = HTTPConnection.connect

    def connect(connection):
        client_sock, peer_sock = socket.socketpair()
        client_sock.settimeout(connection.timeout)
        connection.sock = client_sock

        def serve():
            try:
                body = _drain_http_request(peer_sock)
                respond(peer_sock, body)
            except OSError:
                pass
            finally:
                try:
                    peer_sock.shutdown(socket.SHUT_WR)
                except OSError:
                    pass
                try:
                    peer_sock.close()
                except OSError:
                    pass

        t = threading.Thread(target=serve, daemon=True)
        with lock:
            threads.append(t)
        t.start()

    with patch.object(HTTPConnection, "connect", connect):
        try:
            yield
        finally:
            for t in threads:
                t.join(5.0)


def _write_sse_stream(peer: socket.socket, frames: list[dict | str], *, terminate: bool = True) -> None:
    peer.sendall(_HEAD)
    for frame in frames:
        peer.sendall(_sse_data(frame))
    if terminate:
        peer.sendall(b"0\r\n\r\n")


class _StubCardConn:
    """In-memory connection that runs real `_engage_native_refusal` SQL updates."""

    def __init__(self, *, base: str = "understanding", overlay: str = "none"):
        self.base = base
        self.overlay = overlay
        self.sealed_rows: dict[str, dict] = {}
        self.abstained_events: list[dict] = []

    @contextmanager
    def transaction(self):
        yield

    @contextmanager
    def cursor(self):
        yield _StubCardCursor(self)


class _StubCardCursor:
    def __init__(self, conn: _StubCardConn):
        self._conn = conn
        self._row = None

    def execute(self, sql: str, params=()):
        text = " ".join(sql.split())
        if text == "SELECT base,overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE":
            self._row = (self._conn.base, self._conn.overlay)
        elif text == "UPDATE spine.cards SET base=%s,overlay=%s WHERE tenant_id=%s AND card_id=%s":
            self._conn.base, self._conn.overlay = params[0], params[1]
            self._row = None
        else:
            raise AssertionError(f"unexpected SQL in stub conn: {text}")

    def fetchone(self):
        return self._row


def _run_pipeline_with_call(call, *, health: pipeline.ProviderHealth | None = None):
    conn = _StubCardConn(base="understanding", overlay="none")
    prompts = {step: f"STEP:{step} The example gallery latch sticks." for step in CLAIM_TYPES}

    def fake_record_step(c, *, step, response, leaves, tokens_in=None,
                         tokens_out=None, model_served=None, **kwargs):
        out = pipeline.parse_response(step, response, leaves)
        kept, withheld, prose = _withhold_and_keep_prose(out.model_dump(mode="json"))
        if withheld:
            kept["_prose_withheld"] = withheld
        c.sealed_rows[step] = {
            "body": kept,
            "prose": prose,
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "model_served": model_served,
        }
        if isinstance(out, Abstained):
            c.abstained_events.append({"step": step, "cause": out.cause})
        return f"example-run-{step}", out

    with ExitStack() as stack:
        for name, value in {
            "_card_lease": nullcontext(),
            "enter_understanding": None,
            "_seal_pipeline": None,
            "load_release": {"access.entrance": True},
            "campus_list": [("example-gallery-door", "Example Gallery Door")],
            "spend_ceiling_reached": False,
        }.items():
            stack.enter_context(patch.object(pipeline, name, return_value=value))
        stack.enter_context(patch.object(pipeline, "record_step", side_effect=fake_record_step))
        stack.enter_context(patch.dict(pipeline.BUDGETS, _RUNNER))
        stack.enter_context(patch.dict(pipeline.BREAKER, {"latency_to_open_ms": 120_000.0}))
        packet = pipeline.run_pipeline(
            conn, tenant_id="example-campus", card_id="example-gallery",
            call=call, prompts=prompts, input_refs=["report:1"],
            model_for=lambda _step: ("kimi-k3", "v1"),
            taxonomy_release="example-taxonomy", graph_release="example-graph",
            health=health,
        )
    return packet, conn


class _NothingSleeps(unittest.TestCase):
    """The windows here only end a hang, so a client that sleeps inside the provider's would not be felt."""

    def setUp(self):
        slept = self.enterContext(noted_sleeps())
        self.addCleanup(lambda: self.assertEqual(slept, [], "the product slept inside the provider's window"))


class OpenAIRefusalAdapterTest(_NothingSleeps):
    """Adapter predicates for OpenAI-compatible safety refusals and malformed wire shapes."""

    def test_delta_and_message_refusal_and_refusal_finish_reasons_count_as_progress(self):
        for frame in (
            {"choices": [{"index": 0, "delta": {"refusal": "I cannot assist."}}]},
            {"choices": [{"index": 0, "message": {"refusal": "I cannot assist."}}]},
            {"choices": [{"index": 0, "delta": {}, "finish_reason": "content_filter"}]},
            {"choices": [{"index": 0, "delta": {}, "finish_reason": "refusal"}]},
        ):
            raw = json.dumps(frame)
            with self.subTest(frame=raw):
                self.assertTrue(openai_is_progress(raw))
                self.assertIsNone(openai_error_of(raw))

    def test_empty_null_and_malformed_refusal_fields_never_crash_or_fake_progress(self):
        for frame in (
            {"choices": [{"index": 0, "delta": {"role": "assistant", "refusal": ""}}]},
            {"choices": [{"index": 0, "delta": {"role": "assistant", "refusal": "   "}}]},
            {"choices": [{"index": 0, "delta": {"refusal": "\n\t"}}]},
            {"choices": [{"index": 0, "delta": {"refusal": "\u200b\ufeff"}}]},
            {"choices": [{"index": 0, "delta": {"role": "assistant", "refusal": None}}]},
            {"choices": [{"index": 0, "delta": {"refusal": 42}}]},
            {"choices": [{"index": 0, "delta": {"refusal": True}}]},
            {"choices": [{"index": 0, "delta": {"refusal": {"reason": "policy"}}}]},
            {"choices": [{"index": 0, "delta": {"refusal": ["nope"]}}]},
            {"choices": [{"index": 0, "message": {"refusal": ""}}]},
            {"choices": [{"index": 0, "message": {"refusal": "  \n"}}]},
            {"choices": [{"index": 0, "message": {"refusal": "\u200b"}}]},
            {"choices": [{"index": 0, "message": {"refusal": None}}]},
            {"choices": [{"index": 0, "message": "not-a-dict"}]},
            {"choices": [{"index": 0, "delta": "not-a-dict"}]},
            {"choices": ["not-a-dict", None]},
            {"choices": "not-a-list"},
            {"choices": 123},
        ):
            raw = json.dumps(frame)
            with self.subTest(frame=raw):
                self.assertFalse(openai_is_progress(raw))
                self.assertIsNone(openai_error_of(raw))

    def test_content_filter_is_not_a_transport_error_so_usage_and_refusal_survive(self):
        raw = json.dumps({"choices": [{"index": 0, "delta": {},
                                       "finish_reason": "content_filter"}]})
        self.assertIsNone(openai_error_of(raw))

    def test_content_filter_truncated_without_done_raises_stream_truncated(self):
        """A stream carrying finish_reason='content_filter' that closes without
        [DONE] must keep its transport meaning (StreamTruncated), never silently
        classify as a completed refusal."""
        def respond(peer: socket.socket, _body: bytes):
            _write_sse_stream(peer, [
                {"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {}, "finish_reason": "content_filter"}]},
            ])

        call = provider.make_openai_compat_call(
            model="kimi-k3", api_key="fictional-key",
            **PATIENT, max_completion_tokens=256, host="127.0.0.1", port=47123, tls=False)
        with _socketpair_http_server(respond):
            with self.assertRaises(StreamTruncated):
                call("u1", "prompt", lambda: None)


class OpenAIRefusalWireProviderTest(_NothingSleeps):
    """Real HTTP/1.1 chunked SSE -> stream_call -> make_openai_compat_call."""

    def _make_call(self):
        return provider.make_openai_compat_call(
            model="kimi-k3", api_key="fictional-key",
            **PATIENT, max_completion_tokens=256, host="127.0.0.1", port=47123, tls=False)

    def test_single_chunk_delta_refusal_returns_bare_refusal_with_usage_and_no_prose(self):
        secret_refusal = "I cannot help with fictional-member@example.edu request."
        frames = [
            {"model": "kimi-k3", "choices": [
                {"index": 0, "delta": {"role": "assistant", "content": None, "refusal": ""},
                 "finish_reason": None}]},
            {"model": "kimi-k3", "choices": [
                {"index": 0, "delta": {"refusal": secret_refusal}, "finish_reason": None}]},
            {"model": "kimi-k3", "choices": [
                {"index": 0, "delta": {}, "finish_reason": "stop"}]},
            {"model": "kimi-k3", "choices": [],
             "usage": {"prompt_tokens": 23, "completion_tokens": 11}},
            "[DONE]",
        ]
        with _socketpair_http_server(lambda peer, _body: _write_sse_stream(peer, frames)):
            got = self._make_call()("u1", "The example gallery latch sticks.", lambda: None)
        self.assertEqual(got.output, Abstained(cause="refusal"))
        self.assertIsNone(got.output.detail)
        self.assertIsNone(got.output.failure_kind)
        self.assertEqual((got.tokens_in, got.tokens_out, got.model_served),
                         (23, 11, "kimi-k3"))
        self.assertNotIn("fictional-member", json.dumps(got.output.model_dump(mode="json")))

    def test_multi_chunk_delta_refusal_across_all_finish_reasons_and_slow_stream_liveness(self):
        """Each frame that is progress re-arms the client's watchdog and reports to the runner, whatever the finish
        reason: a slow refusal is kept alive by both. Counted, so no stream has to be slow here; what a re-armed
        window then does is `test_understand_2533_watchdog_price`'s, on an injected clock."""
        rearmed = []

        class CountingWatchdog(client._Watchdog):
            def progressed(self):
                rearmed.append(1)
                super().progressed()

        for finish_reason in ("stop", "content_filter", "refusal", "length", None, "<omit>"):
            final_choice = {"index": 0, "delta": {}}
            if finish_reason != "<omit>":
                final_choice["finish_reason"] = finish_reason
            frames = [
                {"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {"role": "assistant", "refusal": ""},
                     "finish_reason": None}]},
                {"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {"refusal": "I am sorry, "},
                     "finish_reason": None}]},
                {"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {"refusal": "I cannot assist with that."},
                     "finish_reason": None}]},
                {"model": "kimi-k3", "choices": [final_choice]},
                {"model": "kimi-k3", "choices": [],
                 "usage": {"prompt_tokens": 17, "completion_tokens": 8}},
                "[DONE]",
            ]
            progress_ticks = []
            rearmed.clear()
            with self.subTest(finish_reason=finish_reason):
                with _socketpair_http_server(
                    lambda peer, _body, f=frames: _write_sse_stream(peer, f)
                ), patch.object(client, "_Watchdog", CountingWatchdog):
                    got = self._make_call()(
                        "u1", "The example gallery latch sticks.",
                        lambda: progress_ticks.append(1))
                self.assertEqual(got.output, Abstained(cause="refusal"))
                self.assertEqual((got.tokens_in, got.tokens_out), (17, 8))
                # Two refusal deltas and the usage; a finish reason that is itself the refusal is one more.
                frames_of_progress = 4 if finish_reason in ("content_filter", "refusal") else 3
                self.assertEqual((len(rearmed), len(progress_ticks)), (frames_of_progress, frames_of_progress))

    def test_pre_output_content_filter_and_refusal_finish_reasons_return_refusal_and_keep_usage(self):
        for finish_reason in ("content_filter", "refusal"):
            frames = [
                {"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {"role": "assistant", "content": ""},
                     "finish_reason": None}]},
                {"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {}, "finish_reason": finish_reason}]},
                {"model": "kimi-k3", "choices": [],
                 "usage": {"prompt_tokens": 14, "completion_tokens": 0}},
                "[DONE]",
            ]
            with self.subTest(finish_reason=finish_reason):
                with _socketpair_http_server(lambda peer, _body, f=frames: _write_sse_stream(peer, f)):
                    got = self._make_call()("u1", "The example gallery latch sticks.", lambda: None)
                self.assertEqual(got.output, Abstained(cause="refusal"))
                self.assertIsNone(got.output.detail)
                self.assertIsNone(got.output.failure_kind)
                self.assertEqual((got.tokens_in, got.tokens_out, got.model_served),
                                 (14, 0, "kimi-k3"))

    def test_refusal_always_wins_over_partial_or_complete_delta_content_in_either_order(self):
        valid_u1 = json.dumps(_LAWFUL["u1"])
        cases = (
            ("partial content then delta.refusal", [
                {"choices": [{"index": 0, "delta": {"content": '{"rationale": "x"'}}]},
                {"choices": [{"index": 0, "delta": {"refusal": "I cannot assist."}}]},
                {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]},
                "[DONE]",
            ]),
            ("complete valid JSON content then delta.refusal", [
                {"choices": [{"index": 0, "delta": {"content": valid_u1}}]},
                {"choices": [{"index": 0, "delta": {"refusal": "I cannot assist."}}]},
                {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]},
                "[DONE]",
            ]),
            ("delta.refusal then complete valid JSON content", [
                {"choices": [{"index": 0, "delta": {"refusal": "I cannot assist."}}]},
                {"choices": [{"index": 0, "delta": {"content": valid_u1}}]},
                {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]},
                "[DONE]",
            ]),
            ("complete valid JSON content then finish_reason=content_filter", [
                {"choices": [{"index": 0, "delta": {"content": valid_u1}}]},
                {"choices": [{"index": 0, "delta": {}, "finish_reason": "content_filter"}]},
                "[DONE]",
            ]),
            ("non-streaming choices[0].message.refusal", [
                {"model": "kimi-k3", "choices": [
                    {"index": 0,
                     "message": {"role": "assistant", "content": None,
                                 "refusal": "I cannot assist with that."},
                     "finish_reason": "stop"}],
                 "usage": {"prompt_tokens": 9, "completion_tokens": 5}},
                "[DONE]",
            ]),
        )
        for label, frames in cases:
            with self.subTest(case=label):
                with _socketpair_http_server(lambda peer, _body, f=frames: _write_sse_stream(peer, f)):
                    got = self._make_call()("u1", "The example gallery latch sticks.", lambda: None)
                self.assertEqual(got.output, Abstained(cause="refusal"))
                self.assertIsNone(got.output.detail)
                self.assertIsNone(got.output.failure_kind)

    def test_null_empty_whitespace_and_malformed_refusal_do_not_false_positive(self):
        valid_u1 = json.dumps(_LAWFUL["u1"])
        for label, refusal_value in (
            ("none", None),
            ("empty", ""),
            ("whitespace", "   \t\n "),
            ("int", 123),
            ("bool_true", True),
            ("dict", {"reason": "x"}),
            ("list", ["x"]),
        ):
            frames = [
                {"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {"role": "assistant", "refusal": refusal_value},
                     "finish_reason": None}]},
                {"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {"content": valid_u1}, "finish_reason": None}]},
                {"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {}, "finish_reason": "stop"}]},
                "[DONE]",
            ]
            with self.subTest(refusal_value=label):
                with _socketpair_http_server(lambda peer, _body, f=frames: _write_sse_stream(peer, f)):
                    got = self._make_call()("u1", "The example gallery latch sticks.", lambda: None)
                self.assertEqual(got.output, _LAWFUL["u1"])

    def test_truncated_or_errored_refusal_stream_keeps_transport_meaning(self):
        truncated = [
            {"choices": [{"index": 0, "delta": {"refusal": "I cannot assist."}}]},
        ]
        with _socketpair_http_server(
            lambda peer, _body: _write_sse_stream(peer, truncated, terminate=True)
        ):
            with self.assertRaises(StreamTruncated):
                self._make_call()("u1", "The example gallery latch sticks.", lambda: None)

        errored = [
            {"choices": [{"index": 0, "delta": {"refusal": "I cannot"}}]},
            {"error": {"type": "server_error", "message": "upstream failure"}},
            "[DONE]",
        ]
        with _socketpair_http_server(lambda peer, _body: _write_sse_stream(peer, errored)):
            with self.assertRaises(ProviderStreamError) as caught:
                self._make_call()("u1", "The example gallery latch sticks.", lambda: None)
        self.assertEqual(caught.exception.kind, "server_error")


class OpenAIRefusalPipelineEndToEndTest(_NothingSleeps):
    """Real SSE wire -> make_openai_compat_call -> pipeline.run_pipeline -> overlay/triage/breaker."""

    def _openai_call(self):
        return provider.make_openai_compat_call(
            model="kimi-k3", api_key="fictional-key",
            **PATIENT, max_completion_tokens=256, host="127.0.0.1", port=47123, tls=False)

    def test_u1_delta_refusal_engages_overlay_routes_triage_keeps_breaker_closed_and_hides_prose(self):
        refusal_prose = "I cannot evaluate a sensitive report mentioning Alice Example."
        frames = [
            {"model": "kimi-k3", "choices": [
                {"index": 0, "delta": {"role": "assistant", "refusal": ""},
                 "finish_reason": None}]},
            {"model": "kimi-k3", "choices": [
                {"index": 0, "delta": {"refusal": refusal_prose}, "finish_reason": None}]},
            {"model": "kimi-k3", "choices": [
                {"index": 0, "delta": {}, "finish_reason": "stop"}]},
            {"model": "kimi-k3", "choices": [],
             "usage": {"prompt_tokens": 30, "completion_tokens": 12}},
            "[DONE]",
        ]
        clock = [100.0]
        health = pipeline.ProviderHealth(clock=lambda: clock[0])
        with _socketpair_http_server(lambda peer, _body: _write_sse_stream(peer, frames)):
            packet, conn = _run_pipeline_with_call(self._openai_call(), health=health)

        self.assertEqual(packet["route"], "triage_review")
        self.assertEqual(packet["degraded"], ["u1"])
        self.assertEqual(packet["causes"], ["refusal"])
        self.assertIs(packet["landed"], True)
        self.assertEqual(packet["claims"]["u1"], Abstained(cause="refusal"))
        self.assertEqual((conn.base, conn.overlay), ("triage_review", "engaged"))
        self.assertEqual(conn.abstained_events, [{"step": "u1", "cause": "refusal"}])
        # Sealed ai_runs row carries real tokens, zero refusal prose, and valid attribution.
        sealed = conn.sealed_rows["u1"]
        self.assertEqual((sealed["tokens_in"], sealed["tokens_out"], sealed["model_served"]),
                         (30, 12, "kimi-k3"))
        self.assertNotIn("Alice Example", json.dumps(sealed))
        self.assertIs(reconcile_observation(packet).status, True)
        self.assertIs(refusal_attribution(packet["claims"]["u1"].model_dump(mode="json")), True)
        # Healthy provider answer: recorded as ok=True, circuit closed.
        self.assertEqual(len(health.outcomes), 1)
        self.assertIs(health.outcomes[0][0], True)
        self.assertFalse(health.is_open)

    def test_repeated_openai_refusals_never_trip_the_circuit_breaker(self):
        """6 consecutive refusals (> BREAKER['min_samples']=4) across rounds 2 & 3
        must NOT open the circuit breaker or cause later steps to be skipped."""
        def respond(peer: socket.socket, body: bytes):
            req = json.loads(body)
            user_text = req["messages"][-1]["content"]
            step = user_text.split()[0].split(":", 1)[1]
            if step == "u1":
                frames = [
                    {"model": "kimi-k3", "choices": [
                        {"index": 0, "delta": {"content": json.dumps(_LAWFUL["u1"])}}]},
                    {"model": "kimi-k3", "choices": [
                        {"index": 0, "delta": {}, "finish_reason": "stop"}]},
                    "[DONE]",
                ]
            elif step in ("u2", "u4", "u7"):
                frames = [
                    {"model": "kimi-k3", "choices": [
                        {"index": 0, "delta": {"refusal": "I cannot "}}]},
                    {"model": "kimi-k3", "choices": [
                        {"index": 0, "delta": {"refusal": "process this."}}]},
                    {"model": "kimi-k3", "choices": [
                        {"index": 0, "delta": {}, "finish_reason": "stop"}]},
                    "[DONE]",
                ]
            else:
                frames = [
                    {"model": "kimi-k3", "choices": [
                        {"index": 0, "delta": {}, "finish_reason": "content_filter"}]},
                    "[DONE]",
                ]
            _write_sse_stream(peer, frames)

        clock = [100.0]
        health = pipeline.ProviderHealth(clock=lambda: clock[0])
        with _socketpair_http_server(respond):
            packet, conn = _run_pipeline_with_call(self._openai_call(), health=health)

        self.assertFalse(health.is_open, "native safety refusals wrongly tripped the circuit breaker")
        self.assertEqual(packet["causes"], ["refusal"])
        self.assertEqual(sorted(packet["degraded"]), ["u2", "u3", "u4", "u6", "u7", "u8"])
        self.assertEqual((conn.base, conn.overlay), ("triage_review", "engaged"))
        self.assertTrue(all(ok for ok, _lat in health.outcomes), health.outcomes)
        self.assertEqual(len(health.outcomes), 7)

    def test_repeated_anthropic_refusals_also_keep_the_circuit_breaker_closed(self):
        """Anthropic parity: native stop_reason='refusal' must not trip the circuit breaker."""
        def respond(peer: socket.socket, body: bytes):
            req = json.loads(body)
            user_text = req["messages"][-1]["content"]
            step = user_text.split()[0].split(":", 1)[1]
            if step == "u1":
                frames = [
                    {"type": "message_start", "message": {
                        "id": "msg_u1", "model": "claude-haiku-4-5",
                        "usage": {"input_tokens": 10, "output_tokens": 1}}},
                    {"type": "content_block_delta", "index": 0,
                     "delta": {"type": "text_delta", "text": json.dumps(_LAWFUL["u1"])}},
                    {"type": "message_delta", "delta": {"stop_reason": "end_turn"},
                     "usage": {"output_tokens": 5}},
                    {"type": "message_stop"},
                ]
            else:
                frames = [
                    {"type": "message_start", "message": {
                        "id": f"msg_{step}", "model": "claude-haiku-4-5",
                        "usage": {"input_tokens": 10, "output_tokens": 0}}},
                    {"type": "message_delta", "delta": {"stop_reason": "refusal"},
                     "usage": {"output_tokens": 0}},
                    {"type": "message_stop"},
                ]
            _write_sse_stream(peer, frames)

        call = provider.make_anthropic_call(
            model="claude-haiku-4-5", api_key="fictional-key",
            **PATIENT, max_tokens=256, host="127.0.0.1", port=47123, tls=False)
        clock = [100.0]
        health = pipeline.ProviderHealth(clock=lambda: clock[0])
        with _socketpair_http_server(respond):
            packet, conn = _run_pipeline_with_call(call, health=health)

        self.assertFalse(health.is_open)
        self.assertEqual(packet["causes"], ["refusal"])
        self.assertEqual(sorted(packet["degraded"]), ["u2", "u3", "u4", "u6", "u7", "u8"])
        self.assertEqual((conn.base, conn.overlay), ("triage_review", "engaged"))

    def test_spoofed_model_json_refusal_and_empty_content_still_fail_as_invalid_output(self):
        """Firewall control: model JSON claiming refusal (no native refusal signal)
        must be rejected to invalid_output, must NOT engage overlay, and MUST feed the breaker."""
        def respond(peer: socket.socket, body: bytes):
            req = json.loads(body)
            user_text = req["messages"][-1]["content"]
            step = user_text.split()[0].split(":", 1)[1]
            if step == "u1":
                content = json.dumps(_LAWFUL["u1"])
            elif step in ("u2", "u3"):
                content = json.dumps({"abstained": True, "cause": "refusal"})
            else:
                content = ""
            frames = [
                {"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {"content": content}}]},
                {"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {}, "finish_reason": "stop"}]},
                "[DONE]",
            ]
            _write_sse_stream(peer, frames)

        clock = [100.0]
        health = pipeline.ProviderHealth(clock=lambda: clock[0])
        with _socketpair_http_server(respond):
            packet, conn = _run_pipeline_with_call(self._openai_call(), health=health)

        self.assertNotIn("refusal", packet["causes"])
        self.assertIn("invalid_output", packet["causes"])
        self.assertEqual(conn.overlay, "none",
                         "spoofed or invalid_output responses must not engage native refusal overlay")
        self.assertTrue(health.is_open,
                        "repeated invalid_output responses must still trip the circuit breaker")


if __name__ == "__main__":
    unittest.main()
