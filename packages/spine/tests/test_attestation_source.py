"""An operator's attestation identifies its exact route in the signed export."""
import os
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

import psycopg

from packages.spine import worker
from packages.spine.proof.export import read_export
from packages.spine.proof.verify import verify_export
from packages.spine.route.apply import override, route_card
from packages.spine.store.anchor import checkpoint_card, checkpoint_tenant, local_tsa_signer
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util, test_verification as fixtures
from packages.spine.tests.local_tsa import _generate_local_tsa
from packages.spine.verification import attest_verification, leaf_and_class

VERIFIER = Path(__file__).resolve().parents[3] / "verifier/verify_libration_export.py"


class SignedExport:
    @classmethod
    def _use_fixture(cls):
        cls.addClassCleanup(cls.fixture_class.tearDownClass)
        cls.fixture = cls.fixture_class()
        cls._pending_export_seals = set()
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.directory = Path(folder.name)
        _generate_local_tsa(folder.name)
        cls.signer = staticmethod(local_tsa_signer(folder.name))
        cls.ca = cls.directory / "ca.crt"

    def _other_export_seal_cards(self, card):
        card_id = str(card)
        pending = type(self)._pending_export_seals
        unanchored = {}
        for cid, literal, as_of, already_anchored in self.fixture._q(
            "SELECT e.card_id, e.literal, e.payload->>'as_of', "
            "  EXISTS ("
            "    SELECT 1 FROM spine.events prior "
            "    JOIN spine.card_merkle pm "
            "      ON pm.tenant_id = prior.tenant_id AND pm.card_id = prior.card_id "
            "      AND pm.event_id = prior.event_id "
            "    WHERE prior.tenant_id = e.tenant_id AND prior.card_id = e.card_id "
            "      AND prior.literal = 'access.export_generated' "
            "      AND prior.payload->>'as_of' = e.payload->>'as_of'"
            "  ) "
            "FROM spine.events e "
            "LEFT JOIN spine.card_merkle m "
            "  ON m.tenant_id = e.tenant_id AND m.card_id = e.card_id "
            "  AND m.event_id = e.event_id "
            "WHERE e.tenant_id = %s AND e.card_id IS NOT NULL "
            "  AND e.card_id <> %s AND m.event_id IS NULL "
            "ORDER BY e.card_id, e.seq",
            fixtures.T, card_id,
        ):
            unanchored.setdefault(str(cid), []).append((literal, as_of, bool(already_anchored)))
        # Drop seals already anchored outside `_export` (e.g. by `worker._seal`).
        pending.difference_update(
            {pair for pair in pending if pair[0] != card_id and pair[0] not in unanchored}
        )
        return [
            cid for cid, rows in unanchored.items()
            if len(rows) == len({as_of for _, as_of, _ in rows})
            and all(
                literal == "access.export_generated"
                and as_of is not None
                and not already_anchored
                and (cid, as_of) in pending
                for literal, as_of, already_anchored in rows
            )
        ]

    def _export(self, card, *, failure=None):
        fixture = self.fixture
        self.assertEqual(fold_staging(fixture.conn, tenant_id=fixtures.T)["quarantined"], 0)
        # Anchor the exported card, and on any other card admit only the
        # `access.export_generated` seal left by an earlier `_export`, so an
        # unrelated unanchored event on another card still fails merkle.
        pending = type(self)._pending_export_seals
        for cid in (*self._other_export_seal_cards(card), card):
            checkpoint_card(fixture.conn, tenant_id=fixtures.T, card_id=cid, sign=self.signer)
            pending.difference_update({pair for pair in pending if pair[0] == str(cid)})
        checkpoint_tenant(fixture.conn, tenant_id=fixtures.T, sign=self.signer)
        seq, digest = fixture._q(
            "SELECT head_seq, head_hash FROM spine.chain_state WHERE tenant_id=%s", fixtures.T,
        )[0]
        digest = bytes(digest)
        fixture._sign_in()
        response = fixture.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(response.status_code, 200, response.text)
        bundle = response.json()
        pending.add((str(card), bundle["checkpoints"][-1]["checkpoint_id"]))
        path = self.directory / "proof.json"
        path.write_bytes(response.content)
        skeptic = subprocess.run(
            [sys.executable, str(VERIFIER), str(path), "--ca", str(self.ca),
             "--head", f"{seq}:{digest.hex()}", "--explain"],
            capture_output=True, text=True, timeout=90,
        )
        self.assertEqual(skeptic.returncode, int(failure is not None),
                         skeptic.stdout + skeptic.stderr)
        internal = verify_export(
            read_export(path), trusted_ca_pem=self.ca.read_bytes(),
            expected_head={"seq": seq, "row_hash": digest},
        )
        self.assertEqual(internal.failed_layer, failure, internal.detail)
        if failure is not None:
            self.assertTrue(any(line.startswith(f"RED [{failure}]:")
                                for line in skeptic.stdout.splitlines()), skeptic.stdout)
        return bundle["events"], skeptic.stdout, internal.detail


