"""The OPENAI_COMPAT adapter (router arc, card-6 lock) — pure witnesses.

Each function answers the one question the provider alone can answer;
these pin the answers against R3's verified wire shapes and R2's
usage-drop finding. DB-free by design — the adapter is pure.
"""
import json, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from packages.spine.understand.client import (  # noqa: E402
    OPENAI_COMPAT, openai_error_of, openai_is_progress, openai_is_terminal)

CHUNK = {"id": "c", "object": "chat.completion.chunk", "model": "kimi-k3",
         "choices": [{"index": 0, "delta": {"content": "Hel"},
                      "finish_reason": None}]}


def _j(**kw):
    d = dict(CHUNK); d.update(kw); return json.dumps(d)


class OpenAICompatAdapter(unittest.TestCase):
    def test_DONE_is_the_only_terminal(self):
        self.assertTrue(openai_is_terminal("[DONE]"))
        self.assertTrue(openai_is_terminal(" [DONE]\n"))
        for not_term in (_j(), json.dumps({"type": "message_stop"}),
                         _j(choices=[{"delta": {},
                                      "finish_reason": "stop"}])):
            self.assertFalse(openai_is_terminal(not_term))

    def test_finish_reason_is_NOT_terminal_so_usage_survives(self):
        """R2 (a): Moonshot rides usage ON the finish_reason chunk;
        OpenAI sends it AFTER. Tearing down on finish_reason starves the
        spend breaker silently on the happy path."""
        usage_chunk = _j(choices=[{"delta": {}, "finish_reason": "stop"}],
                         usage={"prompt_tokens": 19, "completion_tokens": 3})
        self.assertFalse(openai_is_terminal(usage_chunk))
        self.assertTrue(openai_is_progress(usage_chunk))

    def test_progress_is_the_model_answering_R3_exact(self):
        """Card 6 ruled R3's spec, tightened by #2854 to match what
        `_assemble_openai` and `chars_in_events` actually consume. Progress:
        non-empty `choices[0].delta.content` / `reasoning_content` or the
        usage frame. NOT progress: {}, empty deltas, the bare role handshake,
        `choices[1+]`, and unconsumed `tool_calls` fragments."""
        for yes in (
            _j(),
            _j(choices=[{"delta": {"reasoning_content": "hm"},
                         "finish_reason": None}]),
            json.dumps({"usage": {"prompt_tokens": 1}}),
        ):
            self.assertTrue(openai_is_progress(yes), yes)
        for no in (
            "{}",
            json.dumps({"choices": []}),
            _j(choices=[{"delta": {}, "finish_reason": None}]),
            _j(choices=[{"delta": {"content": ""}, "finish_reason": None}]),
            _j(choices=[{"delta": {"role": "assistant", "content": ""},
                         "finish_reason": None}]),
            _j(choices=[{"delta": {"tool_calls": [
                {"function": {"name": "f"}}]}, "finish_reason": None}]),
        ):
            self.assertFalse(openai_is_progress(no), no)

    def test_DONE_and_garbage_are_not_progress(self):
        for frame in ("[DONE]", "", "not json", "[1,2,3]"):
            self.assertFalse(openai_is_progress(frame), frame)

    def test_error_envelope_reaches_error_of(self):
        kind, msg = openai_error_of(json.dumps(
            {"error": {"type": "engine_overloaded_error",
                       "message": "busy"}}))
        self.assertEqual(kind, "engine_overloaded_error")
        self.assertEqual(msg, "busy")

    def test_a_non_dict_error_is_hardened_not_swallowed(self):
        """The Anthropic-side door's lesson, inherited: a bare-string
        error must degrade to ('error','') — never to 'ordinary frame'."""
        self.assertEqual(openai_error_of(json.dumps({"error": "boom"})),
                         ("error", ""))

    def test_content_filter_and_refusal_are_factory_refusals_not_transport_errors(self):
        """#2080: `finish_reason` of `content_filter` or `refusal` is a
        native safety refusal handled by the provider factory after `[DONE]`
        (so trailing usage survives and the refusal engages §5.1a(iii)
        without tripping the circuit breaker), never a `ProviderStreamError`."""
        for reason in ("content_filter", "refusal"):
            frame = _j(choices=[{"delta": {}, "finish_reason": reason}])
            self.assertIsNone(openai_error_of(frame))
            self.assertTrue(openai_is_progress(frame))

    def test_length_is_the_factorys_concern_not_the_transports(self):
        self.assertIsNone(openai_error_of(_j(choices=[
            {"delta": {}, "finish_reason": "length"}])))

    def test_ordinary_frames_and_garbage_carry_no_error(self):
        for frame in (_j(), "not json", "[DONE]"):
            self.assertIsNone(openai_error_of(frame))

    def test_the_adapter_triple_is_wired_in_order(self):
        self.assertIs(OPENAI_COMPAT.is_terminal, openai_is_terminal)
        self.assertIs(OPENAI_COMPAT.is_progress, openai_is_progress)
        self.assertIs(OPENAI_COMPAT.error_of, openai_error_of)



