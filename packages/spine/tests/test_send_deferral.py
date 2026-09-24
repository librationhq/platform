"""G-23 D3b — THE WIRE MUST OBEY THE CLOCK.

`plan_channels` can be perfect and quiet hours still be theatre: if the
send worker picks up a row whose `deferred_until` has not passed, the
notice goes out at 2:14 AM anyway and the whole feature is a comment. This
is the property that makes the rest of D3 real, so it is witnessed against
the REAL producer — `run_send` and `_drive_queued`, not a stub.

Also witnessed here, because both are claims the D3a commit made in prose:

  * a HELD delivery stays `queued`, so `mark_ambiguous` — which sweeps
    only `sending` — can never count it unreached. Canon requires exactly
    that ("the unreached timer runs from actual dispatch, so a held
    routine notice is never falsely counted unreached"), and D3a asserted
    it "holds by construction" without ever running it.
  * the deferral clock cannot be pushed back by a resume loop. 0075's
    guard refuses it in SQL; this proves the WORKER does not try, because
    a worker that re-defers on every pass turns a hold into an indefinite
    one and canon calls that "a drop with a dashboard entry".
"""
import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    release_deferred, resume_send)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "deferral-graph/v1"
# `release_deferred` sweeps the whole TENANT, so two fixtures sharing a
# number made one test's send indistinguishable from another's leftover.
# 555-01xx register, one per fixture.
SUFFIXES = ("held", "live", "sweep", "push", "rel", "future", "freeze")
PHONE = {s: f"+155501{50 + i}" for i, s in enumerate(SUFFIXES)}
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class Adapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class Deferral(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # 0083: the gravest switch refuses an ANONYMOUS flip, and
            # the freeze legs below are thrown by bare SQL — so the
            # fixture names itself, once, for the whole session.
            cur.execute("SELECT set_config('app.freeze_actor','test-"
                        "fixture',false), set_config('app.freeze_reason',"
                        "'fixture: the freeze legs under witness',false)")
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-23 D3)',"
                "'2026-08-07','the deferral campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"d3"}'))
            for sfx in SUFFIXES:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-d3-{sfx}",
                     f"Deferral Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _dispatching_notice(self, sfx, deferred_until):
        """Walk the real producers to an approved notice, then stage one
        queued delivery carrying `deferred_until`."""
        space = f"space-d3-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            ref = f"d3-{sfx}-00"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)", (T1, ref, space, NOW - timedelta(days=30),
                           NOW - timedelta(hours=1), NOW))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,'sms',%s,'sis.contacts',%s,%s)",
                (T1, ref, PHONE[sfx], NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Deferral Hall")
        notice = drafted["notice_id"]
        # **THE ROWS ARE MINTED INSIDE `run_send`**, so a clock cannot be
        # set on them beforehand. The honest fixture is the one the crash
        # paths already use: put the notice in `dispatching` and insert the
        # queued delivery directly (exactly as db/apply_harness.py does),
        # then drive it with `resume_send` — a REAL producer of the same
        # `_drive_queued` loop `run_send` uses, not a stub of it.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "deferred_until) VALUES (%s,%s,%s,'sms',%s,"
                "'queued',%s)", (T1, notice, ref, PHONE[sfx],
                                 deferred_until))
        return notice

    def test_the_WIRE_REFUSES_a_row_whose_clock_has_NOT_PASSED(self):
        """The property the whole feature rests on. A held row must not be
        picked up, no matter how many times the worker runs."""
        notice = self._dispatching_notice(
            "held", datetime.now(timezone.utc) + timedelta(hours=6))
        adapter = Adapter()
        resume_send(self.conn, tenant_id=T1, notice_id=notice,
                    adapter=adapter)
        self.assertEqual(adapter.sent, [],
                         "the wire sent a message that was held until "
                         "morning — quiet hours are a comment, not a law")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.delivery_projections "
                        "WHERE notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "queued",
                             "a held delivery left `queued`")

    def test_a_row_whose_clock_HAS_passed_is_SENT(self):
        """The other side of the same law: an elapsed deferral must not
        become a permanent hold. Canon calls an indefinite visible hold
        "a drop with a dashboard entry"."""
        notice = self._dispatching_notice(
            "live", datetime.now(timezone.utc) - timedelta(minutes=1))
        adapter = Adapter()
        resume_send(self.conn, tenant_id=T1, notice_id=notice,
                    adapter=adapter)
        self.assertIn(PHONE["live"], adapter.sent,
                      "an ELAPSED deferral was treated as a hold — the "
                      "message never went at all")

    def test_A_HELD_ROW_IS_RELEASED_and_is_NOT_STRANDED_FOREVER(self):
        """**THE TRAP THE FIRST CURE BUILT.** Making the wire obey the
        clock is only half a law. `_activate` moves a notice to
        `notice_active` as soon as its DUE rows are driven, and
        `resume_send` refuses anything that is not `dispatching` — so the
        held row had NOTHING that would ever pick it up again. A hold
        nothing can lift is not a hold; canon calls it "a drop with a
        dashboard entry". This witness found it by resuming twice, and
        `release_deferred` is the answer.
        """
        notice = self._dispatching_notice(
            "rel", datetime.now(timezone.utc) + timedelta(hours=6))
        adapter = Adapter()
        # The real sequence, not a shortcut: the resume drives nothing
        # (the row is not due) and activates the notice anyway, shutting
        # the door behind the held row. Then the clock passes — expressed
        # as a lawful BRING-FORWARD, the only direction 0075 permits.
        resume_send(self.conn, tenant_id=T1, notice_id=notice,
                    adapter=Adapter())
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET "
                        "deferred_until = now() - interval '1 minute' "
                        "WHERE notice_id = %s", (notice,))
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "notice_active",
                             "the fixture did not shut the resume door — "
                             "this test would prove nothing")
        with self.assertRaises(ValueError):
            resume_send(self.conn, tenant_id=T1, notice_id=notice,
                        adapter=Adapter())
        out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self.assertIn(PHONE["rel"], adapter.sent,
                      "a due row on an ACTIVE notice was never released — "
                      "the hold became permanent")
        self.assertTrue(any(r["notice_id"] == notice for r in out))

    def test_the_release_sweep_LEAVES_A_ROW_THAT_IS_NOT_YET_DUE(self):
        """The sweeper must not become a way around the window it exists
        to serve.

        **THIS IS GUARDED AT TWO LAYERS AND ONLY ONE IS LOAD-BEARING —
        MY OWN SABOTAGE SAID SO.** Removing `deferred_until <= now()` from
        `release_deferred`'s scan left this test GREEN, because
        `_drive_queued` filters the clock again when it picks rows up. So
        the sweeper's own filter is an optimisation and a second layer,
        not the guard; the guard is in the drive loop, and the sabotage
        that DOES redden this is D1's. Naming that is the difference
        between defence in depth and a probe that passes for the wrong
        reason — the class `db/apply_harness.py` already calls out: "a
        probe shadowed by another law proves the wrong thing"."""
        notice = self._dispatching_notice(
            "future", datetime.now(timezone.utc) + timedelta(hours=6))
        adapter = Adapter()
        release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self.assertNotIn(PHONE["future"], adapter.sent,
                         "the release sweep sent a row whose hold had not "
                         "elapsed — the sweeper defeated the window")

    def test_the_WIRE_NEVER_PUSHES_A_DEFERRAL_BACK(self):
        """0075 refuses a lengthened deferral in SQL. This proves the
        WORKER does not attempt one: a resume loop that re-defers on every
        pass turns a hold into an indefinite one, and it would raise
        against the guard rather than fail quietly — so a passing resume
        IS the proof that no push-back was tried."""
        when = datetime.now(timezone.utc) + timedelta(hours=6)
        notice = self._dispatching_notice("push", when)
        adapter = Adapter()
        for _ in range(3):
            release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        with self.conn.cursor() as cur:
            cur.execute("SELECT deferred_until FROM "
                        "spine.delivery_projections WHERE notice_id = %s",
                        (notice,))
            after = cur.fetchone()[0]
        self.assertEqual(after, when,
                         "the resume loop moved the deferral clock")
        self.assertNotIn(PHONE["push"], adapter.sent,
                         "a held row was sent on resume")

    def test_A_FREEZE_THROWN_WHILE_A_ROW_IS_HELD_BITES_ON_RELEASE(self):
        """**THE KILL SWITCH MUST OUTLIVE THE HOLD.** A routine notice is
        held overnight; at 3 AM a named human throws the send freeze
        because something is wrong. Morning comes, the clock elapses, and
        `release_deferred` picks the row up — the freeze has to bite THERE,
        or the hold has quietly created a window in which the emergency
        stop does not apply.

        It does bite, and not because I wired it: `_move`'s `queued →
        sending` UPDATE carries the freeze legs (the D1 door's F2), so
        every path to the wire inherits them, including one written
        afterwards. This witness pins that inheritance rather than
        assuming it — the same mistake I made about this function's
        concurrency, where I named a double-send hazard and then found
        `_move`'s compare-and-swap had made it impossible all along.
        """
        notice = self._dispatching_notice(
            "freeze", datetime.now(timezone.utc) - timedelta(minutes=1))
        # the throw ASKS FIRST (`AND NOT frozen`, `DO NOTHING`), because
        # 0083 refuses by name a write that puts the switch where it
        # already is — and a fixture seating a world is not an act.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenant_send_freeze SET frozen = true, "
                        "reason = 'probe: thrown while a notice was held' "
                        "WHERE tenant_id = %s AND NOT frozen", (T1,))
            if cur.rowcount == 0:
                cur.execute(
                    "INSERT INTO spine.tenant_send_freeze (tenant_id, "
                    "frozen, reason) VALUES (%s, true, 'probe: thrown "
                    "while a notice was held') ON CONFLICT (tenant_id) "
                    "DO NOTHING", (T1,))
        adapter = Adapter()
        try:
            try:
                release_deferred(self.conn, tenant_id=T1, adapter=adapter)
            except Exception:
                # A refusal is a lawful outcome here; a SEND is not.
                pass
            self.assertNotIn(
                PHONE["freeze"], adapter.sent,
                "a freeze thrown while the notice was held did not bite "
                "when the hold lifted — the hold opened a window where the "
                "emergency stop did not apply")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenant_send_freeze SET frozen = "
                            "false WHERE tenant_id = %s AND frozen", (T1,))

    def test_the_NOTICE_CARRIES_ITS_URGENCY_CLASS_from_the_draft(self):
        """Canon: "each notice carries an urgency class." Until 0075 none
        did -- U4 produced one and it died with the call. The class is
        written at DRAFT time because it is a fact about the notice, not
        something to re-derive at send time, where the audience is already
        sealed and nobody is looking."""
        # Its OWN membership: relying on one a later-running test creates
        # made this pass or fail on alphabetical ordering, which is not a
        # property of the code under test.
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,'d3-urg-00','space-d3-held',"
                "'residence',%s,'sis.housing',%s,%s)",
                (T1, NOW - timedelta(days=30), NOW - timedelta(hours=1),
                 NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card,
            entities=["space-d3-held"], owner_ref="ops-lead", now=NOW,
            urgency="urgent", safety_adjacent=True)
        with self.conn.cursor() as cur:
            cur.execute("SELECT urgency, safety_adjacent FROM spine.notices "
                        "WHERE notice_id = %s", (drafted["notice_id"],))
            self.assertEqual(cur.fetchone(), ("urgent", True),
                             "the notice did not carry the class it was "
                             "drafted with")

    def test_an_UNRATIFIED_urgency_word_is_REFUSED_at_the_draft(self):
        """A caller passing 'high' or 'p1' must meet the ratified
        vocabulary, not a constraint violation halfway through a draft --
        and never a silently-stored word the cascade would then treat as
        unclassified."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        with self.assertRaises(ValueError) as caught:
            assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                             entities=["space-d3-held"],
                             owner_ref="ops-lead", now=NOW, urgency="p1")
        self.assertIn("ratified", str(caught.exception).lower())

    def test_TRIPWIRE_the_ambiguity_sweep_never_reaches_a_HELD_row(self):
        """**THIS IS A TRIPWIRE, NOT A DISCOVERY, AND THE DIFFERENCE IS
        WORTH STATING.** `mark_ambiguous` filters `state = 'sending'` and a
        held row is `queued`, so it is out of the sweep today whatever this
        test does — it cannot fail against the current code. What it guards
        is the plausible future edit: someone widens the sweep to `queued`
        to chase "stuck" rows, and every held routine notice is instantly
        recorded as an unknown outcome for a person who was never messaged
        at all. Canon requires the opposite ("the unreached timer runs from
        actual dispatch"). D3a claimed this held "by construction" and
        never ran it; running it is how the construction stays true."""
        from packages.spine.notify.send import mark_ambiguous
        notice = self._dispatching_notice(
            "sweep", datetime.now(timezone.utc) + timedelta(hours=6))
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET updated_at = "
                        "now() - interval '30 days' WHERE notice_id = %s",
                        (notice,))
        mark_ambiguous(self.conn, tenant_id=T1, older_than_seconds=1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.delivery_projections "
                        "WHERE notice_id = %s", (notice,))
            self.assertEqual(
                cur.fetchone()[0], "queued",
                "a HELD delivery was swept into an ambiguous outcome — the "
                "person was never messaged, and the record would claim we "
                "do not know whether they were")


if __name__ == "__main__":
    unittest.main()