class AttestationExport(SignedExport):
    fixture_class = fixtures.Attestation

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.fixture_class._seed_db()
        cls._use_fixture()
        cls.app_dsn = psycopg.conninfo.make_conninfo(db_util.DSN, options="-c role=spine_app")

    def _app_connection(self):
        return psycopg.connect(self.app_dsn, autocommit=True)

    def _route(self, *, repeated=False):
        fixture = self.fixture
        card = fixture._triaged_card()
        run = str(uuid.uuid4())
        for attempt in range(2 if repeated else 1):
            if attempt:
                # The existing re-route fixture uses a hand-seated rewind.
                # The currently built writer cannot return this card to triage.
                fixture._q(
                    "UPDATE spine.cards SET base='triaged' WHERE tenant_id=%s AND card_id=%s",
                    fixtures.T, card,
                )
            route_card(
                fixture.conn, tenant_id=fixtures.T, card_id=card,
                issue_class="condition.security_hardware",
                entities=["asset-opener-aspen-w"], urgency="urgent",
                calendar_window="business_hours", now=fixtures.NOW, issue_class_run=run,
            )
        override(
            fixture.conn, tenant_id=fixtures.T, card_id=card,
            owner_ref="seat-locksmith-day", actor_ref=fixtures.HANDLE,
            reason="placed by hand after routing raised an exception",
        )
        return card, run

    def _post_attestation(self, card, *, ratified=False):
        fixture = self.fixture
        fixture._walk_to_work_done(card, expect_no_claims=not ratified)
        with patch.dict(os.environ, {"SPINE_DATABASE_URL": self.app_dsn}):
            fixture._sign_in()
            response = fixture._post(card, reason_code=fixtures.A_CODE, evidence=fixtures.EVIDENCE)
            self.assertEqual(response.status_code, 200, response.text)
        staged = dict(fixture._staged(card))
        expected_actor = {"type": "human", "ref": fixtures.HANDLE}
        self.assertEqual(staged["verification.class_selected"]["_actor"], expected_actor)
        self.assertEqual(staged["verification.confirmed"]["_actor"], expected_actor)

    def _finish(self):
        return worker._terminal(
            self.fixture.conn, tenant_id=fixtures.T, sign=self.signer,
            trusted_ca_pem=self.ca.read_bytes(),
        )

    def _complete_protect(self, card):
        # Put the card at the same terminal gate as the living-loop fixture.
        self.fixture._q(
            "UPDATE spine.cards SET protect='protect_complete' WHERE tenant_id=%s AND card_id=%s",
            fixtures.T, card,
        )


