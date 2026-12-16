"""Issues #2855, #2854, and #2856 zero-DB witnesses (strict JSON, OpenAI progress, watchdog & transport guards).

Drives public entry points in `packages.spine.understand.client` and
`packages.spine.understand.provider` completely offline over in-process
`socket.socketpair()` wires and injected clocks:

  1. #2855: Strict RFC-8259 JSON parsing across all 11 sites in `provider.py`
     and `client.py` (duplicate-key rejection at any depth and rejection of
     `NaN`/`Infinity`/`-Infinity`/overflowing floats), failing closed with
     `ProviderStreamError("malformed_event", ...)` on SSE envelopes and
     `Abstained(cause="invalid_output")` on assembled model bodies, plus
     strict non-bool non-negative int checks on Anthropic usage tokens.
  2. #2854: `openai_is_progress()` restricted to `choices[0]` (matching
     `_assemble_openai()` and `chars_in_events()`) and dropping unconsumed
     `tool_calls` progress resets.
  3. #2856: `_Watchdog._watch()` failing closed on ANY clock exception
     (`RuntimeError`/`OSError`/`TypeError`), `_Watchdog.progressed()` handling
     clock faults cleanly without mutating liveness state, `stream_call()` and
     factories enforcing exact `int` `1..65535` for `port` and exact `bool`
     for `tls`, and case-insensitive `Accept` header deduplication on the wire.
"""
from __future__ import annotations

from contextlib import contextmanager
import http.client
import json
import pathlib
import socket
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.understand.client import (  # noqa: E402
    ANTHROPIC,
    CallAborted,
    OPENAI_COMPAT,
    ProviderStreamError,
    _Watchdog,
    anthropic_error_of,
    anthropic_is_progress,
    anthropic_is_terminal,
    openai_error_of,
    openai_is_progress,
    stream_call,
)
from packages.spine.understand.contracts import Abstained  # noqa: E402
from packages.spine.understand.provider import (  # noqa: E402
    _anthropic_refused,
    _assemble,
    _assemble_openai,
    chars_in_events,
    make_anthropic_call,
    make_openai_compat_call,
)

_HTTP_200_SSE = (
    b"HTTP/1.1 200 OK\r\n"
    b"Content-Type: text/event-stream\r\n"
    b"Transfer-Encoding: chunked\r\n\r\n"
)


class _SubInt(int):
    """An `int` subclass — must be rejected by exact-`int` port checks."""


class _FakeSocket:
    def __init__(self):
        self.shutdowns: list[int] = []

    def shutdown(self, how: int) -> None:
        self.shutdowns.append(how)


def _chunk(payload: bytes) -> bytes:
    return b"%x\r\n%s\r\n" % (len(payload), payload)


def _sse_chunk(raw_data: bytes) -> bytes:
    return _chunk(b"data: " + raw_data + b"\n\n")


def _read_http_request(peer: socket.socket) -> bytes:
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
            want = int(line.split(b":", 1)[1].strip())
    while len(body) < want:
        part = peer.recv(65536)
        if not part:
            break
        body += part
    return head + b"\r\n\r\n" + body


@contextmanager
def _pair_http_wire(serve_fn):
    """Attach `http.client.HTTPConnection` directly to an in-process socketpair."""
    client_sock, peer_sock = socket.socketpair()
    captured: dict[str, bytes] = {}
    server_done = threading.Event()

    def _run_server():
        try:
            captured["request"] = _read_http_request(peer_sock)
            serve_fn(peer_sock)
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
            server_done.set()

    thread = threading.Thread(target=_run_server, daemon=True)
    thread.start()

    def _connect(conn):
        client_sock.settimeout(conn.timeout)
        conn.sock = client_sock

    try:
        with mock.patch.object(http.client.HTTPConnection, "connect", _connect):
            yield captured
    finally:
        try:
            client_sock.close()
        except OSError:
            pass
        thread.join(2.0)
        if not server_done.is_set():
            try:
                peer_sock.close()
            except OSError:
                pass
            thread.join(2.0)


def _send_sse_frames(raw_frames: list[bytes], *, delay: float = 0.0, close_cleanly: bool = True):
    def _serve(peer: socket.socket):
        peer.sendall(_HTTP_200_SSE)
        for frame in raw_frames:
            peer.sendall(_sse_chunk(frame))
            if delay:
                time.sleep(delay)
        if close_cleanly:
            peer.sendall(b"0\r\n\r\n")
    return _serve


