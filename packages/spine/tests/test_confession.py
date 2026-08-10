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
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    mint_correction_audience)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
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


if __name__ == "__main__":
    unittest.main()
