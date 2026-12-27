"""Issue #2369 — zero-DB contract tests for `CardNotice.approvable` and
`console_approvability()` parity with `compose.record_approval()`.

Every condition that makes `POST /api/console/notices/{id}/approve`
unconditionally refuse with HTTP 409 must yield `approvable=False` and an
explicit `unapprovable_reason` on `CardNotice` so `CaseRoom.tsx::SignPanel`
never arms Hold-to-Sign ("N phones will ring") over a guaranteed-409 notice.
"""
from __future__ import annotations

import contextlib
import itertools
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import HTTPException  # noqa: E402

from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.console.notice_read import (  # noqa: E402
    CardNotice, _NOTICES, console_approvability, read_notices)
from packages.spine.notify.compose import OFF_SPAN, record_approval  # noqa: E402
from packages.spine.notify.send import NO_SIGNED_WORDS  # noqa: E402
from packages.spine.statespec.model import Aud, Base, Notice, Protect  # noqa: E402
from packages.spine.tests import test_journey_1_member_reports  # noqa: E402

_T = "00000000-0000-4000-8000-000000002369"
_CARD = "11111111-2222-4333-8444-555555552369"
_NOTICE = "aaaaaaaa-0000-4000-8000-000000002369"
_SNAP = "bbbbbbbb-0000-4000-8000-000000002369"
_APPR = "cccccccc-0000-4000-8000-000000002369"
_NEW_APPR = "dddddddd-0000-4000-8000-000000002369"
_OPERATOR_ID = "eeeeeeee-0000-4000-8000-000000002369"
_APPROVED_AT = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)


