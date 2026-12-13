"""Red-first tests for #2469 (chars_in_events malformed event shapes) and
#2473 (WHATWG §9.2.5–§9.2.6 SSE framing in client.stream_call).

Zero-DB and socket-free: exercises stream_call and the provider factories
through fake HTTPConnection/HTTPResponse streams (including Python's real
http.client.HTTPResponse over an in-memory socket) so every claim runs
deterministically in sandboxed environments without binding TCP ports.
"""
from __future__ import annotations

import http.client
import io
import json
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.understand import client, pipeline, provider  # noqa: E402
from packages.spine.understand.client import (  # noqa: E402
    ANTHROPIC,
    OPENAI_COMPAT,
    ProviderStreamError,
    StreamTruncated,
    openai_error_of,
    openai_is_progress,
    stream_call,
)
from packages.spine.understand.contracts import Abstained  # noqa: E402


def _http_chunk(payload: bytes) -> bytes:
    return b"%x\r\n%s\r\n" % (len(payload), payload)


class _FakeSock:
    """In-memory socket stub satisfying http.client and _Watchdog."""

    def __init__(self, wire_bytes: bytes = b""):
        self._wire = wire_bytes
        self.timeout = None
        self.shutdown_called = False

    def settimeout(self, timeout):
        self.timeout = timeout

    def shutdown(self, _how):
        self.shutdown_called = True

    def makefile(self, mode="rb"):
        return io.BufferedReader(io.BytesIO(self._wire))

    def close(self):
        pass


class _ChunkedStreamResponse:
    """Fake HTTPResponse yielding caller-specified byte chunks via read1()."""

    def __init__(self, chunks: list[bytes], status: int = 200,
                 on_read=None):
        self.status = status
        self._chunks = list(chunks)
        self._index = 0
        self._buf = b""
        self._on_read = on_read

    def read1(self, n: int = -1) -> bytes:
        if self._buf:
            out = self._buf if n < 0 else self._buf[:n]
            self._buf = b"" if n < 0 else self._buf[n:]
            return out
        if self._index >= len(self._chunks):
            return b""
        chunk = self._chunks[self._index]
        self._index += 1
        if self._on_read is not None:
            self._on_read(self._index - 1, chunk)
        if n >= 0 and len(chunk) > n:
            self._buf = chunk[n:]
            return chunk[:n]
        return chunk

    def read(self, n: int = -1) -> bytes:
        return self.read1(n)

    def readline(self, limit: int = -1) -> bytes:
        # Mirrors http.client.HTTPResponse.readline so pre-cure tests fail
        # on the exact old readline() defect rather than AttributeError.
        buf = bytearray()
        while True:
            if limit >= 0 and len(buf) >= limit:
                return bytes(buf)
            b = self.read1(1)
            if not b:
                return bytes(buf)
            buf.extend(b)
            if b == b"\n":
                return bytes(buf)

    def close(self):
        pass


def _make_fake_conn_cls(resp, sock: _FakeSock | None = None):
    """Build a fake HTTPConnection class returning `resp` without sockets."""

    class _FakeHTTPConnection:
        def __init__(self, host, port, timeout=None):
            self.host = host
            self.port = port
            self.timeout = timeout
            self.sock = sock or _FakeSock()
            self.requests = []

        def connect(self):
            pass

        def request(self, method, path, body=None, headers=None):
            self.requests.append((method, path, body, headers))

        def getresponse(self):
            return resp

        def close(self):
            resp.close()

    return _FakeHTTPConnection


def _run_stream(chunks: list[bytes], *, adapter=ANTHROPIC, on_progress=None,
                on_read=None):
    resp = _ChunkedStreamResponse(chunks, on_read=on_read)
    conn_cls = _make_fake_conn_cls(resp)
    with patch.object(http.client, "HTTPConnection", conn_cls):
        return stream_call(
            host="127.0.0.1",
            port=80,
            path="/v1/messages",
            headers={"content-type": "application/json"},
            body={"model": "fictional-model", "stream": True},
            on_progress=on_progress or (lambda: None),
            first_progress_seconds=5.0,
            hard_timeout_seconds=10.0,
            adapter=adapter,
            tls=False,
        )


