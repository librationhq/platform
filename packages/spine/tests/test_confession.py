"""harm_correction PIECE C1a — THE CONFESSION'S AUDIENCE, minted RED-first.

`mint_correction_audience` seals the harmed people into
`spine.impact_snapshots` — the INSERT-ONLY, ENABLE-ALWAYS-triggered table
whose own seal calls itself *"the only irreversible one — a wrong record
that cannot be corrected."* So every witness here guards a PERMANENT record:

  * the confession names EXACTLY the harmed (one person named twice is one
    recipient), resolved back through the send-worker's own shield walk
    (reason_ref → memberships → member_ref);
  * it is sealed against the EXACT graph release + criteria version + full
    threshold context the harmful guidance was signed under — the covenant
    point (`correction.py`: *"sealed against the exact guidance that
    harmed"*);
  * a harmed member with NO resolvable membership FAILS LOUD and seals
    NOTHING, rather than fabricating a reason_ref or silently dropping them
    (that person is C2/D-034 reach-ref territory, ruled-but-unbuilt);
  * a correction pointed at guidance no human ever signed is refused (you
    cannot confess against a release that was never chosen).

The audience is NAMED, not computed: the human named the harmed in the
correction, and that IS the authority — so no criteria graph walk runs, and
the Recipients are built from the harmed members' REAL membership rows so
`seal_assessment` derives a real digest and real traces from real evidence.
"""
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import psycopg  # noqa: E402
from packages.spine.notify.cascade import plan_channels  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    compose_and_approve_confession, mint_correction_audience)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
#: ~4 days behind the real wall clock. `spine.memberships` refuses an `as_of`
#: in the FUTURE (0051's belief trigger: a source cannot claim freshness from
#: the future), so the fixture's evidence must be stamped in the PAST. Fixed
#: rather than dynamic, mirroring the sibling `test_correction`; time only
#: carries this further into the past, never toward the refusal.
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
RELEASE = "confession-graph/v1"