class OpenAIAssembly(unittest.TestCase):
    """_assemble_openai's laws — pure, like the adapter above. The
    end-to-end factory witness (a _FakeOpenAI speaking documented frames
    through stream_call) rides the router slice with the _Server harness;
    these pin the read itself."""

    def _asm(self, frames):
        from packages.spine.understand.provider import _assemble_openai
        return _assemble_openai([json.dumps(f) if not isinstance(f, str)
                                 else f for f in frames])

    def test_dual_home_usage_and_model_last_wins(self):
        text, ti, to, served = self._asm([
            {"model": "", "choices": [{"delta": {"role": "assistant",
                                                 "content": ""}}]},
            {"model": "kimi-k3",
             "choices": [{"delta": {"content": "hi"}}]},
            # Moonshot legacy home: usage INSIDE choices[0], on the
            # finish_reason chunk — the #1 wild bug is missing this.
            {"model": "kimi-k3", "choices": [
                {"delta": {}, "finish_reason": "stop",
                 "usage": {"prompt_tokens": 19, "completion_tokens": 3}}]},
        ])
        self.assertEqual((text, ti, to, served), ("hi", 19, 3, "kimi-k3"))

    def test_top_level_usage_wins_and_empty_model_never_overwrites(self):
        text, ti, to, served = self._asm([
            {"model": "srv-a", "choices": [{"delta": {"content": "x"}}]},
            {"model": "", "choices": [],
             "usage": {"prompt_tokens": 7, "completion_tokens": 2}},
        ])
        self.assertEqual((text, ti, to, served), ("x", 7, 2, "srv-a"))

    def test_top_level_usage_BEATS_the_legacy_home(self):
        """The door fed both homes different numbers and the old order
        sealed the LEGACY pair into the immutable ledger. The standard
        home wins now — witnessed with both present and different."""
        _, ti, to, _ = self._asm([
            {"choices": [{"delta": {"content": "x"}, "finish_reason": "stop",
                          "usage": {"prompt_tokens": 7,
                                    "completion_tokens": 9}}],
             "usage": {"prompt_tokens": 1000, "completion_tokens": 2000}},
        ])
        self.assertEqual((ti, to), (1000, 2000))

    def test_hostile_usage_types_never_reach_the_ledger(self):
        _, ti, to, _ = self._asm([
            {"choices": [], "usage": {"prompt_tokens": "19",
                                      "completion_tokens": -5}},
        ])
        self.assertEqual((ti, to), (None, None))

    def test_a_real_error_on_a_chunk_object_is_caught(self):
        kind, msg = openai_error_of(json.dumps(
            {"object": "chat.completion.chunk",
             "error": {"type": "rate_limit", "message": "429"}}))
        self.assertEqual((kind, msg), ("rate_limit", "429"))

    def test_error_null_on_a_healthy_chunk_is_not_a_failure(self):
        self.assertIsNone(openai_error_of(_j(error=None)))

    def test_reasoning_content_is_discarded_never_output(self):
        text, *_ = self._asm([
            {"choices": [{"delta": {"reasoning_content": "let me think"}}]},
            {"choices": [{"delta": {"content": "answer"}}]},
        ])
        self.assertEqual(text, "answer")

    def test_non_string_content_dropped_and_missing_usage_stays_NULL(self):
        text, ti, to, served = self._asm([
            {"choices": [{"delta": {"content": None}}]},
            {"choices": [{"delta": {"content": 42}}]},
            "[DONE]",
        ])
        self.assertEqual((text, ti, to, served), ("", None, None, None))

    def test_the_no_key_law_is_inherited_verbatim(self):
        from packages.spine.understand.provider import make_openai_compat_call
        with self.assertRaises(ValueError):
            make_openai_compat_call(
                model="kimi-k3", api_key="", first_progress_seconds=4.0,
                hard_timeout_seconds=30.0, max_completion_tokens=800,
                host="localhost")


