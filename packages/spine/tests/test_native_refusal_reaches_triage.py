# K1 · A COMMITTED NATIVE REFUSAL REACHES TRIAGE BEFORE ITS PASS ENDS.
# RED-FIRST: first written on main 7d9185ace, before any K1 byte was
# carried; it is red on main's code.
"""End to end: the production Anthropic factory against a loopback fake
speaking the documented SSE, `run_pipeline` on a real database with every
migration applied, and the triage reads a human sees.

The documented wire shape of a native refusal (client.py's first-progress
note): HTTP 200, `message_start`, `message_delta` carrying
`stop_reason: "refusal"`, `message_stop`, the chunked terminator — an EMPTY
content array, zero deltas.

FAILURE MODES, enumerated before the code (each one is a way this test
must go red):

1. DETECTION — the provider discards the native `stop_reason` and the
   empty text seals `invalid_output`, so nothing downstream ever learns a
   refusal happened (sabotage S1).
2. ENGAGEMENT — the refusal is sealed but the card is not moved to
   `triage_review` with overlay `engaged`, so `triage_order` (which reads
   only `base = 'triage_review'`) never shows it (sabotage S2).
3. PROJECTION — the card moves, but `card_triage_signals.refused` does not
   read the staged `understand.abstained` refusal, so the card sorts at
   its intake tier instead of refusal rank (sabotage S3).
4. EARLY DELIVERY — the refusal is sealed only when the whole round
   resolves, so one slow sibling (u3, HELD on the wire here) keeps a
   refused card out of the queue until the pass ends (sabotage S4).
   A budget must not be what resolves the held sibling: at the ratified
   `first_progress_seconds` a loaded machine could reach the poll after
   the pipeline had already given up on u3, and round-end delivery would
   then pass for early delivery. So this test raises that budget to 25 s
   (below the fake's 45 s hold and the 30 s round bound) and, while u3
   is held, requires that no step row for u3 and no final
   `understand.pipeline_*` row has been staged for the card.
5. THE CARD-DEADLINE CONFOUND — at `card_landing_seconds` the pass lands
   the card in `triage_review` by itself and stages
   `understand.card_landed`; a pass that merely hit that deadline would
   look engaged. Excluded twice: the budget is raised for this test, and
   the assertions require that NO `understand.card_landed` row exists yet.

Fictional data only: db_util.TENANT and a fictional report text.
"""
import json
import pathlib
import re
import socket
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.own_work import noted_sleeps  # noqa: E402
from packages.spine.tests.test_provider import (  # noqa: E402
    _HEAD, _LAWFUL, _frame)
from packages.spine.triage.order import triage_order  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402
from packages.spine.understand import provider  # noqa: E402
from packages.spine.understand.contracts import STEPS  # noqa: E402

T = db_util.TENANT
_MARK = re.compile(rb"MARK-(u[1-8])-MARK")
_REPORT = "The east elevator in Aspen Hall is stuck between floors."