class AttestationSource(AttestationExport, unittest.TestCase):
    def _assert_machine_source(self, card, run, *, routes=1):
        events, stdout, detail = self._export(card)
        relevant = [e for e in events if e["card_id"] == card and e["literal"] in {
            "route.exception", "route.resolved", "verification.class_selected",
            "verification.confirmed",
        }]
        self.assertEqual([e["literal"] for e in relevant], ["route.exception"] * routes + [
            "route.resolved", "verification.class_selected",
            "verification.confirmed",
        ])
        route, override_event, selected, confirmed = relevant[-4:]
        for older_route in relevant[:routes - 1]:
            self.assertEqual(older_route["payload"], route["payload"])
        self.assertEqual(route["payload"]["issue_class_run"], run)
        self.assertEqual(override_event["actor_type"], "human")
        self.assertNotIn("issue_class", override_event["payload"])
        self.assertLess(selected["seq"], confirmed["seq"])
        for event in (selected, confirmed):
            self.assertEqual((event["actor_type"], event["actor_ref"]), ("human", fixtures.HANDLE))
        self.assertEqual(selected["payload"]["leaf_source"], "machine")
        self.assertEqual(selected["payload"].get("leaf_seq"), route["seq"])
        self.assertEqual(selected["payload"].get("issue_class_run"), run)
        self.assertEqual(selected["payload"].get("leaf_proof_version"), 1)
        self.assertNotIn("_leaf_source_staging_id", selected["payload"])
        self.assertNotIn("_class_selection_staging_id", confirmed["payload"])
        verdict = f"verified source: operator_attestation seq {selected['seq']} uses routing seq {route['seq']}"
        self.assertIn(verdict, stdout)
        self.assertIn(verdict, detail)

    def test_machine_attestation_names_and_verifies_the_source_with_either_fold_timing(self):
        for fold_route in (False, True):
            with self.subTest(fold_route=fold_route):
                card, run = self._route()
                if fold_route:
                    self.assertEqual(fold_staging(self.fixture.conn, tenant_id=fixtures.T)["quarantined"], 0)
                self._post_attestation(card)
                self._assert_machine_source(card, run)

    def test_new_attestation_selects_an_actual_sealed_event_for_a_legacy_route(self):
        for repeated in (False, True):
            with self.subTest(repeated=repeated):
                card, run = self._route(repeated=repeated)
                # An old fold assigned its own transport UUID. In the
                # duplicate case there are two signed choices with equal payloads.
                with patch("packages.spine.store.fold._route_event_id", return_value=None):
                    self.assertEqual(fold_staging(self.fixture.conn, tenant_id=fixtures.T)["quarantined"], 0)
                self._post_attestation(card)
                self._assert_machine_source(card, run, routes=2 if repeated else 1)

    def test_an_early_started_attestation_transaction_seals_after_its_source(self):
        with self._app_connection() as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (fixtures.T,))
            self.assertEqual(conn.execute("SELECT current_user").fetchone(), ("spine_app",))
            with conn.transaction():
                conn.execute("SELECT now()")
                card, run = self._route()
                self.fixture._walk_to_work_done(card)
                attest_verification(
                    conn, tenant_id=fixtures.T, card_id=card, actor_ref=fixtures.HANDLE,
                    reason_code=fixtures.A_CODE, evidence=fixtures.EVIDENCE,
                )
        self._assert_machine_source(card, run)

    def test_human_ratification_takes_precedence_without_a_machine_source(self):
        card, run = self._route()
        # Existing routed-first fixture shape: the active card cannot ratify
        # via the normal writer, so this stages the ratification before attest.
        self.fixture._stage(card, "claim.ratified", {
            "issue_class": "condition.security_hardware",
            "entities": ["asset-x"],
            "urgency": "routine",
            "safety_adjacent": False,
            "ratification_reason": "the fixture's operator checked the issue",
            "_actor": {"type": "human", "ref": fixtures.HANDLE},
        })
        self._post_attestation(card, ratified=True)
        events, stdout, detail = self._export(card)
        source, = [e for e in events if e["card_id"] == card and e["literal"] == "route.exception"]
        selection, = [
            e for e in events if e["card_id"] == card
            and e["literal"] == "verification.class_selected"
        ]
        self.assertEqual(source["payload"]["issue_class_run"], run)
        self.assertEqual(selection["payload"]["leaf_source"], "ratified")
        self.assertNotIn("leaf_proof_version", selection["payload"])
        self.assertNotIn("leaf_seq", selection["payload"])
        self.assertNotIn(f"verified source: operator_attestation seq {selection['seq']} ", stdout)
        self.assertNotIn(f"verified source: operator_attestation seq {selection['seq']} ", detail)

    def test_fold_quarantines_bricking_machine_sources_and_keeps_export_green(self):
        card_rat, run = self._route()
        older_events, _, _ = self._export(card_rat)
        source, = [
            e for e in older_events if e["card_id"] == card_rat
            and e["literal"] == "route.exception"
        ]
        self.fixture._stage(card_rat, "claim.ratified", {
            "issue_class": source["payload"]["issue_class"],
            "entities": ["asset-x"],
            "urgency": "routine",
            "safety_adjacent": False,
            "ratification_reason": "fictional concurrent operator ratification",
            "_actor": {"type": "human", "ref": fixtures.HANDLE},
        })
        self.fixture._stage(card_rat, "verification.class_selected", {
            "class": "operator_attestation",
            "leaf": source["payload"]["issue_class"],
            "leaf_source": "machine",
            "leaf_proof_version": 1,
            "leaf_seq": source["seq"],
            "issue_class_run": run,
            "_actor": {"type": "human", "ref": fixtures.HANDLE},
        })
        selection_id = self.fixture._q(
            "SELECT staging_id FROM spine.event_staging "
            "WHERE tenant_id=%s AND card_id=%s AND literal='verification.class_selected' "
            "ORDER BY staging_seq DESC LIMIT 1",
            fixtures.T, card_rat,
        )[0][0]
        self.fixture._stage(card_rat, "verification.confirmed", {
            "class": "operator_attestation",
            "leaf": source["payload"]["issue_class"],
            "reason_code": fixtures.A_CODE,
            "_class_selection_staging_id": str(selection_id),
            "_actor": {"type": "human", "ref": fixtures.HANDLE},
        })
        folded = fold_staging(self.fixture.conn, tenant_id=fixtures.T)
        self.assertEqual(folded["quarantined"], 2, folded)
        events, _, _ = self._export(card_rat)
        self.assertFalse(any(
            e["card_id"] == card_rat
            and e["literal"] in ("verification.class_selected", "verification.confirmed")
            for e in events
        ))

        card_cross, run_cross = self._route()
        route_sid = self.fixture._q(
            "SELECT staging_id FROM spine.event_staging "
            "WHERE tenant_id=%s AND card_id=%s AND literal='route.exception' "
            "ORDER BY staging_seq DESC LIMIT 1",
            fixtures.T, card_cross,
        )[0][0]
        self.fixture._stage(card_cross, "verification.class_selected", {
            "class": "operator_attestation",
            "leaf": source["payload"]["issue_class"],
            "leaf_source": "machine",
            "leaf_proof_version": 1,
            "leaf_seq": source["seq"],
            "issue_class_run": run,
            "_actor": {"type": "human", "ref": fixtures.HANDLE},
        })
        self.fixture._stage(card_cross, "verification.class_selected", {
            "class": "operator_attestation",
            "leaf": source["payload"]["issue_class"],
            "leaf_source": "machine",
            "leaf_proof_version": 1,
            "_leaf_source_staging_id": str(route_sid),
            "issue_class_run": run_cross,
            "_actor": {"type": "system_job", "ref": "worker.verification"},
        })
        folded_cross = fold_staging(self.fixture.conn, tenant_id=fixtures.T)
        self.assertEqual(folded_cross["quarantined"], 2, folded_cross)
        events_cross, _, _ = self._export(card_cross)
        self.assertFalse(any(
            e["card_id"] == card_cross and e["literal"] == "verification.class_selected"
            for e in events_cross
        ))


