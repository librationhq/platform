"""Issue #2369 — zero-DB contract tests for `CardNotice.approvable` and
`console_approvability()` parity with `compose.record_approval()`.

Every condition that makes `POST /api/console/notices/{id}/approve`
unconditionally refuse with HTTP 409 must yield `approvable=False` and an
explicit `unapprovable_reason` on `CardNotice` so `CaseRoom.tsx::SignPanel`
never arms Hold-to-Sign ("N phones will ring") over a guaranteed-409 notice.
"""
from __future__ import annotations

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.console.notice_read import (  # noqa: E402
    CardNotice, _NOTICES, console_approvability)
from packages.spine.notify.compose import OFF_SPAN  # noqa: E402
from packages.spine.statespec.model import Aud, Base, Notice, Protect  # noqa: E402


class NoticeReadApprovabilityUnitTest(unittest.TestCase):
    def _check(self, **overrides):
        params = dict(
            state=Notice.DRAFT.value,
            harm_correction=False,
            card_base=Base.ACTIVE.value,
            card_protect=Protect.IMPACT_ESTIMATED.value,
            audience_status=Aud.UNSERVED.value,
            recipient_count=12,
            words_body="Campus notice about Cadwell Commons.",
        )
        params.update(overrides)
        return console_approvability(**params)

    def test_card_notice_model_exposes_approvable_and_reason_fields(self):
        self.assertIn("approvable", CardNotice.model_fields)
        self.assertIn("unapprovable_reason", CardNotice.model_fields)

    def test_notices_query_joins_cards_and_audiences_with_tenant_scope(self):
        sql = " ".join(_NOTICES.lower().split())
        self.assertIn("join spine.cards", sql)
        self.assertIn("c.tenant_id = n.tenant_id", sql)
        self.assertIn("join spine.audiences", sql)
        self.assertIn("aud.tenant_id = n.tenant_id", sql)
        self.assertIn("aud.audience_idx = n.audience_idx", sql)

    def test_approvable_ordinary_draft_and_pending_approval(self):
        for state in (Notice.DRAFT.value, Notice.PENDING_APPROVAL.value):
            for base in (Base.ACTIVE.value, Base.TRIAGED.value):
                for protect in (
                    Protect.NONE.value,
                    Protect.IMPACT_ASSESSING.value,
                    Protect.IMPACT_ESTIMATED.value,
                    Protect.GUIDING.value,
                ):
                    for aud in (Aud.UNSERVED.value, Aud.SERVED.value):
                        with self.subTest(state=state, base=base,
                                          protect=protect, aud=aud):
                            self.assertEqual(
                                self._check(
                                    state=state, card_base=base,
                                    card_protect=protect, audience_status=aud),
                                (True, None),
                            )

    def test_state_1_harm_correction_is_unapprovable_on_console_route(self):
        for state in (Notice.DRAFT.value, Notice.PENDING_APPROVAL.value):
            with self.subTest(state=state, base="active"):
                self.assertEqual(
                    self._check(state=state, harm_correction=True),
                    (False, "harm_correction"),
                )
            with self.subTest(state=state, base="reopened_discharged"):
                # On a reopened card, a harm_correction rides its frozen slot
                # even when discharged, yet POST .../approve still refuses 409
                # because authorized_by is never passed.
                self.assertEqual(
                    self._check(
                        state=state,
                        harm_correction=True,
                        card_base=Base.REOPENED_FOR_CORRECTION.value,
                        card_protect=Protect.PROTECT_COMPLETE.value,
                        audience_status=Aud.DISCHARGED.value,
                    ),
                    (False, "harm_correction"),
                )

    def test_state_2_all_off_span_card_bases_are_unapprovable(self):
        expected_off_span = {
            "resolved",
            "resolved_pending_proof",
            "closed_not_campus",
            "closed_unverified",
            "merged",
        }
        self.assertEqual(OFF_SPAN, expected_off_span)
        for base in sorted(OFF_SPAN):
            for state in (Notice.DRAFT.value, Notice.PENDING_APPROVAL.value):
                with self.subTest(base=base, state=state):
                    self.assertEqual(
                        self._check(
                            state=state,
                            card_base=base,
                            card_protect=Protect.PROTECT_COMPLETE.value,
                            audience_status=Aud.DISCHARGED.value,
                        ),
                        (False, "card_off_span"),
                    )

    def test_state_3_active_protect_complete_is_unapprovable(self):
        for state in (Notice.DRAFT.value, Notice.PENDING_APPROVAL.value):
            with self.subTest(state=state):
                self.assertEqual(
                    self._check(
                        state=state,
                        card_base=Base.ACTIVE.value,
                        card_protect=Protect.PROTECT_COMPLETE.value,
                    ),
                    (False, "protect_complete"),
                )

    def test_state_4_reopened_for_correction_ordinary_draft_is_unapprovable(self):
        for state in (Notice.DRAFT.value, Notice.PENDING_APPROVAL.value):
            with self.subTest(state=state):
                self.assertEqual(
                    self._check(
                        state=state,
                        harm_correction=False,
                        card_base=Base.REOPENED_FOR_CORRECTION.value,
                        card_protect=Protect.PROTECT_COMPLETE.value,
                        audience_status=Aud.DISCHARGED.value,
                    ),
                    (False, "reopened_ordinary_draft"),
                )

    def test_state_5_discharged_audience_slot_is_unapprovable(self):
        for state in (Notice.DRAFT.value, Notice.PENDING_APPROVAL.value):
            with self.subTest(state=state):
                self.assertEqual(
                    self._check(
                        state=state,
                        card_base=Base.ACTIVE.value,
                        card_protect=Protect.GUIDING.value,
                        audience_status=Aud.DISCHARGED.value,
                    ),
                    (False, "audience_discharged"),
                )

    def test_non_draft_notice_states_are_unapprovable(self):
        non_drafts = (
            "approved", "dispatching", "notice_active", "withdrawn",
            "rejected", "expired", "notice_resolved", "dispatch_expired",
        )
        for state in non_drafts:
            with self.subTest(state=state):
                self.assertEqual(
                    self._check(state=state),
                    (False, "not_draft"),
                )

    def test_missing_assessment_zero_recipients_and_unwordable_are_unapprovable(self):
        self.assertEqual(
            self._check(recipient_count=None),
            (False, "no_sealed_assessment"),
        )
        self.assertEqual(
            self._check(recipient_count=0),
            (False, "no_recipients"),
        )
        self.assertEqual(
            self._check(words_body=None),
            (False, "unwordable"),
        )

    def test_precedence_matches_record_approval_order(self):
        # harm_correction beats missing assessment because console /approve
        # can never approve a confession even once assessed.
        self.assertEqual(
            self._check(harm_correction=True, recipient_count=None),
            (False, "harm_correction"),
        )
        # protect_complete beats audience_discharged on (active, protect_complete),
        # matching compose.py:852 before compose.py:871.
        self.assertEqual(
            self._check(
                card_base=Base.ACTIVE.value,
                card_protect=Protect.PROTECT_COMPLETE.value,
                audience_status=Aud.DISCHARGED.value,
            ),
            (False, "protect_complete"),
        )


if __name__ == "__main__":
    unittest.main()