class Confession(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (C1a)',"
                "'2026-08-10','the confession campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"conf"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,'space-corr-1','space',"
                "'Confession Hall','asserted_fact','{\"source_document\":"
                "\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T, RELEASE, cls.ontology))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    _n = 0

    def _seed_member(self, ref):
        """A real, non-superseded residence membership at Confession Hall —
        the evidence a confession Recipient is built from. `as_of` is in the
        past so 0051's belief trigger accepts the row."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at)"
                " VALUES (%s,%s,'space-corr-1','residence',%s,'sis.housing',"
                "%s,%s)",
                (T, ref, NOW - timedelta(days=30), NOW - timedelta(hours=1),
                 NOW))

    def _a_signed_notice(self):
        """Walk a real card to an APPROVED notice — the guidance a confession
        corrects. Returns (card, notice_id, corrected_snapshot_id, harmed_ref)
        where `harmed_ref` really lives in the audience the notice reached."""
        type(self)._n += 1
        ref = f"corr-{self._n:03d}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T,))
            card = str(cur.fetchone()[0])
        self._seed_member(ref)
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=["space-corr-1"], owner_ref="ops-lead",
                             now=NOW)
        record_approval(self.conn, tenant_id=T, notice_id=d["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Confession Hall")
        with self.conn.cursor() as cur:
            # the snapshot the human actually signed — the mint's borrow source
            cur.execute(
                "SELECT (a.artifact->>'snapshot_id') FROM spine.approvals a "
                "JOIN spine.notices n ON n.tenant_id=a.tenant_id "
                "  AND n.approval_id=a.approval_id "
                "WHERE n.notice_id=%s", (d["notice_id"],))
            corrected_snap = cur.fetchone()[0]
        return card, d["notice_id"], corrected_snap, ref

    def _borrowed(self, snapshot_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT graph_release_ref, criteria_version, "
                        "threshold_versions FROM spine.impact_snapshots "
                        "WHERE snapshot_id=%s", (snapshot_id,))
            return cur.fetchone()

    # ── the WHO: exactly the harmed, resolved through the send shield ──
    def test_the_confession_names_exactly_the_harmed(self):
        card, notice, _snap, ref = self._a_signed_notice()
        sid = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[ref, ref])  # named twice → still ONE person
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_count, inclusion_traces FROM "
                        "spine.impact_snapshots WHERE snapshot_id=%s", (sid,))
            count, traces = cur.fetchone()
        self.assertEqual(count, 1, "recipient_count is the DEDUPED harmed "
                         "count — one person named twice is one recipient")
        # THE SEND WORKER'S OWN SHIELD WALK (send.py:248-256): the sealed
        # traces carry NO person, only reason_refs — resolving them back
        # through the guarded mirror must land on EXACTLY the harmed people.
        refs = sorted({r for t in traces for r in t.get("reason_refs", ())})
        self.assertTrue(refs, "the sealed traces carry no membership refs — "
                        "there is nothing for the send worker to resolve")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT member_ref FROM spine.memberships WHERE "
                "tenant_id=%s AND membership_id = ANY(%s::uuid[]) UNION "
                "SELECT DISTINCT member_ref FROM spine.declared_dependencies "
                "WHERE tenant_id=%s AND dep_id = ANY(%s::uuid[])",
                (T, refs, T, refs))
            walked = {m for (m,) in cur.fetchall()}
        self.assertEqual(walked, {ref}, "the sealed traces resolve to "
                         "someone OTHER than exactly the harmed person")

    # ── the AGAINST-WHAT: the exact signed guidance (the covenant) ──
    def test_the_confession_borrows_the_harming_notices_release(self):
        card, notice, corrected_snap, ref = self._a_signed_notice()
        sid = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[ref])
        c_release, c_version, c_thr = self._borrowed(sid)
        o_release, o_version, o_thr = self._borrowed(corrected_snap)
        self.assertEqual(c_release, o_release, "the confession was sealed "
                         "against a DIFFERENT graph release than the guidance "
                         "that harmed — the covenant is broken")
        self.assertEqual(c_version, o_version,
                         "a different criteria version than the harm's")
        self.assertEqual(c_thr, o_thr, "the confession invented its own "
                         "threshold context instead of borrowing the harm's "
                         "— a threshold retuned between the two would be "
                         "undetectable in the sealed row")

    # ── the FAIL-LOUD: no membership → refuse, and seal NOTHING ──
    def test_a_harmed_member_with_no_membership_FAILS_LOUD(self):
        card, notice, _snap, ref = self._a_signed_notice()
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots WHERE "
                        "card_id=%s", (card,))
            before = cur.fetchone()[0]
        ghost = f"corr-ghost-{self._n:03d}"  # named harmed, but never a member
        with self.assertRaises(ValueError) as caught:
            mint_correction_audience(
                self.conn, tenant_id=T, card_id=card,
                corrected_notice_id=notice, harmed_recipients=[ref, ghost])
        self.assertIn(ghost, str(caught.exception),
                      "the refusal does not name the unreachable harmed "
                      "member — a silent drop is exactly what it forbids")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots WHERE "
                        "card_id=%s", (card,))
            self.assertEqual(cur.fetchone()[0], before,
                             "it refused but STILL sealed a confession — a "
                             "partial audience in an immutable row is the "
                             "silent drop wearing a refusal's clothes")

    # ── the UNSIGNED: no approved snapshot → refuse ──
    def test_confessing_against_unsigned_guidance_is_refused(self):
        type(self)._n += 1
        ref = f"corr-{self._n:03d}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T,))
            card = str(cur.fetchone()[0])
        self._seed_member(ref)
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=["space-corr-1"], owner_ref="ops-lead",
                             now=NOW)  # a DRAFT — never approved by a human
        with self.assertRaises(ValueError) as caught:
            mint_correction_audience(
                self.conn, tenant_id=T, card_id=card,
                corrected_notice_id=d["notice_id"], harmed_recipients=[ref])
        self.assertIn("approved", str(caught.exception).lower(),
                      "a confession against guidance no human signed must "
                      "refuse — there is no chosen release to seal against")

    # ── the IMMUTABLE row: the reason every refusal above exists ──
    def test_the_sealed_confession_cannot_be_corrected(self):
        card, notice, _snap, ref = self._a_signed_notice()
        sid = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[ref])
        for sql in ("UPDATE spine.impact_snapshots SET recipient_count=99 "
                    "WHERE snapshot_id=%s",
                    "DELETE FROM spine.impact_snapshots WHERE snapshot_id=%s"):
            with self.subTest(op=sql.split()[0]):
                with self.conn.cursor() as cur:
                    with self.assertRaises(psycopg.errors.RaiseException):
                        cur.execute(sql, (sid,))

    # ═══ PIECE C1b — THE CORRECTION-AS-APPROVAL BINDING ═══════════════════
    # `compose_and_approve_confession` drafts the confession's re-notify on a
    # FRESH audience slot and lets the correction's human approve it, binding
    # the approval to EXACTLY the C1a snapshot — never the harming notice's,
    # never something newer that raced onto the card between C1a and now.

    def _confession_snapshot(self, card, notice, ref):
        """C1a: seal the harmed person into an immutable snapshot, borrowing
        the harming notice's signed release. This is what C1b must bind."""
        return mint_correction_audience(
            self.conn, tenant_id=T, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[ref])

    def _bound_snapshot(self, notice_id):
        """The snapshot the notice's approval ACTUALLY bound — notice →
        approval → the artifact the approver signed (send.py's own join)."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT a.artifact->>'snapshot_id' FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id=n.tenant_id "
                "  AND a.approval_id=n.approval_id WHERE n.notice_id=%s",
                (notice_id,))
            row = cur.fetchone()
            return row[0] if row else None

    def _newest_snapshot(self, card):
        """record_approval's EXACT derivation — the snapshot it will bind."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT snapshot_id FROM spine.impact_snapshots "
                        "WHERE tenant_id=%s AND card_id=%s "
                        "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1",
                        (T, card))
            return str(cur.fetchone()[0])

    # ── the BINDING: approved, and bound to EXACTLY the confession ──
    def test_the_confession_approval_binds_EXACTLY_the_confession_snapshot(self):
        card, notice, harming_snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        self.assertNotEqual(conf, harming_snap, "C1a should seal a NEW "
                            "snapshot, not reuse the harming notice's")
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera",
            reason="we misdirected residents; telling the harmed now")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, urgency FROM spine.notices WHERE "
                        "notice_id=%s", (cnotice,))
            state, urgency = cur.fetchone()
        self.assertEqual(state, "approved", "the confession notice never "
                         "reached approved")
        self.assertEqual(self._bound_snapshot(cnotice), conf,
                         "the approval bound a DIFFERENT snapshot than the "
                         "confession's — the covenant is broken")
        self.assertNotEqual(self._bound_snapshot(cnotice), harming_snap,
                            "the confession bound the HARMING notice's "
                            "audience, not the harmed people's")
        # the urgency-class choice, pinned: the safety FLOOR is `urgent`
        # (canon U4's safety class), not None/elevated (below) or critical
        # (above the floor).
        self.assertEqual(urgency, "urgent", "a harm_correction is "
                         "urgency-classed at a safety floor (canon:638)")

    # ── the AUTHORITY: the correction's human, sealed in notice.approved ──
    def test_the_approver_and_reason_are_the_correction_humans_sealed(self):
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        reason = "the room range was wrong; the harmed are owed this first"
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason=reason)
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            # the sealed notice.approved event names the HUMAN, not a machine
            cur.execute(
                "SELECT actor_type, actor_ref FROM spine.events WHERE "
                "card_id=%s AND literal='notice.approved' AND "
                "payload->>'notice_id'=%s", (card, cnotice))
            self.assertEqual(cur.fetchone(), ("human", "dean-rivera"),
                             "the confession's approval was not sealed to the "
                             "correction's named human")
            # the approval row carries THAT human + reason, and the notice is
            # OWNED by them (§5.6's triad: owner · approval · expiry)
            cur.execute(
                "SELECT a.approver_ref, a.reason, n.owner_ref FROM "
                "spine.approvals a JOIN spine.notices n ON "
                "n.approval_id=a.approval_id AND n.tenant_id=a.tenant_id "
                "WHERE n.notice_id=%s", (cnotice,))
            self.assertEqual(cur.fetchone(),
                             ("dean-rivera", reason, "dean-rivera"))

    # ── the DELIVERY tie to piece A: safety_adjacent ⇒ never held ──
    def test_the_confession_notice_is_safety_adjacent_so_A_never_holds_it(self):
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="reaching the harmed now")
        with self.conn.cursor() as cur:
            cur.execute("SELECT safety_adjacent FROM spine.notices WHERE "
                        "notice_id=%s", (cnotice,))
            self.assertTrue(cur.fetchone()[0], "the confession notice does "
                            "not carry safety_adjacent — piece A would let "
                            "the comfort feature hold it")
        # THE TIE TO A: piece A's plan_channels holds a routine notice at
        # 2:14 AM but NEVER a safety_adjacent one — so the flag above IS the
        # never-held delivery. Same clock, flag flipped, is the control.
        night = datetime(2026, 8, 7, 9, 14, tzinfo=timezone.utc)  # 02:14 LA
        kw = dict(urgency="routine", channels=("sms", "email"),
                  tenant_timezone="America/Los_Angeles",
                  quiet_hours={"start": "21:00", "end": "08:00"},
                  cascade_window_minutes=15, now=night)
        held = plan_channels(safety_adjacent=False, **kw)
        self.assertIsNotNone(held[0].deferred_until, "the control failed: a "
                             "routine notice at 2:14 AM should be held")
        for p in plan_channels(safety_adjacent=True, **kw):
            self.assertIsNone(p.deferred_until, "piece A held a "
                              "safety_adjacent confession — it must not")
            self.assertFalse(p.refused)

    # ── the FRESH slot: never the harming notice's audience ──
    def test_the_confession_does_not_collide_with_the_harming_audience(self):
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        with self.conn.cursor() as cur:
            cur.execute("SELECT audience_idx FROM spine.notices WHERE "
                        "notice_id=%s", (notice,))
            harming_idx = cur.fetchone()[0]
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="reaching the harmed now")
        with self.conn.cursor() as cur:
            cur.execute("SELECT audience_idx FROM spine.notices WHERE "
                        "notice_id=%s", (cnotice,))
            conf_idx = cur.fetchone()[0]
        self.assertNotEqual(conf_idx, harming_idx, "the confession reused the "
                            "harming notice's audience slot")
        self.assertGreater(conf_idx, 0, "the confession composed on slot 0 — "
                           "the original notice's own audience")

    # ── the LOAD-BEARING GUARD: a newer snapshot ⇒ REFUSE, roll back ──
    def test_a_newer_snapshot_on_the_card_makes_the_binding_REFUSE(self):
        """The covenant's whole reason to exist. record_approval derives the
        card's NEWEST snapshot; if a non-confession assessment sealed on the
        card AFTER C1a, binding it would confess to the WRONG audience. The
        guard must refuse and roll the whole act back — a false confession is
        worse than none."""
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        # SABOTAGE: a newer, NON-confession snapshot races onto the card
        # (a re-assessment) after C1a sealed the confession.
        intruder = assess_and_draft(
            self.conn, tenant_id=T, card_id=card, entities=["space-corr-1"],
            owner_ref="ops-lead", now=NOW)["snapshot_id"]
        # record_approval binds the NEWEST — assert the sabotage actually put
        # the intruder there (separate autocommit seals ⇒ later created_at),
        # so this witness tests the guard, not a clock tie.
        self.assertEqual(self._newest_snapshot(card), intruder,
                         "sabotage precondition: the intruder must be newest")
        self.assertNotEqual(intruder, conf)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE card_id=%s "
                        "AND state='approved'", (card,))
            approved_before = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.audiences WHERE "
                        "card_id=%s", (card,))
            audiences_before = cur.fetchone()[0]
        with self.assertRaises(ValueError) as caught:
            compose_and_approve_confession(
                self.conn, tenant_id=T, card_id=card,
                confession_snapshot_id=conf, approver_ref="dean-rivera",
                reason="this must never bind the intruder")
        self.assertIn(intruder, str(caught.exception), "the refusal does not "
                      "name the snapshot it wrongly bound")
        # ROLLED BACK: no approved notice bound the intruder, and the fresh
        # audience slot the refusal opened is gone — compose + approve were
        # one transaction.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.notices n JOIN spine.approvals a "
                "ON a.approval_id=n.approval_id AND a.tenant_id=n.tenant_id "
                "WHERE n.card_id=%s AND a.artifact->>'snapshot_id'=%s",
                (card, intruder))
            self.assertEqual(cur.fetchone()[0], 0, "an approval bound the "
                             "intruder snapshot — the wrong audience was "
                             "confessed to")
            cur.execute("SELECT count(*) FROM spine.notices WHERE card_id=%s "
                        "AND state='approved'", (card,))
            self.assertEqual(cur.fetchone()[0], approved_before,
                             "a confession notice survived the refusal")
            cur.execute("SELECT count(*) FROM spine.audiences WHERE "
                        "card_id=%s", (card,))
            self.assertEqual(cur.fetchone()[0], audiences_before,
                             "the refused confession left its audience slot "
                             "behind — the rollback was not whole")


if __name__ == "__main__":
    unittest.main()