class MixedSourceExports(AttestationExport, unittest.TestCase):
    def test_mixed_export_distinguishes_legacy_attribution_from_a_verified_link(self):
        legacy, _ = self._route()

        def legacy_class_selection(cur, tenant_id, card_id):
            leaf, source, mapped = leaf_and_class(cur, tenant_id, card_id)
            return leaf, source, mapped, {}

        with patch("packages.spine.verification.leaf_class_and_source", legacy_class_selection):
            self._post_attestation(legacy)
        legacy_events, legacy_stdout, _ = self._export(legacy)
        legacy_selection, = [
            event for event in legacy_events if event["card_id"] == legacy
            and event["literal"] == "verification.class_selected"
        ]
        self.assertNotIn("leaf_proof_version", legacy_selection["payload"])
        older_source = f"legacy source: operator_attestation seq {legacy_selection['seq']}"
        self.assertNotIn(older_source, legacy_stdout)
        self._complete_protect(legacy)
        self.assertEqual(self._finish()["resolved"], 1)

        current, _ = self._route()
        self._post_attestation(current)
        _, stdout, detail = self._export(current)
        self.assertIn(older_source, stdout)
        self.assertIn(older_source, detail)
        self.assertIn("verified source: operator_attestation", stdout)
        self.assertIn("verified source: operator_attestation", detail)
        self._complete_protect(current)
        self.assertEqual(self._finish()["resolved"], 1)