class RouterRegistry(unittest.TestCase):
    """router.py — the egress allowlist is code, and these pin it."""

    def test_the_allowlist_is_exactly_the_three_locked_destinations(self):
        """THE REAL GUARD: it reddens on ANY allowlist change and is
        updated by a reviewed diff, nowhere else. fireworks was REMOVED
        2026-08-19 (MX-04 quarantine) and RE-ENTERED 2026-08-20 by the
        reviewed diff that re-pointed the test below — the founder's key
        minted by his own hand under E9.3 v1.22's recorded act (D-093 as
        superseded; council 5 ruling 2). Three destinations again, exactly
        as the name of this test has said since the lock-in."""
        from packages.spine.understand.router import PROVIDERS
        self.assertEqual(
            {p: (s.host, s.path, s.wire, s.key_env)
             for p, s in PROVIDERS.items()},
            {"anthropic": ("api.anthropic.com", "/v1/messages",
                           "anthropic", "ANTHROPIC_API_KEY"),
             "moonshot": ("api.moonshot.ai", "/v1/chat/completions",
                          "openai_compat", "MOONSHOT_API_KEY"),
             "fireworks": ("api.fireworks.ai",
                           "/inference/v1/chat/completions",
                           "openai_compat", "FIREWORKS_API_KEY")},
            "the egress allowlist moved — adding or changing a "
            "destination is a reviewed act with a reason. fireworks "
            "re-entered 2026-08-20 by a reviewed diff carrying the "
            "ceremonial re-mint's record (router.py's row comment names "
            "it); any OTHER move lands here first, on purpose")

    def test_an_unknown_provider_is_refused_by_name(self):
        from packages.spine.understand.router import build_call
        with self.assertRaises(ValueError):
            build_call(provider="openrouter", model="x",
                       first_progress_seconds=4.0,
                       hard_timeout_seconds=30.0, max_tokens=100)

    def test_the_RE_MINTED_provider_is_constructible_ONLY_with_its_key_and_names_its_ceremony(self):
        """RE-POINTED, never deleted or weakened — the lineage, in order:
        `test_a_missing_key_is_not_constructible` (pre-quarantine: the row
        existed and refused only on the absent key) →
        `test_the_QUARANTINED_provider_is_not_constructible_AT_ALL`
        (MX-04, 2026-08-19: the row itself removed, so the refusal was
        UNCONDITIONAL) → this (2026-08-20: the row re-entered by the
        reviewed diff the quarantine's own comment required, on the
        founder's ceremonial re-mint). The old assertion — refuses without
        a key — SURVIVES as leg (a).

        (a) key ABSENT → `build_call` refuses with the factories' no-key
            refusal (a live call the founder has not funded is not
            constructible);
        (b) key PRESENT, a FAKE literal → a callable comes back, NEVER
            invoked (no network; the package tripwire would refuse it
            anyway);
        (c) the row's comment in `router.py` NAMES the ceremony — `v1.22`
            and the key id `key_6gYkM9Cvo` — read from SOURCE, because the
            citation is a claim about current code and a comment that
            outlives its fact is the class this campaign keeps finding.

        Every environment value here is the test's OWN (`patch.dict`);
        nothing reads the real shell, and `.env` is never opened."""
        import os
        import pathlib
        from unittest import mock
        from packages.spine.understand import router
        from packages.spine.understand.router import build_call
        # (a) — the absence is ASSERTED, not assumed: patch.dict restores
        # whatever the real environment carried when the block exits.
        with mock.patch.dict(os.environ, {}):
            os.environ.pop("FIREWORKS_API_KEY", None)
            with self.assertRaises(ValueError) as ctx:
                build_call(provider="fireworks", model="kimi-k3",
                           first_progress_seconds=4.0,
                           hard_timeout_seconds=30.0, max_tokens=100)
            self.assertNotIn(
                "allowlist", str(ctx.exception),
                "refused as UNKNOWN — the row is not in the allowlist; "
                "the re-entry did not land")
        # (b)
        with mock.patch.dict(os.environ,
                             {"FIREWORKS_API_KEY": "fw-test-fake-key-000000"}):
            call = build_call(provider="fireworks", model="kimi-k3",
                              first_progress_seconds=0.1,
                              hard_timeout_seconds=0.2, max_tokens=10,
                              host="127.0.0.1", port=1, tls=False)
        self.assertTrue(callable(call), "a funded fireworks call must be "
                        "constructible — and it is never invoked here")
        # (c) — the comment that stands directly above the row.
        src = pathlib.Path(router.__file__).read_text()
        at = src.index('"fireworks": ProviderSpec(')
        comment = src[src.rindex('"moonshot": ProviderSpec('):at]
        row = src[at:]
        for needle in ("v1.22", "key_6gYkM9Cvo", "9CHG", "2026-08-20"):
            self.assertIn(needle, comment,
                          f"router.py's fireworks row comment does not name "
                          f"{needle!r} — the ceremony citation is stale or "
                          "missing, and the row is then a bare credential")
        self.assertIn("api.fireworks.ai", row)
        self.assertIn("FIREWORKS_API_KEY", row)