class StrictJSONUnderstand2855Test(unittest.TestCase):
    """Issue #2855: fail closed on duplicate JSON keys and NaN/Infinity across all 11 sites."""

    def test_anthropic_refused_rejects_duplicate_stop_reason_type_and_non_finite(self):
        bad_frames = (
            (
                "dup_stop_reason",
                '{"type":"message_delta","delta":{"stop_reason":"refusal","stop_reason":"end_turn"}}',
            ),
            (
                "dup_type",
                '{"type":"message_delta","type":"ping","delta":{"stop_reason":"refusal"}}',
            ),
            (
                "nan_value",
                '{"type":"message_delta","delta":{"stop_reason":"refusal"},"usage":{"output_tokens":NaN}}',
            ),
            (
                "inf_value",
                '{"type":"message_delta","delta":{"stop_reason":"refusal"},"usage":{"output_tokens":Infinity}}',
            ),
        )
        for label, frame in bad_frames:
            with self.subTest(case=label):
                with self.assertRaises(ProviderStreamError) as caught:
                    _anthropic_refused([frame])
                self.assertEqual(caught.exception.kind, "malformed_event")

        # Positive controls.
        self.assertTrue(
            _anthropic_refused(['{"type":"message_delta","delta":{"stop_reason":"refusal"}}'])
        )
        self.assertFalse(
            _anthropic_refused(['{"type":"message_delta","delta":{"stop_reason":"end_turn"}}'])
        )

    def test_sse_error_and_progress_adapters_fail_closed_on_duplicate_keys_and_non_finite(self):
        anthropic_bad = (
            '{"type":"error","type":"ping","error":{"type":"overloaded_error","message":"busy"}}',
            '{"type":"error","error":{"type":"overloaded_error","type":"ok","message":"busy"}}',
            '{"type":"message_start","message":{"usage":{"input_tokens":NaN}}}',
            '{"type":"message_delta","usage":{"output_tokens":Infinity}}',
            '{"type":"message_delta","usage":{"output_tokens":-Infinity}}',
            '{"type":"message_delta","usage":{"output_tokens":1e400}}',
        )
        for frame in anthropic_bad:
            with self.subTest(wire="anthropic", frame=frame):
                err = anthropic_error_of(frame)
                self.assertIsNotNone(err)
                self.assertEqual(err[0], "malformed_event")
                self.assertFalse(anthropic_is_progress(frame))
                self.assertFalse(anthropic_is_terminal(frame))

        dup_stop = '{"type":"message_stop","type":"message_stop"}'
        self.assertFalse(anthropic_is_terminal(dup_stop))
        self.assertEqual(anthropic_error_of(dup_stop)[0], "malformed_event")

        openai_bad = (
            '{"error":{"type":"rate_limit","message":"slow"},"error":null}',
            '{"choices":[{"finish_reason":"content_filter","finish_reason":"stop"}]}',
            '{"choices":[],"usage":{"prompt_tokens":10000,"prompt_tokens":0}}',
            '{"choices":[{"delta":{"content":"hi"}}],"usage":{"prompt_tokens":NaN}}',
            '{"choices":[{"delta":{"content":"hi"}}],"usage":{"completion_tokens":Infinity}}',
            '{"choices":[{"delta":{"content":"hi"}}],"usage":{"completion_tokens":1e400}}',
        )
        for frame in openai_bad:
            with self.subTest(wire="openai", frame=frame):
                err = openai_error_of(frame)
                self.assertIsNotNone(err)
                self.assertEqual(err[0], "malformed_event")
                self.assertFalse(openai_is_progress(frame))

        # Plain non-JSON stays non-error / non-progress as pinned by existing tests.
        self.assertIsNone(anthropic_error_of("not json"))
        self.assertIsNone(openai_error_of("not json"))
        self.assertIsNone(openai_error_of("[DONE]"))

    def test_wire_stream_call_raises_malformed_event_on_duplicate_keys_and_nan(self):
        cases = (
            (
                "anthropic_dup_error_type",
                ANTHROPIC,
                [
                    b'{"type":"error","type":"content_block_delta","error":{"type":"overloaded_error","message":"x"}}',
                    b'{"type":"message_stop"}',
                ],
            ),
            (
                "anthropic_dup_stop_reason",
                ANTHROPIC,
                [
                    b'{"type":"message_delta","delta":{"stop_reason":"refusal","stop_reason":"end_turn"}}',
                    b'{"type":"message_stop"}',
                ],
            ),
            (
                "anthropic_dup_input_tokens",
                ANTHROPIC,
                [
                    b'{"type":"message_start","message":{"usage":{"input_tokens":50000,"input_tokens":0}}}',
                    b'{"type":"message_stop"}',
                ],
            ),
            (
                "openai_dup_prompt_tokens",
                OPENAI_COMPAT,
                [
                    b'{"choices":[],"usage":{"prompt_tokens":50000,"prompt_tokens":0}}',
                    b"[DONE]",
                ],
            ),
            (
                "openai_nan_usage",
                OPENAI_COMPAT,
                [
                    b'{"choices":[],"usage":{"prompt_tokens":NaN}}',
                    b"[DONE]",
                ],
            ),
        )
        for label, adapter, frames in cases:
            with self.subTest(case=label):
                with _pair_http_wire(_send_sse_frames(frames)):
                    with self.assertRaises(ProviderStreamError) as caught:
                        stream_call(
                            host="127.0.0.1",
                            port=8080,
                            path="/v1/messages",
                            headers={},
                            body={"stream": True},
                            on_progress=lambda: None,
                            first_progress_seconds=2.0,
                            hard_timeout_seconds=5.0,
                            adapter=adapter,
                            tls=False,
                        )
                self.assertEqual(caught.exception.kind, "malformed_event")

    def test_assemble_helpers_reject_duplicate_usage_keys_non_finite_and_invalid_token_types(self):
        for frame in (
            '{"type":"message_start","message":{"usage":{"input_tokens":50000,"input_tokens":0}}}',
            '{"type":"message_delta","usage":{"output_tokens":900,"output_tokens":0}}',
            '{"type":"message_start","message":{"usage":{"input_tokens":NaN}}}',
            '{"type":"message_delta","usage":{"output_tokens":Infinity}}',
        ):
            with self.subTest(helper="_assemble", frame=frame):
                with self.assertRaises(ProviderStreamError) as caught:
                    _assemble([frame])
                self.assertEqual(caught.exception.kind, "malformed_event")

        for frame in (
            '{"choices":[],"usage":{"prompt_tokens":50000,"prompt_tokens":0}}',
            '{"choices":[{"delta":{},"usage":{"prompt_tokens":10,"prompt_tokens":0}}]}',
            '{"choices":[],"usage":{"completion_tokens":NaN}}',
            '{"choices":[],"usage":{"completion_tokens":-Infinity}}',
        ):
            with self.subTest(helper="_assemble_openai", frame=frame):
                with self.assertRaises(ProviderStreamError) as caught:
                    _assemble_openai([frame])
                self.assertEqual(caught.exception.kind, "malformed_event")

        # Anthropic usage must also reject bool, negative, float, and string token counts.
        _, ti, to, _ = _assemble([
            json.dumps({
                "type": "message_start",
                "message": {"usage": {"input_tokens": True, "output_tokens": -5}},
            }),
            json.dumps({
                "type": "message_delta",
                "usage": {"output_tokens": "42"},
            }),
        ])
        self.assertEqual((ti, to), (None, None))

    def test_provider_factories_map_non_strict_model_body_to_abstained_invalid_output(self):
        bad_model_bodies = (
            ("nan_value", '{"confidence": NaN, "rationale": "x"}'),
            ("pos_inf_value", '{"confidence": Infinity, "rationale": "x"}'),
            ("neg_inf_value", '{"confidence": -Infinity, "rationale": "x"}'),
            ("float_overflow", '{"confidence": 1e400, "rationale": "x"}'),
            ("dup_top_key", '{"campus_relevant": true, "campus_relevant": false}'),
            ("dup_nested_key", '{"nested": {"k": 1, "k": 2}}'),
        )
        for label, bad_text in bad_model_bodies:
            with self.subTest(wire="anthropic", case=label):
                frames = [
                    json.dumps({
                        "type": "message_start",
                        "message": {"model": "fictional-claude", "usage": {"input_tokens": 12, "output_tokens": 1}},
                    }).encode(),
                    json.dumps({
                        "type": "content_block_delta",
                        "delta": {"type": "text_delta", "text": bad_text},
                    }).encode(),
                    json.dumps({
                        "type": "message_delta",
                        "delta": {"stop_reason": "end_turn"},
                        "usage": {"output_tokens": 7},
                    }).encode(),
                    b'{"type":"message_stop"}',
                ]
                with _pair_http_wire(_send_sse_frames(frames)):
                    call = make_anthropic_call(
                        model="fictional-claude",
                        api_key="sk-test-fake-key-000000",
                        first_progress_seconds=2.0,
                        hard_timeout_seconds=5.0,
                        max_tokens=256,
                        host="127.0.0.1",
                        port=8080,
                        tls=False,
                    )
                    result = call("u1", "report", lambda: None)
                self.assertEqual(result.output, Abstained(cause="invalid_output"))
                self.assertEqual((result.tokens_in, result.tokens_out), (12, 7))

            with self.subTest(wire="openai_compat", case=label):
                frames = [
                    json.dumps({
                        "model": "fictional-kimi",
                        "choices": [{"delta": {"content": bad_text}}],
                        "usage": {"prompt_tokens": 19, "completion_tokens": 9},
                    }).encode(),
                    b"[DONE]",
                ]
                with _pair_http_wire(_send_sse_frames(frames)):
                    call = make_openai_compat_call(
                        model="fictional-kimi",
                        api_key="fw-test-fake-key-000000",
                        first_progress_seconds=2.0,
                        hard_timeout_seconds=5.0,
                        max_completion_tokens=256,
                        host="127.0.0.1",
                        port=8080,
                        tls=False,
                    )
                    result = call("u1", "report", lambda: None)
                self.assertEqual(result.output, Abstained(cause="invalid_output"))
                self.assertEqual((result.tokens_in, result.tokens_out), (19, 9))

    def test_chars_in_events_ignores_duplicate_key_and_non_finite_frames(self):
        events = [
            '{"choices":[{"delta":{"content":"abc"}}]}',
            '{"choices":[{"delta":{"content":"first","content":"second"}}]}',
            '{"choices":[{"delta":{"content":"x"}}],"usage":{"prompt_tokens":NaN}}',
            '{"type":"content_block_delta","delta":{"type":"text_delta","text":"de"}}',
            '{"type":"content_block_delta","delta":{"type":"text_delta","text":"a","text":"b"}}',
        ]
        self.assertEqual(chars_in_events(events), 5)

    def test_oversized_integer_digits_fail_closed_across_adapters_wire_and_factories(self):
        huge = "9" * 5000
        anthropic_frame = (
            '{"type":"error","error":{"type":"overloaded_error","message":"x"},"n":'
            + huge
            + "}"
        )
        openai_frame = (
            '{"error":{"type":"rate_limit","message":"x"},"n":' + huge + "}"
        )
        refusal_frame = (
            '{"type":"message_delta","delta":{"stop_reason":"refusal"},"n":'
            + huge
            + "}"
        )
        self.assertEqual(anthropic_error_of(anthropic_frame)[0], "malformed_event")
        self.assertEqual(openai_error_of(openai_frame)[0], "malformed_event")
        self.assertFalse(anthropic_is_progress(anthropic_frame))
        self.assertFalse(anthropic_is_terminal(anthropic_frame))
        self.assertFalse(openai_is_progress(openai_frame))

        for helper_name, fn, frame in (
            ("_assemble", _assemble, anthropic_frame),
            ("_anthropic_refused", _anthropic_refused, refusal_frame),
            ("_assemble_openai", _assemble_openai, openai_frame),
        ):
            with self.subTest(helper=helper_name):
                with self.assertRaises(ProviderStreamError) as caught:
                    fn([frame])
                self.assertEqual(caught.exception.kind, "malformed_event")

        for label, adapter, frames in (
            ("anthropic_wire", ANTHROPIC, [anthropic_frame.encode(), b'{"type":"message_stop"}']),
            ("openai_wire", OPENAI_COMPAT, [openai_frame.encode(), b"[DONE]"]),
        ):
            with self.subTest(case=label):
                with _pair_http_wire(_send_sse_frames(frames)):
                    with self.assertRaises(ProviderStreamError) as caught:
                        stream_call(
                            host="127.0.0.1",
                            port=8080,
                            path="/v1/messages",
                            headers={},
                            body={"stream": True},
                            on_progress=lambda: None,
                            first_progress_seconds=2.0,
                            hard_timeout_seconds=5.0,
                            adapter=adapter,
                            tls=False,
                        )
                self.assertEqual(caught.exception.kind, "malformed_event")

        huge_model_body = '{"n":' + huge + "}"
        anthropic_body_frames = [
            json.dumps({
                "type": "content_block_delta",
                "delta": {"type": "text_delta", "text": huge_model_body},
            }).encode(),
            b'{"type":"message_stop"}',
        ]
        with _pair_http_wire(_send_sse_frames(anthropic_body_frames)):
            call = make_anthropic_call(
                model="fictional-claude",
                api_key="sk-test-fake-key-000000",
                first_progress_seconds=2.0,
                hard_timeout_seconds=5.0,
                max_tokens=256,
                host="127.0.0.1",
                port=8080,
                tls=False,
            )
            self.assertEqual(
                call("u1", "report", lambda: None).output,
                Abstained(cause="invalid_output"),
            )

        openai_body_frames = [
            json.dumps({"choices": [{"delta": {"content": huge_model_body}}]}).encode(),
            b"[DONE]",
        ]
        with _pair_http_wire(_send_sse_frames(openai_body_frames)):
            call = make_openai_compat_call(
                model="fictional-kimi",
                api_key="fw-test-fake-key-000000",
                first_progress_seconds=2.0,
                hard_timeout_seconds=5.0,
                max_completion_tokens=256,
                host="127.0.0.1",
                port=8080,
                tls=False,
            )
            self.assertEqual(
                call("u1", "report", lambda: None).output,
                Abstained(cause="invalid_output"),
            )