def _run_real_http_response(body_chunks: list[bytes], *,
                            terminate_chunked: bool = True,
                            adapter=ANTHROPIC, on_progress=None):
    """Drive Python's real http.client.HTTPResponse (chunked transfer-encoding)
    over an in-memory socket so read1() and IncompleteRead are exercised."""
    wire = (
        b"HTTP/1.1 200 OK\r\n"
        b"Content-Type: text/event-stream\r\n"
        b"Transfer-Encoding: chunked\r\n\r\n"
        + b"".join(_http_chunk(c) for c in body_chunks)
        + (b"0\r\n\r\n" if terminate_chunked else b"")
    )
    fake_sock = _FakeSock(wire)
    resp = http.client.HTTPResponse(fake_sock)
    resp.begin()
    conn_cls = _make_fake_conn_cls(resp, sock=fake_sock)
    try:
        with patch.object(http.client, "HTTPConnection", conn_cls):
            return stream_call(
                host="127.0.0.1",
                port=80,
                path="/v1/messages",
                headers={"content-type": "application/json"},
                body={"model": "fictional-model", "stream": True},
                on_progress=on_progress or (lambda: None),
                first_progress_seconds=5.0,
                hard_timeout_seconds=10.0,
                adapter=adapter,
                tls=False,
            )
    finally:
        resp.close()


class CharsInEvents2469Test(unittest.TestCase):
    """#2469: malformed event shapes must never raise KeyError or wipe counts."""

    def test_dict_choices_does_not_raise_keyerror_or_wipe_40000_chars(self):
        # 40,000 streamed answer chars followed by a truncated-stream event
        # carrying `choices` as a non-empty JSON dict without key 0.
        events = [
            json.dumps({
                "choices": [{"delta": {"content": "a" * 20_000}}]
            }),
            json.dumps({
                "type": "content_block_delta",
                "delta": {"type": "text_delta", "text": "b" * 20_000},
            }),
            json.dumps({"choices": {"upstream_error": "reset"}}),
        ]
        self.assertEqual(provider.chars_in_events(events), 40_000)

    def test_pipeline_run_step_preserves_40000_out_chars_with_dict_choices(self):
        # End-to-end through pipeline._run_step(): before the fix,
        # KeyError(0) was caught by `except Exception: slot.out_chars = 0`,
        # wiping all 40,000 streamed characters to 0.
        events = [
            json.dumps({"choices": [{"delta": {"content": "x" * 40_000}}]}),
            json.dumps({"choices": {"upstream_error": "reset"}}),
        ]

        def truncated_call(_step, _prompt, _on_progress):
            raise StreamTruncated("cut", events=events)

        slot = pipeline._Slot(started=100.0)
        pipeline._run_step(truncated_call, "u1", "fictional report", slot)
        self.assertEqual(slot.out_chars, 40_000)

    def test_all_malformed_shapes_preserve_accumulated_40000_chars(self):
        events = [
            json.dumps({"choices": [{"delta": {"content": "c" * 20_000}}]}),
            # Non-dict events (raw objects and JSON literals)
            None,
            42,
            ["not", "a", "dict"],
            "not valid json",
            json.dumps([1, 2, 3]),
            json.dumps("bare string"),
            json.dumps(None),
            # Dict `choices` (with and without key "0" / 0)
            json.dumps({"choices": {"upstream_error": "reset"}}),
            {"choices": {0: {"delta": {"content": "must-not-count"}}}},
            # Non-list `choices`
            json.dumps({"choices": "abc"}),
            json.dumps({"choices": 7}),
            json.dumps({"choices": True}),
            # Non-dict `choices[0]`
            json.dumps({"choices": [None]}),
            json.dumps({"choices": ["bad"]}),
            json.dumps({"choices": [123]}),
            json.dumps({"choices": [["nested"]]}),
            # Non-dict `delta` (OpenAI & Anthropic)
            json.dumps({"choices": [{"delta": "bad"}]}),
            json.dumps({"choices": [{"delta": ["bad"]}]}),
            json.dumps({"choices": [{"delta": 99}]}),
            json.dumps({"type": "content_block_delta", "delta": "bad"}),
            json.dumps({"type": "content_block_delta", "delta": ["bad"]}),
            json.dumps({"type": "content_block_delta", "delta": 99}),
            # Non-str `content` / `text`
            json.dumps({"choices": [{"delta": {"content": None}}]}),
            json.dumps({"choices": [{"delta": {"content": 12345}}]}),
            json.dumps({"choices": [{"delta": {"content": ["a"]}}]}),
            json.dumps({"type": "content_block_delta",
                        "delta": {"type": "text_delta", "text": None}}),
            json.dumps({"type": "content_block_delta",
                        "delta": {"type": "text_delta", "text": 12345}}),
            json.dumps({"type": "content_block_delta",
                        "delta": {"type": "text_delta", "text": {"k": "v"}}}),
            # More valid chars after all malformed frames
            json.dumps({
                "type": "content_block_delta",
                "delta": {"type": "text_delta", "text": "d" * 20_000},
            }),
        ]
        self.assertEqual(provider.chars_in_events(events), 40_000)

    def test_sibling_helpers_survive_malformed_shapes(self):
        # Audit siblings in provider.py and client.py adapters.
        malformed_anthropic = [
            json.dumps({"type": "content_block_delta", "delta": "bad"}),
            json.dumps({"type": "content_block_delta", "delta": ["bad"]}),
            json.dumps({"type": "message_start", "message": "bad"}),
            json.dumps({"type": "message_start", "message": {"usage": "bad"}}),
            json.dumps({"type": "message_start",
                        "message": {"usage": ["input_tokens"]}}),
            json.dumps({"type": "message_delta", "usage": "bad"}),
            json.dumps({"type": "message_delta", "usage": ["output_tokens"]}),
            json.dumps({
                "type": "content_block_delta",
                "delta": {"type": "text_delta", "text": "ok"},
            }),
        ]
        text, t_in, t_out, served = provider._assemble(malformed_anthropic)
        self.assertEqual((text, t_in, t_out, served), ("ok", None, None, None))

        for bad in (
            json.dumps({"choices": 42}),
            json.dumps({"choices": True}),
            json.dumps({"choices": {"upstream_error": "reset"}}),
        ):
            self.assertFalse(openai_is_progress(bad))
            self.assertIsNone(openai_error_of(bad))


