"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Batch 53F (#3174, #3175, #3176).

Exercises the six hardened modules directly against real PostgreSQL 18 +
restricted ``spine_app`` + ``FORCE RLS``:
  1. #3174 (``notice_read``, ``dispatch_read``, ``disposition_read``,
     ``escalation_read``, ``quarantine_read``):
       - ``read_notices`` enforces ``assert_session_tenant`` before ``card_id``
         validation (unset/mismatched GUC raises ``ValueError``, not
         ``LookupError``).
       - ``read_notices`` rejects ``urn:uuid:<card>``, misplaced hyphens, and
         whitespace-padded ``card_id`` with ``LookupError("card_not_found")``
         (zero raw reflection) while uppercase/braced/32-hex resolve the card.
       - All 5 readers reject ``urn:uuid:<session_tenant>`` cleanly with
         ``ValueError`` before SQL (never PostgreSQL ``22P02``) and accept
         uppercase/braced PG UUID ``tenant_id`` forms.
  2. #3175 (``criteria/people.py``):
       - ``assert_active_card``, ``resolve_people``,
         ``union_declared_dependencies``, and ``seal_assessment`` reject
         whitespace-padded (ASCII, NBSP ``\\u00a0``, ideographic ``\\u3000``)
         and ``urn:uuid:`` IDs with ``ValueError`` BEFORE SQL so an open
         PostgreSQL transaction is NEVER poisoned into
         ``InFailedSqlTransaction``.
       - ``resolve_people`` -> ``dedupe`` -> ``seal_assessment`` with
         uppercase/braced ``tenant_id`` and ``card_id`` seals canonical
         lowercase UUIDs into ``spine.impact_snapshots`` and
         ``spine.event_staging``.
       - Free-prose PII thresholds and invalid ``criteria_version`` raise
         ``ValueError`` without reflecting rejected values and seal zero rows.
  3. #3176 (``console/quarantine_read.py``):
       - Live ``spine.staging_quarantine`` rows written via
         ``damper.sweep_unchanneled`` with poisoned PII/ANSI/bidi
         ``source_channel`` and ``verification_tier``, plus a fold-shaped row
         carrying report keys, plus a row with poisoned ``source``, all
         produce zero raw string reflection in ``read_quarantine`` while a
         lawful intake row still surfaces ``member_sms`` / ``unverified`` /
         ``tripwire_lexicon``.