class _RoutedFakeAnthropic:
    """test_provider's `_FakeAnthropic` pattern, routed per step.

    Each connection is read whole, routed by the marker the stand-in
    prompt carries, answered, then drained before close (the law
    test_provider.py records: FIN first, swallow the rest, never RST).
    u2 sends the documented native refusal; u3 sends NOTHING until the
    test sets `release_u3`; every other step answers lawfully.
    """

    def __init__(self):
        self.release_u3 = threading.Event()
        self.u3_held = threading.Event()
        self.served: list[str] = []
        self._threads: list[threading.Thread] = []
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(16)
        self.sock.settimeout(0.2)
        self.port = self.sock.getsockname()[1]
        self._stop = threading.Event()
        self._accept = threading.Thread(target=self._loop, daemon=True)
        self._accept.start()

    def _loop(self):
        while not self._stop.is_set():
            try:
                c, _ = self.sock.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            t = threading.Thread(target=self._serve, args=(c,), daemon=True)
            self._threads.append(t)
            t.start()

    @staticmethod
    def _read_request(c) -> bytes:
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = c.recv(65536)
            if not chunk:
                return buf
            buf += chunk
        head, _, body = buf.partition(b"\r\n\r\n")
        want = 0
        for line in head.split(b"\r\n"):
            if line.lower().startswith(b"content-length:"):
                want = int(line.split(b":", 1)[1])
        while len(body) < want:
            chunk = c.recv(65536)
            if not chunk:
                break
            body += chunk
        return body

    def _serve(self, c):
        c.settimeout(30)
        try:
            body = self._read_request(c)
            m = _MARK.search(body)
            step = m.group(1).decode() if m else "?"
            if step == "u3":
                self.u3_held.set()
                # HELD ON THE WIRE: no headers, no frames, until the test
                # (or `close`) lets it go.
                self.release_u3.wait()
            c.sendall(_HEAD)
            c.sendall(_frame({"type": "message_start", "message": {
                "id": f"msg_{step}", "model": "claude-haiku-4-5",
                "usage": {"input_tokens": 11, "output_tokens": 1}}}))
            if step == "u2":
                # The documented native refusal: no content block at all.
                c.sendall(_frame({"type": "message_delta",
                                  "delta": {"stop_reason": "refusal",
                                            "stop_sequence": None},
                                  "usage": {"output_tokens": 0}}))
            else:
                text = json.dumps(_LAWFUL.get(step, {}))
                c.sendall(_frame({"type": "content_block_start", "index": 0,
                                  "content_block": {"type": "text",
                                                    "text": ""}}))
                c.sendall(_frame({"type": "content_block_delta", "index": 0,
                                  "delta": {"type": "text_delta",
                                            "text": text}}))
                c.sendall(_frame({"type": "content_block_stop", "index": 0}))
                c.sendall(_frame({"type": "message_delta",
                                  "delta": {"stop_reason": "end_turn"},
                                  "usage": {"output_tokens": 7}}))
            c.sendall(_frame({"type": "message_stop"}))
            c.sendall(b"0\r\n\r\n")
            self.served.append(step)
        except OSError:
            pass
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

    def close(self):
        self.release_u3.set()
        self._stop.set()
        self._accept.join(5)
        for t in list(self._threads):
            t.join(5)
        try:
            self.sock.close()
        except OSError:
            pass


class NativeRefusalReachesTriageTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.watch = psycopg.connect(db_util.DSN, autocommit=True)
        for conn in (cls.conn, cls.watch):
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T,))

    @classmethod
    def tearDownClass(cls):
        cls.watch.close()
        cls.conn.close()
        db_util.stop_db()

    def _card_with_report(self) -> str:
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "content_text, provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'member-k1@example.edu', "
                "'unverified', %s, '{}', 'normal')", (T, card, _REPORT))
        P.enter_understanding(self.conn, tenant_id=T, card_id=card)
        return card

    def _seen(self, card) -> dict:
        with self.watch.cursor() as cur:
            cur.execute("SELECT base, overlay FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s", (T, card))
            base, overlay = cur.fetchone()
            cur.execute(
                "SELECT g.refused, spine.triage_rank(g.tier_rank, "
                "g.degraded, g.refused) FROM spine.card_triage_signals g "
                "WHERE g.tenant_id = %s AND g.card_id = %s", (T, card))
            row = cur.fetchone()
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'understand.card_landed'", (T, card))
            landed_rows = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND literal IN ('understand.pipeline_completed',"
                "'understand.pipeline_degraded')", (T, card))
            final_rows = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND literal IN ('understand.step_completed',"
                "'understand.abstained') AND payload->>'step' = 'u3'",
                (T, card))
            u3_rows = cur.fetchone()[0]
        listed = [r for r in triage_order(self.watch, tenant_id=T)
                  if r["card_id"] == card]
        return {"base": base, "overlay": overlay,
                "refused": row[0] if row else None,
                "rank": row[1] if row else None,
                "listed": listed, "card_landed_rows": landed_rows,
                "final_rows": final_rows, "u3_rows": u3_rows}

    def test_a_native_refusal_is_in_the_queue_while_a_sibling_is_held(self):
        # Neither a deadline landing (failure mode 5) nor a budget that
        # resolves the held u3 (failure mode 4) may stand in for the early
        # delivery: every budget outlasts the poll's hang bound, so only
        # `release_u3` ends the hold.
        budgets = mock.patch.dict(P.BUDGETS, {
            "card_landing_seconds": 600.0, "first_progress_seconds": 600.0,
            "hard_timeout_seconds": 600.0})
        budgets.start()
        self.addCleanup(budgets.stop)

        card = self._card_with_report()
        fake = _RoutedFakeAnthropic()
        self.addCleanup(fake.close)
        call = provider.make_anthropic_call(
            model="claude-haiku-4-5", api_key="test-key",
            first_progress_seconds=P.BUDGETS["first_progress_seconds"],
            hard_timeout_seconds=P.BUDGETS["hard_timeout_seconds"],
            max_tokens=1024, host="127.0.0.1", port=fake.port, tls=False)

        outcome: dict = {}

        def run():
            try:
                outcome["result"] = P.run_pipeline(
                    self.conn, tenant_id=T, card_id=card, call=call,
                    prompts={s: f"MARK-{s}-MARK stand-in prompt"
                             for s in STEPS},
                    input_refs=["report:1"],
                    taxonomy_release="issue-taxonomy/v0",
                    model_for=lambda step: ("claude-haiku-4-5", "20251001"))
            except BaseException as exc:  # noqa: BLE001 — asserted below
                outcome["error"] = exc

        # The refusal's way to the queue has no clock here, so it may not sleep.
        slept = self.enterContext(noted_sleeps())
        worker = threading.Thread(target=run, daemon=True)
        worker.start()
        self.addCleanup(worker.join, 60)
        self.addCleanup(fake.release_u3.set)

        self.assertTrue(fake.u3_held.wait(60),
                        "round 2 never reached the wire (u3 not dispatched)")
        # Poll while u3 is still HELD, for as long as the pass can still
        # deliver; the 60 s only end a hang.
        deadline = time.monotonic() + 60.0
        seen = self._seen(card)
        while worker.is_alive() and time.monotonic() < deadline:
            if (seen["base"] == "triage_review" and seen["refused"]
                    and seen["listed"]):
                break
            time.sleep(0.05)
            seen = self._seen(card)
        self.assertEqual(slept, [])
        self.assertFalse(fake.release_u3.is_set())
        self.assertNotIn("u3", fake.served, "u3 must still be held")
        self.assertEqual((seen["base"], seen["overlay"]),
                         ("triage_review", "engaged"),
                         f"the refused card must be engaged in triage while "
                         f"its sibling is held: {seen}")
        self.assertIs(seen["refused"], True,
                      f"card_triage_signals must read the refusal: {seen}")
        self.assertEqual(len(seen["listed"]), 1,
                         f"triage_order must list the card: {seen}")
        self.assertIs(seen["listed"][0]["floored"], True)
        self.assertEqual(seen["rank"], 1, "refusal rank is rank 1")
        self.assertEqual(seen["card_landed_rows"], 0,
                         "a deadline landing is not an engagement")
        self.assertEqual(seen["final_rows"], 0,
                         f"no final pipeline event while u3 is held: {seen}")
        self.assertEqual(seen["u3_rows"], 0,
                         f"u3 is not sealed while it is held: {seen}")

        fake.release_u3.set()
        worker.join(60)
        self.assertFalse(worker.is_alive(), "the pass must end")
        self.assertNotIn("error", outcome,
                         f"the pass must end without error: "
                         f"{outcome.get('error')!r}")
        self.assertIn("u3", fake.served)
        after = self._seen(card)
        self.assertEqual(after["base"], "triage_review",
                         "the pass must not move the card back")
        self.assertIs(after["refused"], True)


if __name__ == "__main__":
    unittest.main()
