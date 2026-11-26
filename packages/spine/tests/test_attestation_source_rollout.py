"""A mixed fold fleet must leave the tenant's signed proof usable."""
import unittest
from contextlib import contextmanager
from unittest.mock import patch

from packages.spine import worker
from packages.spine.store import fold
from packages.spine.tests.test_attestation_source import AttestationExport, fixtures
from packages.spine.verification import leaf_and_class


class AttestationSourceRollout(AttestationExport, unittest.TestCase):
    @contextmanager
    def _worker_connection(self):
        with self._app_connection() as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (fixtures.T,))
            self.assertEqual(conn.execute("SELECT current_user").fetchone(), ("spine_app",))
            yield conn

    def _fold_without_source_support(self):
        with self._worker_connection() as conn:
            # Keep the real per-row savepoint, INSERT, hash, and quarantine.
            # A prior folder did no payload conversion and used fresh routing IDs.
            with (patch("packages.spine.store.fold._resolve_verification_source"),
                  patch("packages.spine.store.fold._route_event_id", return_value=None)):
                return fold.fold_staging(conn, tenant_id=fixtures.T)

    def test_a_prior_folder_quarantines_unresolved_links_and_the_neighbor_can_finish(self):
        legacy, _ = self._route()

        def unmarked_selection(cur, tenant_id, card_id):
            leaf, source, mapped = leaf_and_class(cur, tenant_id, card_id)
            return leaf, source, mapped, {}

        with patch("packages.spine.verification.leaf_class_and_source", unmarked_selection):
            self._post_attestation(legacy)
        self._complete_protect(legacy)

        affected, _ = self._route()
        self._post_attestation(affected)
        self._complete_protect(affected)
        neighbor, _ = self._route()

        folded = self._fold_without_source_support()
        self.assertEqual(folded["quarantined"], 2, folded)
        quarantine = self.fixture._q(
            "SELECT s.literal, s.folded, q.staging_row->'payload' = s.payload, q.reason "
            "FROM spine.staging_quarantine q JOIN spine.event_staging s "
            "ON s.tenant_id = q.tenant_id AND s.staging_id = (q.staging_row->>'staging_id')::uuid "
            "WHERE s.tenant_id = %s AND s.card_id = %s ORDER BY s.staging_seq",
            fixtures.T, affected,
        )
        self.assertEqual(quarantine, [
            ("verification.class_selected", True, True, "unfoldable staging row: CheckViolation"),
            ("verification.confirmed", True, True, "unfoldable staging row: CheckViolation"),
        ])
        self.assertEqual(fold.fold_staging(self.fixture.conn, tenant_id=fixtures.T),
                         {"sealed": 0, "quarantined": 0})

        self._post_attestation(neighbor)
        self._complete_protect(neighbor)
        with self._worker_connection() as conn:
            report = worker._seal(conn, tenant_id=fixtures.T, sign=self.signer)
            self.assertEqual(report["quarantined"], 0, report)
            events, stdout, _ = self._export(neighbor)
            terminal = worker._terminal(conn, tenant_id=fixtures.T, sign=self.signer,
                                        trusted_ca_pem=self.ca.read_bytes())
        selections = {e["card_id"]: e for e in events if e["literal"] == "verification.class_selected"}
        self.assertEqual(set(selections), {legacy, neighbor})
        self.assertNotIn("leaf_proof_version", selections[legacy]["payload"])
        self.assertIn(f"legacy source: operator_attestation seq {selections[legacy]['seq']}", stdout)
        self.assertIn(f"verified source: operator_attestation seq {selections[neighbor]['seq']}", stdout)
        self.assertFalse(any(e["card_id"] == affected and e["literal"] == "verification.confirmed"
                             for e in events))
        self.assertEqual(terminal["resolved"], 2, terminal)
        self.assertEqual([(row["card_id"], row["layer"]) for row in terminal["held"]],
                         [(affected, "source")])
        self.assertEqual(self.fixture._tracks(affected)[0], "resolved_pending_proof")
        for card in (legacy, neighbor):
            self.assertEqual(self.fixture._tracks(card)[0], "resolved")

    def test_a_version_one_selection_cannot_seal_without_its_sequence(self):
        resolve_source = fold._resolve_verification_source

        def omit_resolution(write_null):
            def resolve(cur, tenant, card, literal, payload, seq):
                if literal == "verification.class_selected":
                    payload.pop("_leaf_source_staging_id")
                    if write_null:
                        payload["leaf_seq"] = None
                else:
                    resolve_source(cur, tenant, card, literal, payload, seq)
            return resolve

        for write_null in (False, True):
            with self.subTest(write_null=write_null):
                card, _ = self._route()
                self._post_attestation(card)
                with patch("packages.spine.store.fold._resolve_verification_source",
                           side_effect=omit_resolution(write_null)):
                    folded = fold.fold_staging(self.fixture.conn, tenant_id=fixtures.T)
                self.assertEqual(folded["quarantined"], 2, folded)
                self.assertEqual(self.fixture._q(
                    "SELECT literal FROM spine.events WHERE tenant_id = %s AND card_id = %s "
                    "AND literal IN ('verification.class_selected', 'verification.confirmed')",
                    fixtures.T, card,
                ), [])