class RouterGuards(unittest.TestCase):
    """The re-door's riders: the two security-bearing cures, witnessed —
    deleting either mutant must turn these red."""

    def test_a_non_loopback_override_is_refused_by_name(self):
        import os
        from packages.spine.understand.router import build_call
        os.environ["MOONSHOT_API_KEY"] = "k"
        try:
            with self.assertRaises(ValueError) as ctx:
                build_call(provider="moonshot", model="m",
                           first_progress_seconds=4.0,
                           hard_timeout_seconds=30.0, max_tokens=10,
                           host="203.0.113.10")
            self.assertIn("loopback", str(ctx.exception))
        finally:
            os.environ.pop("MOONSHOT_API_KEY", None)

    def test_the_key_is_stripped_before_it_can_reach_a_header(self):
        import os
        from packages.spine.understand.router import build_call
        os.environ["MOONSHOT_API_KEY"] = "sk-fake\n"
        try:
            # constructible = the strip happened; an unstripped newline
            # would raise from the header check with the key verbatim.
            call = build_call(provider="moonshot", model="m",
                              first_progress_seconds=0.1,
                              hard_timeout_seconds=0.2, max_tokens=10,
                              host="127.0.0.1", port=1, tls=False)
            self.assertTrue(callable(call))
        finally:
            os.environ.pop("MOONSHOT_API_KEY", None)


