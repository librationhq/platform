"""The worker's own check before it closes a card sees every row of the campus
that an export carries, whatever key the row has.

It reads the events in pages. The first page once began BELOW the highest key,
so a row at that very key was on no page and nothing said so: the check called
the campus sound and the worker closed a card as proved, while every export of
it was refused. The product makes no such row (`seq` counts up by one, ids are
random); this check exists for what is wrong with the record at rest.

A real PostgreSQL, the shipped role `spine_app` (it may INSERT events,
migration 0116), a real local authority. All data is fictional.
`test_seal_check_stops_early` holds the same without a database.
"""
from __future__ import annotations

import unittest
import uuid
from unittest import mock

import psycopg

from packages.spine import worker
from packages.spine.proof import export as proof_export
from packages.spine.proof.verify import verify_export
# the module, never its class by name: that one would run here once more
from packages.spine.tests import test_terminal_organ as organ

HIGHEST, LOWEST = 2**63 - 1, -2**63  # what `seq` and `event_id` can hold
LAST_ID = "ffffffff-ffff-ffff-ffff-ffffffffffff"
BEFORE_LAST_ID = "ffffffff-ffff-ffff-ffff-fffffffffffe"
FIRST_ID = "00000000-0000-0000-0000-000000000000"


class _Campus(unittest.TestCase):
    """The terminal organ's own database, authority and card at the gate."""

    setUpClass = classmethod(organ.TheTerminalHolds.setUpClass.__func__)
    tearDownClass = classmethod(organ.TheTerminalHolds.tearDownClass.__func__)
    _campus, _gate = organ.TheTerminalHolds._campus, organ.TheTerminalHolds._gate
    _card, _base, _sealed = map(staticmethod, (
        organ.TheTerminalHolds._card, organ.TheTerminalHolds._base,
        organ.TheTerminalHolds._sealed))

    def _sound(self):
        """A sound, anchored campus: the closing card and another one."""
        tenant = str(uuid.uuid4())
        conn, other, closing = self._gate(tenant, f"every-row-{tenant}")
        conn.execute("SET ROLE spine_app")
        # no authority is pinned: the chain is anchored and no card moves
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign)
        self.assertEqual((out["errors"], out["chain"]["anchored"]), ({}, 2))
        return conn, tenant, closing, other

    @staticmethod
    def _write(conn, tenant, card, key):
        """One event at `key`, beside the chain, that no seal ever covered."""
        conn.execute(
            "INSERT INTO spine.events (event_id, tenant_id, seq, card_id, "
            "literal, actor_type, actor_ref, payload, canonical_bytes, "
            "row_hash) VALUES (%s, %s, %s, %s, 'delivery.state_changed', "
            "'system_job', 'nobody', '{\"to\": \"delivered\"}', 'forged', "
            "'forged')", (key[1], tenant, key[0], card))

    def _exported(self, conn, tenant, card):
        """What a skeptic hears who verifies the card's export."""
        return verify_export(
            proof_export.parse_export_bytes(proof_export.serialize_export_bytes(
                proof_export.export_card(conn, tenant_id=tenant, card_id=card))),
            trusted_ca_pem=self.ca)

    def _checked(self, conn, tenant, card):
        return proof_export.verify_export_for_terminal_seal(
            conn, tenant_id=tenant, card_id=card, trusted_ca_pem=self.ca)[0]


class TheCheckSaysWhatTheExportSays(_Campus):
    def test_a_row_at_either_end_on_either_card(self):
        """With a page that begins and one that ends at the row: three rows,
        and pages of one to four."""
        conn, tenant, closing, other = self._sound()
        self.assertTrue(self._exported(conn, tenant, closing).ok)
        self.assertTrue(self._checked(conn, tenant, closing).ok)
        keys = [(seq, event_id) for seq in (HIGHEST, LOWEST)
                for event_id in (LAST_ID, BEFORE_LAST_ID, FIRST_ID)]
        for key in keys:
            for name, card in (("closing", closing), ("another", other)):
                with conn.transaction(force_rollback=True):
                    conn.execute(
                        "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
                    self._write(conn, tenant, card, key)
                    exported = self._exported(conn, tenant, closing)
                    self.assertFalse(exported.ok)
                    for size in (1, 2, 3, 4, 500):
                        with self.subTest(key=key, card=name, page_rows=size), \
                                mock.patch.object(
                                    proof_export, "_PAGE_ROWS", size):
                            self.assertEqual(
                                self._checked(conn, tenant, closing), exported)
        self.assertTrue(self._checked(conn, tenant, closing).ok)

    def test_the_table_holds_one_row_at_a_key(self):
        """So no page can end between two: `test_seal_check_stops_early` has
        what would happen."""
        conn, tenant, closing, other = self._sound()
        for again in ((HIGHEST, FIRST_ID), (LOWEST, LAST_ID)):
            with self.subTest(again=again), \
                    self.assertRaises(psycopg.errors.UniqueViolation), \
                    conn.transaction():
                self._write(conn, tenant, closing, (HIGHEST, LAST_ID))
                self._write(conn, tenant, other, again)


class NoCardClosesOverARowOfAnotherCard(_Campus):
    on_the_closing_card = False

    def test_the_card_stays_open_while_its_export_is_refused(self):
        """Through the worker's own pass. The database holds an id once, so
        each row is another campus's."""
        for key in ((HIGHEST, LAST_ID), (HIGHEST, BEFORE_LAST_ID),
                    (LOWEST, FIRST_ID)):
            with self.subTest(key=key):
                conn, tenant, closing, other = self._sound()
                self._write(conn, tenant,
                            closing if self.on_the_closing_card else other, key)
                exported = self._exported(conn, tenant, closing)
                self.assertFalse(exported.ok)
                out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                                  trusted_ca_pem=self.ca)
                self.assertEqual(
                    (self._base(conn, tenant, closing),
                     self._sealed(conn, tenant)),
                    ("resolved_pending_proof", 0),
                    f"closed as proved; its export says: {exported.detail}")
                [held] = out["terminal"]["held"]
                self.assertEqual(
                    (held["card_id"], held["layer"], held["detail"]),
                    (closing, exported.failed_layer, exported.detail))


class NoCardClosesOverARowOfItsOwn(NoCardClosesOverARowOfAnotherCard):
    on_the_closing_card = True


if __name__ == "__main__":
    unittest.main()
