# D5 piece 3 · THE REAL PROVIDER `call`, WITNESSED AGAINST A LOCAL FAKE.
# RED-FIRST.
#
# Never the live provider: a fake that speaks Anthropic's documented SSE
# is the only honest way to witness assembly + usage-extraction, and the
# transport's own stall/dribble/refuse/die laws already live in
# test_client.py. The load-bearing law here is the LAST one: the token
# usage the real call reads out must reach `ai_runs`, or D5 piece 1's
# spend breaker sums zeros forever.
import json
import pathlib
import socket
import sys
import threading
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import provider  # noqa: E402
from packages.spine.understand import spend as S  # noqa: E402
from packages.spine.understand.client import CallResult  # noqa: E402
from packages.spine.understand.contracts import STEPS  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402

T = db_util.TENANT

_HEAD = (b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\n"
         b"Transfer-Encoding: chunked\r\n\r\n")


def _chunk(payload: bytes) -> bytes:
    return b"%x\r\n%s\r\n" % (len(payload), payload)


def _frame(obj: dict) -> bytes:
    return _chunk(b"data: " + json.dumps(obj).encode() + b"\n\n")


#: A well-formed U1 claim — what the model is prompted to return.
_CLAIM = {"rationale": "clear", "confidence": 0.9, "campus_relevant": True,
          "emergency_like": False, "person_implicating": False}


class _FakeAnthropic:
    """A local server speaking Anthropic's documented streaming frames."""

    def __init__(self, *, text: str, input_tokens=11, output_tokens=7):
        self._text = text
        self._in = input_tokens
        self._out = output_tokens
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(1)
        self.port = self.sock.getsockname()[1]
        threading.Thread(target=self._serve, daemon=True).start()

    def _serve(self):
        # **DRAIN BEFORE CLOSING** — the law `test_client.py`'s `_Server`
        # already carries, and the root of the gate's recurring
        # `ConnectionResetError: [Errno 54]`. `http.client` sends headers
        # and body in TWO `send()` calls and this handler does ONE
        # `recv`, so the body is often still unread — and closing a
        # socket with unread data sends **RST, not FIN**, which discards
        # the client's still-buffered response mid-read.
        #
        # DELETING THE EAGER `close()` WAS NOT THE CURE, MEASURED: `c` is
        # a local, so it is reclaimed at scope exit and the RST simply
        # moved a few microseconds later — turning a deterministic break
        # into a flake. A probe mirroring this handler byte for byte,
        # closing NOTHING explicitly, still left unread request bytes on
        # **7%** of connections and still reset the client. Across the
        # three shipped wire cases at tip: **12/900 (1.33%) idle,
        # 95/3600 (2.64%) under a CPU squeeze — and 0/8100 after this
        # drain.** A harness bug, but `npm run gate` is the success
        # condition and it was nondeterministic.
        #
        # **RE-MEASURED INDEPENDENTLY (2026-08-14), APPENDED RATHER THAN
        # REWRITTEN — the numbers above are this commit's own and the
        # ones below are a second lens's.** Under a 10-/12-way squeeze
        # the door measured **12/2700 = 0.44% pre-cure, 0/2700 post** —
        # and **all twelve were HERE**, in this file's two `_FakeAnthropic`
        # cases. Zero appeared in `test_openai_adapter.py`'s wire case
        # across 900 samples of it. So the rate is real and this handler
        # is where it was measured; the identically-shaped drain in the
        # OpenAI-side fake is **PROPHYLACTIC** — same shape, same law, no
        # observed flake of its own. Measured-versus-inherited, said
        # plainly, because a cure that borrows another case's evidence is
        # a claim nobody checked.
        try:
            c, _ = self.sock.accept()
        except OSError:
            return
        try:
            c.recv(65536)
            c.sendall(_HEAD)
            c.sendall(_frame({"type": "message_start", "message": {
                "id": "msg_1",
                "usage": {"input_tokens": self._in, "output_tokens": 1}}}))
            c.sendall(_frame({"type": "content_block_start", "index": 0,
                              "content_block": {"type": "text", "text": ""}}))
            # the model's answer streamed in two text deltas, as it
            # really is.
            half = len(self._text) // 2
            for piece in (self._text[:half], self._text[half:]):
                c.sendall(_frame({
                    "type": "content_block_delta", "index": 0,
                    "delta": {"type": "text_delta", "text": piece}}))
                time.sleep(0.01)
            c.sendall(_frame({"type": "content_block_stop", "index": 0}))
            c.sendall(_frame({"type": "message_delta",
                              "delta": {"stop_reason": "end_turn"},
                              "usage": {"output_tokens": self._out}}))
            c.sendall(_frame({"type": "message_stop"}))
            c.sendall(b"0\r\n\r\n")
        except OSError:
            pass                                # the client hung up first
        finally:
            try:
                # FIN first, so the client finishes and closes; then
                # swallow whatever of the request is still queued, so the
                # close below meets an EMPTY receive buffer and sends FIN
                # rather than RST.
                c.shutdown(socket.SHUT_WR)
                while c.recv(65536):
                    pass
            except OSError:
                pass
            for s in (c, self.sock):            # single-shot: no lingering
                try:                            # listener, no leaked fd
                    s.close()
                except OSError:
                    pass


