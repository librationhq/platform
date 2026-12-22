"""J-3.delivery, AC-10 — THREE TEXTS LOST ON ONE NOTICE, CARRIED TO A NAMED
HUMAN, AND A STRANGER VERIFIES IT. One public journey on the living loop's
campus (Loop Hall's four residents), walked as one story because its
relationships are what it proves: one recipient's late receipt beside two
recipients still waiting on the same notice, the one resend each, the human
obligation the console shows, and the export a stranger verifies.

Failure modes, named before the code:
  (1) a sibling's late receipt restarts the window of the recipients still
      waiting on the same notice, so their one resend comes late or never;
  (2) a beat inside the window resends early, or opens a task for a
      recipient the reconcile still owns;
  (3) at the window a recipient is resent more than once, or on another
      row's delivery id, or a resend that is lost again is resent again
      past the next window (the bound is one: `send.RESENDS_ON_AMBIGUITY`);
  (4) the person the one resend did not reach is on no queue, or the
      console shows the wrong person, or loses the obligation that was
      already there (Nadia's STOP, `endpoint_suppressed`);
  (5) the export carries the resend out of order (its seal is not between
      the row's two sends), names the wrong people in the obligations, or
      carries a human act nobody did.

WHICH SIDE OF THE LINE (journey 3's rule, kept): after the campus fixture
every human act is an HTTP route and every machine act is `worker.beat`,
here with the injectable send clock (`beat(send_clock=…)`) so the window is
walked, never slept. `Lossy` below is the living loop's SMS fake whose
transport dies after the bytes leave on every first send; the provider kept
Okafor's message, and its message list (`lookup`, the evidence the reconcile
reads) shows it once her receipt arrives. Wren's resend is accepted; Tam's
dies again. The class builds its own database (the living loop's
`setUpClass`), and every read is keyed to this card or notice, so no other
notice can turn it green or red. Fixtures are fictional (555-01xx,
example.edu).

NOT WALKED HERE: the stopped claimant and the expired dispatch claim (#580's
other leg) — no worker road reaches them yet.
"""
import collections
import sys
import pathlib
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    RECONCILIATION_WINDOW as WINDOW)
from packages.spine.notify.sms import SendAmbiguous  # noqa: E402
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402

T1, SEAT, NOW = loop.T1, loop.SEAT, loop.NOW
WREN, OKAFOR, NADIA, TAM = loop.WREN, loop.OKAFOR, loop.NADIA, loop.TAM
EP = loop.EP
LOST = "the transport died after the bytes left"


class Lossy(loop.FakeWire):
    """Every first send dies after the bytes leave; the provider kept
    `kept`'s, and lists it once `receipt_arrived`; a resend to `lose` dies
    again. `calls` is every client ref the wire was handed, in order."""

    def __init__(self, *, kept, lose):
        super().__init__()
        self.kept, self.lose, self.receipt_arrived = kept, lose, False
        self.calls, self.held = [], {}

    def send(self, *, endpoint, body, client_ref):
        self.calls.append(client_ref)
        first = self.calls.count(client_ref) == 1
        if first and endpoint == self.kept:
            self.held[client_ref] = f"SM-held-{client_ref[:8]}"
        if first or endpoint == self.lose:
            raise SendAmbiguous(LOST)
        return super().send(endpoint=endpoint, body=body,
                            client_ref=client_ref)

    def lookup(self, *, client_ref):
        return self.held.get(client_ref) if self.receipt_arrived else None


