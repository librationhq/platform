"""Q-33 — THE AUTHORIZATION EPOCH MUST SURVIVE THE HOLD.

D3 built a DESIGNED multi-hour gap between §5.7's fence and the wire — a
routine notice held for morning, an email leg staggered behind its SMS —
and across that gap `_move` re-verified exactly one of the epoch's legs
(the freeze). Canon's list, quoted in `notify/dispatch.py`'s own header:
*"any revocation, freeze, cap change, or release change bumps the epoch."*
The D3 door made it concrete: 400 rows held 21:30→08:00; at 23:00 an
operator lowers the blast-radius cap to 50 to stop the campaign; at 08:00
the sweeper drives all 400. The cap never fires. A named human's stop
order not stopping a send is the covenant itself.

`verify_hold_epoch` is the cure: before a held notice's rows are driven —
`release_deferred`'s per-notice loop head, `resume_send`'s entry — the
authorization is re-derived and compared against what was signed:

  * the notice is still in a drivable state with its approval attached
    (an ended notice's held rows are D6's to withdraw, never to send);
  * the approval still has a LIVE token — a revocation mid-hold refuses;
  * the cap still covers the SIGNED audience — the count the human
    signed for, which is the count the notify cap binds (3_Engineering.md, section 7);
  * the freezes — redundantly with `_move`'s legs, because a loud refusal
    at the notice's head beats four hundred quiet ones at the rows.
  * **the EXPIRY — the leg this list left out, appended 2026-08-14 rather
    than rewritten.** `dispatch.py::verify_hold_epoch` names it FIRST
    ("the leg canon's list does not name and the ARC-δ door proved was
    missing"): a held row does not outlive the clock a named human set on
    the notice it belongs to. The list above was the code's own list at
    the time and stopped being true when the leg landed; the mutation
    sweep found the WITNESS missing for the same reason the list was —
    nothing in this module, `test_send_deferral` or `test_q34_q35` went
    RED when the leg was deleted.

**WHAT IS DELIBERATELY NOT RE-CHECKED, AND WHY IT IS NOT A HOLE:** the
graph-release leg. The fence's release compare exists to catch a NEW
assessment changing the audience between claim and wire. Post-mint, the
cohort is FROZEN IN ROWS — 0073's inversion holds every identity column
of every delivery row — so a release change after dispatch cannot alter
who is driven. The leg's job is already done by the schema.

A refusal LEAVES THE ROWS QUEUED — an epoch refusal is recoverable, not
an ending — and the sweep CONTINUES past the refused notice, because one
notice's stop order must not silence every other campus's morning
release.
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
RELEASE = "epoch-hold-graph/v1"
NULL_RELEASE = "epoch-hold-null/v1"
LEG_RELEASE = "epoch-hold-legs/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class Adapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class EpochHold(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cls._save_cap()
        with cls.conn.cursor() as cur:
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (Q-33)',"
                "'2026-08-07','the epoch-hold campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"q33"}'))
            for sfx in ("cap", "revoke", "clean", "resume", "res2"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-q33-{sfx}",
                     f"Epoch Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls._restore_cap()
        cls.conn.close()

    @classmethod
    def _restore_cap(cls):
        # SAVE-AND-RESTORE, never a hardcoded number: writing 150 here
        # would re-create the exact defect the sibling commit cured
        # (a test rewriting a founder-ratified value) one file over.
        with cls.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'blast_radius_cap'",
                        (cls._saved_cap,))

    _saved_cap = None

    @classmethod
    def _save_cap(cls):
        with cls.conn.cursor() as cur:
            cur.execute("SELECT value FROM spine.send_policy WHERE "
                        "policy_key = 'blast_radius_cap'")
            import json as _json
            cls._saved_cap = _json.dumps(cur.fetchone()[0])

    def _held_notice(self, sfx, phone):
        """A real walk to a dispatching notice with one HELD queued row —
        the shape run_send leaves behind when quiet hours bite."""
        space = f"space-q33-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            ref = f"q33-{sfx}-00"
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
                (T1, ref, phone, NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Epoch Hall")
        notice = drafted["notice_id"]
        with self.conn.cursor() as cur:
            # a LIVE token, issued the way token.py's act would (the walk
            # does not issue one; the revocation tests revoke THIS token,
            # and revoked-means-revoked — never never-tokenized).
            cur.execute(
                "INSERT INTO spine.approval_tokens (tenant_id, "
                "approval_id, kind, digest) SELECT %s, approval_id, "
                "'case', %s FROM spine.notices WHERE notice_id = %s",
                (T1, b"q33-witness-digest", notice))
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "deferred_until, detail) VALUES (%s,%s,%s,'sms',%s,"
                "'queued', now() - interval '1 minute', 'held for the "
                "witness')", (T1, notice, ref, phone))
        return notice

    def _state_of(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.delivery_projections "
                        "WHERE notice_id = %s", (notice,))
            return cur.fetchone()[0]

    def test_a_CAP_LOWERED_MID_HOLD_refuses_the_release(self):
        """The door's own scenario, one person wide: the operator's stop
        order must stop the held send."""
        notice = self._held_notice("cap", "+12015550170")
        adapter = Adapter()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = "
                        "'{\"cap\": 0}' WHERE policy_key = "
                        "'blast_radius_cap'")
        try:
            out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        finally:
            self._restore_cap()
        self.assertNotIn("+12015550170", adapter.sent,
                         "the cap was lowered mid-hold and the release "
                         "drove the rows anyway — the operator's stop "
                         "order did not stop the send")
        self.assertEqual(self._state_of(notice), "queued",
                         "an epoch refusal must leave the rows queued — "
                         "recoverable, not an ending")
        refused = [r for r in out if r.get("notice_id") == notice
                   and r.get("epoch_refused")]
        self.assertTrue(refused,
                        "the refusal was not RECORDED in the sweep's "
                        "return — a silent skip is indistinguishable "
                        "from a strand")
        self.assertIn("cap", refused[0]["epoch_refused"].lower())

    def test_a_REVOCATION_MID_HOLD_refuses_the_release(self):
        """No production writer of `revoked_at` exists yet (the revocation
        act is unbuilt); the witness drives the column directly, stated as
        such — the leg must exist before the writer, or the writer arrives
        to find nothing listening."""
        notice = self._held_notice("revoke", "+12015550171")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.approval_tokens SET revoked_at = now() "
                "WHERE tenant_id = %s AND approval_id = "
                "(SELECT approval_id FROM spine.notices WHERE "
                "notice_id = %s)", (T1, notice))
            self.assertGreater(cur.rowcount, 0,
                               "the fixture revoked nothing — this test "
                               "would prove nothing")
        adapter = Adapter()
        out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        # assert on THIS fixture's phone: the sweep is tenant-wide, and an
        # earlier test's row lawfully released here is not this witness's
        # subject (the outside-its-subject law).
        self.assertNotIn("+12015550171", adapter.sent,
                         "the approval was revoked mid-hold and the "
                         "release sent anyway — a revoked authorization "
                         "reached a wire")
        self.assertEqual(self._state_of(notice), "queued")
        refused = [r for r in out if r.get("notice_id") == notice
                   and r.get("epoch_refused")]
        self.assertTrue(refused, "the revocation refusal went unrecorded")

    def test_the_sweep_CONTINUES_past_a_refused_notice(self):
        """One campus's stop order must not silence another campus's
        morning release. Two held notices; one's approval is revoked; the
        other must still send in the same pass."""
        # two fresh notices — distinct spaces, distinct phones.
        revoked = self._held_notice("resume", "+12015550172")
        clean = self._held_notice("clean", "+12015550173")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.approval_tokens SET revoked_at = now() "
                "WHERE tenant_id = %s AND approval_id = "
                "(SELECT approval_id FROM spine.notices WHERE "
                "notice_id = %s)", (T1, revoked))
        adapter = Adapter()
        out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self.assertIn("+12015550173", adapter.sent,
                      "a refused notice silenced the whole sweep — one "
                      "stop order stopped every campus")
        self.assertNotIn("+12015550172", adapter.sent,
                         "the revoked notice sent anyway")
        self.assertEqual(self._state_of(revoked), "queued")

    def test_RESUME_verifies_the_epoch_too(self):
        """`resume_send` is the other door into `_drive_queued` for a
        stranded `dispatching` notice — the same hold, the same gap, the
        same law."""
        notice = self._held_notice("res2", "+12015550174")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.approval_tokens SET revoked_at = now() "
                "WHERE tenant_id = %s AND approval_id = "
                "(SELECT approval_id FROM spine.notices WHERE "
                "notice_id = %s)", (T1, notice))
        from packages.spine.notify.dispatch import EpochStale
        with self.assertRaises(EpochStale):
            resume_send(self.conn, tenant_id=T1, notice_id=notice,
                        adapter=Adapter())
        self.assertEqual(self._state_of(notice), "queued",
                         "the resume refusal did not leave the rows "
                         "recoverable")


class LegWitnesses(unittest.TestCase):
    """The re-door's P2-3: two of the four legs had no witness at all —
    'each leg broken separately, 4/4 BIT' was an overclaim, because a leg
    without a witness has no sabotage that can miss."""

    setUpClass = None  # assigned below — shares EpochHold's fixture shape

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
            for rid, note in ((LEG_RELEASE, "the leg-witness campus"),):
                cur.execute(
                    "INSERT INTO spine.releases (release_id, kind, "
                    "ratified_by, ratified_at, note) VALUES (%s,'graph',"
                    "'founder (Q-33 legs)','2026-08-07',%s) "
                    "ON CONFLICT DO NOTHING", (rid, note))
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, "
                    "release_id, ontology_release, compiled_from) VALUES "
                    "(%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                    (T1, rid, cls.ontology,
                     '{"source":"synthetic fixture","ingestion_run":"q33l"}'))
            # "gfrz"/"expy" seat the 2026-08-14 isolating witnesses — a
            # space of their own, because a witness borrowing another
            # test's space is a witness whose subject is not its own.
            for sfx in ("state", "frz", "kind", "gfrz", "expy"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, LEG_RELEASE, cls.ontology, f"space-q33l-{sfx}",
                     f"Leg Hall {sfx}", '{"source_document": "plan.pdf"}'))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    _held_notice = EpochHold._held_notice
    _state_of = EpochHold._state_of

    def test_the_STATE_leg_refuses_an_ENDED_notice_directly(self):
        """RACE-ONLY BY CONSTRUCTION, and stated as such: both callers
        filter state before calling, so this leg fires only when the
        state moves between the scan and the check. A direct call is the
        honest witness for a race-window guard."""
        from packages.spine.notify.dispatch import (EpochStale,
                                                    verify_hold_epoch)
        notice = self._held_notice_leg("state", "+12015550181")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'notice_resolved'"
                        " WHERE notice_id = %s", (notice,))
        with self.assertRaises(EpochStale) as caught:
            verify_hold_epoch(self.conn, tenant_id=T1, notice_id=notice)
        self.assertIn("ending act", str(caught.exception))

    def _held_notice_leg(self, sfx, phone):
        return self._held_notice_at(f"space-q33l-{sfx}", sfx, phone)

    def _held_notice_at(self, space, sfx, phone):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            ref = f"q33l-{sfx}-00"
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
                (T1, ref, phone, NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Leg Hall")
        notice = drafted["notice_id"]
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approval_tokens (tenant_id, "
                "approval_id, kind, digest) SELECT %s, approval_id, "
                "'case', %s FROM spine.notices WHERE notice_id = %s",
                (T1, b"q33l-digest", notice))
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "deferred_until, detail) VALUES (%s,%s,%s,'sms',%s,"
                "'queued', now() - interval '1 minute', 'held for the "
                "witness')", (T1, notice, ref, phone))
        return notice

    def test_the_HEADS_OWN_FREEZE_LEG_refuses_DIRECTLY_BOTH_HALVES(self):
        """**THE ISOLATING WITNESS FOR THE SIBLING BELOW, and it is not
        optional here.** `test_the_FREEZE_leg_refuses_at_the_HEAD_and_
        records` drives `release_deferred`, and `_move` carries its OWN
        freeze legs at the rows — so the sweep refuses either way.
        Measured 2026-08-14: neutering `verify_hold_epoch`'s
        `if grow[0]["frozen"] or (trow and trow[0])` left that test GREEN.
        A leg 'DELIBERATELY redundant' is still a leg, and a redundancy
        nothing can distinguish is not a measurement.

        This calls `verify_hold_epoch` DIRECTLY, so nothing stands behind
        it, and it drives the TWO HALVES SEPARATELY — the campus switch
        and the platform switch — because a half covered by its sibling
        half is the same hole one level down. Each half is thrown with the
        other verifiably OPEN, and the refusal must NAME which switch it
        read: a message saying "tenant" while the GLOBAL switch is the
        live one is a false record handed to the operator.

        RED-first (2026-08-14): with the leg neutered, both halves return
        None and both `assertRaises` blocks fail.
        """
        from packages.spine.notify.dispatch import (EpochStale,
                                                    verify_hold_epoch)
        notice = self._held_notice_leg("gfrz", "+12015550184")

        def _tenant(frozen):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenant_send_freeze SET "
                            "frozen = %s WHERE tenant_id = %s AND "
                            "frozen <> %s", (frozen, T1, frozen))
                if frozen and cur.rowcount == 0:
                    cur.execute("INSERT INTO spine.tenant_send_freeze "
                                "(tenant_id, frozen) VALUES (%s, true) "
                                "ON CONFLICT (tenant_id) DO NOTHING", (T1,))

        def _global(frozen):
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.send_policy SET value = "
                    "jsonb_set(value,'{frozen}',%s::jsonb) "
                    "WHERE policy_key = 'global_send_freeze' "
                    "AND (value->>'frozen')::boolean <> %s",
                    (json.dumps(frozen), frozen))

        # ① the CAMPUS half alone.
        _tenant(True)
        try:
            with self.assertRaises(
                    EpochStale,
                    msg="the head let a held notice through with the CAMPUS "
                        "freeze live — the loud refusal at the notice head "
                        "is gone, and only `_move`'s four hundred quiet "
                        "row-level ones remain") as caught:
                verify_hold_epoch(self.conn, tenant_id=T1, notice_id=notice)
        finally:
            _tenant(False)
        self.assertIn("tenant send FREEZE", str(caught.exception),
                      "the campus switch was live and the head named some "
                      "other refusal — or named the wrong switch")

        # ② the PLATFORM half alone, with the campus switch OPEN and said
        #    so rather than assumed.
        with self.conn.cursor() as cur:
            cur.execute("SELECT COALESCE(frozen,false) FROM "
                        "spine.tenant_send_freeze WHERE tenant_id = %s",
                        (T1,))
            row = cur.fetchone()
        self.assertFalse(row and row[0],
                         "the campus switch is still thrown — half ② would "
                         "pass on half ①'s leg and prove nothing")
        _global(True)
        try:
            with self.assertRaises(
                    EpochStale,
                    msg="the head let a held notice through with the "
                        "PLATFORM freeze live — a held send outlived the "
                        "kill switch an operator throws when something is "
                        "wrong everywhere") as caught2:
                verify_hold_epoch(self.conn, tenant_id=T1, notice_id=notice)
        finally:
            _global(False)
        self.assertIn("GLOBAL send FREEZE", str(caught2.exception),
                      "the platform switch was live and the head did not "
                      "name it — the operator would read the wrong switch")

    def test_an_EXPIRY_THAT_PASSED_UNDER_THE_HOLD_refuses_AT_THE_HEAD(self):
        """**THE LEG THIS FILE'S OWN HEADER NEVER LEARNED.** The module
        docstring above lists what `verify_hold_epoch` re-verifies —
        state, token, cap, freezes — and the EXPIRY is not in it, while
        `dispatch.py::verify_hold_epoch` lists it FIRST ("the leg canon's
        list does not name and the ARC-δ door proved was missing").
        Measured 2026-08-14: neutering that leg left every test in this
        module, in `test_send_deferral` and in `test_q34_q35` GREEN — the
        leg had NO witness anywhere.

        A held row must not outlive the clock a named human set on the
        notice it belongs to: a notice expires at midnight, its rows are
        held until morning, and the sweeper must not drive them at 08:00
        with guidance the institution has already said is over. The
        `expire_due_notices` sweeper is the ENDING act and cannot cover
        this half — the two are complementary — so this leg is the only
        thing between a passed clock and a wire.

        Direct, so nothing stands behind it, and the ONLY defect in the
        world it builds is the clock: state `dispatching`, token live,
        cap intact, both switches open.

        RED-first (2026-08-14): with the leg neutered this returns None
        and the `assertRaises` fails.
        """
        from packages.spine.notify.dispatch import (EpochStale,
                                                    verify_hold_epoch)
        notice = self._held_notice_leg("expy", "+12015550185")
        # the epoch stands before the clock moves — so the refusal below
        # is the CLOCK's and not some leg that was already broken.
        verify_hold_epoch(self.conn, tenant_id=T1, notice_id=notice)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = now() - "
                        "interval '1 minute' WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, notice))
        with self.assertRaises(
                EpochStale,
                msg="a held row outlived the expiry a NAMED HUMAN set on "
                    "its notice — the sweeper would drive it in the morning "
                    "and reach people with guidance the institution has "
                    "already said is over") as caught:
            verify_hold_epoch(self.conn, tenant_id=T1, notice_id=notice)
        self.assertIn("passed under the hold", str(caught.exception),
                      "a held row outlived the named human's own clock, or "
                      "some other leg refused and this witness proves "
                      "nothing about the expiry")

    def test_the_FREEZE_leg_refuses_at_the_HEAD_and_records(self):
        """The head's freeze leg is DELIBERATELY redundant with `_move`'s
        — this witnesses the head's own refusal and its record.

        **WHAT IT ACTUALLY MEASURES, AFTER THE 2026-08-14 MUTATION SWEEP
        (kept, annotated, never weakened):** that the SWEEP refuses and
        RECORDS under a live campus freeze. It cannot tell the head's leg
        from `_move`'s — neutering the head's leg leaves it GREEN — so the
        "at the HEAD" half of its name is held by
        `test_the_HEADS_OWN_FREEZE_LEG_refuses_DIRECTLY_BOTH_HALVES`
        above. The recording half is this test's own and stays here."""
        notice = self._held_notice_at("space-q33l-frz", "frz", "+12015550182")
        # the throw ASKS FIRST (`AND NOT frozen`, `DO NOTHING`), because
        # 0083 refuses by name a write that puts the switch where it
        # already is — and a fixture seating a world is not an act.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenant_send_freeze SET frozen = true "
                        "WHERE tenant_id = %s AND NOT frozen", (T1,))
            if cur.rowcount == 0:
                cur.execute("INSERT INTO spine.tenant_send_freeze "
                            "(tenant_id, frozen) VALUES (%s, true) "
                            "ON CONFLICT (tenant_id) DO NOTHING", (T1,))
        adapter = Adapter()
        try:
            out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenant_send_freeze SET "
                            "frozen = false WHERE tenant_id = %s AND frozen",
                            (T1,))
        self.assertNotIn("+12015550182", adapter.sent,
                         "a live freeze did not refuse the release at "
                         "the head")
        refused = [r for r in out if r.get("notice_id") == notice
                   and r.get("epoch_refused")]
        self.assertTrue(refused, "the freeze refusal went unrecorded")
        self.assertIn("FREEZE", refused[0]["epoch_refused"])

    def test_revoking_the_CASE_token_refuses_even_with_a_LIVE_policy_token(
            self):
        """THE RE-DOOR'S P0, as a witness. 0064 has the human sign TWO
        objects; revoking the CASE token — the send's own authorization —
        must refuse even while the addition-policy token lives. The first
        predicate was unkinded and read any live token as 'fine'."""
        notice = self._held_notice_at("space-q33l-kind", "kind",
                                      "+12015550183")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approval_tokens (tenant_id, "
                "approval_id, kind, digest, policy) SELECT %s, "
                "approval_id, 'addition_policy', %s, %s FROM "
                "spine.notices WHERE notice_id = %s",
                (T1, b"q33l-policy-digest",
                 '{"approver_ref": "dean-rivera"}', notice))
            cur.execute(
                "UPDATE spine.approval_tokens SET revoked_at = now() "
                "WHERE tenant_id = %s AND kind = 'case' AND approval_id ="
                " (SELECT approval_id FROM spine.notices WHERE "
                "notice_id = %s)", (T1, notice))
            self.assertGreater(cur.rowcount, 0, "nothing revoked")
        adapter = Adapter()
        out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self.assertNotIn("+12015550183", adapter.sent,
                         "the CASE token was revoked and the send went "
                         "anyway because a POLICY token lived — the "
                         "unkinded-predicate hole, back from the dead")
        refused = [r for r in out if r.get("notice_id") == notice
                   and r.get("epoch_refused")]
        self.assertTrue(refused)