class _ParityCursor:
    """In-memory cursor faithful to every SQL read/write on `read_notices`,
    `console_approve_notice`, `record_approval`, `rendering_artifact`,
    `lock_notice_parent`, `snapshot_commitment`, and `send_frozen`."""

    def __init__(self, state: dict):
        self._s = state
        self._rows: list[tuple] = []
        self.description: list[SimpleNamespace] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        self._rows = []
        self.description = []
        self.rowcount = 0
        s = self._s
        if q == "SELECT spine.current_tenant()":
            self._rows = [(s["tenant_id"],)]
        elif q == "LOCK TABLE spine.operator_roles IN SHARE MODE":
            pass
        elif "FROM (SELECT r.handle FROM spine.operator_roles r" in q and "shield_officer" in q:
            self._rows = [(False,)]
        elif q.startswith("SELECT o.active FROM spine.operators o"):
            self._rows = [(True,)]
        elif q.startswith("SELECT EXISTS (") and "FROM spine.operator_roles r JOIN spine.operators o" in q:
            self._rows = [(True,)]
        elif q.startswith("SELECT r.zone FROM spine.operator_roles r"):
            self._rows = [(None,)]
        elif "FROM spine.operator_roles" in q:
            self._rows = [(False,)]
        elif q.startswith("SELECT 1 FROM spine.notices"):
            self._rows = [(1,)]
        elif q.startswith("SELECT n.notice_id, n.state, n.owner_ref"):
            cols = [
                "notice_id", "state", "owner_ref", "urgency",
                "harm_correction", "expiry", "correction_event_id",
                "instruction", "approver_ref", "reason", "approved_at",
                "artifact", "corrected_literal", "corrected_at",
                "card_base", "card_protect", "audience_status",
            ]
            self.description = [SimpleNamespace(name=c) for c in cols]
            self._rows = [(
                s["notice_id"], s["state"], "ops-lead", "urgent",
                s["harm_correction"], None, None, s.get("instruction"),
                s["approver_ref"],
                "prior seal" if s["approver_ref"] is not None else None,
                _APPROVED_AT if s["approver_ref"] is not None else None,
                s["artifact"], None, None,
                s["card_base"], s["card_protect"], s["audience_status"],
            )]
        elif q.startswith("SELECT d.notice_id, d.channel, d.state"):
            self.description = [
                SimpleNamespace(name=c)
                for c in ("notice_id", "channel", "state", "detail", "n")
            ]
            self._rows = []
        elif q.startswith("SELECT card_id, audience_idx, state, harm_correction, approval_id FROM spine.notices"):
            self._rows = [(
                s["card_id"], 0, s["state"], s["harm_correction"],
                s["approval_id"],
            )]
        elif q.startswith("SELECT card_id, audience_idx, harm_correction, state, approval_id FROM spine.notices"):
            locked_aid = s.get("locked_approval_id", s["approval_id"])
            self._rows = [(
                s["card_id"], 0, s["harm_correction"], s["state"],
                locked_aid,
            )]
        elif q.startswith("SELECT card_id, audience_idx, harm_correction FROM spine.notices"):
            self._rows = [(s["card_id"], 0, s["harm_correction"])]
        elif q.startswith("SELECT base, protect FROM spine.cards"):
            self._rows = [(s["card_base"], s["card_protect"])]
        elif q.startswith("SELECT status FROM spine.audiences"):
            self._rows = [(s["audience_status"],)]
        elif q.startswith("SELECT COALESCE((SELECT (p.value->>'frozen')"):
            self._rows = [(False, False)]
        elif q.startswith("SELECT snapshot_id, recipient_count FROM spine.impact_snapshots"):
            if s["recipient_count"] is None:
                self._rows = []
            else:
                self._rows = [(_SNAP, s["recipient_count"])]
        elif q.startswith("SELECT recipient_count, inclusion_traces, criteria_version FROM spine.impact_snapshots"):
            self._rows = [(s["recipient_count"], [], "criteria/v1")]
        elif q.startswith("SELECT template_release, template_id, template_slots, instruction FROM spine.notices"):
            self._rows = [("notice-templates/v2", "ordinary.urgent", {"place": "Cadwell Commons"}, s.get("instruction"))]
        elif q.startswith("SELECT criteria_version, graph_release_ref, memberships_digest, threshold_versions::text FROM spine.impact_snapshots"):
            self._rows = [("criteria/v1", "graph/v1", b"\x00" * 32, "{}")]
        elif q.startswith("INSERT INTO spine.approvals"):
            s["approval_inserts"] = s.get("approval_inserts", 0) + 1
            self._rows = [(_NEW_APPR,)]
            self.rowcount = 1
        elif q.startswith("UPDATE spine.notices SET state = 'approved'"):
            if s["state"] in ("draft", "pending_approval") and (
                "AND approval_id IS NULL" not in q or s["approval_id"] is None
            ):
                self.rowcount = 1
        elif q.startswith("INSERT INTO spine.event_staging"):
            self.rowcount = 1
        elif q == "SHOW transaction_isolation":
            self._rows = [("read committed",)]
        elif q == "LOCK TABLE spine.operator_roles IN SHARE MODE":
            pass
        elif q.startswith("SELECT o.active FROM spine.operators o"):
            self._rows = [(True,)]
        elif "shield_officer" in q and "FROM spine.operator_roles" in q:
            self._rows = [(False,)]
        elif q.startswith("SELECT r.zone FROM spine.operator_roles r"):
            self._rows = [(None,)]
        elif q.startswith("INSERT INTO spine.harm_risk_episodes"):
            self.rowcount = 1  # the clock of an urgent approval (`waiting_alarm.watch`)
        else:
            raise AssertionError(f"unexpected SQL in parity cursor: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _ParityConn:
    def __init__(self, state: dict):
        self.state = state

    def cursor(self):
        return _ParityCursor(self.state)

    @contextlib.contextmanager
    def transaction(self):
        yield

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False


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

    def test_journey_1_notice_shape_pin_matches_card_notice_fields(self):
        self.assertEqual(
            test_journey_1_member_reports.NOTICE,
            sorted(CardNotice.model_fields),
        )

    def _state(self, **overrides) -> dict:
        s = dict(
            tenant_id=_T,
            card_id=_CARD,
            notice_id=_NOTICE,
            state=Notice.DRAFT.value,
            harm_correction=False,
            card_base=Base.ACTIVE.value,
            card_protect=Protect.IMPACT_ESTIMATED.value,
            audience_status=Aud.UNSERVED.value,
            recipient_count=3,
            approver_ref=None,
            approval_id=None,
            artifact=None,
            instruction=None,
            approval_inserts=0,
        )
        s.update(overrides)
        return s

    def _call_console_approve(self, conn: _ParityConn, *, renderable: bool) -> int:
        def _fake_render(_conn, *, tenant_id: str, notice_id: str) -> str:
            if not renderable:
                raise ValueError("template BUILD_AUTHORED refused")
            return "Campus notice about Cadwell Commons."

        operator = WitnessedOperator(
            operator_id=_OPERATOR_ID,
            handle="dean-okonkwo",
            display_name="Dean Okonkwo",
            tenant_id=_T,
            campus="meridian-ridge",
        )
        digest = None
        if renderable:
            with mock.patch("packages.spine.console.notice_read.render_body",
                            side_effect=_fake_render):
                digest = read_notices(conn, tenant_id=_T, card_id=_CARD).notices[0].rendering_hash
        body = console_api.ApproveIn(
            reason="verified Cadwell Commons outage",
            rendering_hash=digest,
        )
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": _T}),
            mock.patch.object(console_api, "_conn", return_value=conn),
            mock.patch("packages.spine.notify.compose.render_body",
                       side_effect=_fake_render),
        ):
            try:
                out = console_api.console_approve_notice(
                    uuid.UUID(_NOTICE), body, operator=operator)
            except HTTPException as exc:
                return exc.status_code
        self.assertEqual(out["state"], "approved")
        return 200

    def test_console_approve_refuses_zero_recipients_409_while_direct_record_approval_keeps_zero_baseline(self):
        conn = _ParityConn(self._state(recipient_count=0))
        # Console route MUST refuse 0 recipients with 409 (parity with no_recipients).
        self.assertEqual(
            self._call_console_approve(conn, renderable=True), 409,
        )
        # Explicit require_recipients=True on record_approval refuses ValueError.
        with mock.patch("packages.spine.notify.compose.render_body",
                        return_value="Campus notice about Cadwell Commons."):
            with self.assertRaises(ValueError):
                record_approval(
                    conn, tenant_id=_T, notice_id=_NOTICE,
                    approver_ref="dean-okonkwo",
                    reason="verified Cadwell Commons outage",
                    require_recipients=True,
                )
            # Lower-producer default (require_recipients=False) stays intact for
            # test_reassess_identity.py::test_known_empty_approval_keeps_the_existing_zero_baseline_band.
            aid = record_approval(
                conn, tenant_id=_T, notice_id=_NOTICE,
                approver_ref="dean-okonkwo",
                reason="verified Cadwell Commons outage",
            )
            self.assertEqual(aid, _NEW_APPR)

    def test_2460_leg_a_prior_approval_with_stale_artifact_never_approves_new_words(self):
        """Issue #2460 Leg (a) — D-086 ('you approve what you are looking at'):
        a draft/pending_approval carrying a prior approval_id with stale
        artifact['rendered_body'] while spine.notices.instruction/slots render
        new words MUST NOT report approvable=True and MUST be refused 409 by
        POST /approve (and ValueError by record_approval) so an operator can
        never view stale signed_artifact text and seal/dispatch new bytes."""
        stale_body = "OLD STALE SIGNED TEXT about Cadwell Commons."
        new_instruction = "Use the Hargrove Hall entrance until cleared."
        new_body = (
            "Campus notice about Cadwell Commons. "
            f"{new_instruction} Open the link. — Meridian Ridge College"
        )
        for st in (Notice.DRAFT.value, Notice.PENDING_APPROVAL.value):
            with self.subTest(state=st):
                conn = _ParityConn(self._state(
                    state=st,
                    approver_ref="dean-okonkwo",
                    approval_id=_APPR,
                    artifact={"recipient_count": 3, "rendered_body": stale_body},
                    instruction=new_instruction,
                ))
                with mock.patch("packages.spine.console.notice_read.render_body",
                                return_value=new_body) as read_render:
                    n = read_notices(conn, tenant_id=_T, card_id=_CARD).notices[0]
                # D-086 piece 3 preserved: signed_artifact stays untouched, never re-rendered.
                self.assertEqual(read_render.call_count, 0)
                self.assertEqual(n.words.source, "signed_artifact")
                self.assertEqual(n.words.body, stale_body)
                self.assertEqual(n.words.instruction, new_instruction)
                # Cannot be approved while prior approval_id is uncleared.
                self.assertFalse(n.approvable)
                self.assertEqual(n.unapprovable_reason, "prior_approval")
                self.assertEqual(self._call_console_approve(conn, renderable=True), 409)
                self.assertEqual(conn.state["approval_inserts"], 0)
                with mock.patch("packages.spine.notify.compose.render_body",
                                return_value=new_body):
                    with self.assertRaisesRegex(ValueError, "prior approval"):
                        record_approval(
                            conn, tenant_id=_T, notice_id=_NOTICE,
                            approver_ref="dean-okonkwo",
                            reason="attempting re-sign over stale prior approval",
                        )
                self.assertEqual(conn.state["approval_inserts"], 0)

    def test_2460_leg_b_prior_approval_without_rendered_body_refuses_consistently(self):
        """Issue #2460 Leg (b) — UI/API parity deadlock: a draft/pending_approval
        carrying a legacy pre-piece-2 approval_id lacking rendered_body keeps
        the FLOOR D-086 piece 3 refusal on `words` (`source='signed_artifact'`,
        `body=None`, `NO_SIGNED_WORDS`) AND refuses approval consistently
        (`approvable=False`, `unapprovable_reason='prior_approval'`, HTTP 409)
        whether or not notice columns are renderable."""
        for st in (Notice.DRAFT.value, Notice.PENDING_APPROVAL.value):
            for renderable in (True, False):
                with self.subTest(state=st, renderable=renderable):
                    conn = _ParityConn(self._state(
                        state=st,
                        approver_ref="dean-okonkwo",
                        approval_id=_APPR,
                        artifact={"recipient_count": 3},
                    ))
                    render_mock = (
                        mock.patch("packages.spine.console.notice_read.render_body",
                                   return_value="Campus notice about Cadwell Commons.")
                        if renderable else
                        mock.patch("packages.spine.console.notice_read.render_body",
                                   side_effect=ValueError("template BUILD_AUTHORED refused"))
                    )
                    with render_mock as read_render:
                        n = read_notices(conn, tenant_id=_T, card_id=_CARD).notices[0]
                    # FLOOR contract (test_console_notices.py:352): pre-piece-2
                    # seal keeps signed_artifact + NO_SIGNED_WORDS without re-rendering.
                    self.assertEqual(read_render.call_count, 0)
                    self.assertEqual(n.words.source, "signed_artifact")
                    self.assertIsNone(n.words.body)
                    self.assertEqual(n.words.refusal, f"notice {_NOTICE!r}{NO_SIGNED_WORDS}")
                    # Exact read/UI/API parity: unapprovable + HTTP 409.
                    self.assertFalse(n.approvable)
                    self.assertEqual(n.unapprovable_reason, "prior_approval")
                    self.assertEqual(self._call_console_approve(conn, renderable=renderable), 409)
                    self.assertEqual(conn.state["approval_inserts"], 0)

    def test_2460_non_approvable_signed_notice_reads_signed_artifact_without_rendering(self):
        signed_body = "Signed campus notice about Cadwell Commons."
        for st in ("approved", "dispatching", "notice_active", "withdrawn", "expired"):
            with self.subTest(state=st):
                conn = _ParityConn(self._state(
                    state=st,
                    approver_ref="dean-okonkwo",
                    approval_id=_APPR,
                    artifact={"recipient_count": 3, "rendered_body": signed_body},
                ))
                with mock.patch("packages.spine.console.notice_read.render_body",
                                side_effect=AssertionError("must never re-render signed notice")):
                    n = read_notices(conn, tenant_id=_T, card_id=_CARD).notices[0]
                self.assertEqual(n.words.source, "signed_artifact")
                self.assertEqual(n.words.body, signed_body)
                self.assertIsNone(n.words.refusal)
                self.assertFalse(n.approvable)
                self.assertEqual(n.unapprovable_reason, "not_draft")

    def test_2460_concurrent_prior_approval_under_lock_refuses_without_insert(self):
        conn = _ParityConn(self._state(
            state=Notice.DRAFT.value,
            approver_ref=None,
            approval_id=None,
            locked_approval_id=_APPR,
        ))
        with mock.patch("packages.spine.notify.compose.render_body",
                        return_value="Campus notice about Cadwell Commons."):
            with self.assertRaises(ValueError):
                record_approval(
                    conn, tenant_id=_T, notice_id=_NOTICE,
                    approver_ref="dean-okonkwo",
                    reason="concurrent prior approval race",
                )
        self.assertEqual(conn.state["approval_inserts"], 0)

    def test_exhaustive_parity_between_read_notices_and_console_approve_notice(self):
        """Exhaustive oracle over all 10 Notice × 2 harm_correction × 12 Base ×
        5 Protect × 3 Aud × 3 recipient_count × 2 renderable × 2 prior_approval
        = 43,200 states proving exact iff-200/409 parity between `read_notices`
        / `console_approvability` and `POST /api/console/notices/{id}/approve`."""
        mismatches: list[tuple] = []
        render_ok = "Campus notice about Cadwell Commons."
        operator = WitnessedOperator(
            operator_id=_OPERATOR_ID,
            handle="dean-okonkwo",
            display_name="Dean Okonkwo",
            tenant_id=_T,
            campus="meridian-ridge",
        )

        def _fake_render_factory(ok: bool):
            def _fn(_conn, *, tenant_id: str, notice_id: str) -> str:
                if not ok:
                    raise ValueError("template BUILD_AUTHORED refused")
                return render_ok
            return _fn

        # Compute the canonical DD-033 (#493) digest once for the renderable
        # draft shape (every approvable state shares the same snapshot/words).
        with mock.patch("packages.spine.console.notice_read.render_body",
                        side_effect=_fake_render_factory(True)):
            valid_digest = read_notices(
                _ParityConn(self._state()), tenant_id=_T, card_id=_CARD,
            ).notices[0].rendering_hash
        self.assertIsInstance(valid_digest, str)
        self.assertEqual(len(valid_digest), 64)
        body = console_api.ApproveIn(
            reason="verified Cadwell Commons outage",
            rendering_hash=valid_digest,
        )

        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": _T}):
            for renderable in (False, True):
                fake_render = _fake_render_factory(renderable)
                with (
                    mock.patch("packages.spine.notify.compose.render_body",
                               side_effect=fake_render),
                    mock.patch("packages.spine.console.notice_read.render_body",
                               side_effect=fake_render),
                ):
                    for (
                        nstate, harm, base, protect, aud, rcount, has_prior
                    ) in itertools.product(
                        (n.value for n in Notice),
                        (False, True),
                        (b.value for b in Base),
                        (p.value for p in Protect),
                        (a.value for a in Aud),
                        (None, 0, 3),
                        (False, True),
                    ):
                        approvable, reason = console_approvability(
                            state=nstate,
                            harm_correction=harm,
                            card_base=base,
                            card_protect=protect,
                            audience_status=aud,
                            recipient_count=rcount,
                            words_body=render_ok if renderable else None,
                            has_prior_approval=has_prior,
                        )
                        self.assertEqual(approvable, reason is None)
                        conn = _ParityConn(self._state(
                            state=nstate,
                            harm_correction=harm,
                            card_base=base,
                            card_protect=protect,
                            audience_status=aud,
                            recipient_count=rcount,
                            approver_ref="dean-okonkwo" if has_prior else None,
                            approval_id=_APPR if has_prior else None,
                            artifact={"recipient_count": 3, "rendered_body": "old"} if has_prior else None,
                        ))
                        with mock.patch.object(console_api, "_conn", return_value=conn):
                            try:
                                console_api.console_approve_notice(
                                    uuid.UUID(_NOTICE), body, operator=operator)
                                status = 200
                            except HTTPException as exc:
                                status = exc.status_code
                        expected_status = 200 if approvable else 409
                        if status != expected_status:
                            mismatches.append((
                                nstate, harm, base, protect, aud, rcount,
                                renderable, has_prior, approvable, reason, status,
                            ))
        self.assertEqual(
            mismatches, [],
            f"found {len(mismatches)} parity mismatches; first 5: {mismatches[:5]}",
        )


if __name__ == "__main__":
    unittest.main()