class OpenAIWire(unittest.TestCase):
    """End to end: the registry-built call through stream_call against a
    local fake speaking R3's documented Moonshot frames."""

    def test_registry_call_reads_the_documented_wire(self):
        import os, socket, threading
        from packages.spine.tests.local_wire import LocalWire
        from packages.spine.understand.router import build_call

        HEAD = (b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\n"
                b"Transfer-Encoding: chunked\r\n\r\n")

        def chunk(p): return b"%x\r\n%s\r\n" % (len(p), p)
        def frame(o): return chunk(b"data: " + json.dumps(o).encode() + b"\n\n")

        wire = LocalWire()
        self.addCleanup(wire.close)

        def serve():
            # Serve once, then DRAIN BEFORE CLOSING — `test_client.py`'s
            # `_Server` law, mirrored in `test_provider.py`'s
            # `_FakeAnthropic`. `http.client` sends headers and body in
            # TWO `send()` calls and this handler does ONE `recv`, so
            # closing on the unread remainder sends RST, not FIN, and
            # discards the client's still-buffered response mid-read:
            # the gate's recurring `ConnectionResetError [Errno 54]`,
            # measured at 1.33% of wire cases idle / 2.64% under load.
            #
            # **THAT LAST CLAUSE ATTRIBUTED SOMEBODY ELSE'S MEASUREMENT TO
            # THIS CASE, corrected 2026-08-14 by appending rather than
            # rewriting.** The rates it quotes were measured across the
            # wire cases as a group, and an independent re-run localised
            # them: **12/2700 = 0.44% pre-cure under a 10-/12-way squeeze,
            # 0/2700 post — ALL TWELVE in `test_provider.py`'s two
            # `_FakeAnthropic` cases, and ZERO here across 900 samples of
            # this case.** So THIS drain is **PROPHYLACTIC**: the same
            # handler shape under the same law, cured because the law is
            # the law, not because this socket was ever observed to reset.
            # The measured case is `test_provider.py`; a comment that let
            # a borrowed number read as this case's own was presumed shown
            # as confirmed, one file over.
            try:
                c = wire.accept()
            except OSError:
                return
            try:
                c.recv(65536)
                c.sendall(HEAD)
                c.sendall(frame({"id": "c1",
                                 "object": "chat.completion.chunk",
                                 "model": "kimi-k3", "choices": [
                                     {"index": 0,
                                      "delta": {"role": "assistant",
                                                "content": ""},
                                      "finish_reason": None}]}))
                c.sendall(frame({"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {"reasoning_content": "hm"},
                     "finish_reason": None}]}))
                c.sendall(frame({"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {"content": "{\"ok\": true}"},
                     "finish_reason": None}]}))
                # Moonshot shape: usage rides the finish_reason chunk.
                c.sendall(frame({"model": "kimi-k3", "choices": [
                    {"index": 0, "delta": {}, "finish_reason": "stop",
                     "usage": {"prompt_tokens": 19,
                               "completion_tokens": 13}}]}))
                c.sendall(chunk(b"data: [DONE]\n\n"))
                c.sendall(b"0\r\n\r\n")
            except OSError:
                pass                            # the client hung up first
            finally:
                try:
                    c.shutdown(socket.SHUT_WR)
                    while c.recv(65536):
                        pass
                except OSError:
                    pass
                try:
                    c.close()
                except OSError:
                    pass

        threading.Thread(target=serve, daemon=True).start()
        os.environ["MOONSHOT_API_KEY"] = "fake-key-for-the-local-wire"
        try:
            call = build_call(provider="moonshot", model="kimi-k3",
                              first_progress_seconds=4.0,
                              hard_timeout_seconds=30.0, max_tokens=200,
                              host="127.0.0.1", port=wire.port, tls=False)
            with wire.client_connection():
                got = call("u1", "is this campus-relevant?", lambda: None)
        finally:
            os.environ.pop("MOONSHOT_API_KEY", None)
        self.assertEqual(got.output, {"ok": True})
        self.assertEqual((got.tokens_in, got.tokens_out), (19, 13))
        self.assertEqual(got.model_served, "kimi-k3")


class TheRatifiedReasoningControlReachesTheWire(unittest.TestCase):
    """**D-137 ruling 2's WITNESS (the door's F-4 — a ratified
    wire-surface change had zero coverage on either arm).**
    `reasoning_effort` is a reasoning control, not a sampling param;
    the founder ratified "medium" for the understand steps. These legs
    pin the BODY: present exactly when set, absent when None. The
    Anthropic arm is immune by signature (`make_anthropic_call` accepts
    no such param; the router threads it only into the compat branch)."""

    def _capture(self, **kw):
        from packages.spine.understand import provider as prov
        captured = {}

        def fake_stream_call(**s_kw):
            captured.update(s_kw)
            return {"events": ['{"usage": {"prompt_tokens": 1, '
                               '"completion_tokens": 1}, "choices": '
                               '[{"delta": {"content": "{}"}}]}'],
                    }
        real = prov.stream_call
        prov.stream_call = fake_stream_call
        try:
            call = prov.make_openai_compat_call(
                model="m", api_key="k", first_progress_seconds=1.0,
                hard_timeout_seconds=2.0, max_completion_tokens=8,
                host="127.0.0.1", tls=False, **kw)
            call("u1", "hello", lambda *a: None)
        finally:
            prov.stream_call = real
        return captured["body"]

    def test_SET_reaches_the_body_verbatim(self):
        body = self._capture(reasoning_effort="medium")
        self.assertEqual(body.get("reasoning_effort"), "medium")

    def test_NONE_leaves_the_body_untouched(self):
        body = self._capture()
        self.assertNotIn("reasoning_effort", body)


if __name__ == "__main__":
    unittest.main()
