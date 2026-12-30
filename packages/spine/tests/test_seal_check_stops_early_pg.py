"""The worker's own check before it closes a card, over a real PostgreSQL and as
the shipped role `spine_app` (row security forced): the events read in pages are
one snapshot of one campus, the same file as an export's, and each page comes
off the (tenant_id, seq) index. Once it stops early, no statement reads more on
an older campus. `test_seal_check_stops_early` holds the rest.

All data is fictional (`example.edu`).
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import unittest
import uuid
from unittest import mock

import psycopg

from packages.spine.proof import export as proof_export
from packages.spine.proof import verify as proof_verify
from packages.spine.store.anchor import (
    checkpoint_card, checkpoint_tenant, local_tsa_signer)
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util
from packages.spine.tests.local_tsa import _generate_local_tsa

CAMPUS = "00000000-0000-4000-8000-000000391801"
OTHER = "00000000-0000-4000-8000-000000391802"


class _Recording(psycopg.Cursor):
    """Notes every statement with its parameters."""

    log: list = []

    def execute(self, query, params=None, **kwargs):
        self.log.append((query, params))
        return super().execute(query, params, **kwargs)


class SealCheckReadsOneSnapshotInPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        tsa = tempfile.mkdtemp(prefix="libration-stops-early-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, ignore_errors=True)
        _generate_local_tsa(tsa)
        with open(os.path.join(tsa, "ca.crt"), "rb") as f:
            cls.ca = f.read()
        cls.sign = staticmethod(local_tsa_signer(tsa))
        cls.cards = {}
        for tenant, slug in ((CAMPUS, "stops-early"), (OTHER, "stops-early-2")):
            cls.admin.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, 'Fictional College', true)",
                (tenant, slug))
            cls.cards[tenant] = [cls._card(tenant) for _ in range(3)]
            for n in range(12):  # three cards by turns: pages cut inside them
                cls._seal(tenant, cls.cards[tenant][n % 3], anchor=n >= 9)

    @classmethod
    def _card(cls, tenant):
        cls.admin.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (tenant,))
        return str(cls.admin.execute(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
            "RETURNING card_id", (tenant,)).fetchone()[0])

    @classmethod
    def _seal(cls, tenant, card, *, anchor=True, events=1):
        cls.admin.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (tenant,))
        cls.admin.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) SELECT %s, %s, 'delivery.endpoint_suppressed', %s::jsonb "
            "FROM generate_series(1, %s)",
            (tenant, card, json.dumps({
                "member_ref": "member-0042@example.edu", "channel": "email",
                "_actor": {"type": "system_job", "ref": "send-worker"}}),
             events))
        if fold_staging(cls.admin, tenant_id=tenant)["quarantined"]:
            raise AssertionError("a fictional event was quarantined")
        if anchor:
            checkpoint_card(cls.admin, tenant_id=tenant, card_id=card,
                            sign=cls.sign)
            checkpoint_tenant(cls.admin, tenant_id=tenant, sign=cls.sign)

    def setUp(self):
        self.log = []
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.conn.execute("SET ROLE spine_app")
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (CAMPUS,))
        self.conn.cursor_factory = type("R", (_Recording,), {"log": self.log})
        self._page_rows(4)

    def _page_rows(self, count):
        patcher = mock.patch.object(proof_export, "_PAGE_ROWS", count)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _check(self, tenant=CAMPUS, card=None):
        return proof_export.verify_export_for_terminal_seal(
            self.conn, tenant_id=tenant,
            card_id=card or self.cards[CAMPUS][0], trusted_ca_pem=self.ca)

    def _file_sha(self):
        return hashlib.sha256(proof_export.serialize_export_bytes(
            proof_export.export_card(
                self.conn, tenant_id=CAMPUS,
                card_id=self.cards[CAMPUS][0]))).hexdigest()

    def _pages(self):
        return [(q, p) for q, p in self.log if "ORDER BY seq DESC" in q]

    def test_the_pages_are_the_file_an_export_writes(self):
        role = self.conn.execute(
            "SELECT rolsuper, rolbypassrls FROM pg_roles "
            "WHERE rolname = current_user").fetchone()
        self.assertEqual(role, (False, False))
        for size in (1, 3, 4, 500):
            with self.subTest(page_rows=size), \
                    mock.patch.object(proof_export, "_PAGE_ROWS", size):
                verdict, sha, _selections = self._check()
                self.assertTrue(verdict.ok, verdict.detail)
                self.assertEqual(sha, self._file_sha())
        self.assertGreater(len(self._pages()), 12)

    def test_an_event_sealed_between_two_pages_is_not_seen(self):
        """By another connection, with its leaves and checkpoints: a check that
        saw some of it would call a sound campus broken."""
        real, sealed = proof_export._event, []

        def seal_after_the_first_row(row):
            if not sealed:
                sealed.append(True)
                self._seal(CAMPUS, self.cards[CAMPUS][1])
            return real(row)

        for in_transaction in (False, True):
            with self.subTest(callers_own_transaction=in_transaction):
                sealed.clear()
                self.log.clear()
                before = self._file_sha()
                with mock.patch.object(proof_export, "_event",
                                       seal_after_the_first_row):
                    if in_transaction:
                        with self.conn.transaction():
                            self.conn.execute("SET TRANSACTION ISOLATION "
                                              "LEVEL REPEATABLE READ")
                            verdict, sha, _selections = self._check()
                    else:
                        verdict, sha, _selections = self._check()
                self.assertTrue(sealed)
                self.assertGreater(len(self._pages()), 2)
                self.assertTrue(verdict.ok, verdict.detail)
                self.assertEqual(sha, before)
                verdict, sha, _selections = self._check()  # and then it is
                self.assertTrue(verdict.ok, verdict.detail)
                self.assertNotEqual(sha, before)

    def test_it_stops_early_and_leaves_the_connection_as_it_was(self):
        with mock.patch.object(proof_verify, "MAX_BYTES", 4_000), \
                mock.patch.object(proof_export, "MAX_BYTES", 4_000):
            verdict, sha, selections = self._check()
        self.assertEqual((verdict.ok, verdict.failed_layer, sha, selections),
                         (False, "unusable", "", set()))
        self.assertIn("bytes", verdict.detail)
        self.assertLess(len(self._pages()), 3)
        self.assertIs(self.conn.info.transaction_status,
                      psycopg.pq.TransactionStatus.IDLE)
        self.assertEqual(self.conn.prepare_threshold, 5)
        self.assertTrue(self._check()[0].ok)
        self.assertEqual(self.conn.prepare_threshold, 5)

    def test_another_campus_is_refused_before_a_page_is_read(self):
        with self.assertRaises(Exception):
            self._check(OTHER)
        self.assertEqual(self._pages(), [])

    def test_a_page_comes_off_the_index(self):
        """The product's own statement, first page and later, and it is never
        prepared: PostgreSQL may plan a prepared one for a campus of average
        size, and beside small ones that read and sorted every older event of
        a large one for each page."""
        for _ in range(2):  # the table holds more than the campus asked for
            tenant, card, _others = self._raw_campus()
            self._grow(tenant, card, 1, 3_000)
        self._page_rows(500)
        self._check(tenant, card)
        pages = self._pages()
        self.assertGreater(len(pages), 6)
        self.assertEqual([q for (q,) in self.conn.execute(
            "SELECT statement FROM pg_prepared_statements").fetchall()
            if "FROM spine." in q], [])
        # the first has no bound above it, and needs none to be off the index
        for (query, bounds), cond in ((pages[0], "tenant_id = "),
                                      (pages[3], "seq <= ")):
            plan = "\n".join(r[0] for r in self.conn.execute(
                f"EXPLAIN (ANALYZE, BUFFERS) {query}", bounds,
                prepare=False).fetchall())
            with self.subTest(below=bounds[1:]):
                self.assertRegex(
                    plan, "Index Scan Backward using events_tenant_id_seq_key")
                self.assertRegex(plan, f"Index Cond: .*{cond}")
                self.assertNotIn("Seq Scan", plan)
                self.assertNotIn("Bitmap", plan)

    def _raw_campus(self):
        """A new campus with two cards, and the session is its own."""
        tenant = str(uuid.uuid4())
        self.admin.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, %s, 'Fictional College', true)",
            (tenant, f"stops-early-{tenant}"))
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (tenant,))
        return tenant, self._card(tenant), self._card(tenant)

    def _grow(self, tenant, card, first, last):
        """Events as a year leaves them, each with a leaf and a checkpoint,
        straight into the tables: no chain, for what is asked of the server."""
        self.admin.execute(
            "WITH e AS (INSERT INTO spine.events (tenant_id, seq, card_id, "
            "literal, actor_type, actor_ref, payload, canonical_bytes, "
            "row_hash) SELECT %s, n, %s, 'delivery.endpoint_suppressed', "
            "'system_job', 'send-worker', jsonb_build_object('note', "
            "repeat('x', 300)), convert_to(repeat('x', 300), 'UTF8'), "
            "sha256(n::text::bytea) FROM generate_series(%s::int, %s::int) n "
            "RETURNING *), c AS (INSERT INTO spine.checkpoints (tenant_id, "
            "seq_from, seq_to, root_hash) SELECT tenant_id, 1, seq, row_hash "
            "FROM e) INSERT INTO spine.card_merkle (tenant_id, card_id, "
            "event_id, leaf_hash) SELECT tenant_id, card_id, event_id, "
            "row_hash FROM e", (tenant, card, first, last))
        for table in ("events", "card_merkle", "checkpoints"):
            self.admin.execute(f"ANALYZE spine.{table}")

    def _rows_read(self):
        """What the server reads for each statement of the check, handed out
        or not: the rows of every scan, those a filter drops included."""
        def scans(node):
            own = (node["Actual Rows"] + node.get("Rows Removed by Filter", 0)
                   ) * node["Actual Loops"] if "Scan" in node["Node Type"] else 0
            return own + sum(scans(n) for n in node.get("Plans", ()))

        plans = psycopg.ClientCursor(self.conn)
        return [(q, scans(plans.execute(
            f"EXPLAIN (ANALYZE, FORMAT JSON) {q}", p).fetchone()[0][0]["Plan"]))
            for q, p in list(self.log) if "FROM spine." in q]

    def test_an_early_stop_reads_no_more_of_an_older_campus(self):
        """Not one statement of it, for a card whose events are all old."""
        tenant, card, others = self._raw_campus()
        self._grow(tenant, others, 1, 1_000)
        self._grow(tenant, card, 1_001, 1_010)  # neither the first nor the last
        self._page_rows(100)
        for first, last in ((1_011, 5_000), (5_001, 10_000)):
            self._grow(tenant, others, first, last)
            self.log.clear()
            with self.subTest(events=last), \
                    mock.patch.object(proof_verify, "MAX_BYTES", 200_000), \
                    mock.patch.object(proof_export, "MAX_BYTES", 200_000):
                verdict, sha, _selections = self._check(tenant, card)
                self.assertEqual((verdict.failed_layer, sha), ("unusable", ""))
                read = self._rows_read()
                self.assertGreater(len(read), 4)
                self.assertEqual([r for r in read if r[1] > 300], [])


if __name__ == "__main__":
    unittest.main()
