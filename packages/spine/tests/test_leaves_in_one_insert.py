"""A card's leaves are written by ONE statement (`store/anchor.py::
checkpoint_card`), on a real database with a local test authority.

Every checkpoint of a card writes all its leaves again (`ON CONFLICT DO
NOTHING`), and it did so one statement each: a card of 10,000 events that
earned one more cost 10,000 round trips on that beat. The witness is a COUNT
of statements, never a clock. The ways one statement could go wrong:

  * a leaf left out, doubled, or paired with another event's hash;
  * leaves written out of event order, so that two workers on one card could
    each wait for the other;
  * a leaf the store refuses, with its neighbours or the checkpoint kept;
  * a worker lost between the leaves and the checkpoint, its leaves kept: the
    card would then read as anchored with no checkpoint over them;
  * a second worker's leaves lost when the first one's are taken back;
  * a statement the tests without a database do not know (`leaf_insert`).

Every checkpoint here is written as `spine_app`, the worker's own role, which
row security binds. The fixtures and the counts are the superuser's. Fictional
campuses, no network.
"""
import pathlib
import shutil
import sys
import tempfile
import threading
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.store.anchor import checkpoint_card  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.store.merkle import leaf_hash  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.leaf_insert import LEAF_INSERT  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

LEAVES = "SELECT count(*) FROM spine.card_merkle WHERE tenant_id = %s"
CHECKPOINTS = "SELECT count(*) FROM spine.checkpoints WHERE tenant_id = %s"


