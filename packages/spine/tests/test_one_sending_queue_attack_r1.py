"""#945, the attacker's round one: what the one sending queue does to the people of a notice it cannot send.

Every act is a public entry: `worker.beat` as the application's own role (`spine_app`), with the product's seams for
its clocks (`send_clock`, and the send budget's clock, `send_budget`), the console's approve route through the
in-process `TestClient`, and the rows and follow-ups the product writes, read after the fact. Two shapes no route can
produce are hand-minted the way the tree's own witnesses mint them: an approval sealed before signed words
(`test_one_sending_queue.test_18`, `test_refused_seal_holds_nobody_back`), and a sealed snapshot whose need flag is not
a boolean (`test_restore_reach`'s `fexbadbool`), which the follow-up sweep already isolates per notice.

Each property here holds on main (`631a7264`), where the worker drives a minted notice before it activates it and the
release never reads the need flag.

Fictional data only: area code 415 and `555 01xx` residents, an on-call under area code 617.
"""
import json
import os
import pathlib
import sys
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1


class Clock:
    """The send budget's clock: it moves only when a wire says a call took time."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class Wire:
    """An SMS seam (`sms.py`'s shape) that writes each call's `client_ref` (the delivery row it was handed) to
    `ledger`, and costs `seconds` on the virtual clock for a resident's text."""

    wire = "fake"

    def __init__(self, seconds=1.0):
        self.clock, self.seconds, self.ledger = Clock(), seconds, []

    def send(self, *, endpoint, body, client_ref, subject=None):
        self.ledger.append(client_ref)
        if endpoint != wc.EP_ONCALL:
            self.clock.t += self.seconds
        return f"SM{len(self.ledger):032x}"


def approve(client, notice):
    """THE ONE APPROVE CALL OF THIS MODULE: the console's route, as the seeded seat."""
    wc.approve(client, notice)


class _Campus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "one-sending-queue-attack-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)   # the institution's mirror and the fixtures
        cls.addClassCleanup(cls.conn.close)
        cls.app = psycopg.connect(make_conninfo(db_util.DSN, options="-c role=spine_app"), autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.app.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cls.ontology = wc.open_release(cls.conn)
        wc.set_roster(cls.client)

    def _q(self, sql, args=()):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else cur.rowcount

    def hall(self, **people):
        """A drafted urgent notice over a fresh hall. `people`: `{prefix: high_need}`. Returns `(notice, {prefix:
        ref})`."""
        refs = {k: f"{k}-{wc.letters()}" for k in people}
        notice, _ = wc.drafted(self.conn, self.ontology, {refs[k]: {"high_need": hn} for k, hn in people.items()})
        return str(notice), refs

    def card(self, notice):
        return self._q("SELECT card_id::text FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                       (T1, notice))[0][0]

    def beat(self, at, wire, seconds=SEND_BUDGET_SECONDS):
        """One `worker.beat` at send clock `at`, as the application's role. Returns the whole beat's report."""
        return worker.beat(self.app, tenant_id=T1, adapter=wire, now=wc.NOW, send_clock=at,
                           send_budget=SendBudget(seconds, clock=wire.clock),
                           window_at=lambda moment: "business_hours")

    def texted(self, wire):
        """`{(notice, recipient)}` of every row the wire was handed."""
        return set(self._q("SELECT notice_id::text, recipient_ref FROM spine.delivery_projections "
                           "WHERE tenant_id = %s AND delivery_id::text = ANY(%s)", (T1, wire.ledger)))

    def followed_up(self, notice):
        """The residents of the notice with an open follow-up (a human asked to reach them)."""
        return sorted(m for m, tasks in wc.tasks(self.conn, notice).items() if any(o for _, o in tasks))


class ARefusedNoticeTheClockEnds(_Campus):
    def test_F1_the_people_of_a_notice_whose_words_the_wire_refuses_are_handed_to_a_human_when_its_clock_ends(self):
        """An urgent notice over a hall of two, one of them a declared high-need resident, whose approval carries no
        signed words (a seal from before them; the INSERT-only store holds one only as an inserted row, as
        `test_one_sending_queue.test_18` mints it). The beat arms and mints it, and the wire refuses its words: nobody
        on it can ever be texted. Its own clock then ends (its expiry before the worker's clock and the database's).
        Property: one beat later each of its residents has an open follow-up, a human asked to reach her, as #483's
        design A owes every signed person a dispatch the clock ended did not reach."""
        from packages.spine.notify.compose import NEWEST_SNAPSHOT, rendering_artifact
        from packages.spine.notify.token import snapshot_commitment
        notice, ref = self.hall(o=False, hn=True)
        card = self.card(notice)
        [(snap, _)] = self._q(NEWEST_SNAPSHOT, (T1, card, False))
        art = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=str(snap), notice_id=notice)
        legacy = {k: art[k] for k in ("snapshot_id", "recipient_count", "criteria_version", "criteria_trace",
                                      "sample", "sample_suppressed", "k_threshold")}
        [(approval,)] = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, reason, rendering_hash, artifact, "
            "snapshot_digest) VALUES (%s,%s,%s,'hand-minted seal (attack witness)',%s,%s,%s) RETURNING approval_id",
            (T1, card, wc.SEAT, b"\x00" * 32, json.dumps(legacy),
             snapshot_commitment(self.conn, tenant_id=T1, snapshot_id=str(snap))))
        self.assertEqual(self._q("UPDATE spine.notices SET state = 'approved', approval_id = %s WHERE tenant_id = %s "
                                 "AND notice_id = %s AND state = 'draft'", (approval, T1, notice)), 1)
        s0 = wc.db_now(self.conn)
        wire = Wire()
        self.beat(s0, wire)
        self.assertEqual(self.texted(wire), set(), "precondition: the wire refused the notice's words")
        self.assertEqual(sorted(r[0] for r in wc.rows(self.conn, notice).values()), ["queued", "queued"],
                         "precondition: the notice was minted and its rows wait")
        self.assertEqual(self._q("UPDATE spine.notices SET expiry = %s WHERE tenant_id = %s AND notice_id = %s "
                                 "AND state IN ('dispatching','notice_active')",
                                 (wc.NOW - timedelta(days=1), T1, notice)), 1)
        self.beat(s0 + timedelta(seconds=send.SEND_UNKNOWN_SECONDS + 1), Wire())
        [(ended,)] = self._q("SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                             (T1, notice))
        self.assertEqual(self.followed_up(notice), sorted(ref.values()),
                         f"its clock ended it {ended!r}, and the residents of a notice nobody could send, one of "
                         "them high-need, were never handed to a human")


class AnUnreadableNeedFlag(_Campus):
    def test_F2_one_notice_whose_need_flag_cannot_be_read_holds_nobody_else_back(self):
        """Notice B is approved over a sealed snapshot one of whose traces carries a need flag that is not a boolean
        (a shape this repository does not write; `restore_reach`'s campus sweep isolates it per notice,
        `test_restore_reach`'s `fexbadbool`). Notice O, over a hall of an ordinary and a declared high-need resident,
        is approved beside it. One beat with budget to spare. Property: O's residents are texted on that beat: one
        notice whose need cannot be read never keeps another notice's people from their texts. (On the head the
        release raises before any row is driven, on every beat while B has a due row.)"""
        bad, _ = self.hall(b=False)
        card = self.card(bad)
        self.assertEqual(self._q(
            "INSERT INTO spine.impact_snapshots (tenant_id, card_id, criteria_version, graph_release_ref, "
            "memberships_digest, threshold_versions, recipient_count, inclusion_traces, harm_correction, seeds) "
            "SELECT tenant_id, card_id, criteria_version, graph_release_ref, memberships_digest, threshold_versions, "
            "recipient_count, jsonb_set(inclusion_traces, '{0,high_need}', '\"unreadable\"'::jsonb), "
            "harm_correction, seeds FROM spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s "
            "AND NOT harm_correction", (T1, card)), 1)
        approve(self.client, bad)
        [(flag,)] = self._q("SELECT s.inclusion_traces->0->>'high_need' FROM spine.notices n JOIN spine.approvals a "
                            "ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                            "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
                            "AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
                            "WHERE n.tenant_id = %s AND n.notice_id = %s", (T1, bad))
        self.assertEqual(flag, "unreadable", "precondition: the approval signed the snapshot with the bad flag")
        other, ref = self.hall(o=False, hn=True)
        approve(self.client, other)
        s0 = wc.db_now(self.conn)
        wire = Wire()
        out = self.beat(s0, wire)
        self.assertEqual({r for n, r in self.texted(wire) if n == other}, set(ref.values()),
                         f"one notice's unreadable need flag kept another notice's residents, one of them high-need, "
                         f"from their texts: {out['errors'].get('dispatch')}")


if __name__ == "__main__":
    unittest.main()