class AmbiguousSiblings(unittest.TestCase):
    # BORROWED WHOLE, never inherited (journey 3's and 5's pattern).
    setUpClass = loop.LivingLoop.__dict__["setUpClass"]
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]
    _understanding = loop.LivingLoop._understanding
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _sign_in = loop.LivingLoop._sign_in
    _authority = loop.LivingLoop._authority
    _skeptic = loop.LivingLoop._skeptic

    def test_three_texts_LOST_a_SIBLINGS_receipt_and_a_STRANGER_VERIFIES(
            self):
        sign, _, ca_path = self._authority()

        def beat(wire=None, at=None, signer=None):
            out = worker.beat(self.conn, tenant_id=T1, adapter=wire,
                              understanding=self._understanding(),
                              sign=signer, now=NOW, send_clock=at)
            self.assertEqual(out["errors"], {}, out)
            return out

        def rows():
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT recipient_ref, delivery_id::text, state, "
                    "receipt_ref, attempt_count, updated_at FROM "
                    "spine.delivery_projections WHERE tenant_id = %s AND "
                    "notice_id = %s AND channel = 'sms'", (T1, notice))
                return {r[0]: r[1:] for r in cur.fetchall()}

        def waiting(since):
            got = rows()
            return {m: (got[m][1], got[m][3], got[m][4]) for m in (WREN, TAM)
                    }, dict.fromkeys((WREN, TAM),
                                     ("outcome_ambiguous", 1, since))

        def resends():
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT payload->>'delivery_id', payload->>'attempt' "
                    "FROM spine.event_staging WHERE tenant_id = %s AND "
                    "card_id = %s AND literal = "
                    "'delivery.resent_on_ambiguity'", (T1, card))
                return sorted(cur.fetchall())

        def owed():
            r = self.client.get("/api/console/escalations")
            self.assertEqual(r.status_code, 200, r.text)
            return sorted((e["member_ref"], e["reason"], e["high_need"])
                          for e in r.json()["escalations"]
                          if e["notice_id"] == notice)

        def emails():
            with self.conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM spine.delivery_projections "
                            "WHERE tenant_id = %s AND notice_id = %s AND "
                            "channel = 'email'", (T1, notice))
                return cur.fetchone()[0]

        # ── ① a member reports; the beat drafts; a named human signs.
        card = self._report("The east stair of Loop Hall is dark and its "
                            "exit sign is out.")
        beat()
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        self._sign_in()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        signed = self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "every Loop Hall resident must know the stair "
                            "is dark",
                  "rendering_hash": digest})
        self.assertEqual(signed.status_code, 200, signed.text)

        # ── ② the wire: three texts lost in transit, Nadia's STOP honored.
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            s0 = cur.fetchone()[0].replace(microsecond=0) + timedelta(
                seconds=1)
        wire = Lossy(kept=EP[OKAFOR], lose=EP[TAM])
        beat(wire, s0)
        first = rows()
        ids = {m: first[m][0] for m in (WREN, OKAFOR, TAM)}
        self.assertEqual({m: (r[1], r[3], r[4]) for m, r in first.items()
                          if m != NADIA},
                         dict.fromkeys(ids, ("outcome_ambiguous", 1, s0)))
        self.assertEqual(first[NADIA][1], "endpoint_suppressed")
        self.assertEqual(emails(), 0, "an SMS-only journey minted email rows")
        self.assertEqual(sorted(wire.calls), sorted(ids.values()))
        self.assertEqual(owed(), [(NADIA, "endpoint_suppressed", False)],
                         "the obligation already owed is not on the queue")

        # ── ③ five minutes in, Okafor's late receipt arrives: her row
        # reconciles, and her two siblings keep the clock their window
        # started on (failure mode 1).
        wire.receipt_arrived = True
        out = beat(wire, s0 + timedelta(minutes=5))
        self.assertEqual(out["dispatch"]["reconcile"],
                         {**dict.fromkeys(out["dispatch"]["reconcile"], 0),
                          "reconciled": 1, "waiting": 2})
        self.assertEqual(rows()[OKAFOR][1:4],
                         ("dispatched", wire.held[ids[OKAFOR]], 1))
        self.assertEqual(*waiting(s0),
                         msg="a sibling's receipt restarted the others' "
                             "window")
        self.assertEqual(resends(), [])
        self.assertEqual(owed(), [(NADIA, "endpoint_suppressed", False)])

        # ── ④ a beat just inside the window: no resend, no new task, and
        # both clocks still where they started (failure mode 2).
        out = beat(wire, s0 + WINDOW - timedelta(microseconds=1))
        self.assertEqual(out["dispatch"]["reconcile"],
                         {**dict.fromkeys(out["dispatch"]["reconcile"], 0),
                          "waiting": 2})
        self.assertEqual(*waiting(s0))
        self.assertEqual(resends(), [])
        self.assertEqual(len(wire.calls), 3, "a text was sent inside the "
                         "window")
        self.assertEqual(owed(), [(NADIA, "endpoint_suppressed", False)])

        # ── ⑤ at the window: one resend each, on its own delivery id;
        # Wren's is accepted, Tam's is lost again, and the console shows Tam
        # owed under `outcome_unknown` beside Nadia (modes 3 and 4).
        out = beat(wire, s0 + WINDOW)
        self.assertEqual(out["dispatch"]["reconcile"]["resent"], 2,
                         out["dispatch"])
        self.assertEqual(resends(), sorted((ids[m], "2") for m in (WREN, TAM)))
        self.assertEqual(collections.Counter(wire.calls),
                         {ids[OKAFOR]: 1, ids[WREN]: 2, ids[TAM]: 2})
        now_rows = rows()
        self.assertEqual({m: now_rows[m][1:] for m in (WREN, TAM)}, {
            WREN: ("dispatched", f"SM-{ids[WREN][:8]}", 2, s0 + WINDOW),
            TAM: ("outcome_ambiguous", None, 2, s0 + WINDOW)},
            "the lost resend's row does not start its window at the resend")
        self.client.cookies.clear()
        self.assertEqual(self.client.get("/api/console/escalations"
                                         ).status_code, 401)
        self._sign_in()
        self.assertEqual(owed(), [(NADIA, "endpoint_suppressed", False),
                                  (TAM, "outcome_unknown", False)],
                         "the person the one resend did not reach has no "
                         "human, or a reached person has one")

        # ── ⑥ past the next window: the bound holds (mode 3).
        out = beat(wire, s0 + 2 * WINDOW + timedelta(minutes=1))
        self.assertEqual(out["dispatch"]["reconcile"],
                         {**dict.fromkeys(out["dispatch"]["reconcile"], 0),
                          "exhausted": 1})
        self.assertEqual(collections.Counter(wire.calls)[ids[TAM]], 2)
        self.assertEqual(rows()[TAM][1:],
                         ("outcome_ambiguous", None, 2, s0 + WINDOW))
        self.assertEqual(len(resends()), 2)
        self.assertEqual(emails(), 0)
        self.assertEqual(owed(), [(NADIA, "endpoint_suppressed", False),
                                  (TAM, "outcome_unknown", False)])

        # ── ⑦ the stranger: one beat folds and anchors; the export is
        # refused to a cookieless caller and verified by the published CLI
        # in its own process, the CA and the head pinned (mode 5).
        beat(signer=sign)
        self.client.cookies.clear()
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card}/export").status_code, 401)
        mine = [e for e in self._skeptic(card, ca_path)
                if e["card_id"] == card]
        sends = collections.defaultdict(list)
        for e in mine:
            p = e["payload"]
            if e["literal"] == "delivery.state_changed" and \
                    p.get("from") == "sending":
                sends[p["delivery_id"]].append((e["seq"], p["to"]))
        # every exported resend, counted, not keyed: one per row, each
        # the resend job's own, attempt 2, on SMS, on this notice
        resent = [e for e in mine
                  if e["literal"] == "delivery.resent_on_ambiguity"]
        self.assertEqual(
            sorted((e["payload"]["delivery_id"], e["payload"]["channel"],
                    e["payload"]["attempt"], e["payload"]["notice_id"],
                    e["actor_type"], e["actor_ref"]) for e in resent),
            sorted((ids[m], "sms", 2, notice, "system_job",
                    "spine.an_ambiguous_send_is_resent_once")
                   for m in (WREN, TAM)))
        at = {e["payload"]["delivery_id"]: e["seq"] for e in resent}
        for m, last in ((WREN, "dispatched"),
                        (TAM, "outcome_ambiguous")):
            (s1, to1), (s2, to2) = sends[ids[m]]
            self.assertEqual((to1, to2), ("outcome_ambiguous", last), m)
            self.assertLess(s1, at[ids[m]], m)
            self.assertLess(at[ids[m]], s2, m)
        # the late receipt, in the same verified export: Okafor's one send
        # went ambiguous, and the reconcile moved it onto her accept rung
        (s1, to1), = sends[ids[OKAFOR]]
        late = [(e["seq"], e["payload"]["from"], e["payload"]["to"],
                 e["payload"].get("wire"), e["payload"].get("channel"))
                for e in mine if e["literal"] == "delivery.state_changed"
                and e["payload"]["delivery_id"] == ids[OKAFOR]
                and e["payload"]["from"] == "outcome_ambiguous"]
        self.assertEqual(to1, "outcome_ambiguous")
        self.assertEqual([x[1:] for x in late], [
            ("outcome_ambiguous", "dispatched", "fake", "sms")])
        self.assertLess(s1, late[0][0])
        # each human follow-up names its person, its reason and THIS notice
        self.assertEqual(
            sorted((e["payload"]["member_ref"], e["payload"]["reason"],
                    e["payload"]["high_need"], e["payload"]["notice_id"])
                   for e in mine if e["literal"] == "restore_reach.opened"),
            [(NADIA, "endpoint_suppressed", False, notice),
             (TAM, "outcome_unknown", False, notice)])
        self.assertEqual(
            collections.Counter((e["literal"], e["actor_ref"]) for e in mine
                                if e["actor_type"] == "human"),
            {("report.received", "wren@example.edu"): 1,
             ("notice.approved", SEAT): 1})


if __name__ == "__main__":
    unittest.main()
