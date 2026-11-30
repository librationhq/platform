"""F1-045, ruling 18 (2026-09-03): what a projected state can substantiate.

The migrated-schema population is checked in test_projection_honesty_catalog.
These fast tests check the evidence table, lexicon, classifier and source
reader inventory. The separate CaseRoom rendering check is outstanding and
can use the same delivery evidence table.
"""
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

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
        "clock_ended_dispatch": "dispatch_expired",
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
        "expired_dispatch_window_obligation": "dispatch_expired",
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


def evidence_votes():
    return Counter(
        f"{axis}:{word}"
        for axis, classes in EVIDENCE.items()
        for words in classes.values()
        for word in words.split()
    )


class ProjectionHonesty(unittest.TestCase):
    def test_evidence_is_unique_and_matches_the_lexicon(self):
        votes = evidence_votes()
        self.assertTrue(votes)
        self.assertEqual(
            sorted(word for word, count in votes.items() if count != 1),
            [],
            "literals with duplicate evidence assignments",
        )
        answers, _ = lexicon.parse_lexicon()
        raw = lexicon.DELIBERATELY_RAW.keys() | lexicon.RULED_RAW.keys()
        self.assertEqual(set(answers), votes.keys() - raw,
                         "lexicon coverage differs from the evidence table")

    def test_delivery_classifier_obeys_the_evidence_table(self):
        self.assertEqual(set(CLASSIFICATION), set(DELIVERY))
        for evidence, states in DELIVERY.items():
            for state in states:
                with self.subTest(state=state, evidence=evidence):
                    self.assertEqual(_classify(state), CLASSIFICATION[evidence])
        self.assertEqual(_classify("fictional_unknown_state"), ("presumed", False))

        allowed = DeliveryRung.model_json_schema()["properties"]["honesty"]["enum"]
        self.assertEqual(set(allowed), {kind for kind, _ in CLASSIFICATION.values()})

    @staticmethod
    def _console_claims_read_readers(src_root: Path) -> list[str]:
        suffixes = {".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs"}
        readers = []
        for path in src_root.rglob("*"):
            if not path.is_file() or path.suffix not in suffixes:
                continue
            if re.search(r"\.test\.[^.]+$", path.name) or path.name.endswith((".d.ts", ".d.mts", ".d.cts")):
                continue
            if re.search(r"\bclaims_read\b", path.read_text(encoding="utf-8")):
                readers.append(path.relative_to(src_root).as_posix())
        return sorted(readers)

    def test_delivery_honesty_has_one_console_reader(self):
        # Keep the production JS/TS reader inventory explicit so the separate
        # rendering check can account for every reader of this wire field.
        self.assertEqual(self._console_claims_read_readers(CONSOLE.parent),
                         ["console/CaseRoom.tsx"])

    def test_console_reader_inventory_sees_non_tsx_production_modules(self):
        snippet = "export const readLabel = (d: { claims_read: boolean }) => d.claims_read;\n"
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "web" / "src"
            shutil.copytree(CONSOLE.parent, src)
            (src / "console" / "fictionalHelper.test.ts").write_text(snippet, encoding="utf-8")
            (src / "console" / "fictionalTypes.d.ts").write_text(snippet, encoding="utf-8")
            with mock.patch.object(sys.modules[__name__], "CONSOLE", src / "console"):
                self.test_delivery_honesty_has_one_console_reader()
                for filename in ("fictionalReader.ts", "fictionalReader.js"):
                    planted = src / "console" / filename
                    planted.write_text(snippet, encoding="utf-8")
                    try:
                        self.assertIn(
                            f"console/{filename}",
                            self._console_claims_read_readers(src),
                        )
                        with self.assertRaises(AssertionError):
                            self.test_delivery_honesty_has_one_console_reader()
                    finally:
                        planted.unlink()