class WhatwgSseFraming2473Test(unittest.TestCase):
    """#2473: strict bounded WHATWG §9.2.5–§9.2.6 SSE framing in stream_call."""

    def test_multiline_data_anthropic_refusal_reaches_make_anthropic_call(self):
        stream = (
            b"event: message_start\n"
            b'data: {"type":"message_start","message":{"id":"msg_1",'
            b'"model":"claude-haiku-4-5",'
            b'"usage":{"input_tokens":15,"output_tokens":1}}}\n\n'
            b"event: message_delta\n"
            b'data: {"type": "message_delta",\n'
            b'data:  "delta": {"stop_reason": "refusal", "stop_sequence": null},\n'
            b'data:  "usage": {"output_tokens": 0}}\n\n'
            b"event: message_stop\n"
            b'data: {"type":"message_stop"}\n\n'
        )
        progress_hits = []
        resp = _ChunkedStreamResponse([stream])
        conn_cls = _make_fake_conn_cls(resp)
        with patch.object(http.client, "HTTPConnection", conn_cls):
            call = provider.make_anthropic_call(
                model="claude-haiku-4-5",
                api_key="fictional-test-key",
                first_progress_seconds=5.0,
                hard_timeout_seconds=10.0,
                max_tokens=256,
                host="127.0.0.1",
                port=80,
                tls=False,
            )
            result = call("u1", "fictional prompt",
                          lambda: progress_hits.append(1))
        self.assertIsInstance(result.output, Abstained)
        self.assertEqual(result.output.cause, "refusal")
        self.assertEqual(result.tokens_in, 15)
        self.assertEqual(result.tokens_out, 0)
        self.assertEqual(result.model_served, "claude-haiku-4-5")
        # All 3 frames (message_start, multiline message_delta, message_stop)
        # must register progress.
        self.assertEqual(len(progress_hits), 3)

    def test_multiline_data_content_block_delta_and_inband_error(self):
        stream = (
            b'data: {"type":"message_start","message":{"model":"claude-haiku-4-5",'
            b'"usage":{"input_tokens":12,"output_tokens":1}}}\n\n'
            b'data: {"type":"content_block_delta",\n'
            b'data:  "index":0,\n'
            b'data:  "delta":{"type":"text_delta","text":"{\\"ok\\":true}"}}\n\n'
            b'data: {"type":"message_stop"}\n\n'
        )
        out = _run_stream([stream], adapter=ANTHROPIC)
        text, t_in, t_out, served = provider._assemble(out["events"])
        self.assertEqual(text, '{"ok":true}')
        self.assertEqual((t_in, t_out, served), (12, 1, "claude-haiku-4-5"))

        # Multiline in-band error must also fire ProviderStreamError immediately.
        err_stream = (
            b'data: {"type":"error",\n'
            b'data:  "error":{"type":"overloaded_error","message":"busy"}}\n\n'
        )
        with self.assertRaises(ProviderStreamError) as caught:
            _run_stream([err_stream], adapter=ANTHROPIC)
        self.assertEqual(caught.exception.kind, "overloaded_error")

    def test_leading_utf8_bom_on_message_start_preserves_tokens_and_model(self):
        # Single leading UTF-8 BOM — tested both contiguous and split across chunks.
        payload = (
            b'\xef\xbb\xbfdata: {"type":"message_start","message":'
            b'{"model":"claude-sonnet-5","usage":{"input_tokens":77,"output_tokens":2}}}\n\n'
            b'data: {"type":"content_block_delta","delta":{"type":"text_delta","text":"hi"}}\n\n'
            b'data: {"type":"message_stop"}\n\n'
        )
        for label, chunks in (
            ("single_chunk", [payload]),
            ("split_bom", [b"\xef", b"\xbb", payload[2:]]),
            ("real_http_response", None),
        ):
            with self.subTest(case=label):
                if chunks is None:
                    out = _run_real_http_response([b"\xef\xbb", payload[2:]])
                else:
                    out = _run_stream(chunks, adapter=ANTHROPIC)
                text, t_in, t_out, served = provider._assemble(out["events"])
                self.assertEqual(text, "hi")
                self.assertEqual(t_in, 77)
                self.assertEqual(t_out, 2)
                self.assertEqual(served, "claude-sonnet-5")

    def test_midstream_and_second_bom_are_untouched(self):
        # 1. Double leading BOM: only the FIRST BOM is stripped; the second
        #    stays as part of the field name so that line is NOT a `data:` field.
        double_bom = (
            b'\xef\xbb\xbf\xef\xbb\xbfdata: {"type":"message_start",'
            b'"message":{"model":"wrong-model","usage":{"input_tokens":999}}}\n\n'
            b'data: {"type":"content_block_delta","delta":{"type":"text_delta","text":"ok"}}\n\n'
            b'data: {"type":"message_stop"}\n\n'
        )
        out = _run_stream([double_bom], adapter=ANTHROPIC)
        text, t_in, _t_out, served = provider._assemble(out["events"])
        self.assertEqual(text, "ok")
        self.assertIsNone(t_in)
        self.assertIsNone(served)

        # 2. Mid-stream BOM before `data:` is NOT stripped; BOM inside a data
        #    value is preserved verbatim.
        mid_bom = (
            b'data: {"type":"message_start","message":{"model":"claude-haiku-4-5",'
            b'"usage":{"input_tokens":5}}}\n\n'
            b'\xef\xbb\xbfdata: {"type":"content_block_delta",'
            b'"delta":{"type":"text_delta","text":"SHOULD_NOT_APPEAR"}}\n\n'
            b'data: {"type":"content_block_delta",'
            b'"delta":{"type":"text_delta","text":"\xef\xbb\xbfkept"}}\n\n'
            b'data: {"type":"message_stop"}\n\n'
        )
        out2 = _run_stream([mid_bom], adapter=ANTHROPIC)
        text2, t_in2, _t_out2, served2 = provider._assemble(out2["events"])
        self.assertEqual(text2, "\ufeffkept")
        self.assertEqual(t_in2, 5)
        self.assertEqual(served2, "claude-haiku-4-5")

    def test_bare_cr_line_endings_parse_all_events(self):
        stream = (
            b'data: {"type":"message_start","message":{"model":"claude-haiku-4-5",'
            b'"usage":{"input_tokens":9}}}\r\r'
            b'data: {"type":"content_block_delta",\r'
            b'data:  "delta":{"type":"text_delta","text":"cr-ok"}}\r\r'
            b'data: {"type":"message_stop"}\r\r'
        )
        out = _run_real_http_response([stream], adapter=ANTHROPIC)
        text, t_in, _t_out, served = provider._assemble(out["events"])
        self.assertEqual(len(out["events"]), 3)
        self.assertEqual(text, "cr-ok")
        self.assertEqual(t_in, 9)
        self.assertEqual(served, "claude-haiku-4-5")

    def test_crlf_split_across_chunk_boundaries(self):
        # Split EVERY \r\n across two chunks so a naive parser would turn
        # \r + \n into a blank line and split a multiline event in half!
        chunks = [
            b'data: {"type":"content_block_delta",\r',
            b'\ndata:  "delta":{"type":"text_delta","text":"split-crlf"}}\r',
            b'\n\r',
            b'\ndata: {"type":"message_stop"}\r',
            b'\n\r',
            b'\n',
        ]
        out = _run_stream(chunks, adapter=ANTHROPIC)
        self.assertEqual(len(out["events"]), 2)
        text, _, _, _ = provider._assemble(out["events"])
        self.assertEqual(text, "split-crlf")

    def test_single_leading_space_stripped_and_comments_ignored(self):
        # WHATWG §9.2.6: strip at most ONE leading U+0020 space after `data:`;
        # preserve additional leading spaces, trailing spaces, and tabs;
        # ignore `:keepalive` comments and non-data fields.
        stream = (
            b":keepalive\n"
            b": another comment\n"
            b"event: custom\n"
            b"id: 42\n"
            b"retry: 1000\n\n"
            b"data:  leading-space  \n\n"
            b"data:\tkeep-tab\n\n"
            b"data:no-space\n\n"
            b'data: {"type":"message_stop"}\n\n'
        )
        progress_count = []
        out = _run_stream(
            [stream],
            adapter=ANTHROPIC,
            on_progress=lambda: progress_count.append(1),
        )
        self.assertEqual(
            out["events"],
            [
                " leading-space  ",
                "\tkeep-tab",
                "no-space",
                '{"type":"message_stop"}',
            ],
        )
        # Only message_stop is a parseable Anthropic progress frame.
        self.assertEqual(len(progress_count), 1)

    def test_partial_chunk_on_progress_fires_immediately_on_event_completion(self):
        # Progress must fire as soon as an event's blank line arrives, NOT
        # delayed until EOF or a subsequent chunk.
        events_at_read = []
        progress_hits = []

        def on_read(idx, _chunk):
            events_at_read.append((idx, len(progress_hits)))

        chunks = [
            b'data: {"type":"content_block_delta",',
            b'"delta":{"type":"text_delta","text":"a"}}\n\n',
            b": keepalive\n",
            b'data: {"type":"message_stop"}\n\n',
        ]
        out = _run_stream(
            chunks,
            adapter=ANTHROPIC,
            on_progress=lambda: progress_hits.append(1),
            on_read=on_read,
        )
        self.assertEqual(len(out["events"]), 2)
        # Before chunk 0: 0 progress; before chunk 1 (incomplete line): 0;
        # before chunk 2 (after chunk 1 completed event 1): 1 progress!
        self.assertEqual(events_at_read[0], (0, 0))
        self.assertEqual(events_at_read[1], (1, 0))
        self.assertEqual(events_at_read[2], (2, 1))
        # Comment chunk 2 must NOT increment progress before chunk 3 is read.
        self.assertEqual(events_at_read[3], (3, 1))
        self.assertEqual(len(progress_hits), 2)

    def test_max_frame_bytes_enforced_across_accumulated_multiline_data(self):
        # Each individual line is well below MAX_FRAME_BYTES, but the
        # assembled multiline `data:` event exceeds MAX_FRAME_BYTES.
        with patch.object(client, "MAX_FRAME_BYTES", 100), \
             patch.object(client, "MAX_STREAM_BYTES", 10_000):
            chunks = [
                b"data: " + b"a" * 40 + b"\n",
                b"data: " + b"b" * 40 + b"\n",
                b"data: " + b"c" * 40 + b"\n\n",
                b'data: {"type":"message_stop"}\n\n',
            ]
            with self.assertRaises(ProviderStreamError) as caught:
                _run_stream(chunks, adapter=ANTHROPIC)
            self.assertEqual(caught.exception.kind, "oversized_frame")

            # Also verify a single unterminated line over MAX_FRAME_BYTES fails.
            with self.assertRaises(ProviderStreamError) as caught2:
                _run_stream([b"data: " + b"x" * 150], adapter=ANTHROPIC)
            self.assertEqual(caught2.exception.kind, "oversized_frame")

            # Repeated empty `data:` lines must also trip MAX_FRAME_BYTES
            # through the `\n` joiner accounting.
            with self.assertRaises(ProviderStreamError) as caught3:
                _run_stream([b"data:\n" * 105 + b"\n"], adapter=ANTHROPIC)
            self.assertEqual(caught3.exception.kind, "oversized_frame")

    def test_one_byte_chunks_with_bom_multibyte_utf8_and_mixed_line_endings(self):
        # Feed 1 byte per read1() across a leading BOM, 4-byte UTF-8 text
        # split mid-codepoint, CRLF, bare CR, LF, comments, and multiline JSON.
        emoji_utf8 = "\U0001f514".encode("utf-8")  # 4-byte UTF-8 sequence
        payload = (
            b"\xef\xbb\xbf"
            b":keepalive\r\n"
            b'data: {"type":"message_start","message":{"model":"claude-haiku-4-5",'
            b'"usage":{"input_tokens":31}}}\r\n\r\n'
            b'data: {"type":"content_block_delta",\r'
            b'data:  "delta":{"type":"text_delta","text":"alert '
            + emoji_utf8
            + b'"}}\r\r'
            b'data: {"type":"message_stop"}\n\n'
        )
        one_byte_chunks = [bytes([b]) for b in payload]
        out = _run_stream(one_byte_chunks, adapter=ANTHROPIC)
        text, t_in, _t_out, served = provider._assemble(out["events"])
        self.assertEqual(len(out["events"]), 3)
        self.assertEqual(text, "alert \U0001f514")
        self.assertEqual(t_in, 31)
        self.assertEqual(served, "claude-haiku-4-5")

    def test_max_stream_bytes_enforced_across_valid_events(self):
        with patch.object(client, "MAX_FRAME_BYTES", 200), \
             patch.object(client, "MAX_STREAM_BYTES", 300):
            frame = b'data: {"type":"content_block_delta","delta":{"type":"text_delta","text":"aaaaaaaaaa"}}\n\n'
            with self.assertRaises(ProviderStreamError) as caught:
                _run_stream([frame] * 10, adapter=ANTHROPIC)
            self.assertEqual(caught.exception.kind, "oversized_stream")

    def test_openai_done_termination_and_trailing_unterminated_event(self):
        # OpenAI [DONE] with leading BOM, multiline JSON, and trailing data
        # after [DONE] that must not be consumed.
        stream = (
            b'\xef\xbb\xbfdata: {"model":"kimi-k3",\r\n'
            b'data:  "choices":[{"delta":{"content":"hello"}}]}\r\n\r\n'
            b'data: [DONE]\r\n\r\n'
            b'data: {"choices":[{"delta":{"content":"SHOULD_NOT_BE_READ"}}]}\r\n\r\n'
        )
        out = _run_real_http_response([stream], adapter=OPENAI_COMPAT)
        self.assertEqual(len(out["events"]), 2)
        self.assertEqual(out["events"][-1], "[DONE]")
        text, _ti, _to, served = provider._assemble_openai(out["events"])
        self.assertEqual(text, "hello")
        self.assertEqual(served, "kimi-k3")

        # WHATWG §9.2.6: trailing unterminated event at EOF (no final blank
        # line) must NOT be dispatched, so a terminal frame without a blank
        # line is honestly treated as truncated.
        unterminated = (
            b'data: {"type":"message_start","message":{"id":"m1"}}\n\n'
            b'data: {"type":"message_stop"}\n'
        )
        with self.assertRaises(StreamTruncated) as caught:
            _run_stream([unterminated], adapter=ANTHROPIC)
        self.assertEqual(len(caught.exception.events), 1)
        self.assertIn("message_start", caught.exception.events[0])

    def test_real_http_response_mid_chunk_hangup_is_stream_truncated(self):
        # Real HTTPResponse with chunked header promising 512 bytes then EOF:
        # must raise StreamTruncated carrying previously completed events.
        wire = (
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: text/event-stream\r\n"
            b"Transfer-Encoding: chunked\r\n\r\n"
            + _http_chunk(
                b'data: {"type":"content_block_delta","delta":'
                b'{"type":"text_delta","text":"delivered"}}\n\n'
            )
            + b"200\r\n"
            + b'data: {"type":"content_block_delta","delta":{"text":"cut'
        )
        fake_sock = _FakeSock(wire)
        resp = http.client.HTTPResponse(fake_sock)
        resp.begin()
        conn_cls = _make_fake_conn_cls(resp, sock=fake_sock)
        try:
            with patch.object(http.client, "HTTPConnection", conn_cls):
                with self.assertRaises(StreamTruncated) as caught:
                    stream_call(
                        host="127.0.0.1",
                        port=80,
                        path="/v1/messages",
                        headers={"content-type": "application/json"},
                        body={"model": "fictional-model", "stream": True},
                        on_progress=lambda: None,
                        first_progress_seconds=5.0,
                        hard_timeout_seconds=10.0,
                        adapter=ANTHROPIC,
                        tls=False,
                    )
        finally:
            resp.close()
        self.assertEqual(len(caught.exception.events), 1)
        self.assertEqual(provider.chars_in_events(caught.exception.events),
                         len("delivered"))


if __name__ == "__main__":
    unittest.main()