class RideBackSource(SignedExport, unittest.TestCase):
    fixture_class = fixtures.RideBack

    @classmethod
    def setUpClass(cls):
        cls.fixture_class.setUpClass()
        cls._use_fixture()

    def test_ride_back_approval_records_and_verifies_the_machine_leaf_source(self):
        fixture = self.fixture
        walked, = fixture._walk("e1")
        card = walked["card"]
        fixture._sign_in()
        approval = fixture._approve(card)
        self.assertEqual(approval.status_code, 200, approval.text)
        staged = dict(fixture._staged(card))["verification.class_selected"]
        self.assertEqual(staged["_actor"], {"type": "human", "ref": fixtures.HANDLE})
        events, stdout, detail = self._export(card)
        route, = [
            event for event in events if event["card_id"] == card
            and event["literal"] == "route.resolved"
        ]
        selected, = [
            event for event in events if event["card_id"] == card
            and event["literal"] == "verification.class_selected"
        ]
        self.assertEqual((selected["actor_type"], selected["actor_ref"]), ("human", fixtures.HANDLE))
        self.assertEqual(selected["payload"]["class"], "reporter_ride_back")
        self.assertEqual(selected["payload"]["leaf_source"], "machine")
        self.assertEqual(selected["payload"].get("leaf_seq"), route["seq"])
        self.assertEqual(selected["payload"].get("issue_class_run"),
                         route["payload"]["issue_class_run"])
        verdict = f"verified source: reporter_ride_back seq {selected['seq']} uses routing seq {route['seq']}"
        self.assertIn(verdict, stdout)
        self.assertIn(verdict, detail)


class SourceConformance(AttestationExport, unittest.TestCase):
    def test_intact_signatures_do_not_verify_a_different_cards_routing_link(self):
        other, run = self._route()
        older_events, _, _ = self._export(other)
        source, = [
            event for event in older_events if event["card_id"] == other
            and event["literal"] == "route.exception"
        ]
        card, _ = self._route()
        # An independently authored conformance record, sealed and anchored
        # without the fold's source guard. The selected leaf and run are real,
        # on the wrong card.
        self.fixture._stage(card, "verification.class_selected", {
            "class": "operator_attestation",
            "leaf": source["payload"]["issue_class"],
            "leaf_source": "machine",
            "leaf_proof_version": 1,
            "leaf_seq": source["seq"],
            "issue_class_run": run,
            "_actor": {"type": "human", "ref": fixtures.HANDLE},
        })
        with patch("packages.spine.store.fold._resolve_verification_source"):
            _, stdout, detail = self._export(card, failure="source")
        self.assertIn(f"routing seq {source['seq']} does not supply this leaf and run", stdout)
        self.assertIn(f"routing seq {source['seq']} does not supply this leaf and run", detail)


