"""PILOT ARC A · phase 2b — THE NOTICE/CASE READ, WITNESSED.

`console/notice_read.py` is the read behind DESIGN.md §5.6's case-room: a
card's notices, each with its triad (owner · the named approver + reason +
time · expiry), its per-channel delivery ladder classed presumed-vs-confirmed,
and its confession linkage. This file holds the properties the surface cannot
hold for itself — and the one that matters most is the last of them:

  1. an honest read carries the TRIAD and NAMES the human who signed;
  2. **presumed ≠ confirmed** — every rung is classed by what the wire
     proves, `claims_read` is True for `confirmed_read` and nothing else,
     and the 0006 CHECK is the schema's own version of the same law;
  3. a DRAFT names no approver, and the read says so rather than inventing
     one (DON'T 11);
  4. the confession linkage points back to the corrected event;
  5. NO recipient identity rides out — the delivery read is an aggregate
     (§5.6's withheld variant, measured);
  6. the measured refusals — an unset session tenant refuses rather than
     reading empty, and a fabricated card is flat-refused like a real one.

**MODULE-LEVEL NOTE — RUN THIS FILE DIRECTLY, NOT THE SHARDED ORACLE.**
`/tmp/spine-shard-gate.lock` was held while this was built, so the sharded
`evals/run_evals.py` was not run; this module was exercised on its own
(`python -m pytest packages/spine/tests/test_console_notices.py`). It is
auto-discovered by `evals/statespec_shards.py` (`GLOB = "test*.py"`) and
rides the gate the moment the shard lock lifts, with zero edits to `evals/`.
"""
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.notice_read import (  # noqa: E402
    read_notices, _classify)
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import NO_SIGNED_WORDS  # noqa: E402
from packages.spine.notify.templates import render_body  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000000e2"
CROSS = "00000000-0000-4000-8000-0000000000e3"
RELEASE = "console-notices-graph/v1"
#: In the past — `a_mirrored_belief_is_not_rewritten` refuses an `as_of`
#: later than `now()`. Same reason `test_console_ledger.py` dates its fixture
#: back.
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
APPROVER = "dean-okonkwo"
#: A body no template, no release and no artifact on this tree can ever
#: contain — so a read that produced it produced it by RE-RENDERING, and the
#: witness below can say so by NAME rather than by a count. The whole point
#: of a poison over a plain spy: an artifact-sourced read and a re-render can
#: AGREE today, and D-086 (2)'s hazard is precisely the day they stop.
POISON = "☠ THE CONSOLE READ RE-RENDERED THIS NOTICE ☠"


class ConsoleNoticesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            for t, slug in ((TENANT, "console-notices"), (CROSS, "cn-cross")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name, synthetic) VALUES (%s,%s,%s,true) "
                    "ON CONFLICT DO NOTHING", (t, slug, f"{slug} College"))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (arc A phase "
                "2b)','2026-08-12','the console-notices campus') "
                "ON CONFLICT DO NOTHING", (RELEASE,))
            for t in (TENANT, CROSS):
                cur.execute("SELECT set_config('app.tenant_id',%s,false)", (t,))
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                    "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                    "ON CONFLICT DO NOTHING",
                    (t, RELEASE, cls.ontology,
                     '{"source":"synthetic fixture","ingestion_run":"cn"}'))
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES (%s,%s,%s,"
                    "'space-cn-1','space','Cadwell Commons','asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO "
                    "NOTHING", (t, RELEASE, cls.ontology))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _card(self, tenant=TENANT) -> str:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (tenant,))
            card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-cn-1','residence',%s,"
                    "'sis.housing',%s,%s)",
                    (tenant, f"cn-{card[:8]}-{i}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        # LEAVES THE SESSION ON `tenant`, so the `assess_and_draft` that
        # follows (it calls `assert_session_tenant` itself) sees the tenant it
        # is working for. A test that reads under a DIFFERENT tenant sets the
        # GUC back itself — the cross-tenant witness below does exactly that.
        return card

    def _drafted(self, tenant=TENANT):
        card = self._card(tenant)
        drafted = assess_and_draft(self.conn, tenant_id=tenant, card_id=card,
                                   entities=["space-cn-1"],
                                   owner_ref="ops-lead", now=NOW)
        return card, drafted["notice_id"]

    def _approved(self, tenant=TENANT):
        card, notice = self._drafted(tenant)
        record_approval(self.conn, tenant_id=tenant, notice_id=notice,
                        approver_ref=APPROVER,
                        reason="the outage affects Cadwell Commons")
        return card, notice

    def _deliver(self, notice, rows):
        """INSERT delivery rungs directly — this is a READ test, so it owns
        the states rather than driving `run_send` through adapters and
        contacts. `recipient_ref` is deliberately a recognisable secret, so
        the person-data witness can prove it never rides out."""
        with self.conn.cursor() as cur:
            for i, (channel, state) in enumerate(rows):
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, state) VALUES "
                    "(%s,%s,%s,%s,%s)",
                    (TENANT, notice, f"PERSON-SECRET-{i:02d}", channel, state))

    # ── 1 · the honest read — the triad, and the named human ────────────────
    def test_the_read_carries_the_TRIAD_and_NAMES_the_approver(self):
        card, notice = self._approved()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = %s WHERE "
                        "notice_id = %s", (NOW + timedelta(days=2), notice))
        read = read_notices(self.conn, tenant_id=TENANT, card_id=card)
        self.assertEqual(len(read.notices), 1)
        n = read.notices[0]
        # §5.6's three locks, each present and each from the wire.
        self.assertEqual(n.owner_ref, "ops-lead", "the owner is missing")
        self.assertIsNotNone(n.approval, "an approved notice has no approval")
        self.assertEqual(n.approval.approver_ref, APPROVER,
                         "DON'T 11: the named human is not on the record")
        self.assertIn("Cadwell Commons", n.approval.reason)
        self.assertIsNotNone(n.approval.approved_at)
        self.assertEqual(n.expiry, NOW + timedelta(days=2))

    # ── 2 · presumed ≠ confirmed, and the confirmed-overclaim RED-first ─────
    def test_a_gateway_accepted_rung_is_PRESUMED_and_claims_NO_read(self):
        """**THE GRAVEST SURFACE DEFECT REFUSED AT THE WIRE.** DON'T 4:
        `gateway_accepted` is the ceiling and it is never a read. This pins
        the classifier so that making it claim otherwise — the sabotage the
        phase report ran and reverted — turns this red.

        The classifier is driven directly over EVERY state, because a
        fixture that happened to omit one would leave that rung's honesty
        unwitnessed, and an unwitnessed classing is one migration from wrong.
        """
        # confirmed_read is the ONE read; nothing else is.
        self.assertEqual(_classify("confirmed_read"), ("confirmed", True))
        for presumed in ("gateway_accepted", "carrier_delivered",
                         "dispatched", "sending", "queued",
                         "outcome_ambiguous"):
            self.assertEqual(_classify(presumed), ("presumed", False),
                             f"{presumed} was not classed presumed — a rung "
                             f"the wire does not prove read must never claim "
                             f"it")
        for gone in ("endpoint_suppressed", "failed"):
            self.assertEqual(_classify(gone), ("did_not_go", False))
        # a state this read has not learned yet is presumed, never confirmed —
        # the safe direction for an unknown to be wrong in.
        self.assertEqual(_classify("some_future_rung"), ("presumed", False),
                         "an unrecognised rung claimed a read")

    def test_the_ladder_reads_with_its_honesty_and_a_COUNT(self):
        card, notice = self._approved()
        self._deliver(notice, [
            ("in_app", "confirmed_read"),   # the only confirmed
            ("sms", "gateway_accepted"),
            ("sms", "gateway_accepted"),    # a second recipient → count 2
            ("email", "gateway_accepted"),
            ("sms", "endpoint_suppressed"),  # STOP honored
            ("push", "failed"),
        ])
        read = read_notices(self.conn, tenant_id=TENANT, card_id=card)
        rungs = {(d.channel, d.state): d for d in read.notices[0].deliveries}
        self.assertEqual(rungs[("sms", "gateway_accepted")].count, 2,
                         "the ladder did not aggregate the two recipients")
        self.assertTrue(rungs[("in_app", "confirmed_read")].claims_read)
        self.assertEqual(rungs[("in_app", "confirmed_read")].honesty,
                         "confirmed")
        # NOT ONE presumed rung claims a read.
        for (ch, st), rung in rungs.items():
            if st != "confirmed_read":
                self.assertFalse(rung.claims_read,
                                 f"{ch}/{st} claimed a read it cannot prove")
        self.assertEqual(rungs[("sms", "endpoint_suppressed")].honesty,
                         "did_not_go")

    def test_the_SCHEMA_itself_refuses_confirmed_read_on_sms(self):
        """The 0006 `delivery_honesty_ceiling` CHECK is the classing's
        backstop: `claims_read` cannot lie on a channel with no first-party
        evidence, because the row cannot exist."""
        card, notice = self._approved()
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, state) VALUES "
                    "(%s,%s,'x','sms','confirmed_read')", (TENANT, notice))

    # ── 3 · a draft names no one ────────────────────────────────────────────
    def test_a_DRAFT_notice_names_no_approver(self):
        card, _ = self._drafted()
        read = read_notices(self.conn, tenant_id=TENANT, card_id=card)
        self.assertIsNone(read.notices[0].approval,
                          "a draft carried an approver — the surface would "
                          "render an anonymous gravity as a signed one")

    # ── 4 · the confession linkage ──────────────────────────────────────────
    def test_the_confession_linkage_POINTS_BACK_to_the_corrected_event(self):
        card, notice = self._approved()
        fold_staging(self.conn, tenant_id=TENANT)
        with self.conn.cursor() as cur:
            # any sealed event on this card stands in for the corrected
            # `correction.issued` — the read joins on the ref, it does not
            # re-verify the act the writer already sealed.
            cur.execute("SELECT event_id, literal FROM spine.events WHERE "
                        "tenant_id=%s AND card_id=%s ORDER BY seq LIMIT 1",
                        (TENANT, card))
            event_id, literal = cur.fetchone()
            cur.execute("UPDATE spine.notices SET correction_event_id=%s, "
                        "harm_correction=true WHERE notice_id=%s",
                        (event_id, notice))
        read = read_notices(self.conn, tenant_id=TENANT, card_id=card)
        n = read.notices[0]
        self.assertTrue(n.harm_correction)
        self.assertIsNotNone(n.confession, "the confession tie is missing")
        self.assertEqual(n.confession.correction_event_id, str(event_id))
        self.assertEqual(n.confession.corrected_literal, literal,
                         "the LEFT JOIN did not surface the corrected event")
        self.assertIsNotNone(n.confession.corrected_at)

    # ── 5 · no person-data ──────────────────────────────────────────────────
    def test_NO_recipient_identity_rides_out(self):
        """§5.6's withheld variant, measured: the operator sees the fates,
        never the people. 0015 exists to keep person-data off this console."""
        card, notice = self._approved()
        self._deliver(notice, [("sms", "gateway_accepted"),
                               ("email", "failed")])
        read = read_notices(self.conn, tenant_id=TENANT, card_id=card)
        blob = read.model_dump_json()
        self.assertNotIn("PERSON-SECRET", blob,
                         "a recipient_ref rode out on the wire — the console "
                         "is the one surface 0015 keeps person-data off")

    # ── 6 · the measured refusals ───────────────────────────────────────────
    def test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY(self):
        card, _ = self._approved()  # a real notice exists for this card
        bare = psycopg.connect(db_util.DSN, autocommit=True)  # GUC unset
        try:
            with self.assertRaises(ValueError) as caught:
                read_notices(bare, tenant_id=TENANT, card_id=card)
            self.assertIn("app.tenant_id", str(caught.exception),
                          "the refusal does not name the GUC an operator "
                          "must set")
            with bare.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (TENANT,))
            self.assertEqual(
                len(read_notices(bare, tenant_id=TENANT,
                                 card_id=card).notices), 1,
                "the same read read empty even WITH the tenant set — the "
                "refusal was masking a real failure, not RLS")
        finally:
            bare.close()

    def test_a_CROSS_TENANT_card_is_the_same_flat_refusal(self):
        foreign_card, _ = self._approved(tenant=CROSS)
        # read under TENANT — the tenant predicate (and the session guard)
        # exclude it, so it is a miss indistinguishable from a fabricated id.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
        with self.assertRaises(LookupError):
            read_notices(self.conn, tenant_id=TENANT, card_id=foreign_card)
        # a malformed id is the same refusal, never a 500.
        with self.assertRaises(LookupError):
            read_notices(self.conn, tenant_id=TENANT, card_id="not-a-uuid")

    # ── 7 · THE WORDS, AND WHICH OF THE TWO SOURCES ANSWERED (D-086 3) ─────
    def _sealed_body(self, notice) -> str:
        """The `rendered_body` inside the approval's artifact, read straight
        out of the store — the same field `notify/send.py` sources the wire
        text from, fetched here without going near the read under test."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT a.artifact->>'rendered_body' FROM "
                        "spine.approvals a JOIN spine.notices n "
                        "ON n.approval_id = a.approval_id "
                        "WHERE n.tenant_id = %s AND n.notice_id = %s",
                        (TENANT, notice))
            return cur.fetchone()[0]

    def test_a_SIGNED_notice_reads_the_ARTIFACT_BYTES_not_a_rendering(self):
        """**THE ONE LAW OF THE READ, in its byte form.** What the operator
        is shown must BE what the phone will carry — not a second rendering
        that happens to agree."""
        card, notice = self._approved()
        w = read_notices(self.conn, tenant_id=TENANT,
                         card_id=card).notices[0].words
        self.assertEqual(w.source, "signed_artifact",
                         "an approved notice was read from somewhere other "
                         "than the artifact a named human signed")
        self.assertIsNone(w.refusal)
        self.assertEqual(w.body, self._sealed_body(notice),
                         "the read's body is not the sealed artifact's — "
                         "the well would show one thing and the wire carry "
                         "another, which is the hazard D-086 (2) closed")
        self.assertTrue(w.body, "the signed body is empty")

    def test_the_read_NEVER_RE_RENDERS_a_notice_that_was_SIGNED(self):
        """**THE SABOTAGE, STANDING — and the one the door looks for first.**

        A read that re-renders passes every byte-comparison on this tree,
        because the render and the artifact agree TODAY. So `render_body` is
        replaced with one that returns a body nothing can ever agree with: a
        signed notice that comes back poisoned re-rendered, and says so.

        **THE CONTROL ON THE CONTROL:** with the identical patch live, an
        UNSIGNED notice must come back POISONED. Without that leg the
        assertion above would pass just as happily against a patch that
        never reached the module at all.
        """
        signed_card, signed_notice = self._approved()
        draft_card, _ = self._drafted()
        with mock.patch("packages.spine.console.notice_read.render_body",
                        return_value=POISON) as renderer:
            signed = read_notices(self.conn, tenant_id=TENANT,
                                  card_id=signed_card).notices[0].words
            renders_for_a_signed_notice = renderer.call_count
            unsigned = read_notices(self.conn, tenant_id=TENANT,
                                    card_id=draft_card).notices[0].words
        self.assertEqual(
            0, renders_for_a_signed_notice,
            "the read called `render_body` for a notice whose words were "
            "already signed — the artifact is the only lawful source there "
            "(D-086 (2)), and a rendering that agrees today is still the "
            "defect")
        self.assertNotEqual(POISON, signed.body)
        self.assertEqual(signed.body, self._sealed_body(signed_notice))
        self.assertEqual(
            POISON, unsigned.body,
            "the patch never reached the read, so the assertion above "
            "proved nothing — an UNSIGNED notice has no artifact and MUST "
            "come back from the renderer")

    def test_an_UNSIGNED_notice_reads_its_OWN_COLUMNS_and_says_so(self):
        card, notice = self._drafted()
        w = read_notices(self.conn, tenant_id=TENANT,
                         card_id=card).notices[0].words
        self.assertEqual(w.source, "notice_columns",
                         "a draft claimed a signed source — there is no "
                         "artifact before a signature, so the surface would "
                         "be claiming a seal that does not exist")
        self.assertIsNone(w.refusal)
        self.assertEqual(
            w.body, render_body(self.conn, tenant_id=TENANT,
                                notice_id=notice),
            "the unsigned body is not what the one guarded reader renders")

    def test_the_OPERATORS_TYPED_LINE_rides_the_read_AND_the_body(self):
        """A45 Q1(a): the instruction is a NAMED HUMAN's own sentence. It
        rides its own field so the console's input can show what is there,
        and it must really be IN the words — `notice-templates/v2` declares
        the `{instruction}` slot on every row (measured: v2 is the release in
        force on this tree)."""
        card, notice = self._drafted()
        line = "Use the Hargrove Hall entrance until this is cleared."
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET instruction = %s WHERE "
                        "tenant_id = %s AND notice_id = %s",
                        (line, TENANT, notice))
        w = read_notices(self.conn, tenant_id=TENANT,
                         card_id=card).notices[0].words
        self.assertEqual(w.instruction, line)
        self.assertIn(line, w.body,
                      "the operator's typed line is not in the words this "
                      "notice sends — the field would be writing to a column "
                      "nobody reads")

    def test_an_UNWORDABLE_draft_carries_the_RAISERS_OWN_SENTENCE(self):
        """A refusal is never a blank. The read carries `render_body`'s own
        words — never a summary — and the rest of the card still reads."""
        card, notice = self._drafted()
        with self.conn.cursor() as cur:
            # the candidate release 0103 seated: `render_body` refuses a
            # BUILD_AUTHORED row, which is what makes "a candidate cannot
            # reach a person" a property of the code.
            cur.execute("UPDATE spine.notices SET template_release = "
                        "'notice-templates/v0' WHERE tenant_id = %s AND "
                        "notice_id = %s", (TENANT, notice))
        read = read_notices(self.conn, tenant_id=TENANT, card_id=card)
        w = read.notices[0].words
        self.assertIsNone(w.body, "an unratified template rendered anyway")
        self.assertIn("BUILD_AUTHORED", w.refusal,
                      "the refusal is not the raiser's own sentence")
        self.assertEqual(len(read.notices), 1,
                         "one unwordable notice blanked the whole card")

    def test_a_PRE_PIECE_2_SEAL_refuses_in_THE_WIRES_OWN_WORDS(self):
        """An approval sealed before D-086 piece 2 carries no signed body.
        The read must refuse it in the SAME sentence `notify/send.py` refuses
        it with — one constant, two surfaces — and must never quietly render
        a body to fill the gap, which would dress unsigned words as signed
        ones.

        **THE FIXTURE IS A RECONSTRUCTION AND SAYS SO.** A live pre-0106
        approval is a real row in a real database; this tree cannot make one
        through the product (`record_approval` always seals the content
        now), and `spine.approvals` is INSERT-only under an `ENABLE ALWAYS`
        trigger so an existing artifact cannot be thinned. So the row is
        INSERTed with a piece-1-shaped artifact and pointed at from a
        notice that is still a `draft` — lawful (`approval_before_flight`
        only binds the flying states, and 0106's pointer guard only fires
        once a notice has left them), and the exact shape the read meets:
        an approval on the row, and no signed words inside it.
        """
        card, notice = self._drafted()
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) VALUES "
                "(%s,%s,%s,%s,%s,%s) RETURNING approval_id",
                (TENANT, card, APPROVER, "a seal from before the words",
                 b"\x00" * 32, '{"recipient_count": 3}'))
            legacy = cur.fetchone()[0]
            cur.execute("UPDATE spine.notices SET approval_id = %s WHERE "
                        "tenant_id = %s AND notice_id = %s",
                        (legacy, TENANT, notice))
        w = read_notices(self.conn, tenant_id=TENANT,
                         card_id=card).notices[0].words
        self.assertEqual(w.source, "signed_artifact")
        self.assertIsNone(w.body,
                          "a seal with no signed words produced words — the "
                          "read filled the gap with a rendering nobody "
                          "signed")
        self.assertEqual(w.refusal, f"notice {notice!r}{NO_SIGNED_WORDS}",
                         "the read and the wire refuse the same artifact in "
                         "different words")

    def test_the_ROUTE_refuses_FLAT_with_no_enumeration_oracle(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TENANT,))
            no_notice = str(cur.fetchone()[0])
        absent = "00000000-0000-4000-8000-00000000dead"
        answers = []
        for card in (no_notice, absent):
            r = self.client.get(f"/api/console/cards/{card}/notices")
            self.assertEqual(r.status_code, 404, card)
            answers.append(r.json()["detail"])
        self.assertEqual(answers[0], answers[1],
                         "a real card with no notice is told apart from a "
                         "fabricated one — that difference IS the oracle")
        self.assertNotIn(str(no_notice), answers[0],
                         "the refusal echoes the id back at the caller")


if __name__ == "__main__":
    unittest.main()