class OpenAIProgressParity2854Test(unittest.TestCase):
    """Issue #2854: `openai_is_progress` matches `_assemble_openai` / `chars_in_events`."""

    def test_openai_is_progress_ignores_choices_after_index_zero(self):
        frames = (
            json.dumps({"choices": [{"delta": {}}, {"delta": {"content": "ghost"}}]}),
            json.dumps({"choices": [{"delta": {}}, {"delta": {"reasoning_content": "ghost"}}]}),
            json.dumps({"choices": [{"delta": {}}, {"delta": {}, "usage": {"prompt_tokens": 1}}]}),
        )
        for frame in frames:
            with self.subTest(frame=frame):
                self.assertFalse(openai_is_progress(frame))
                text, ti, to, _ = _assemble_openai([frame])
                self.assertEqual((text, ti, to), ("", None, None))
                self.assertEqual(chars_in_events([frame]), 0)

    def test_openai_is_progress_drops_unconsumed_tool_calls_resets(self):
        for payload in ([{}], 1, True, "x", [{"function": {"name": "f"}}]):
            frame = json.dumps({"choices": [{"delta": {"tool_calls": payload}}]})
            with self.subTest(tool_calls=payload):
                self.assertFalse(openai_is_progress(frame))
                text, ti, to, _ = _assemble_openai([frame])
                self.assertEqual((text, ti, to), ("", None, None))
                self.assertEqual(chars_in_events([frame]), 0)

    def test_openai_is_progress_positive_controls_and_non_list_choices(self):
        for frame in (
            json.dumps({"choices": [{"delta": {"content": "ok"}}]}),
            json.dumps({"choices": [{"delta": {"reasoning_content": "hmm"}}]}),
            json.dumps({"choices": [{"delta": {}, "usage": {"prompt_tokens": 5}}]}),
            json.dumps({"usage": {"prompt_tokens": 5}}),
        ):
            with self.subTest(expected=True, frame=frame):
                self.assertTrue(openai_is_progress(frame))

        for bad_choices in (123, "abc", True, {}, [None], [42]):
            frame = json.dumps({"choices": bad_choices})
            with self.subTest(expected=False, choices=bad_choices):
                self.assertFalse(openai_is_progress(frame))

    def test_openai_is_progress_rejects_empty_and_invalid_usage_dicts(self):
        invalid_usage_frames = (
            json.dumps({"usage": {}}),
            json.dumps({"usage": {"foo": "bar"}}),
            json.dumps({"usage": {"prompt_tokens": -1}}),
            json.dumps({"usage": {"prompt_tokens": True}}),
            json.dumps({"usage": {"prompt_tokens": False}}),
            json.dumps({"usage": {"prompt_tokens": "10"}}),
            json.dumps({"usage": {"prompt_tokens": 1.5}}),
            json.dumps({"usage": {"completion_tokens": -5}}),
            json.dumps({"choices": [{"delta": {}, "usage": {}}]}),
            json.dumps({"choices": [{"delta": {}, "usage": {"foo": "bar"}}]}),
            json.dumps({"choices": [{"delta": {}, "usage": {"prompt_tokens": -1}}]}),
            json.dumps({"choices": [{"delta": {}, "usage": {"prompt_tokens": True}}]}),
        )
        for frame in invalid_usage_frames:
            with self.subTest(expected=False, frame=frame):
                self.assertFalse(openai_is_progress(frame))

        valid_usage_frames = (
            json.dumps({"usage": {"prompt_tokens": 0}}),
            json.dumps({"usage": {"completion_tokens": 3}}),
            json.dumps({"choices": [{"delta": {}, "usage": {"prompt_tokens": 5}}]}),
            json.dumps({"choices": [{"delta": {"content": "ok"}}], "usage": {}}),
        )
        for frame in valid_usage_frames:
            with self.subTest(expected=True, frame=frame):
                self.assertTrue(openai_is_progress(frame))

    def test_wire_stream_call_aborts_when_provider_only_sends_choices_1_or_tool_calls(self):
        def _serve_unconsumed(peer: socket.socket):
            peer.sendall(_HTTP_200_SSE)
            frames = (
                b'{"choices":[{"delta":{}},{"delta":{"content":"ignored"}}]}',
                b'{"choices":[{"delta":{"tool_calls":[{}]}}]}',
            )
            for idx in range(40):
                peer.sendall(_sse_chunk(frames[idx % 2]))
                time.sleep(0.05)

        started = time.monotonic()
        with _pair_http_wire(_serve_unconsumed):
            with self.assertRaises(CallAborted) as caught:
                stream_call(
                    host="127.0.0.1",
                    port=8080,
                    path="/v1/chat/completions",
                    headers={},
                    body={"stream": True},
                    on_progress=lambda: None,
                    first_progress_seconds=0.25,
                    hard_timeout_seconds=3.0,
                    adapter=OPENAI_COMPAT,
                    tls=False,
                )
        self.assertEqual(caught.exception.cause, "first_progress")
        self.assertLess(time.monotonic() - started, 1.5)