class TerminalSource(AttestationExport, unittest.TestCase):
    def test_an_attestation_source_still_in_staging_holds_then_finalizes(self):
        card, _ = self._route()
        self._export(card)
        self._post_attestation(card)
        self._complete_protect(card)
        report = self._finish()
        self.assertEqual(report["resolved"], 0)
        self.assertIn((card, "source"), [
            (entry["card_id"], entry["layer"]) for entry in report["held"]
        ])
        self._export(card)
        self.assertEqual(self._finish()["resolved"], 1)

    def test_a_fold_without_the_selected_route_identity_cannot_finalize_the_card(self):
        card, _ = self._route()
        self._post_attestation(card)
        self._complete_protect(card)
        # The pre-change fold assigned its own transport UUID. Model an
        # interrupted worker transition without altering any sealed event.
        with patch("packages.spine.store.fold._route_event_id", return_value=None):
            folded = fold_staging(self.fixture.conn, tenant_id=fixtures.T)
        self.assertEqual(folded["quarantined"], 2)
        events, _, _ = self._export(card)
        self.assertFalse(any(event["card_id"] == card and event["literal"] in (
            "verification.class_selected", "verification.confirmed",
        ) for event in events))
        report = self._finish()
        self.assertEqual(report["resolved"], 0)
        self.assertIn((card, "source"), [
            (entry["card_id"], entry["layer"]) for entry in report["held"]
        ])


class SourcePrecedence(unittest.TestCase):
    """The reader's rule on the event facts after coverage has been checked."""

    @classmethod
    def setUpClass(cls):
        from runpy import run_path

        from packages.spine.proof.verify import _verify_leaf_sources

        cls.readers = {
            "in-process": _verify_leaf_sources,
            "standalone": run_path(str(VERIFIER))["_verify_leaf_sources"],
        }

    @staticmethod
    def _event(seq, literal, payload, *, tenant="campus", card="card", actor="human"):
        return {"seq": seq, "literal": literal, "payload": payload,
                "tenant_id": tenant, "card_id": card, "actor_type": actor}

    def _machine_history(self, selection, *, marked=True):
        leaf, run = "access.entrance", "fictional-understanding-run"
        source = self._event(2, "route.resolved", {
            "issue_class": leaf, "issue_class_run": run,
        }, actor="system_job")
        payload = {"class": selection, "leaf": leaf, "leaf_source": "machine"}
        if marked:
            payload.update(leaf_proof_version=1, leaf_seq=2, issue_class_run=run)
        choice = self._event(4, "verification.class_selected", payload)
        return source, choice

    def test_prior_ratification_takes_precedence_for_both_machine_selection_classes(self):
        first = self._event(1, "claim.ratified", {"issue_class": "access.entrance"})
        corrected = self._event(3, "claim.reratified", {
            "issue_class": "access.vertical_transport", "supersedes_seq": None,
        })
        # The older writer can fold the two claims in reverse start order.
        # A carried supersession still counts as an earlier ratification.
        original = self._event(5, "claim.ratified", {"issue_class": "access.entrance"})
        for name, verify in self.readers.items():
            for selection in ("operator_attestation", "reporter_ride_back"):
                source, choice = self._machine_history(selection)
                for claim, history in ((first, [first, source, choice]),
                                       (corrected, [source, corrected, choice, original])):
                    with self.subTest(reader=name, selection=selection, ratification=claim["literal"]):
                        problem, lines = verify(history)
                        self.assertIsNotNone(problem)
                        self.assertIn("earlier ratification", problem)
                        self.assertEqual(lines, [])

    def test_later_and_other_scope_ratifications_leave_the_machine_proof_valid(self):
        source, choice = self._machine_history("operator_attestation")
        different_card = self._event(1, "claim.ratified", {"issue_class": "access.entrance"},
                                    card="other-card")
        different_tenant = self._event(3, "claim.ratified", {"issue_class": "access.entrance"},
                                      tenant="other-campus")
        later = self._event(5, "claim.ratified", {"issue_class": "access.entrance"})
        later_revision = self._event(6, "claim.reratified", {
            "issue_class": "access.vertical_transport", "supersedes_seq": 5,
        })
        for name, verify in self.readers.items():
            with self.subTest(reader=name):
                self.assertEqual(
                    verify([different_card, source, different_tenant, choice, later, later_revision]),
                    (None, ["verified source: operator_attestation seq 4 uses routing seq 2"]),
                )

    def test_unmarked_machine_selection_keeps_its_legacy_verdict(self):
        source, choice = self._machine_history("operator_attestation", marked=False)
        earlier = self._event(1, "claim.ratified", {"issue_class": "access.entrance"})
        for name, verify in self.readers.items():
            with self.subTest(reader=name):
                self.assertEqual(verify([earlier, source, choice]), (None, []))