class LeavesInOneInsert(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        d = tempfile.mkdtemp(prefix="libration-leaves-tsa-")
        cls.addClassCleanup(shutil.rmtree, d, ignore_errors=True)
        _generate_local_tsa(d, name="Leaves TSA")
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": d})
        cls.sign = staticmethod(sign)

    def _connect(self, tenant, role="postgres"):
        conn = psycopg.connect(db_util.DSN, autocommit=True,
                               options=f"-c role={role}")
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        return conn

    def _campus(self, n, events):
        """A campus with one card of `events` folded events and a bystander."""
        tenant = f"00000000-0000-4000-8000-0000000062{n:02d}"
        conn = self._connect(tenant)
        conn.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name,"
                     " synthetic) VALUES (%s, %s, 'Leaves (synthetic)', true)",
                     (tenant, f"leaves-{n}"))
        card, other = [conn.execute(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
            "RETURNING card_id::text", (tenant,)).fetchone()[0]
            for _ in range(2)]
        self._events(conn, tenant, other, 1)
        self._events(conn, tenant, card, events)
        return conn, tenant, card

    def _events(self, conn, tenant, card, n):
        conn.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) SELECT %s, %s, 'understand.step_completed', "
            "'{\"note\": \"fictional\"}' FROM generate_series(1, %s)",
            (tenant, card, n))
        self.assertEqual(fold_staging(conn, tenant_id=tenant)["sealed"], n)

    def _checkpoint(self, conn, tenant, card, sign=None):
        """checkpoint_card as the worker's role, and the statements it sent
        about leaves, spaces apart."""
        sent, real = [], psycopg.Cursor.execute

        def execute(cur, query, *a, **k):
            if "INTO spine.card_merkle" in str(query):
                sent.append(" ".join(query.split()))
            return real(cur, query, *a, **k)
        conn.execute("SET ROLE spine_app")
        try:
            with mock.patch.object(psycopg.Cursor, "execute", execute):
                checkpoint_card(conn, tenant_id=tenant, card_id=card,
                                sign=sign or self.sign,
                                trusted_ca_pem=self.sign.pin)
        finally:
            conn.execute("RESET ROLE")
        return sent

    def _is_the_chains(self, conn, tenant, card):
        """The stored leaves, in the order they were written, are the card's
        events in chain order, each with the leaf of its own row hash."""
        events = conn.execute(
            "SELECT event_id, row_hash FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s ORDER BY seq", (tenant, card)).fetchall()
        stored = conn.execute(
            "SELECT event_id, leaf_hash FROM spine.card_merkle WHERE "
            "tenant_id = %s AND card_id = %s ORDER BY ctid",
            (tenant, card)).fetchall()
        self.assertEqual(stored, [(e, leaf_hash(bytes(h))) for e, h in events])
        return len(stored)

    def _count(self, conn, sql, tenant):
        return conn.execute(sql, (tenant,)).fetchone()[0]

    def test_ONE_STATEMENT_however_many_events_the_card_holds(self):
        for n, events in ((1, 1), (2, 40), (3, 400)):
            with self.subTest(events=events):
                conn, tenant, card = self._campus(n, events)
                self.assertEqual(
                    len(self._checkpoint(conn, tenant, card)), 1)
                self.assertEqual(self._is_the_chains(conn, tenant, card),
                                 events)
                # one more event, its earlier leaves already there
                self._events(conn, tenant, card, 1)
                self.assertEqual(
                    len(self._checkpoint(conn, tenant, card)), 1)
                self.assertEqual(self._is_the_chains(conn, tenant, card),
                                 events + 1)
                # nothing new: a second checkpoint, no second leaf
                self._checkpoint(conn, tenant, card)
                self.assertEqual(self._count(conn, LEAVES, tenant), events + 1)
                self.assertEqual(self._count(conn, CHECKPOINTS, tenant), 3)

    def test_it_is_the_statement_the_STAND_INS_answer(self):
        """The tests without a database take this text and no other. As the
        worker's role, which row security binds."""
        conn, tenant, card = self._campus(8, 2)
        self.assertEqual(self._checkpoint(conn, tenant, card), [LEAF_INSERT])
        self.assertEqual(self._is_the_chains(conn, tenant, card), 2)
        worker_conn = self._connect(tenant, "spine_app")
        self.assertEqual(worker_conn.execute(
            "SELECT rolname::text, rolsuper OR rolbypassrls FROM pg_roles "
            "WHERE rolname = current_user").fetchone(), ("spine_app", False))

    def test_ONE_REFUSED_LEAF_commits_NOTHING(self):
        """An event gone between the read and the write (its insert-only
        trigger disabled and re-enabled in one transaction, the one way it
        can go): its leaf breaks the foreign key."""
        conn, tenant, card = self._campus(4, 30)
        other = self._connect(tenant)

        def sign(query):
            with other.transaction():
                other.execute("ALTER TABLE spine.events "
                              "DISABLE TRIGGER events_insert_only")
                gone = other.execute(
                    "DELETE FROM spine.events WHERE event_id = (SELECT "
                    "event_id FROM spine.events WHERE tenant_id = %s AND "
                    "card_id = %s ORDER BY seq OFFSET 20 LIMIT 1)",
                    (tenant, card)).rowcount
                other.execute("ALTER TABLE spine.events ENABLE ALWAYS TRIGGER "
                              "events_insert_only")
            self.assertEqual(gone, 1)
            return self.sign(query)
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            self._checkpoint(conn, tenant, card, sign)
        self.assertEqual(self._count(conn, LEAVES, tenant), 0)
        self.assertEqual(self._count(conn, CHECKPOINTS, tenant), 0)

    def test_a_WORKER_LOST_before_the_checkpoint_row_leaves_NOTHING(self):
        """The database ends its connection after the leaves are sent. The
        next worker still finds the card unanchored and writes them all."""
        conn, tenant, card = self._campus(7, 30)
        lost, real = self._connect(tenant, "spine_app"), psycopg.Cursor.execute

        def execute(cur, query, *a, **k):
            if "INTO spine.checkpoints" in str(query):
                real(conn.cursor(), "SELECT pg_terminate_backend(%s, 10000)",
                     (lost.info.backend_pid,))
            return real(cur, query, *a, **k)
        with mock.patch.object(psycopg.Cursor, "execute", execute):
            with self.assertRaises(psycopg.OperationalError):
                checkpoint_card(lost, tenant_id=tenant, card_id=card,
                                sign=self.sign, trusted_ca_pem=self.sign.pin)
        self.assertEqual(self._count(conn, LEAVES, tenant), 0)
        self.assertEqual(self._count(conn, CHECKPOINTS, tenant), 0)
        self.assertIn(card, worker._unanchored_cards(conn, tenant_id=tenant))
        self._checkpoint(conn, tenant, card)
        self.assertEqual(self._is_the_chains(conn, tenant, card), 30)

    def test_TWO_WORKERS_on_one_card_neither_LOSE_a_leaf_nor_DEADLOCK(self):
        """Both have read the card and signed before either writes. Then one
        worker's leaves are taken back while the other waits for them."""
        conn, tenant, card = self._campus(5, 400)
        gate, failed = threading.Barrier(2, timeout=60), []

        def sign(query):
            token = self.sign(query)
            gate.wait()
            return token

        def run(c):
            try:
                checkpoint_card(c, tenant_id=tenant, card_id=card, sign=sign,
                                trusted_ca_pem=self.sign.pin)
            except Exception as exc:  # noqa: BLE001 — reported below
                failed.append(exc)
        threads = [threading.Thread(target=run, args=(
            self._connect(tenant, "spine_app"),)) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(120)
        self.assertEqual(failed, [])
        self._is_the_chains(conn, tenant, card)
        self.assertEqual(self._count(conn, LEAVES, tenant), 400)
        self.assertEqual(self._count(conn, CHECKPOINTS, tenant), 2)

        conn, tenant, card = self._campus(6, 60)
        first, second = [self._connect(tenant, "spine_app") for _ in range(2)]
        late = threading.Thread(
            target=checkpoint_card, args=(second,), kwargs=dict(
                tenant_id=tenant, card_id=card, sign=self.sign,
                trusted_ca_pem=self.sign.pin))
        with first.transaction():
            checkpoint_card(first, tenant_id=tenant, card_id=card,
                            sign=self.sign, trusted_ca_pem=self.sign.pin)
            late.start()
            for _ in range(600):
                if conn.execute("SELECT cardinality(pg_blocking_pids(%s))",
                                (second.info.backend_pid,)).fetchone()[0]:
                    break
                late.join(0.1)
            else:
                self.fail("the second worker never waited for the first")
            raise psycopg.Rollback
        late.join(60)
        self.assertEqual(self._is_the_chains(conn, tenant, card), 60)
        self.assertEqual(self._count(conn, CHECKPOINTS, tenant), 1)


if __name__ == "__main__":
    unittest.main()
