"""Issue #2860 zero-DB tests: refuse confessions on active pre-guiding cards.

`statespec/model.py` enables `audience_added` only when `base is Base.ACTIVE`
and `protect in {Protect.GUIDING, Protect.PROTECT_COMPLETE}`.

On an `active` card whose protect track has not yet reached `guiding`
(`protect in ('none', 'impact_assessing', 'impact_estimated')`),
`commit_action(..., 'audience_added')` raises `ActionRefused`. Previously,
`_refuse_off_span()` returned `None` for `base == 'active'`, allowing:
  1. C1c (`authorize_confession_send` / `authorize_confession_send_record`) to
     proceed into C1a's irreversible `mint_correction_audience` seal, and
  2. C1b (`compose_and_approve_confession`) to bypass statespec and manually
     `INSERT` slot 0 into `spine.audiences` without advancing `protect` to
     `guiding` — permanently deadlocking `complete_protect()` and colliding
     with `assess_and_draft()`'s slot 0.
"""
from __future__ import annotations

import os
import unittest
from contextlib import nullcontext
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from psycopg import pq

from packages.spine.api import console_api, session
from packages.spine.api.app import app
from packages.spine.notify import confession
from packages.spine.statespec.model import Base, CardState, Protect, actions

TENANT = "00000000-0000-4000-8000-000000000001"
CARD = "00000000-0000-4000-8000-000000000002"
CORRECTION = "00000000-0000-4000-8000-000000000003"
NOTICE = "00000000-0000-4000-8000-000000000004"
SNAPSHOT = "00000000-0000-4000-8000-000000000005"
CORRECTED_NOTICE = "00000000-0000-4000-8000-000000000006"
APPROVER = "dean-rivera"
SELECTOR = {
    "operator_id": "00000000-0000-4000-8000-000000000007",
    "handle": "ops-lead",
}
WINDOW = datetime(2099, 2, 5, 12, 0, tzinfo=timezone.utc)
PRE_GUIDING_PROTECTS = (
    Protect.NONE.value,
    Protect.IMPACT_ASSESSING.value,
    Protect.IMPACT_ESTIMATED.value,
)


def _c1b_recording_conn(base: str, protect: str):
    """Build a fake psycopg connection that drives the REAL commit_action ->
    statespec/model.py::audience_added guard against (base, protect)."""
    conn = MagicMock(autocommit=True)
    conn.info.transaction_status = pq.TransactionStatus.IDLE
    cur = conn.cursor.return_value.__enter__.return_value
    executed: list[str] = []
    pending_one: list[object] = []
    pending_all: list[list[tuple]] = []

    def fake_execute(sql, params=None):
        executed.append(sql)
        if "spine.current_tenant()" in sql:
            pending_one.append((TENANT,))
        elif sql == "SHOW transaction_isolation":
            pending_one.append(("read committed",))
        elif sql == "LOCK TABLE spine.operator_roles IN SHARE MODE":
            pass
        elif "FROM spine.operators o" in sql:
            pending_one.append((True,))
        elif "shield_officer" in sql and "FROM spine.operator_roles" in sql:
            pending_one.append((False,))
        elif "SELECT r.zone FROM spine.operator_roles r" in sql:
            pending_all.append([(None,)])
        elif "FOR NO KEY UPDATE" in sql and "FROM spine.cards" in sql:
            pending_one.append((base, "owner_assigned", protect, "none", None, False))
        elif "FROM spine.audiences" in sql and "SELECT audience_idx, status" in sql:
            pending_all.append([])
        elif "FROM spine.notices" in sql and "SELECT state, audience_idx" in sql:
            pending_all.append([])
        elif "FROM spine.escalation_tasks" in sql:
            pending_one.append((False,))
        elif "COALESCE(MAX(audience_idx), -1)" in sql and sql.startswith("SELECT"):
            pending_one.append((0,))
        elif "FROM spine.approvals" in sql:
            pending_one.append((SNAPSHOT,))

    def fake_fetchone():
        return pending_one.pop(0) if pending_one else None

    def fake_fetchall():
        return pending_all.pop(0) if pending_all else []

    cur.execute.side_effect = fake_execute
    cur.fetchone.side_effect = fake_fetchone
    cur.fetchall.side_effect = fake_fetchall
    return conn, cur, executed


