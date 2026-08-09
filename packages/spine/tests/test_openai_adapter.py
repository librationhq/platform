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

    def test_liveness_counts_every_real_frame(self):
        """The house doctrine (door-proven): content, reasoning_content
        (K3's thinking phase is never silence), the role handshake, and
        tool-call fragments are all parseable frames = progress."""
        for frame in (
            _j(),
            _j(choices=[{"delta": {"reasoning_content": "hm"},
                         "finish_reason": None}]),
            _j(choices=[{"delta": {"role": "assistant", "content": ""},
                         "finish_reason": None}]),
            _j(choices=[{"delta": {"tool_calls": [
                {"function": {"name": "f"}}]}, "finish_reason": None}]),
        ):
            self.assertTrue(openai_is_progress(frame))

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

    def test_content_filter_is_a_policy_error_never_a_completion(self):
        kind, _ = openai_error_of(_j(choices=[
            {"delta": {}, "finish_reason": "content_filter"}]))
        self.assertEqual(kind, "content_filter")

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


if __name__ == "__main__":
    unittest.main()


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
