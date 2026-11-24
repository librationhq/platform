"""D-24 / F-22 — A STOP HEARD DURING A HOLD STOPS THE SEND AT RELEASE.

The blind investigation's door (2026-09-01, SEAM 2): *"a STOP recorded
during a hold is driven through at release (mint-time consent read is the
only one)"*. The shape: a member consents; a comfort-class notice is minted
during quiet hours, so its row is `queued` with a morning clock; the member
texts STOP — `api/app.py::_sms_consent` records it on BOTH stores; the
clock elapses; `release_deferred` (or `resume_send`) drives the row through
`_drive_queued`, which never asked about consent — and the message goes to
a number that said STOP. Canon's legal floor (ten business days) is not
breached. The code's own promise in `run_send` — the STOP we heard still
stops the send — is.

The cure is ONE rule asked twice: `send.py::_consent_why` is the mint's
decision, extracted, and `_drive_queued` asks it again for every row it is
about to hand to a seam — classed off the NOTICE ROW (0086), so the
emergency carve-out behaves at the drive exactly as at the mint. These
witnesses drive the real producers (`release_deferred`, `resume_send`, the
real STOP writer) with a fake seam that records what it was handed.

**RED-FIRST, against `f3c30bc`:** every witness whose docstring says so
FAILED on HEAD by the adapter receiving the message. The boundary twins
(the emergency that still sends; the START that lifts the STOP) were GREEN
at birth by construction — HEAD sends everything — and their proof is the
sabotage each docstring names, run and restored.

The clock is arranged as `test_send_deferral.py` arranges it: a hold in
the future, then a lawful BRING-FORWARD (`deferred_until = now() - 1
minute`) — the only direction 0075 permits; nothing here pushes a clock
back.
"""
import os
import pathlib
import sys
import unittest
from unittest.mock import patch
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api import app  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks)
from packages.spine.notify.send import (  # noqa: E402
    release_deferred, resume_send)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import install_app_login  # noqa: E402

T1 = db_util.TENANT
RELEASE = "stop-during-hold-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
# `release_deferred` sweeps the whole TENANT and `channel_suppressions` is
# one-live per endpoint, so every fixture owns a number. 555-01xx register.
SUFFIXES = ("release", "resume", "q37", "belief", "emergency", "confess",
            "start")
PHONE = {s: f"+155501{60 + i}" for i, s in enumerate(SUFFIXES)}


class Adapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class StopDuringHold(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        # the real STOP writer opens its own connection from this.
        app_dsn = install_app_login(cls)
        env = patch.dict(os.environ, SPINE_DATABASE_URL=app_dsn,
                         SPINE_TENANT_ID=T1)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (D-24)',"
                "'2026-09-02','the stop-during-hold campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"d24"}'))
            for sfx in SUFFIXES:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-d24-{sfx}",
                     f"Stop Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    # ── fixture ──────────────────────────────────────────────────────
    def _dispatching_notice(self, sfx, deferred_until, *, urgency=None,
                            safety_adjacent=False, harm_correction=False):
        """Walk the real producers to an approved notice, then stage one
        queued delivery carrying `deferred_until` — the crash-path shape
        `test_send_deferral.py` uses, because the rows are minted inside
        `run_send` and a clock cannot be set on them beforehand. Returns
        (notice_id, member_ref)."""
        space = f"space-d24-{sfx}"
        ref = f"d24-{sfx}-00"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)", (T1, ref, space, NOW - timedelta(days=30),
                           NOW - timedelta(hours=1), NOW))
            # the member CONSENTS at the mint — opted_out=false.
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s,false)",
                (T1, ref, PHONE[sfx], NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW, urgency=urgency,
                                   safety_adjacent=safety_adjacent)
        notice = drafted["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera",
                        reason="the outage affects Stop Hall")
        with self.conn.cursor() as cur:
            if harm_correction:
                # the class the confession machinery stamps (0086); not
                # a content column, so 0106 admits it after approval.
                cur.execute("UPDATE spine.notices SET harm_correction = "
                            "true WHERE tenant_id = %s AND notice_id = %s",
                            (T1, notice))
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "deferred_until, detail) VALUES (%s,%s,%s,'sms',%s,"
                "'queued',%s,%s)",
                (T1, notice, ref, PHONE[sfx], deferred_until,
                 "held for the witness" if deferred_until else None))
        return notice, ref

    def _bring_forward(self, notice):
        """The clock elapses — expressed as the lawful bring-forward."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET "
                        "deferred_until = now() - interval '1 minute' "
                        "WHERE notice_id = %s", (notice,))

    def _row(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, detail FROM spine.delivery_projections "
                        "WHERE notice_id = %s", (notice,))
            return cur.fetchone()

    def _withheld_seals(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "literal = 'delivery.endpoint_suppressed' AND "
                        "payload->>'notice_id' = %s", (notice,))
            return [p for (p,) in cur.fetchall()]

    def _assert_withheld(self, notice, ref, adapter, phone):
        self.assertNotIn(
            phone, adapter.sent,
            "the wire sent to a number that said STOP during the hold — "
            "the mint-time consent read was the only one")
        self.assertEqual(self._row(notice), ("endpoint_suppressed",
                                             "opted_out"),
                         "the withheld row does not carry the word "
                         "`restore_reach.py` reads")
        seals = self._withheld_seals(notice)
        self.assertEqual(len(seals), 1, seals)
        self.assertEqual(
            {k: seals[0][k] for k in ("notice_id", "member_ref", "channel",
                                      "why")},
            {"notice_id": notice, "member_ref": ref, "channel": "sms",
             "why": "opted_out"},
            "the drive-time seal is not the mint's own payload shape")

    # ── the witnesses ────────────────────────────────────────────────
    def test_a_STOP_recorded_DURING_the_hold_STOPS_the_send_at_RELEASE(self):
        """THE RED WITNESS (FAILED on HEAD: the adapter received the
        message). A routine notice's held row; the resume activates the
        notice without sending (the row is not due); the member texts
        STOP through the real writer; the clock elapses; the sweep
        releases — and must withhold, seal, and say so in its return.

        Sabotage that reddens it: delete the consent re-read in
        `_drive_queued` (the `_consent_why` call and the withhold branch)
        — the tree before this arc."""
        notice, ref = self._dispatching_notice(
            "release", datetime.now(timezone.utc) + timedelta(hours=6))
        resume_send(self.conn, tenant_id=T1, notice_id=notice,
                    adapter=Adapter())
        app._sms_consent(T1, PHONE["release"], opted_out=True)
        self._bring_forward(notice)
        adapter = Adapter()
        out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self._assert_withheld(notice, ref, adapter, PHONE["release"])
        mine = [r for r in out if r["notice_id"] == notice]
        self.assertEqual((mine[0]["withheld"], mine[0]["accepted"]), (1, 0),
                         "the release did not report the withholding — "
                         "a silent skip, or a false zero")

    def test_the_same_STOP_stops_a_RESUME(self):
        """FAILED on HEAD. Crash schedule (i): the notice is still
        `dispatching` when the STOP lands and the resume drives it.
        Same sabotage as the release witness."""
        notice, ref = self._dispatching_notice(
            "resume", datetime.now(timezone.utc) + timedelta(hours=6))
        app._sms_consent(T1, PHONE["resume"], opted_out=True)
        self._bring_forward(notice)
        adapter = Adapter()
        out = resume_send(self.conn, tenant_id=T1, notice_id=notice,
                          adapter=adapter)
        self._assert_withheld(notice, ref, adapter, PHONE["resume"])
        self.assertEqual((out["withheld"], out["accepted"]), (1, 0))

    def test_a_STOP_heard_on_the_ENDPOINT_ALONE_stops_the_release(self):
        """FAILED on HEAD. Q-37 at the drive: the member belief still
        reads opted_out=false (a roster sync that never saw the STOP);
        the suppression rides ONLY the endpoint row.

        Sabotage that reddens it: drop the `channel_suppressions` read
        from `_consent_why` (leave the member-belief leg)."""
        notice, ref = self._dispatching_notice(
            "q37", datetime.now(timezone.utc) + timedelta(hours=6))
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.channel_suppressions (tenant_id, "
                "channel, endpoint, suppressed, source, as_of) VALUES "
                "(%s,'sms',%s,true,'sms_stop',now())", (T1, PHONE["q37"]))
        self._bring_forward(notice)
        adapter = Adapter()
        release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self._assert_withheld(notice, ref, adapter, PHONE["q37"])

    def test_a_STOP_held_in_the_MEMBER_BELIEF_ALONE_stops_the_release(self):
        """FAILED on HEAD. The other store alone: the contact mirror
        superseded to opted_out=true, no endpoint suppression row.

        Sabotage that reddens it: drop `opted_out or` from the decision
        in `_consent_why` (leave the suppression leg)."""
        notice, ref = self._dispatching_notice(
            "belief", datetime.now(timezone.utc) + timedelta(hours=6))
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.member_contacts SET superseded_at = "
                        "now() WHERE tenant_id = %s AND member_ref = %s "
                        "AND superseded_at IS NULL", (T1, ref))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'sms',%s,'member_sms_stop',now(),now(),true)",
                (T1, ref, PHONE["belief"]))
        self._bring_forward(notice)
        adapter = Adapter()
        release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self._assert_withheld(notice, ref, adapter, PHONE["belief"])

    def test_an_EMERGENCY_still_REACHES_a_STOPped_endpoint_at_the_drive(self):
        """THE BOUNDARY — green at birth (HEAD sends everything), proven
        by sabotage. An URGENT notice's NULL-clock row (never held —
        `plan_channels` never holds an override) resumed after a STOP is
        SENT: canon's FCC-school-ruling exception, Q-38 as ratified,
        classed off the notice row at the drive as at the mint. And a
        row already at the wire is never touched by a later sweep.

        Sabotage that reddens it: in `_consent_why`, make the override
        blind to the class (`emergency_override = False`)."""
        notice, _ref = self._dispatching_notice("emergency", None,
                                                urgency="urgent")
        app._sms_consent(T1, PHONE["emergency"], opted_out=True)
        adapter = Adapter()
        resume_send(self.conn, tenant_id=T1, notice_id=notice,
                    adapter=adapter)
        self.assertEqual(adapter.sent, [PHONE["emergency"]],
                         "an URGENT notice was withheld at the drive by a "
                         "consent opt-out — a member missed an evacuation "
                         "alert they were on the list for")
        self.assertEqual(self._row(notice)[0], "gateway_accepted")
        self.assertEqual(self._withheld_seals(notice), [])
        # the guard: beyond `queued`, a row is out of the drive's reach —
        # the sweep neither re-sends nor re-decides it.
        again = Adapter()
        release_deferred(self.conn, tenant_id=T1, adapter=again)
        self.assertEqual(again.sent, [])
        self.assertEqual(self._row(notice)[0], "gateway_accepted")

    def test_a_HARM_CORRECTION_is_WITHHELD_and_the_LAST_INCH_opens(self):
        """FAILED on HEAD (the confession was sent through the STOP).
        R1 (2026-08-12) at the drive: a `harm_correction` never
        transmits through a STOP — the class VETOES the override even
        though the notice also carries urgent + safety_adjacent, as
        every production confession does. The row is withheld with the
        exact word `restore_reach.py::_OBLIGATION_SURVIVES` reads, and
        the last-inch sweep opens the task a named human carries.

        Sabotage that reddens it: drop `not harm_correction and` from
        `_consent_why`'s override."""
        notice, ref = self._dispatching_notice(
            "confess", None, urgency="urgent", safety_adjacent=True,
            harm_correction=True)
        app._sms_consent(T1, PHONE["confess"], opted_out=True)
        adapter = Adapter()
        resume_send(self.conn, tenant_id=T1, notice_id=notice,
                    adapter=adapter)
        self._assert_withheld(notice, ref, adapter, PHONE["confess"])
        opened = open_restore_reach_tasks(self.conn, tenant_id=T1,
                                          notice_id=notice)
        self.assertEqual(
            [(o["member_ref"], o["reason"], o["opened"]) for o in opened],
            [(ref, "endpoint_suppressed", True)],
            "the withheld confession did not reach the last-inch queue — "
            "the apology was dropped, not handed to a named human")

    def test_a_START_after_the_STOP_lets_the_release_SEND(self):
        """Green at birth, proven by sabotage. The member STOPs and then
        STARTs before the clock elapses: both stores are superseded by
        the START (`record_endpoint_suppression`'s law — one live row,
        the newest act holds), and the release SENDS.

        Sabotage that reddens it: drop `AND suppressed` from the
        suppression read in `_consent_why` — the superseded STOP's
        `suppressed=false` successor then reads as a stop."""
        notice, _ref = self._dispatching_notice(
            "start", datetime.now(timezone.utc) + timedelta(hours=6))
        app._sms_consent(T1, PHONE["start"], opted_out=True)
        app._sms_consent(T1, PHONE["start"], opted_out=False)
        self._bring_forward(notice)
        adapter = Adapter()
        release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self.assertEqual(adapter.sent, [PHONE["start"]],
                         "a START that superseded the STOP was ignored — "
                         "the member's newest act did not hold")
        self.assertEqual(self._row(notice)[0], "gateway_accepted")
        self.assertEqual(self._withheld_seals(notice), [])


if __name__ == "__main__":
    unittest.main()