def _c1c_recording_conn(base: str, protect: str):
    """Build a fake autocommit connection for authorize_confession_send(_record)
    that reaches C1c's _refuse_off_span check before C1a's mint."""
    conn = MagicMock(autocommit=True)
    conn.info.transaction_status = pq.TransactionStatus.IDLE
    cur = conn.cursor.return_value.__enter__.return_value
    executed: list[str] = []

    def fake_execute(sql, params=None):
        executed.append(sql)

    cur.execute.side_effect = fake_execute
    cur.fetchone.side_effect = [
        # 1. Pre-lock assert_session_tenant
        (TENANT,),
        # 2. Post-lock assert_session_tenant
        (TENANT,),
        # 3. SELECT literal, actor_type, actor_ref, payload, card_id FROM spine.events
        (
            "correction.issued",
            "human",
            APPROVER,
            {
                "harmed_recipients": ["member-fictional-1"],
                "corrects_notice_id": CORRECTED_NOTICE,
                "reason": "the stair lamp was out",
            },
            CARD,
        ),
        # 4. SELECT base, protect FROM spine.cards
        (base, protect),
        # 5. finally: pg_advisory_unlock
        (True,),
    ]
    cur.fetchall.return_value = []
    return conn, cur, executed


class Confession2860PreGuidingRefusalTests(unittest.TestCase):
    def test_c1b_refuses_active_pre_guiding_without_inserting_slot_0(self):
        """compose_and_approve_confession drives real commit_action against
        statespec; on (active, none|impact_assessing|impact_estimated) it must
        refuse with ValueError and never fall through to manual INSERT into
        spine.audiences or compose_notice."""
        for protect in PRE_GUIDING_PROTECTS:
            with self.subTest(protect=protect):
                conn, _cur, executed = _c1b_recording_conn(Base.ACTIVE.value, protect)
                with (
                    patch.object(confession, "_refuse_under_freeze"),
                    patch.object(confession, "compose_notice", return_value=NOTICE) as mock_compose,
                    patch.object(confession, "record_approval") as mock_approve,
                ):
                    with self.assertRaises(ValueError) as caught:
                        confession.compose_and_approve_confession(
                            conn,
                            tenant_id=TENANT,
                            card_id=CARD,
                            confession_snapshot_id=SNAPSHOT,
                            approver_ref=APPROVER,
                            reason="the stair lamp was out",
                            authorizer=SELECTOR,
                            expiry=WINDOW,
                        )
                msg = str(caught.exception)
                self.assertIn(CARD, msg)
                self.assertIn("'active'", msg)
                self.assertIn(f"'{protect}'", msg)
                self.assertFalse(
                    any("INSERT INTO spine.audiences" in q for q in executed),
                    f"manual INSERT into spine.audiences ran for (active, {protect!r})",
                )
                mock_compose.assert_not_called()
                mock_approve.assert_not_called()

    def test_c1c_refuses_active_pre_guiding_before_mint_and_unlocks_lease(self):
        """Both authorize_confession_send and authorize_confession_send_record
        must refuse (active, none|impact_assessing|impact_estimated) BEFORE
        mint_correction_audience (C1a), compose_and_approve_confession (C1b),
        or outbox arming, and still release the advisory lock."""
        for fn_name, fn in (
            ("authorize_confession_send", confession.authorize_confession_send),
            ("authorize_confession_send_record", confession.authorize_confession_send_record),
        ):
            for protect in PRE_GUIDING_PROTECTS:
                with self.subTest(entrypoint=fn_name, protect=protect):
                    conn, _cur, executed = _c1c_recording_conn(Base.ACTIVE.value, protect)
                    with (
                        patch.object(confession, "_refuse_under_freeze"),
                        patch.object(
                            confession, "mint_correction_audience", return_value=SNAPSHOT
                        ) as mock_mint,
                        patch.object(
                            confession, "compose_and_approve_confession", return_value=NOTICE
                        ) as mock_c1b,
                    ):
                        with self.assertRaises(ValueError) as caught:
                            fn(
                                conn,
                                tenant_id=TENANT,
                                card_id=CARD,
                                correction_event_id=CORRECTION,
                                expiry=WINDOW,
                                authorizer=SELECTOR,
                            )
                    msg = str(caught.exception)
                    self.assertIn("'active'", msg)
                    self.assertIn(f"'{protect}'", msg)
                    mock_mint.assert_not_called()
                    mock_c1b.assert_not_called()
                    self.assertFalse(
                        any("INSERT INTO spine.outbox" in q for q in executed),
                        "outbox must not be armed on refused pre-guiding card",
                    )
                    self.assertTrue(
                        any("pg_advisory_unlock" in q for q in executed),
                        "confession lease advisory lock must be released on refusal",
                    )

    def test_console_route_returns_409_on_active_pre_guiding_without_mint(self):
        """Through POST /api/console/cards/{card_id}/confessions, an active
        pre-guiding card returns HTTP 409 and never reaches C1a mint."""
        conn = MagicMock(autocommit=True)
        conn.info.transaction_status = pq.TransactionStatus.IDLE
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [
            # Route pre-check: assert_session_tenant + shield-seat check + card existence check
            (TENANT,),
            (TENANT,),
            (False,),
            (1,),
            # C1c pre-lock assert_session_tenant
            (TENANT,),
            # C1c post-lock assert_session_tenant
            (TENANT,),
            # C1c correction.issued event lookup
            (
                "correction.issued",
                "human",
                APPROVER,
                {
                    "harmed_recipients": ["member-fictional-1"],
                    "corrects_notice_id": CORRECTED_NOTICE,
                    "reason": "the stair lamp was out",
                },
                CARD,
            ),
            # C1c SELECT base, protect FROM spine.cards
            (Base.ACTIVE.value, Protect.IMPACT_ASSESSING.value),
            # finally: pg_advisory_unlock
            (True,),
        ]
        cur.fetchall.return_value = []

        shield_conn = MagicMock()
        shield_conn.info = None
        shield_cur = shield_conn.cursor.return_value.__enter__.return_value
        shield_cur.fetchone.side_effect = lambda: (
            (False,)
            if (shield_cur.execute.call_args
                and "FROM spine.operator_roles" in shield_cur.execute.call_args.args[0])
            else (TENANT,)
        )

        with (
            patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
            patch.object(console_api, "_conn", return_value=nullcontext(conn)),
            patch.object(console_api, "_shield_conn", return_value=nullcontext(shield_conn)),
            patch.object(
                session,
                "_verify_token",
                return_value={
                    "op": SELECTOR["operator_id"],
                    "tid": TENANT,
                    "sid": "00000000-0000-4000-8000-000000000008",
                },
            ),
            patch.object(session, "_session_is_open", return_value=True),
            patch.object(
                session,
                "_resolve_operator",
                return_value=session.WitnessedOperator(
                    **SELECTOR,
                    tenant_id=TENANT,
                    display_name="Fictional operations seat",
                    campus="example.edu",
                ),
            ),
            patch.object(confession, "_refuse_under_freeze"),
            patch.object(
                confession, "mint_correction_audience", return_value=SNAPSHOT
            ) as mock_mint,
            patch.object(
                confession, "compose_and_approve_confession", return_value=NOTICE
            ) as mock_c1b,
            TestClient(app, raise_server_exceptions=False) as client,
        ):
            response = client.post(
                f"/api/console/cards/{CARD}/confessions",
                json={
                    "correction_event_id": CORRECTION,
                    "expiry": WINDOW.isoformat(),
                },
                headers={"cookie": f"{session.SESSION_COOKIE}=fictional-session"},
            )

        self.assertEqual(response.status_code, 409, response.text)
        detail = response.json()["detail"]
        self.assertIn("'active'", detail)
        self.assertIn("'impact_assessing'", detail)
        mock_mint.assert_not_called()
        mock_c1b.assert_not_called()

    def test_refuse_off_span_matches_statespec_audience_added_on_active_and_preserves_controls(self):
        """On Base.ACTIVE, _refuse_off_span allows exactly the Protect values
        that statespec's audience_added guard admits, while preserving the
        triaged fixture ceiling, reopened_for_correction, and existing off-span
        / terminal refusals."""
        audience_added = next(a for a in actions() if a.name == "audience_added")
        for protect in Protect:
            state = CardState(base=Base.ACTIVE, protect=protect)
            guard_allows = audience_added.guard(state)
            with self.subTest(active_protect=protect.value, guard_allows=guard_allows):
                if guard_allows:
                    confession._refuse_off_span(CARD, Base.ACTIVE.value, protect.value)
                else:
                    with self.assertRaises(ValueError):
                        confession._refuse_off_span(CARD, Base.ACTIVE.value, protect.value)

        # Controls: preserved allowed states
        confession._refuse_off_span(CARD, Base.TRIAGED.value, Protect.NONE.value)
        confession._refuse_off_span(
            CARD, Base.REOPENED_FOR_CORRECTION.value, Protect.PROTECT_COMPLETE.value
        )

        # Controls: preserved off-span and terminal refusals still name reopen_for_correction
        for base, protect in (
            (Base.RESOLVED_PENDING_PROOF.value, Protect.PROTECT_COMPLETE.value),
            (Base.CLOSED_NOT_CAMPUS.value, Protect.GUIDING.value),
            (Base.RESOLVED.value, Protect.PROTECT_COMPLETE.value),
        ):
            with self.subTest(off_span=(base, protect)):
                with self.assertRaises(ValueError) as caught:
                    confession._refuse_off_span(CARD, base, protect)
                self.assertIn("reopen_for_correction", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