class ProviderAssemblyTest(unittest.TestCase):
    """No DB — request/response assembly + the refusal."""

    def test_assemble_reads_text_and_usage_out_of_the_stream(self):
        events = [
            json.dumps({"type": "message_start", "message": {
                "usage": {"input_tokens": 11, "output_tokens": 1}}}),
            json.dumps({"type": "content_block_delta",
                        "delta": {"type": "text_delta", "text": '{"a":'}}),
            json.dumps({"type": "content_block_delta",
                        "delta": {"type": "text_delta", "text": '1}'}}),
            json.dumps({"type": "message_delta",
                        "usage": {"output_tokens": 7}}),
            json.dumps({"type": "message_stop"}),
        ]
        text, t_in, t_out, _served = provider._assemble(events)
        self.assertEqual(text, '{"a":1}')
        self.assertEqual((t_in, t_out), (11, 7))

    def test_missing_usage_seals_NULL_not_a_fabricated_zero(self):
        text, t_in, t_out, _served = provider._assemble(
            [json.dumps({"type": "content_block_delta",
                         "delta": {"type": "text_delta", "text": "hi"}})])
        self.assertEqual(text, "hi")
        self.assertEqual((t_in, t_out), (None, None))

    def test_a_non_string_text_delta_is_dropped_not_stringified(self):
        # A door's P3: `str(None)` == "None" (or a number's digits) would
        # inject text the model never wrote. Only a real string counts.
        events = [
            json.dumps({"type": "content_block_delta",
                        "delta": {"type": "text_delta", "text": None}}),
            json.dumps({"type": "content_block_delta",
                        "delta": {"type": "text_delta", "text": "real"}}),
            json.dumps({"type": "content_block_delta",
                        "delta": {"type": "text_delta", "text": 42}}),
        ]
        text, _, _, _served = provider._assemble(events)
        self.assertEqual(text, "real")

    def test_no_key_REFUSES_to_build_a_live_call(self):
        with self.assertRaises(ValueError):
            provider.make_anthropic_call(
                model="claude-haiku-4-5", api_key="",
                first_progress_seconds=2.0, hard_timeout_seconds=5.0,
                max_tokens=1024)

    def test_the_factory_calls_the_fake_and_returns_a_CallResult(self):
        server = _FakeAnthropic(text=json.dumps(_CLAIM),
                                input_tokens=11, output_tokens=7)
        call = provider.make_anthropic_call(
            model="claude-haiku-4-5", api_key="test-key",
            first_progress_seconds=2.0, hard_timeout_seconds=5.0,
            max_tokens=1024, host="127.0.0.1", port=server.port, tls=False)
        result = call("u1", "is this campus-relevant?", lambda: None)
        self.assertIsInstance(result, CallResult)
        self.assertEqual(result.output, _CLAIM)        # parsed model JSON
        self.assertEqual(result.tokens_in, 11)
        self.assertEqual(result.tokens_out, 7)

    def test_a_malformed_answer_comes_back_as_raw_text_not_a_guess(self):
        server = _FakeAnthropic(text="not json at all")
        call = provider.make_anthropic_call(
            model="claude-haiku-4-5", api_key="test-key",
            first_progress_seconds=2.0, hard_timeout_seconds=5.0,
            max_tokens=1024, host="127.0.0.1", port=server.port, tls=False)
        result = call("u1", "prompt", lambda: None)
        # the raw string rides back; parse_response turns it into an honest
        # invalid_output abstention downstream, never a fabricated claim.
        self.assertEqual(result.output, "not json at all")


class ProviderTokenFlowTest(unittest.TestCase):
    """The load-bearing law: a real call's usage reaches `ai_runs`, so the
    spend breaker (piece 1) sees real money."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _card(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            return str(cur.fetchone()[0])

    def test_CallResult_tokens_reach_ai_runs_and_the_spend_reader(self):
        card = self._card()

        output = {"rationale": "ok", "confidence": 0.9,
                  "campus_relevant": True, "emergency_like": False,
                  "person_implicating": False}

        def call(step, prompt, on_progress):
            on_progress()
            # U1 spends 1,000,000 in + 2,000,000 out — priced by the seeded
            # rates ($3 + $30) that is exactly $33 of real, ledgered spend.
            # The other steps return a BARE dict (NULL tokens) so the spend
            # delta is U1's alone and this witness stays exact.
            if step == "u1":
                return CallResult(output, 1_000_000, 2_000_000)
            return output

        before = S.spend_this_month_usd(self.conn, tenant_id=T)
        P.run_pipeline(
            self.conn, tenant_id=T, card_id=card, call=call,
            prompts={s: f"prompt for {s}" for s in STEPS},
            input_refs=["report:1"], taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

        row = None
        with self.conn.cursor() as cur:
            cur.execute("SELECT tokens_in, tokens_out FROM spine.ai_runs "
                        "WHERE card_id = %s AND step = 'u1'", (card,))
            row = cur.fetchone()
        self.assertEqual(row, (1_000_000, 2_000_000),
                         "the real call's usage must be SEALED, not NULL")
        after = S.spend_this_month_usd(self.conn, tenant_id=T)
        self.assertAlmostEqual(after - before, 33.0, places=3,
                               msg="the spend breaker must see the real spend")

    def test_a_bare_dict_call_still_seals_NULL_tokens(self):
        """Backward-compatible: a fake that returns a bare output — every
        other test in the suite — records NULL tokens, exactly as before."""
        card = self._card()

        def call(step, prompt, on_progress):
            on_progress()
            return {"rationale": "ok", "confidence": 0.9,
                    "campus_relevant": True, "emergency_like": False,
                    "person_implicating": False}

        P.run_pipeline(
            self.conn, tenant_id=T, card_id=card, call=call,
            prompts={s: f"prompt for {s}" for s in STEPS},
            input_refs=["report:1"], taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

        with self.conn.cursor() as cur:
            cur.execute("SELECT tokens_in, tokens_out FROM spine.ai_runs "
                        "WHERE card_id = %s AND step = 'u1'", (card,))
            self.assertEqual(cur.fetchone(), (None, None))


if __name__ == "__main__":
    unittest.main()