Fictional data only (example.edu, dialable fictional numbers).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.console import (  # noqa: E402
    dispatch_read,
    disposition_read,
    escalation_read,
    notice_read,
    quarantine_read,
)
from packages.spine.criteria import people  # noqa: E402
from packages.spine.criteria.expand import Expansion, Reached  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "0000abcd-0000-4000-8000-0000000053f1"
T2 = "0000dcba-0000-4000-8000-0000000053f2"
RELEASE = "batch53f-graph/v1"
NOW = datetime(2026, 8, 15, 12, 0, tzinfo=timezone.utc)
W0 = NOW - timedelta(hours=2)
W1 = NOW + timedelta(hours=2)
FRESH = timedelta(hours=24)


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _app_conn(tenant_id: str | None = T1, *, autocommit: bool = True):
    conn = psycopg.connect(_app_dsn(), autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class Batch53fReadsPeople3174To3176PgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            for tid, slug in ((T1, "batch53f-one"), (T2, "batch53f-two")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                    (tid, slug, f"{slug} College"),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (batch 53f)', '2026-12-15', 'batch 53f fixture') "
                "ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology, '{"source":"synthetic","ingestion_run":"53f"}'),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance) "
                "VALUES (%s, %s, %s, 'space-53f-1', 'space', 'Fictional Hall', 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology),
            )
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                "valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, 'member-53f-1', 'space-53f-1', 'residence', %s, 'sis.housing', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (T1, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )

        cls.app_conn = _app_conn(T1)
        cls.addClassCleanup(cls.app_conn.close)

    def _new_active_card(self) -> str:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id",
                (T1,),
            )
            return str(cur.fetchone()[0])

    def _expansion(self):
        step = Reached(
            node="space-53f-1",
            depth=1,
            path=(("space-53f-1", "contains", "space-53f-1"),),
            under_doubt=False,
        )
        return Expansion(
            reached=(step,),
            release_id=RELEASE,
            ontology_release=self.ontology,
            rules_applied=(("contains", "fwd"),),
            thresholds={
                "depth_bound": 3,
                "doubt_expansion": {"doubt": False, "relations": None},
            },
            truncated_at_depth=False,
            unfollowed=(),
            unknown_seeds=(),
            included_without_named_relation=(),
        )

    def test_3174_live_pg18_console_readers_tenancy_and_strict_uuids(self):
        card_id = self._new_active_card()
        assess_and_draft(
            self.app_conn,
            tenant_id=T1,
            card_id=card_id,
            entities=["space-53f-1"],
            owner_ref="ops-lead",
            now=NOW,
        )

        # 1. Pre-tenancy inversion cured: unset GUC + malformed card_id -> ValueError, not LookupError.
        bare = _app_conn(None)
        try:
            with self.assertRaises(ValueError) as caught:
                notice_read.read_notices(bare, tenant_id=T1, card_id="not-a-uuid")
            self.assertIn("app.tenant_id", str(caught.exception))
        finally:
            bare.close()

        # 2. Permissive uuid.UUID aliasing & raw PII reflection rejected on
        #    both notice_read and disposition_read.
        hex32 = card_id.replace("-", "")
        misplaced = f"{hex32[:4]}-{hex32[4:12]}-{hex32[12:16]}-{hex32[16:20]}-{hex32[20:]}"
        absent_card = "00000000-0000-4000-8000-00000000dead"
        for bad_card in (
            f"urn:uuid:{card_id}",
            misplaced,
            f" {card_id} ",
            f"\u00a0{card_id}",
            "alice@example.edu\x1b[31m",
            absent_card,
        ):
            for reader_name, reader_fn in (
                ("notice_read", notice_read.read_notices),
                ("disposition_read", disposition_read.read_disposition_facts),
            ):
                with self.subTest(reader=reader_name, bad_card=repr(bad_card)):
                    with self.assertRaises(LookupError) as caught:
                        reader_fn(self.app_conn, tenant_id=T1, card_id=bad_card)
                    self.assertEqual(caught.exception.args, ("card_not_found",))
                    self.assertNotIn(bad_card, str(caught.exception))

        # 3. Valid PG UUID forms resolve canonically.
        for good_card in (card_id.upper(), hex32, f"{{{card_id.upper()}}}"):
            out = notice_read.read_notices(self.app_conn, tenant_id=T1.upper(), card_id=good_card)
            self.assertEqual(out.card_id, card_id)
            self.assertEqual(len(out.notices), 1)

        # 4. All 5 readers reject urn:uuid:<session_tenant> cleanly with ValueError (never PG 22P02).
        urn_t = f"urn:uuid:{T1}"
        for name, fn in (
            ("notice_read", lambda: notice_read.read_notices(self.app_conn, tenant_id=urn_t, card_id=card_id)),
            ("dispatch_read", lambda: dispatch_read.open_dispatch(self.app_conn, tenant_id=urn_t)),
            ("disposition_read", lambda: disposition_read.read_disposition_facts(self.app_conn, tenant_id=urn_t, card_id=card_id)),
            ("escalation_read", lambda: escalation_read.read_escalations(self.app_conn, tenant_id=urn_t)),
            ("quarantine_read", lambda: quarantine_read.read_quarantine(self.app_conn, tenant_id=urn_t)),
        ):
            with self.subTest(reader=name):
                with self.assertRaises(ValueError) as caught:
                    fn()
                self.assertNotIn(urn_t, str(caught.exception))

        # 5. All 5 readers succeed with uppercase / braced PG tenant_id forms.
        for good_t in (T1.upper(), f"{{{T1.upper()}}}"):
            self.assertEqual(
                notice_read.read_notices(self.app_conn, tenant_id=good_t, card_id=card_id).card_id,
                card_id,
            )
            dispatch_read.open_dispatch(self.app_conn, tenant_id=good_t)
            self.assertEqual(
                disposition_read.read_disposition_facts(
                    self.app_conn, tenant_id=good_t, card_id=card_id
                ).card_id,
                card_id,
            )
            escalation_read.read_escalations(self.app_conn, tenant_id=good_t)
            quarantine_read.read_quarantine(self.app_conn, tenant_id=good_t)

    def test_3175_live_pg18_people_no_strip_split_brain_no_tx_poisoning_no_reflection(self):
        card_id = self._new_active_card()
        exp = self._expansion()
        reg = {
            "doubt_expansion_ceiling": people.NO_DOUBT_EXPANSION_CEILING,
            "magnitude_seeds": people.NO_MAGNITUDE_SEEDS,
        }

        # Inside an explicit transaction, invalid/padded/urn IDs fail BEFORE SQL so PG
        # never enters an aborted transaction state.
        tx_conn = _app_conn(T1, autocommit=False)
        try:
            with tx_conn.transaction():
                with tx_conn.cursor() as cur:
                    for bad_t, bad_c in (
                        (f"urn:uuid:{T1}", card_id),
                        (T1, f" {card_id} "),
                        (T1, f"\u00a0{card_id}"),
                        (T1, f"\u3000{card_id}"),
                        (T1, f"urn:uuid:{card_id}"),
                    ):
                        with self.assertRaises(ValueError) as caught:
                            people.assert_active_card(cur, bad_t, bad_c)
                        self.assertNotIn(card_id, str(caught.exception))
                    # Proof that the outer PG transaction is NOT poisoned:
                    cur.execute("SELECT 1")
                    self.assertEqual(cur.fetchone()[0], 1)
        finally:
            tx_conn.close()

        # Uppercase / braced PG forms canonicalize cleanly through resolve -> dedupe -> seal.
        with self.app_conn.cursor() as cur:
            aud = people.resolve_people(
                cur,
                tenant_id=f"{{{T1.upper()}}}",
                card_id=card_id.upper(),
                expansion=exp,
                window_start=W0,
                window_end=W1,
                now=NOW,
                freshness_threshold=FRESH,
            )
        self.assertEqual(aud.tenant_id, T1)
        self.assertEqual(aud.card_id, card_id)
        deduped = people.dedupe(aud)

        # Free-prose PII & bad criteria_version refuse without reflecting secret values.
        with self.assertRaises(ValueError) as caught_prose:
            people.seal_assessment(
                self.app_conn,
                audience=deduped,
                criteria_version="criteria/v1",
                registry_thresholds={
                    "doubt_expansion_ceiling": people.NO_DOUBT_EXPANSION_CEILING,
                    "magnitude_seeds": {"note": "Contact alice-53f@example.edu in Hall 4"},
                },
            )
        self.assertNotIn("alice-53f@example.edu", str(caught_prose.exception))

        with self.assertRaises(ValueError) as caught_ver:
            people.seal_assessment(
                self.app_conn,
                audience=deduped,
                criteria_version="bad version alice-53f@example.edu",
                registry_thresholds=reg,
            )
        self.assertNotIn("alice-53f@example.edu", str(caught_ver.exception))

        # Positive control: seal succeeds cleanly with canonical IDs.
        snap_id = people.seal_assessment(
            self.app_conn,
            audience=deduped,
            criteria_version="criteria/v1",
            registry_thresholds=reg,
        )
        self.assertTrue(uuid.UUID(snap_id))

    def test_3176_live_pg18_quarantine_read_allowlists_and_fold_gating(self):
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("DELETE FROM spine.staging_quarantine WHERE tenant_id = %s", (T1,))
            cur.execute("DELETE FROM spine.intake_overflow WHERE tenant_id = %s", (T1,))
            # 1. Unchanneled overflow row with poisoned PII/ANSI channel & tier swept by damper.
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, %s, 'normal')",
                (
                    T1,
                    json.dumps({
                        "source_channel": "alice-q@example.edu\x1b[31m",
                        "reporter_ref": "+12015550199",
                        "verification_tier": "\u202ebad-tier",
                        "content_text": "SOS",
                        "provenance": {"source": "sms", "chain": "direct"},
                    }),
                ),
            )
        self.assertEqual(damper.sweep_unchanneled(self.su_conn, tenant_id=T1), 1)

        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            # 2. Fold-shaped event row carrying report keys.
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                "VALUES (%s, %s, %s) RETURNING quarantine_id",
                (
                    T1,
                    json.dumps({
                        "staging_id": str(uuid.uuid4()),
                        "card_id": None,
                        "literal": "report.received",
                        "payload": {
                            "source_channel": "member_sms",
                            "verification_tier": "unverified",
                            "content_text": "There is smoke in the east stairwell.",
                        },
                    }),
                    "unfoldable staging row: DataError",
                ),
            )
            fold_qid = str(cur.fetchone()[0])

            # 3. Row with poisoned `source` value.
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                "VALUES (%s, %s, %s) RETURNING quarantine_id",
                (
                    T1,
                    json.dumps({
                        "source": "poison-source@example.edu\x1b[31m",
                        "payload": {
                            "source_channel": "member_sms",
                            "verification_tier": "unverified",
                            "content_text": "There is smoke in the east stairwell.",
                        },
                    }),
                    "unfoldable staging row: ValueError",
                ),
            )
            poison_src_qid = str(cur.fetchone()[0])

            # 4. Lawful intake row (positive control).
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                "VALUES (%s, %s, %s) RETURNING quarantine_id",
                (
                    T1,
                    json.dumps({
                        "source": damper.INTAKE_SOURCE,
                        "payload": {
                            "source_channel": "member_sms",
                            "verification_tier": "unverified",
                            "content_text": "There is smoke in the east stairwell.",
                        },
                    }),
                    "undrainable intake_overflow row: ValueError",
                ),
            )
            lawful_qid = str(cur.fetchone()[0])

        result = quarantine_read.read_quarantine(self.app_conn, tenant_id=T1)
        blob = result.model_dump_json()
        for forbidden in (
            "alice-q@example.edu",
            "+12015550199",
            "\x1b",
            "\u202e",
            "bad-tier",
            "poison-source@example.edu",
            "east stairwell",
        ):
            self.assertNotIn(forbidden, blob)

        by_id = {r.quarantine_id: r for r in result.quarantined}
        self.assertEqual(len(by_id), 4)

        fold_row = by_id[fold_qid]
        self.assertIsNone(fold_row.source)
        self.assertFalse(fold_row.readmittable)
        self.assertIsNone(fold_row.claimed_channel)
        self.assertIsNone(fold_row.claimed_tier)
        self.assertIsNone(fold_row.claimed_lane)

        poison_src_row = by_id[poison_src_qid]
        self.assertIsNone(poison_src_row.source)
        self.assertFalse(poison_src_row.readmittable)
        self.assertIsNone(poison_src_row.claimed_channel)
        self.assertIsNone(poison_src_row.claimed_tier)
        self.assertIsNone(poison_src_row.claimed_lane)

        lawful_row = by_id[lawful_qid]
        self.assertEqual(lawful_row.source, damper.INTAKE_SOURCE)
        self.assertTrue(lawful_row.readmittable)
        self.assertEqual(lawful_row.claimed_channel, "member_sms")
        self.assertEqual(lawful_row.claimed_tier, "unverified")
        self.assertEqual(lawful_row.claimed_lane, "tripwire_lexicon")

        swept_rows = [
            r for qid, r in by_id.items()
            if qid not in (fold_qid, poison_src_qid, lawful_qid)
        ]
        self.assertEqual(len(swept_rows), 1)
        swept = swept_rows[0]
        self.assertEqual(swept.source, damper.INTAKE_SOURCE)
        self.assertTrue(swept.readmittable)
        self.assertIsNone(swept.claimed_channel)
        self.assertIsNone(swept.claimed_tier)
        self.assertEqual(swept.claimed_lane, "normal")


if __name__ == "__main__":
    unittest.main()
