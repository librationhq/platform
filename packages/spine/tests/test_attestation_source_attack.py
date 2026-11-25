"""The attack on #962's routing-source proof: two witnesses, fictional data only.

Both drive the authenticated console export and the standalone verifier CLI
through the maker's own fixtures in `test_attestation_source.py`.
"""
import unittest
from unittest.mock import patch

from packages.spine import worker
from packages.spine.store.fold import fold_staging
from packages.spine.tests import test_verification as fixtures
from packages.spine.tests.test_attestation_source import AttestationExport


class VerifierRatificationPrecedence(AttestationExport, unittest.TestCase):
    def test_a_machine_link_after_a_human_ratification_is_refused_by_both_verifiers(self):
        """BLOCKING. `verifier/EXPORT_FORMAT.md` says this section describes what
        the verifier checks, and that a human ratification takes precedence
        regardless of routing order (its selection is `ratified`, with no
        machine link). Here a named human ratified another class on the card,
        and a later signed selection still claims the machine's earlier route.

        Both verifiers answer GREEN and print `verified source: ... uses
        routing seq N`, so a reader is told the machine's routing event supplied
        the verification class when, by the product's own rule, the human's
        ratification did. A verification run against the wrong class would read
        as properly sourced.
        """
        card, run = self._route()
        events, _, _ = self._export(card)
        route, = [e for e in events if e["card_id"] == card
                  and e["literal"] == "route.exception"]
        self.fixture._stage(card, "claim.ratified", {
            "issue_class": "access.entrance",
            "entities": ["asset-x"],
            "urgency": "routine",
            "safety_adjacent": False,
            "ratification_reason": "the fixture's operator ratified another class",
            "_actor": {"type": "human", "ref": fixtures.HANDLE},
        })
        # An independently authored record, sealed and anchored normally, as
        # the maker's own conformance witness writes one.
        self.fixture._stage(card, "verification.class_selected", {
            "class": "operator_attestation",
            "leaf": route["payload"]["issue_class"],
            "leaf_source": "machine",
            "leaf_proof_version": 1,
            "leaf_seq": route["seq"],
            "issue_class_run": run,
            "_actor": {"type": "human", "ref": fixtures.HANDLE},
        })
        self._export(card, failure="source")


class OldFoldRecoveryLimit(AttestationExport, unittest.TestCase):
    @unittest.expectedFailure
    def test_an_old_fold_sealing_a_marked_selection_holds_only_its_own_card(self):
        """OPEN. The manual says that when an older fold sealed a marked
        selection without its routing link, "the card stays held". In fact the
        tenant's one export reads RED [source] for good, so every card of the
        tenant, including cards attested later, holds at resolved_pending_proof.
        EXPECTED_FAILURE: An older fold worker drains a marked machine selection, the worker order verifier/EXPORT_FORMAT.md calls unsupported, and the stated recovery limit is kept: only that card holds while its neighbour finalizes.
        EXPECTED_FAILURE_PATH: packages/spine/worker.py
        EXPECTED_FAILURE_PATH: packages/spine/proof/verify.py
        EXPECTED_FAILURE_PATH: verifier/EXPORT_FORMAT.md

        For people this means one interrupted rollout stops every card on the
        campus from ever reaching `resolved`, not one card, while the recovery
        the manual names does not exist.
        """
        neighbour, _ = self._route()
        self._post_attestation(neighbour)
        self._export(neighbour)
        lost, _ = self._route()
        self._post_attestation(lost)
        # The pre-change fold: no source resolution and its own transport UUIDs.
        with patch("packages.spine.store.fold._resolve_verification_source",
                   lambda *args, **kwargs: None), \
                patch("packages.spine.store.fold._route_event_id", return_value=None):
            fold_staging(self.fixture.conn, tenant_id=fixtures.T)
        for card in (neighbour, lost):
            self._complete_protect(card)
        # The chain organ anchors every card before the terminal, as a beat does.
        worker._seal(self.fixture.conn, tenant_id=fixtures.T, sign=self.signer)
        report = self._finish()
        held = {(entry["card_id"], entry["layer"]) for entry in report["held"]}
        self.assertIn((lost, "source"), held)
        self.assertNotIn(neighbour, {card for card, _ in held}, report)
        self.assertEqual(report["resolved"], 1, report)


if __name__ == "__main__":
    unittest.main()