class NullClockRows(unittest.TestCase):
    """THE CURE THAT NEVER LANDED. `24482a8` claimed release_deferred now
    takes NULL-clock rows; it deleted a REDUNDANT clause while
    `deferred_until <= now()` — which NULL fails — sat one line below.
    Nothing changed, and the record said it had. This witness went RED
    against that tree, which is what the cure commit never had."""

    @classmethod
    def setUpClass(cls):
        # FULLY SELF-CONTAINED — its own release, its own space. The
        # first version borrowed EpochHold's release and worked only when
        # that class's setUpClass had run first in the same process: a
        # class passing because of something outside its subject, the
        # exact law this campaign keeps re-learning.
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, "
                "ratified_by, ratified_at, note) VALUES (%s,'graph',"
                "'founder (Q-33 null-clock)','2026-08-07',"
                "'the null-clock campus') ON CONFLICT DO NOTHING",
                (NULL_RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T1, NULL_RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"q33n"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,%s,'space-q33-null','space','Epoch Hall null',"
                "'asserted_fact',%s) ON CONFLICT DO NOTHING",
                (T1, NULL_RELEASE, cls.ontology,
                 '{"source_document": "plan.pdf"}'))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    _held_notice = EpochHold._held_notice
    _state_of = EpochHold._state_of

    def test_a_NULL_clock_row_on_an_ACTIVE_notice_is_swept(self):
        """The strand: an urgent (parallel) notice's rows carry NO clock;
        a mid-loop death leaves them queued; a resume without the email
        seam counts them unroutable and ACTIVATES the notice — after
        which resume refuses the state and only this sweep can reach
        them. NULL means due NOW."""
        notice = self._held_notice("null", "+12015550180")
        with self.conn.cursor() as cur:
            # the row as run_send mints it for a parallel class: no clock.
            cur.execute("UPDATE spine.delivery_projections SET "
                        "deferred_until = NULL WHERE notice_id = %s",
                        (notice,))
            # the door is shut behind it, exactly as _activate would.
            cur.execute("UPDATE spine.notices SET state = 'notice_active' "
                        "WHERE notice_id = %s", (notice,))
        adapter = Adapter()
        release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self.assertIn("+12015550180", adapter.sent,
                      "a NULL-clock row on an active notice was invisible "
                      "to the sweep — permanently stranded, and the "
                      "record claimed this was cured")


if __name__ == "__main__":
    unittest.main()