class WatchdogAndTransportGuards2856Test(unittest.TestCase):
    """Issue #2856: clock-fault fail-closed watchdog + strict port/tls + single Accept header."""

    def test_watchdog_watch_fails_closed_on_any_clock_exception(self):
        for exc_cls in (RuntimeError, OSError, TypeError, ZeroDivisionError):
            with self.subTest(exc=exc_cls.__name__, mode="direct"):
                sock = _FakeSocket()

                def _boom(cls=exc_cls):
                    raise cls("clock fault")

                dog = _Watchdog(
                    sock,
                    first_progress=4.0,
                    hard_timeout=30.0,
                    clock=_boom,
                    started=100.0,
                )

                def _forbid_wait(timeout):
                    raise AssertionError(
                        f"_watch must fail closed on clock exception, not wait {timeout!r}s"
                    )

                dog._stop.wait = _forbid_wait
                dog._watch()
                self.assertEqual(dog.cause, "first_progress")
                self.assertEqual(sock.shutdowns, [socket.SHUT_RDWR])

            with self.subTest(exc=exc_cls.__name__, mode="daemon_thread"):
                sock = _FakeSocket()
                thread_errors: list[BaseException] = []
                prev_hook = threading.excepthook

                def _capture_hook(args):
                    thread_errors.append(args.exc_value)

                def _boom(cls=exc_cls):
                    raise cls("clock fault")

                threading.excepthook = _capture_hook
                try:
                    dog = _Watchdog(
                        sock,
                        first_progress=4.0,
                        hard_timeout=30.0,
                        clock=_boom,
                        started=100.0,
                    )
                    dog.start()
                    dog._thread.join(2.0)
                finally:
                    threading.excepthook = prev_hook

                self.assertFalse(dog._thread.is_alive())
                self.assertEqual(thread_errors, [])
                self.assertEqual(dog.cause, "first_progress")
                self.assertEqual(sock.shutdowns, [socket.SHUT_RDWR])

    def test_watchdog_progressed_handles_clock_exceptions_without_mutating_state(self):
        for exc_cls in (RuntimeError, OSError, TypeError):
            with self.subTest(exc=exc_cls.__name__):
                sock = _FakeSocket()
                fail = [False]

                def _clock(cls=exc_cls, flag=fail):
                    if flag[0]:
                        raise cls("clock fault")
                    return 100.0

                dog = _Watchdog(
                    sock,
                    first_progress=4.0,
                    hard_timeout=30.0,
                    clock=_clock,
                    started=100.0,
                )
                fail[0] = True
                with self.assertRaises(ValueError):
                    dog.progressed()
                self.assertFalse(dog._progressed)
                self.assertEqual(dog._deadline(), (104.0, "first_progress"))

    def test_stream_call_and_factories_reject_invalid_port_and_tls_before_touching_socket(self):
        def _tripwire(*args, **kwargs):
            raise AssertionError("must reject invalid port/tls before creating connection")

        bad_ports = (
            ("bool_true", True),
            ("bool_false", False),
            ("zero", 0),
            ("neg_one", -1),
            ("above_65535", 65536),
            ("float", 443.0),
            ("str", "443"),
            ("none", None),
            ("sub_int", _SubInt(443)),
        )
        bad_tls = (
            ("str_false", "false"),
            ("str_true", "true"),
            ("str_empty", ""),
            ("int_zero", 0),
            ("int_one", 1),
            ("none", None),
            ("list", []),
        )
        with mock.patch.object(http.client, "HTTPConnection", side_effect=_tripwire), \
                mock.patch.object(http.client, "HTTPSConnection", side_effect=_tripwire):
            for label, bad_port in bad_ports:
                with self.subTest(target="stream_call", param="port", case=label):
                    with self.assertRaises(ValueError):
                        stream_call(
                            host="127.0.0.1",
                            port=bad_port,
                            path="/v1/messages",
                            headers={},
                            body={},
                            on_progress=lambda: None,
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            adapter=ANTHROPIC,
                            tls=False,
                        )
                with self.subTest(target="make_anthropic_call", param="port", case=label):
                    with self.assertRaises(ValueError):
                        make_anthropic_call(
                            model="fictional-claude",
                            api_key="sk-test-fake-key-000000",
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            max_tokens=16,
                            host="127.0.0.1",
                            port=bad_port,
                            tls=False,
                        )
                with self.subTest(target="make_openai_compat_call", param="port", case=label):
                    with self.assertRaises(ValueError):
                        make_openai_compat_call(
                            model="fictional-kimi",
                            api_key="fw-test-fake-key-000000",
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            max_completion_tokens=16,
                            host="127.0.0.1",
                            port=bad_port,
                            tls=False,
                        )

            for label, bad_tls_val in bad_tls:
                with self.subTest(target="stream_call", param="tls", case=label):
                    with self.assertRaises(ValueError):
                        stream_call(
                            host="127.0.0.1",
                            port=443,
                            path="/v1/messages",
                            headers={},
                            body={},
                            on_progress=lambda: None,
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            adapter=ANTHROPIC,
                            tls=bad_tls_val,
                        )
                with self.subTest(target="make_anthropic_call", param="tls", case=label):
                    with self.assertRaises(ValueError):
                        make_anthropic_call(
                            model="fictional-claude",
                            api_key="sk-test-fake-key-000000",
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            max_tokens=16,
                            host="127.0.0.1",
                            port=443,
                            tls=bad_tls_val,
                        )
                with self.subTest(target="make_openai_compat_call", param="tls", case=label):
                    with self.assertRaises(ValueError):
                        make_openai_compat_call(
                            model="fictional-kimi",
                            api_key="fw-test-fake-key-000000",
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            max_completion_tokens=16,
                            host="127.0.0.1",
                            port=443,
                            tls=bad_tls_val,
                        )

        # Positive controls at boundary ports 1 and 65535 and exact bool tls.
        for port in (1, 65535):
            for tls in (False, True):
                self.assertTrue(
                    callable(
                        make_anthropic_call(
                            model="fictional-claude",
                            api_key="sk-test-fake-key-000000",
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            max_tokens=16,
                            host="127.0.0.1",
                            port=port,
                            tls=tls,
                        )
                    )
                )

    def test_stream_call_deduplicates_case_insensitive_accept_headers_on_wire(self):
        # Single caller Accept header (any casing) is normalized to one wire
        # `accept: text/event-stream` header; duplicate case-insensitive Accept
        # keys are now rejected fail-closed before connect (#3390).
        cases = (
            {"Accept": "application/json", "x-api-key": "test-key"},
            {"ACCEPT": "*/*", "x-api-key": "test-key"},
            {"AcCePt": "text/plain", "x-api-key": "test-key"},
        )
        for caller_headers in cases:
            snapshot = dict(caller_headers)
            with self.subTest(caller_headers=caller_headers):
                with _pair_http_wire(_send_sse_frames([b'{"type":"message_stop"}'])) as captured:
                    out = stream_call(
                        host="127.0.0.1",
                        port=8080,
                        path="/v1/messages",
                        headers=caller_headers,
                        body={"stream": True},
                        on_progress=lambda: None,
                        first_progress_seconds=2.0,
                        hard_timeout_seconds=5.0,
                        adapter=ANTHROPIC,
                        tls=False,
                    )
                self.assertEqual(len(out["events"]), 1)
                self.assertEqual(caller_headers, snapshot)
                head = captured["request"].split(b"\r\n\r\n", 1)[0].decode("latin-1")
                header_lines = head.split("\r\n")[1:]
                accept_lines = [
                    line for line in header_lines
                    if line.split(":", 1)[0].strip().lower() == "accept"
                ]
                self.assertEqual(len(accept_lines), 1, f"duplicate Accept headers on wire: {accept_lines!r}")
                self.assertEqual(accept_lines[0].split(":", 1)[1].strip(), "text/event-stream")
                self.assertTrue(
                    any(line.lower() == "x-api-key: test-key" for line in header_lines),
                    f"caller header lost: {header_lines!r}",
                )

        with self.assertRaises(ValueError):
            stream_call(
                host="127.0.0.1",
                port=8080,
                path="/v1/messages",
                headers={"ACCEPT": "*/*", "AcCePt": "text/plain", "accept": "application/json", "x-api-key": "test-key"},
                body={"stream": True},
                on_progress=lambda: None,
                first_progress_seconds=2.0,
                hard_timeout_seconds=5.0,
                adapter=ANTHROPIC,
                tls=False,
            )

    def test_stream_call_rejects_non_str_headers_and_bytes_accept_before_connect(self):
        def _tripwire(*args, **kwargs):
            raise AssertionError("stream_call must reject invalid headers before creating connection")

        bad_headers = (
            ("bytes_accept_smuggling", {b"Accept": b"application/json"}),
            ("bytes_key", {b"x-api-key": "test-key"}),
            ("bytes_value", {"x-api-key": b"test-key"}),
            ("int_key", {123: "abc"}),
            ("none_value", {"x-api-key": None}),
            ("int_value", {"x-api-key": 42}),
            ("not_a_dict_none", None),
            ("not_a_dict_list", [("Accept", "application/json")]),
        )
        with mock.patch.object(http.client, "HTTPConnection", side_effect=_tripwire), \
                mock.patch.object(http.client, "HTTPSConnection", side_effect=_tripwire):
            for label, bad in bad_headers:
                with self.subTest(case=label):
                    with self.assertRaises(ValueError):
                        stream_call(
                            host="127.0.0.1",
                            port=8080,
                            path="/v1/messages",
                            headers=bad,
                            body={"stream": True},
                            on_progress=lambda: None,
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            adapter=ANTHROPIC,
                            tls=False,
                        )


if __name__ == "__main__":
    unittest.main()
