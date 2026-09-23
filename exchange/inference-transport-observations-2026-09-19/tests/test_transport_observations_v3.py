"""Fictional real-loopback regressions; no live provider, DB or target replacement."""
from dataclasses import FrozenInstanceError, replace
import json
import socket
import threading
import time
import unittest

from packages.spine.understand import client, provider
from packages.spine.understand.runs import Prompt


def a_start(model="fixture-model", tokens_in=11, tokens_out=1):
    return {"type": "message_start", "message": {
        "model": model, "usage": {"input_tokens": tokens_in, "output_tokens": tokens_out}}}


def a_text(text):
    return {"type": "content_block_delta", "delta": {"type": "text_delta", "text": text}}


def a_end(tokens=7, reason="end_turn"):
    return [{"type": "message_delta", "delta": {"stop_reason": reason},
             "usage": {"output_tokens": tokens}}, {"type": "message_stop"}]


def o_frame(model="fixture-model", text="", **extra):
    return {"model": model, "choices": [{"delta": {"content": text}}], **extra}


class Loopback:
    """One owned listener, one request, bounded reads/writes and joined cleanup.

    The script controls the genuine socket peer, not any product callable.
    All request bodies/identity/prose in this file are fictional.
    """
    def __init__(self, actions, *, status=200, chunked=False):
        self.actions = actions
        self.status = status
        self.chunked = chunked
        self.request_body = b""
        self.request_head = b""
        self.accepted = 0
        self.error = None
        self.peer = None
        self.stop = threading.Event()
        self.listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.listener.settimeout(.1)
        self.listener.bind(("127.0.0.1", 0))
        self.listener.listen(1)
        self.port = self.listener.getsockname()[1]
        self.thread = threading.Thread(target=self.serve, name="transport-fixture", daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def serve(self):
        try:
            deadline = time.monotonic() + 6
            while not self.stop.is_set() and time.monotonic() < deadline:
                try:
                    peer, _ = self.listener.accept()
                    break
                except socket.timeout:
                    continue
            else:
                return
            self.peer = peer
            self.accepted += 1
            peer.settimeout(2)
            buf = b""
            while b"\r\n\r\n" not in buf:
                part = peer.recv(8192)
                if not part:
                    raise AssertionError("fixture request headers incomplete")
                buf += part
                if len(buf) > 65536:
                    raise AssertionError("fixture request headers oversized")
            self.request_head, _, body = buf.partition(b"\r\n\r\n")
            lengths = [line.split(b":", 1)[1].strip() for line in self.request_head.split(b"\r\n")
                       if line.lower().startswith(b"content-length:")]
            if len(lengths) != 1:
                raise AssertionError("fixture request length absent")
            expected = int(lengths[0])
            if expected > 1024 * 1024:
                raise AssertionError("fixture request oversized")
            while len(body) < expected:
                part = peer.recv(min(8192, expected - len(body)))
                if not part:
                    raise AssertionError("fixture request body incomplete")
                body += part
            self.request_body = body
            head = (f"HTTP/1.1 {self.status} Fixture\r\nContent-Type: text/event-stream\r\n"
                    "Connection: close\r\n")
            if self.chunked:
                head += "Transfer-Encoding: chunked\r\n"
            peer.sendall(head.encode() + b"\r\n")
            for item in self.actions:
                if self.stop.is_set():
                    break
                if isinstance(item, tuple) and item[0] == "pause":
                    self.stop.wait(item[1])
                    continue
                if isinstance(item, tuple) and item[0] == "wire":
                    peer.sendall(item[1])
                    continue
                raw = item if isinstance(item, bytes) else (
                    item.encode() if isinstance(item, str) else json.dumps(item).encode())
                payload = b"data: " + raw + b"\n\n"
                if self.chunked:
                    payload = b"%x\r\n" % len(payload) + payload + b"\r\n"
                peer.sendall(payload)
            if self.chunked and not any(isinstance(x, tuple) and x[0] == "wire" for x in self.actions):
                peer.sendall(b"0\r\n\r\n")
        except (BrokenPipeError, ConnectionResetError):
            pass  # expected when the real client enforces a bound
        except OSError as exc:
            if not self.stop.is_set():
                self.error = type(exc).__name__
        except Exception as exc:
            self.error = type(exc).__name__
        finally:
            if self.peer is not None:
                try:
                    self.peer.shutdown(socket.SHUT_WR)
                except OSError:
                    pass
                self.peer.close()
            self.listener.close()

    def __exit__(self, *_):
        self.stop.set()
        for sock in (self.peer, self.listener):
            if sock is not None:
                try:
                    sock.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
                sock.close()
        self.thread.join(3)
        if self.thread.is_alive():
            raise AssertionError("fixture thread did not reap")
        if self.error is not None:
            raise AssertionError("fixture failed: " + self.error)


def call_factory(protocol, server, *, first=.6, hard=2):
    args = dict(model="fixture-requested", api_key="fictional-transport-key",
                host="127.0.0.1", port=server.port, tls=False,
                first_progress_seconds=first, hard_timeout_seconds=hard)
    if protocol == "anthropic":
        return provider.make_anthropic_call(max_tokens=128, **args)
    return provider.make_openai_compat_call(max_completion_tokens=128, **args)


class TransportObservationTests(unittest.TestCase):
    def tearDown(self):
        self.assertFalse(any(t.is_alive() and t.name in {"u-client-watchdog", "transport-fixture"}
                             for t in threading.enumerate()))

    def invoke(self, protocol, actions, *, first=.6, hard=2, status=200, chunked=False):
        with Loopback(actions, status=status, chunked=chunked) as server:
            result = call_factory(protocol, server, first=first, hard=hard)(
                "u1", Prompt("fictional standing instruction", "fictional report"), lambda: None)
            self.assertEqual(server.accepted, 1)
            return result, json.loads(server.request_body)

    def test_complete_protocols_preserve_usage_prompt_boundary_and_compatibility(self):
        for protocol, actions in (
            ("anthropic", [a_start(), a_text('{"ok":true}'), *a_end()]),
            ("openai_compat", [o_frame(text='{"ok":true}'),
                {"model": "fixture-model", "choices": [], "usage": {
                    "prompt_tokens": 11, "completion_tokens": 7}}, "[DONE]"]),
        ):
            with self.subTest(protocol=protocol):
                result, body = self.invoke(protocol, actions)
                self.assertEqual(result.output, {"ok": True})
                self.assertEqual((result.tokens_in, result.tokens_out, result.model_served), (11, 7, "fixture-model"))
                self.assertEqual(result.observation.facts.protocol, protocol)
                self.assertTrue(result.observation.facts.terminal_seen)
                self.assertEqual(result.observation.facts.exit_code, "complete")
                self.assertEqual(result.observation.facts.answer_chars, 11)
                self.assertGreater(result.observation.facts.stream_bytes, 0)
                if protocol == "anthropic":
                    self.assertEqual(body["system"], "fictional standing instruction")
                    self.assertEqual(len(body["messages"]), 1)
                    self.assertNotIn("fallbacks", body)
                else:
                    self.assertEqual(body["messages"][0], {"role": "system", "content": "fictional standing instruction"})
                    self.assertEqual(body["stream_options"], {"include_usage": True})
                self.assertEqual(body["messages"][-1]["content"], "fictional report")
        self.assertIsNone(client.CallResult({}, 1, 2).observation)
        self.assertIsNone(client.CallResult({}, 1, 2, "legacy").observation)

    def test_empty_repeated_conflicting_and_invalid_identities_never_last_win(self):
        for models, expected, empty, invalid in (
            (["", "m-a", "m-a"], "m-a", 1, 0),
            (["m-a", "m-b", "m-a"], None, 0, 0),
            (["m-a", 7, "m-a"], None, 0, 1),
            ([None, "m-a"], "m-a", 1, 0),
        ):
            with self.subTest(models=models):
                result, _ = self.invoke("openai_compat", [*(o_frame(m) for m in models), "[DONE]"])
                obs = result.observation
                self.assertEqual(result.model_served, expected)
                self.assertEqual(obs.facts.empty_identity_count, empty)
                self.assertEqual(obs.facts.invalid_identity_count, invalid)
                self.assertEqual(sum(i.count for i in obs.identities), len(models) - empty - invalid)
                if "m-b" in models:
                    self.assertEqual(obs.facts.conflicting_identity_kinds, ("model",))
                    a = next(i for i in obs.identities if i.value == "m-a")
                    self.assertEqual((a.count, a.first_frame, a.last_frame), (2, 1, 3))
        result, _ = self.invoke("openai_compat", [o_frame(system_fingerprint="fp-a"),
            o_frame(system_fingerprint="fp-b"), "[DONE]"])
        self.assertEqual(result.observation.facts.conflicting_identity_kinds, ("system_fingerprint",))
        self.assertEqual(result.model_served, "fixture-model")

    def test_identity_count_and_byte_overflow_keep_refusal_in_same_frame(self):
        modes = ([*(o_frame("m" + str(i)) for i in range(32)),
                  {"model": "overflow", "choices": [{"delta": {"refusal": "fictional refusal"}}]}],
                 [{"model": "x" * 257, "choices": [{"finish_reason": "content_filter"}]}])
        for actions in modes:
            with self.subTest(count=len(actions)):
                with self.assertRaises(client.ProviderStreamError) as caught:
                    self.invoke("openai_compat", [*actions, "[DONE]"])
                exc = caught.exception
                self.assertEqual(exc.kind, "identity_limit")
                self.assertEqual(exc.observation.facts.exit_code, "observation_limit")
                self.assertTrue(exc.observation.facts.identity_overflow)
                self.assertTrue(exc.observation.facts.refusal_signals)
                self.assertLessEqual(len(exc.observation.identities), 32)
                self.assertFalse(hasattr(exc, "events"))

    def test_both_protocols_flag_malformed_and_overflow_usage_without_erasing_counts(self):
        bad_values = (True, -1, "7", None, 1.5, float("inf"), 1 << 63)
        for protocol in ("anthropic", "openai_compat"):
            for value in bad_values:
                with self.subTest(protocol=protocol, value_type=type(value).__name__):
                    if protocol == "anthropic":
                        actions = [a_start(), {"type": "message_delta", "usage": {
                            "input_tokens": value, "output_tokens": 19}}, {"type": "message_stop"}]
                    else:
                        actions = [o_frame(usage={"prompt_tokens": 11, "completion_tokens": 1}),
                            o_frame(usage={"prompt_tokens": value, "completion_tokens": 19}), "[DONE]"]
                    result, _ = self.invoke(protocol, actions)
                    self.assertEqual((result.tokens_in, result.tokens_out), (11, 19))
                    facts = result.observation.facts
                    self.assertIn("tokens_in", facts.overflow_usage_fields if type(value) is int and value > client.MAX_USAGE_TOKENS else facts.invalid_usage_fields)
        for protocol, actions in (
            ("anthropic", [a_start(tokens_in=client.MAX_USAGE_TOKENS), *a_end()]),
            ("openai_compat", [o_frame(usage={"prompt_tokens": client.MAX_USAGE_TOKENS,
                                           "completion_tokens": 0}), "[DONE]"]),
        ):
            result, _ = self.invoke(protocol, actions)
            self.assertEqual(result.tokens_in, client.MAX_USAGE_TOKENS)
        result, _ = self.invoke("openai_compat", [o_frame(usage="malformed"), "[DONE]"])
        self.assertEqual(result.observation.facts.invalid_usage_fields, ("tokens_in", "tokens_out"))
        self.assertIsNone(result.tokens_in)

    def test_refusal_markers_continue_to_terminal_and_actual_final_usage(self):
        cases = (
            ("anthropic", [a_start(), *a_end(23, "refusal")], ("anthropic_stop_reason_refusal",)),
            ("openai_compat", [{"model": "fixture-model", "choices": [{"delta": {
                "refusal": "fictional protected prose"}, "finish_reason": "content_filter"}]},
                {"choices": [], "usage": {"prompt_tokens": 31, "completion_tokens": 23}}, "[DONE]"],
                ("openai_content_filter", "openai_delta_refusal")),
        )
        for protocol, actions, markers in cases:
            with self.subTest(protocol=protocol):
                with self.assertRaises(client.CallAborted) as caught:
                    self.invoke(protocol, actions)
                exc = caught.exception
                self.assertEqual(exc.cause, "refusal")
                self.assertEqual(exc.observation.facts.refusal_signals, markers)
                self.assertEqual(exc.observation.facts.tokens_out, 23)
                self.assertEqual(exc.observation.facts.exit_code, "complete")
                self.assertTrue(exc.observation.facts.terminal_seen)
                self.assertFalse(hasattr(exc, "events"))
                self.assertNotIn("protected prose", str(exc))

    def test_refusal_and_provider_error_coexist_without_error_prose(self):
        for protocol, first, failure in (
            ("anthropic", {"type": "message_delta", "delta": {"stop_reason": "refusal"},
                           "usage": {"input_tokens": 8, "output_tokens": 3}},
             {"type": "error", "error": {"type": "overloaded_error", "message": "fictional secret"}}),
            ("openai_compat", {"choices": [{"delta": {"refusal": "fictional refusal"}}],
                               "usage": {"prompt_tokens": 8, "completion_tokens": 3}},
             {"error": {"type": "fictional arbitrary secret", "message": "fictional secret"}}),
        ):
            with self.subTest(protocol=protocol):
                with self.assertRaises(client.ProviderStreamError) as caught:
                    self.invoke(protocol, [first, failure])
                exc = caught.exception
                self.assertEqual(exc.kind, "overloaded_error" if protocol == "anthropic" else "other_provider_error")
                self.assertEqual(exc.observation.facts.exit_code, "provider_error")
                self.assertEqual((exc.observation.facts.tokens_in, exc.observation.facts.tokens_out), (8, 3))
                self.assertTrue(exc.observation.facts.refusal_signals)
                self.assertFalse(hasattr(exc, "events"))
                self.assertNotIn("fictional secret", str(exc))

    def test_refusal_truncation_and_real_partial_chunk_failure_preserve_facts(self):
        retained_errors = []  # Keep real response ownership alive through every subcase.
        for protocol, frames in (
            ("anthropic", [a_start(), a_text("partial"), {"type": "message_delta",
                "delta": {"stop_reason": "refusal"}, "usage": {"output_tokens": 9}}]),
            ("openai_compat", [o_frame(text="partial"), {"choices": [{"delta": {"refusal": "no"}}],
                "usage": {"prompt_tokens": 11, "completion_tokens": 9}}]),
        ):
            for chunked in (False, True):
                with self.subTest(protocol=protocol, chunked=chunked):
                    actions = frames + ([("wire", b"200\r\ndata: incomplete")] if chunked else [])
                    try:
                        self.invoke(protocol, actions, chunked=chunked)
                    except client.StreamTruncated as exc:
                        retained_errors.append(exc)
                    else:
                        self.fail("the genuine partial stream did not report truncation")
                    failure = retained_errors[-1]
                    # assertRaises clears tracebacks; keep this one intact and
                    # find actual resources by type, not a transport local name.
                    tb = failure.__traceback__
                    stream_frames = []
                    while tb is not None:
                        if tb.tb_frame.f_code is client.stream_call.__code__:
                            stream_frames.append(tb.tb_frame)
                        tb = tb.tb_next
                    self.assertEqual(len(stream_frames), 1)
                    values = tuple(stream_frames[0].f_locals.values())
                    responses = {id(v): v for v in values
                                 if isinstance(v, client.http.client.HTTPResponse)}
                    watchdogs = {id(v): v for v in values if isinstance(v, client._Watchdog)}
                    self.assertEqual(len(responses), 1)
                    self.assertEqual(len(watchdogs), 1)
                    for response in responses.values():
                        self.assertTrue(response.closed)
                        self.assertIsNone(response.fp)
                    for watchdog in watchdogs.values():
                        self.assertEqual(watchdog._sock.fileno(), -1)
                    facts = failure.observation.facts
                    self.assertEqual(facts.exit_code, "truncated")
                    self.assertEqual(facts.answer_chars, 7)
                    self.assertEqual(facts.tokens_out, 9)
                    self.assertTrue(facts.refusal_signals)
                    self.assertFalse(facts.terminal_seen)
                    self.assertFalse(hasattr(failure, "events"))
        self.assertEqual(len(retained_errors), 4)

    def test_refusal_watchdog_exit_keeps_facts_and_reaps_actual_watchdog(self):
        for protocol, first in (
            ("anthropic", {"type": "message_delta", "delta": {"stop_reason": "refusal"},
                           "usage": {"output_tokens": 4}}),
            ("openai_compat", {"choices": [{"delta": {"refusal": "no"}}],
                               "usage": {"completion_tokens": 4}}),
        ):
            with self.subTest(protocol=protocol):
                started = time.monotonic()
                with self.assertRaises(client.CallAborted) as caught:
                    self.invoke(protocol, [first, ("pause", 2)], first=.2, hard=1)
                self.assertEqual(caught.exception.cause, "first_progress")
                self.assertTrue(caught.exception.observation.facts.refusal_signals)
                self.assertEqual(caught.exception.observation.facts.tokens_out, 4)
                self.assertLess(time.monotonic() - started, 1.5)

    def test_hard_budget_is_not_rearmed_by_continuous_progress(self):
        actions = []
        for _ in range(30):
            actions.extend((a_text("x"), ("pause", .04)))
        with self.assertRaises(client.CallAborted) as caught:
            self.invoke("anthropic", actions, first=.3, hard=.24)
        self.assertEqual(caught.exception.cause, "hard_timeout")
        self.assertGreater(caught.exception.observation.facts.answer_chars, 0)
        self.assertEqual(caught.exception.observation.facts.exit_code, "hard_timeout")

    def test_http_failure_is_numeric_and_not_safety_refusal(self):
        for protocol in ("anthropic", "openai_compat"):
            with self.subTest(protocol=protocol):
                with self.assertRaises(client.ProviderHTTPError) as caught:
                    self.invoke(protocol, [], status=429)
                self.assertEqual(caught.exception.status, 429)
                facts = caught.exception.observation.facts
                self.assertEqual(facts.http_status, 429)
                self.assertEqual(facts.exit_code, "http_error")
                self.assertEqual(facts.refusal_signals, ())
                self.assertEqual(facts.frame_count, 0)

    def test_real_assembly_failure_keeps_completed_wire_observation(self):
        for protocol, actions in (
            ("anthropic", [a_start(), {"type": "content_block_delta", "delta": ["fictional prose"]}, *a_end()]),
            ("openai_compat", [o_frame(usage={"prompt_tokens": 11, "completion_tokens": 7}),
                              {"choices": [{"delta": ["fictional prose"]}]}, "[DONE]"]),
        ):
            with self.subTest(protocol=protocol):
                with self.assertRaises(client.ProviderStreamError) as caught:
                    self.invoke(protocol, actions)
                self.assertEqual(caught.exception.kind, "assembly_error")
                self.assertTrue(caught.exception.observation.facts.terminal_seen)
                self.assertEqual(caught.exception.observation.facts.tokens_out, 7)
                self.assertNotIn("fictional prose", str(caught.exception))
                self.assertFalse(hasattr(caught.exception, "events"))

    def test_existing_wire_caps_are_enforced_without_target_replacement(self):
        self.assertEqual(client.MAX_FRAME_BYTES, 4 * 1024 * 1024)
        self.assertEqual(client.MAX_STREAM_BYTES, 8 * 1024 * 1024)
        for actions, expected in (
            ([b"x" * (client.MAX_FRAME_BYTES + 1)], "oversized_frame"),
            ([("wire", b":" + b"x" * (1024 * 1024) + b"\n\n")] * 9, "oversized_stream"),
        ):
            with self.subTest(kind=expected):
                with self.assertRaises(client.ProviderStreamError) as caught:
                    self.invoke("anthropic", actions, first=2, hard=5)
                self.assertEqual(caught.exception.kind, expected)
                self.assertEqual(caught.exception.observation.facts.exit_code, "observation_limit")
                self.assertFalse(hasattr(caught.exception, "events"))

    def test_unrequested_fallback_keeps_model_boundary_and_refuses_unsupported_mode(self):
        actions = [a_start("first-model"), {"type": "content_block_start", "content_block": {
            "type": "fallback", "from": {"model": "first-model"}, "to": {"model": "second-model"}}},
            {"type": "message_delta", "delta": {"stop_reason": "refusal"}, "usage": {
                "output_tokens": 7, "iterations": [{"type": "fallback_message", "model": "second-model"}]}},
            {"type": "message_stop"}]
        with self.assertRaises(client.ProviderStreamError) as caught:
            self.invoke("anthropic", actions)
        obs = caught.exception.observation
        self.assertEqual(caught.exception.kind, "unsupported_fallback")
        self.assertEqual(obs.facts.conflicting_identity_kinds, ("model",))
        self.assertTrue(obs.facts.refusal_signals)
        self.assertTrue(obs.facts.terminal_seen)
        self.assertEqual({i.source for i in obs.identities}, {"anthropic_message_start", "anthropic_fallback_from",
                         "anthropic_fallback_to", "anthropic_fallback_iteration"})
        self.assertIsNone(client.observed_model(obs))

    def test_private_assembler_projection_uses_consistency_and_usage_rules(self):
        events = [json.dumps(o_frame("a", text="one", usage={"prompt_tokens": 5, "completion_tokens": 2})),
                  json.dumps(o_frame("b", text="two", usage={"prompt_tokens": True, "completion_tokens": 9})),
                  "[DONE]"]
        self.assertEqual(provider._assemble_openai(events), ("onetwo", 5, 9, None))
        self.assertEqual(provider._assemble([json.dumps(a_start("a")), json.dumps(a_start("b", True)),
                                            json.dumps(a_text("one")), *map(json.dumps, a_end())]),
                         ("one", 11, 7, None))
        self.assertEqual(provider._assemble_openai([json.dumps({"choices": [{"delta": {"reasoning_content": "private"},
            "usage": {"prompt_tokens": 1, "completion_tokens": 2}}], "usage": {"prompt_tokens": 3, "completion_tokens": 4}})]),
            ("", 3, 4, None))

    def test_observation_values_are_frozen_slotted_and_exactly_typed(self):
        result, _ = self.invoke("openai_compat", [o_frame("fixture-model"), "[DONE]"])
        obs = result.observation
        for item in (obs, obs.facts, obs.identities[0]):
            self.assertFalse(hasattr(item, "__dict__"))
            self.assertNotIn("fixture-model", repr(item))
        with self.assertRaises(FrozenInstanceError):
            obs.facts.tokens_in = 5
        with self.assertRaises(ValueError):
            replace(obs, identities=list(obs.identities))
        for changes in ({"tokens_in": True}, {"tokens_out": 1 << 63}, {"frame_count": -1},
                        {"refusal_signals": ["openai_content_filter"]}, {"http_status": "200"},
                        {"error_code": "fictional-sensitive-type"}, {"cleanup_error_code": "other"}, {"terminal_seen": 1}):
            with self.subTest(fields=tuple(changes)):
                with self.assertRaises(ValueError):
                    replace(obs.facts, **changes)
        with self.assertRaises(ValueError):
            replace(obs.identities[0], value=["bad"])
        for code in ("watchdog_cleanup", "response_cleanup", "connection_cleanup", "multiple_cleanup_failures"):
            secondary = replace(obs, facts=replace(obs.facts, cleanup_error_code=code))
            self.assertEqual(secondary.facts.exit_code, obs.facts.exit_code)
            self.assertEqual(secondary.facts.cleanup_error_code, code)
            self.assertIn(code, client.ERROR_CODES)
        self.assertEqual(client.ProviderStreamError("fictional secret", "other secret").kind, "other_provider_error")
        self.assertEqual(str(client.ProviderStreamError("fictional secret", "other secret")), "other_provider_error")

    def test_request_bytes_are_frozen_before_progress_callback_and_no_reconnect(self):
        original = {"messages": [{"content": "original fictional text"}]}
        with Loopback([a_text("x"), {"type": "message_stop"}]) as server:
            raw = client.stream_call(host="127.0.0.1", port=server.port, path="/fixture",
                headers={"content-type": "application/json"}, body=original,
                on_progress=lambda: original["messages"][0].update(content="later fictional text"),
                first_progress_seconds=.6, hard_timeout_seconds=2, adapter=client.ANTHROPIC)
            self.assertEqual(json.loads(server.request_body)["messages"][0]["content"], "original fictional text")
            self.assertEqual(original["messages"][0]["content"], "later fictional text")
            self.assertEqual(server.accepted, 1)
            self.assertEqual(raw["observation"].facts.exit_code, "complete")
        # Invalid request serialization has frozen failure facts and no socket attempt.
        with self.assertRaises(client.ProviderStreamError) as caught:
            client.stream_call(host="127.0.0.1", port=1, path="/fixture", headers={}, body={"bad": object()},
                on_progress=lambda: None, first_progress_seconds=.2, hard_timeout_seconds=1,
                adapter=client.ANTHROPIC)
        self.assertEqual(caught.exception.kind, "request_encoding")
        self.assertIsNone(caught.exception.observation.facts.http_status)
        self.assertEqual(caught.exception.observation.facts.frame_count, 0)


    def test_malformed_known_protocol_frames_cannot_hide_after_valid_identity(self):
        for protocol, first in (("anthropic", a_start()), ("openai_compat", o_frame())):
            for broken in ("not-json", "[1,2,3]", b"\xff"):
                with self.subTest(protocol=protocol, input_type=type(broken).__name__):
                    with self.assertRaises(client.ProviderStreamError) as caught:
                        self.invoke(protocol, [first, broken])
                    exc = caught.exception
                    self.assertEqual(exc.kind, "invalid_frame")
                    self.assertEqual(exc.observation.facts.exit_code, "invalid_frame")
                    self.assertEqual(len(exc.observation.identities), 1)
                    self.assertFalse(exc.observation.facts.terminal_seen)
        for protocol, ambiguous, marker in (
            ("openai_compat", '{"model":"a","model":"b","choices":[{"delta":{"refusal":"no","refusal":null}}]}', "openai_delta_refusal"),
            ("anthropic", '{"type":"message_delta","delta":{"stop_reason":"refusal","stop_reason":null}}', "anthropic_stop_reason_refusal"),
        ):
            with self.subTest(protocol=protocol, duplicates=True):
                with self.assertRaises(client.ProviderStreamError) as caught:
                    self.invoke(protocol, [ambiguous])
                self.assertEqual(caught.exception.kind, "invalid_frame")
                self.assertEqual(caught.exception.observation.identities, ())
                self.assertIn(marker, caught.exception.observation.facts.refusal_signals)
        result, _ = self.invoke("anthropic", [a_start(), {"type": "future_protocol_event"}, *a_end()])
        self.assertTrue(result.observation.facts.terminal_seen)

    def test_actual_watchdog_orders_expired_progress_and_terminal_stop(self):
        # No replaced clock or worker: the already elapsed real deadline may not
        # be renewed by a progress call, even before the watch thread is scheduled.
        for terminal_first in (False, True):
            left, right = socket.socketpair()
            right.settimeout(1)
            dog = client._Watchdog(left, .01, .02, started=time.monotonic() - .1)
            try:
                dog._lock.acquire()
                dog.start()                  # actual watcher waits on the held lock
                dog._lock.release()
                if terminal_first:
                    cause, clean = dog.complete()
                    self.assertTrue(clean)
                else:
                    cause = dog.progressed()
                    dog.cancel()
                self.assertEqual(cause, "first_progress")
                self.assertEqual(right.recv(1), b"")  # actual shutdown, not just a cause value
            finally:
                dog.cancel()
                left.close()
                right.close()
        left, right = socket.socketpair()
        never_started = client._Watchdog(left, .04, .08)
        try:
            self.assertTrue(never_started.cancel())
        finally:
            left.close()
            right.close()
        left, right = socket.socketpair()
        dog = client._Watchdog(left, .04, .08)
        try:
            dog.start()
            cause, clean = dog.complete()
            self.assertIsNone(cause)
            self.assertTrue(clean)
            threading.Event().wait(.1)       # a stopped watcher cannot later kill the socket
            self.assertIsNone(dog.cause)
            left.sendall(b"x")
            right.settimeout(1)
            self.assertEqual(right.recv(1), b"x")
        finally:
            dog.cancel()
            left.close()
            right.close()

    def test_actual_request_encoding_time_is_inside_original_deadline(self):
        class SlowBody(dict):
            def items(self):
                threading.Event().wait(.08)
                return super().items()
        with Loopback([]) as server:
            with self.assertRaises(client.CallAborted) as caught:
                client.stream_call(host="127.0.0.1", port=server.port, path="/fixture", headers={},
                    body=SlowBody(report="fictional"), on_progress=lambda: None,
                    first_progress_seconds=.02, hard_timeout_seconds=.04, adapter=client.ANTHROPIC)
            self.assertEqual(caught.exception.cause, "first_progress")
            self.assertEqual(server.accepted, 0)
            self.assertEqual(server.request_body, b"")
            self.assertIsNone(caught.exception.observation.facts.http_status)


    def test_documented_refusal_deltas_are_progress_but_do_not_extend_hard_cap(self):
        for hard, expected in ((2, "refusal"), (.24, "hard_timeout")):
            actions = []
            for _ in range(10):
                actions.extend(({"model": "fixture-model", "choices": [{"delta": {"refusal": "no"}}]},
                                ("pause", .04)))
            actions.extend(({"choices": [], "usage": {"prompt_tokens": 11, "completion_tokens": 10}}, "[DONE]"))
            with self.subTest(hard=hard):
                with self.assertRaises(client.CallAborted) as caught:
                    self.invoke("openai_compat", actions, first=.15, hard=hard)
                self.assertEqual(caught.exception.cause, expected)
                self.assertEqual(caught.exception.observation.facts.refusal_signals, ("openai_delta_refusal",))
                self.assertEqual(caught.exception.observation.facts.terminal_seen, expected == "refusal")
                if expected == "refusal":
                    self.assertEqual(caught.exception.observation.facts.tokens_out, 10)
