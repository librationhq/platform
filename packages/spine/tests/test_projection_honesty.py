"""F1-045, ruling 18 (2026-09-03): what a projected state can substantiate.

The schema supplies the population, this table names evidence, and the
classifier and the lexicon supply the implementations being checked. The
separate CaseRoom rendering check is outstanding and can use this same
delivery evidence table.
"""
from collections import Counter
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from packages.spine.console.notice_read import DeliveryRung, _classify
from packages.spine.tests import test_console_lexicon as lexicon

CONSOLE = lexicon.REPO / "web" / "src" / "console"
DELIVERY = json.loads((CONSOLE / "ProjectionHonesty.test.json").read_text())

# A notice lifecycle, urgency assignment, channel, and restore obligation are
# evidence of their own axes. A seal records its event, even where delivery or
# verification figured in that event. It does not turn into a receipt.
EVIDENCE = {
    "notice_state": {
        "unsigned_notice": "draft pending_approval",
        "human_signature": "approved",
        "dispatch_in_progress": "dispatching",
        "active_notice_window": "notice_active",
        "clock_ended_notice": "expired",
        "human_ended_notice": "notice_resolved",
        "signature_refused": "rejected",
        "withdrawn_before_dispatch": "withdrawn",
    },
    "urgency": {"assigned_urgency": "critical elevated routine urgent"},
    "delivery": {evidence: " ".join(literals) for evidence, literals in DELIVERY.items()},
    "channel": {"transport_channel": "email in_app push sms voice"},
    "reason": {
        "dead_channel_obligation": "channel_failed",
        "suppressed_endpoint_obligation": "endpoint_suppressed",
        "ambiguous_outcome_obligation": "outcome_unknown",
        "expired_channel_window_obligation": "unreached_timeout",
    },
    "event": {
        "sealed_event": """
            access.audience_viewed access.door_answered access.export_generated
            access.export_superseded access.holder_registered access.member_view
            anchor.superseded appeal.answered appeal.opened appeal.routed
            assign.acknowledged assign.acknowledged_on_behalf assign.assigned
            assign.reassigned assign.stale_escalated card.merged card.proof_finalized
            card.reopened card.reterminalized claim.ratified claim.reratified
            correction.issued correction.reach_expired degrade.entered degrade.exited
            delivery.endpoint_suppressed delivery.page_fetched
            delivery.post_gap_attested delivery.reconciled_send delivery.release_refused
            delivery.resent_on_ambiguity delivery.state_changed delivery.suppressed_shadow
            emergency_handoff.artifact_ratified emergency_handoff.artifact_revoked
            impact.assessed impact.danger_flagged impact.expanded impact.reassessed
            notice.addition_dispatched notice.approved notice.clarify_sent notice.corrected
            notice.dispatched notice.drafted notice.expired notice.rejected notice.resolved
            notice.stale_escalated notice.updated notice.withdrawn page.acknowledged
            page.delivery_attempted page.manual_fallback_recorded page.sent
            page.stale_escalated protect.obligation_discharged quarantine.readmitted
            redirect.contact_attempted redirect.handoff_confirmed redirect.handoff_progress
            report.dispositioned report.media_stored report.received report.stale_escalated
            restore.performed restore_reach.opened retention.clock_paused
            retention.clock_resumed retention.exit_accounting retention.hold_lifted
            retention.hold_placed retention.shredded route.exception route.resolved
            understand.abstained understand.card_landed understand.pipeline_completed
            understand.pipeline_degraded understand.step_completed verification.class_selected
            verification.confirmed verification.negative verification.ride_back_sent
            verification.sample_sent verification.unobtainable workorder.closed
            workorder.conflict_detected workorder.drafted workorder.linked workorder.pushed
            workorder.status_changed workorder.sync_degraded
        """,
        "sealed_overlay_exposure": "redirect.deflection_sealed",
        "sealed_human_reach_claim": "restore_reach.resolved",
    },
}

CLASSIFICATION = {
    "first_party_read": ("confirmed", True),
    "before_transport": ("presumed", False),
    "dispatch_record": ("presumed", False),
    "gateway_receipt": ("presumed", False),
    "carrier_receipt": ("presumed", False),
    "ambiguous_outcome": ("presumed", False),
    "suppression_record": ("did_not_go", False),
    "failure_record": ("did_not_go", False),
}


class ProjectionHonesty(unittest.TestCase):
    def assert_total(self):
        votes = Counter(
            f"{axis}:{word}"
            for axis, classes in EVIDENCE.items()
            for words in classes.values()
            for word in words.split()
        )
        schema = {f"event:{word}" for word in lexicon.event_literals()}
        for axis, table, column in lexicon.REGISTRIES:
            schema.update(f"{axis}:{word}" for word in lexicon.registry_words(table, column))
        self.assertTrue(schema)
        self.assertEqual(
            (sorted(schema - votes.keys()), sorted(votes.keys() - schema),
             sorted(word for word, count in votes.items() if count != 1)),
            ([], [], []),
            "schema literals missing evidence, stale table literals, or duplicate assignments",
        )
        answers, _ = lexicon.parse_lexicon()
        raw = lexicon.DELIBERATELY_RAW.keys() | lexicon.RULED_RAW.keys()
        self.assertEqual(set(answers), schema - raw, "lexicon coverage differs from the schema")

    def test_evidence_is_total_and_unique(self):
        self.assert_total()

    def test_a_new_check_literal_without_evidence_turns_totality_red(self):
        with tempfile.TemporaryDirectory() as tmp:
            migrations = Path(tmp)
            # Use the live migration sequence and add a new, later CHECK.
            for path in lexicon.MIGRATIONS.glob("*.sql"):
                (migrations / path.name).symlink_to(path)
            populated = lexicon.registry_words("spine.delivery_projections", "state")
            words = ", ".join(repr(word) for word in sorted(populated | {"fictional_new_rung"}))
            (migrations / "9999_fictional_projection.sql").write_text(
                "ALTER TABLE spine.delivery_projections ADD CHECK "
                f"(state IN ({words}));"
            )
            with patch.object(lexicon, "MIGRATIONS", migrations):
                with self.assertRaisesRegex(AssertionError, "delivery:fictional_new_rung"):
                    self.assert_total()

    def test_delivery_classifier_obeys_the_evidence_table(self):
        self.assertEqual(set(CLASSIFICATION), set(DELIVERY))
        for evidence, states in DELIVERY.items():
            for state in states:
                with self.subTest(state=state, evidence=evidence):
                    self.assertEqual(_classify(state), CLASSIFICATION[evidence])
        self.assertEqual(_classify("fictional_unknown_state"), ("presumed", False))

        allowed = DeliveryRung.model_json_schema()["properties"]["honesty"]["enum"]
        self.assertEqual(set(allowed), {kind for kind, _ in CLASSIFICATION.values()})

    def test_delivery_honesty_has_one_console_reader(self):
        # Keep the production TSX reader inventory explicit so the separate
        # rendering check can account for every reader of this wire field.
        readers = []
        for path in (CONSOLE.parent).rglob("*.tsx"):
            if path.name.endswith(".test.tsx"):
                continue
            if re.search(r"\bclaims_read\b", path.read_text()):
                readers.append(path.relative_to(CONSOLE.parent).as_posix())
        self.assertEqual(sorted(readers), ["console/CaseRoom.tsx"])
