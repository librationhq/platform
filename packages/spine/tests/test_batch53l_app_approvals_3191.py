"""Batch 53L ([P1] #3191) — Zero-DB regression witnesses for `spine.approvals`
joins in `packages/spine/api/app.py` (`notice_page` and `_NOTICE_WORDS`).

Failure modes proven red-first before the fix:
  * F1 (Cross-card approval leak on `GET /n/{token}` and `_notice_words`):
    `notice_page` and `_NOTICE_WORDS` previously joined `spine.approvals a` on
    `a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id` without
    `AND a.card_id = n.card_id`. A notice whose `approval_id` points to a
    same-tenant approval belonging to a DIFFERENT card falsely rendered
    `"Approved by <other card approver>"` on the public notice page, and when
    the two notices shared template/instruction columns, `verified_signed_words`
    also rendered the other card's signed words.
  * F2 (Ride-back approval leak on `GET /n/{token}` and `_notice_words`):
    `ride_back.approve` stores reporter check-in approvals in `spine.approvals`
    on the SAME card with `artifact ? 'ride_back'`. Without
    `AND NOT (a.artifact ? 'ride_back')`, both `notice_page` and `_NOTICE_WORDS`
    matched a same-card ride-back approval: `notice_page` displayed the
    ride-back approver as the notice's approver, `_notice_words` classified a
    pure ride-back artifact as `(legacy)` instead of `(no_approval)`, and a
    hybrid artifact carrying `'ride_back'` + signed fields could even render words.
  * F3 (No sibling `spine.approvals` join missed in `packages/spine/api/app.py`):
    Every `JOIN spine.approvals` across `packages/spine/api/app.py` must enforce
    `a.card_id = n.card_id` and `NOT (a.artifact ? 'ride_back')`.
  * Positive controls:
    - A valid same-card, non-ride-back notice approval still displays its
      approver and verified signed words on `GET /n/{token}` and `_notice_words`.
    - An unapproved (`approval_id = NULL`) notice and a corrected notice with a
      cross-card or ride-back approval still render HTTP 200 cleanly (`LEFT JOIN`
      preserves the notice row).

Zero-DB (imports no `db_util`, classified `--no-database` by `road/suite.py`).
Fictional data only (`example.edu`, synthetic UUIDs).
"""
from __future__ import annotations

import contextlib
import html
import os
import pathlib
import re
import sys
import unittest
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.notify.compose import artifact_hash  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000005311"
APP_LOG = "packages.spine.api.app"
NO_APPROVAL_LINE = (
    "This page's notice carries no recorded approval, which should not "
    "happen; nothing was sent on its authority."
)
CANNOT_DRAFT = app_mod.NOTICE_DRAFTS["cannot"]
CORRECTED_DRAFT = app_mod.NOTICE_DRAFTS["corrected"]

_APPROVAL_JOIN_RE = re.compile(
    r"LEFT\s+JOIN\s+spine\.approvals\s+(?P<alias>[a-zA-Z_]\w*)\s+ON\s+(?P<on>.+?)\s+WHERE\b",
    re.IGNORECASE | re.DOTALL,
)


def _signed_notice_artifact(
    *,
    rendered_body: str,
    instruction: str = "Use the west stair until east hall reopens.",
    extra: dict | None = None,
) -> tuple[dict, bytes]:
    art = {
        "recipient_count": 3,
        "criteria_version": "impact/v1",
        "snapshot_id": "00000000-0000-4000-8000-0000000053aa",
        "criteria_trace": {"rule": "building_occupants", "zone": "east-hall"},
        "sample": ["member-a@example.edu"],
        "sample_suppressed": False,
        "k_threshold": 5,
        "template_release": "notice-templates/v2",
        "template_id": "ordinary.urgent",
        "template_slots": {"campus": "Meridian Ridge University (synthetic)"},
        "instruction": instruction,
        "rendered_body": rendered_body,
        "link_rule": "append_url",
    }
    if extra:
        art.update(extra)
    return art, artifact_hash(art)


@dataclass
class _NoticeRow:
    tenant_id: str
    notice_id: str
    card_id: str
    owner_ref: str
    expiry: datetime
    state: str
    approval_id: str | None
    harm_correction: bool = False
    template_release: str = "notice-templates/v2"
    template_id: str = "ordinary.urgent"
    template_slots: dict | None = None
    instruction: str = "Use the west stair until east hall reopens."
    corrections: tuple[str, ...] = ()

    def __post_init__(self):
        if self.template_slots is None:
            self.template_slots = {"campus": "Meridian Ridge University (synthetic)"}


@dataclass
class _ApprovalRow:
    tenant_id: str
    approval_id: str
    card_id: str
    approver_ref: str
    approved_at: datetime
    artifact: dict
    rendering_hash: bytes


@dataclass
class _DeliveryRow:
    tenant_id: str
    delivery_id: str
    notice_id: str
    page_token: str


def _parse_approval_join_predicates(sql: str) -> tuple[bool, bool, bool, bool]:
    """Inspect the actual `LEFT JOIN spine.approvals a ON ...` SQL clause emitted
    by `app.py` and return booleans for which join predicates are enforced:
    `(checks_tenant, checks_approval_id, checks_card_id, excludes_ride_back)`."""
    m = _APPROVAL_JOIN_RE.search(sql)
    if not m:
        raise AssertionError(f"Expected LEFT JOIN spine.approvals in SQL: {sql}")
    alias = m.group("alias")
    on_clause = " ".join(m.group("on").split())
    checks_tenant = bool(
        re.search(
            rf"\b(?:{alias}\.tenant_id\s*=\s*n\.tenant_id|n\.tenant_id\s*=\s*{alias}\.tenant_id)\b",
            on_clause,
        )
    )
    checks_approval_id = bool(
        re.search(
            rf"\b(?:{alias}\.approval_id\s*=\s*n\.approval_id|n\.approval_id\s*=\s*{alias}\.approval_id)\b",
            on_clause,
        )
    )
    checks_card_id = bool(
        re.search(
            rf"\b(?:{alias}\.card_id\s*=\s*n\.card_id|n\.card_id\s*=\s*{alias}\.card_id)\b",
            on_clause,
        )
    )
    excludes_ride_back = bool(
        re.search(
            rf"\bNOT\s*\(\s*{alias}\.artifact\s*\?\s*'ride_back'\s*\)",
            on_clause,
            re.IGNORECASE,
        )
    )
    return checks_tenant, checks_approval_id, checks_card_id, excludes_ride_back


class _SqlEvalCursor:
    """In-memory cursor that genuinely evaluates `LEFT JOIN spine.approvals`
    against the predicates actually present in the executed SQL."""

    def __init__(self, conn: "_SqlEvalConn"):
        self._conn = conn
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def _join_approval(self, sql: str, notice: _NoticeRow) -> _ApprovalRow | None:
        if notice.approval_id is None:
            return None
        checks_tenant, checks_approval_id, checks_card_id, excludes_ride_back = (
            _parse_approval_join_predicates(sql)
        )
        for appr in self._conn.approvals.values():
            if checks_tenant and appr.tenant_id != notice.tenant_id:
                continue
            if checks_approval_id and appr.approval_id != notice.approval_id:
                continue
            if checks_card_id and appr.card_id != notice.card_id:
                continue
            if excludes_ride_back and isinstance(appr.artifact, dict) and "ride_back" in appr.artifact:
                continue
            return appr
        return None

    def execute(self, query, params=None):
        q = " ".join(str(query).split())
        self._conn.executed.append((q, params))

        if q.startswith("SELECT set_config('app.tenant_id'"):
            self._conn.session_tenant = params[0] if params else None
            self._row = (self._conn.session_tenant,)
            return

        if q == "SELECT spine.current_tenant()":
            self._row = (self._conn.session_tenant,)
            return

        if q.startswith("SELECT synthetic FROM spine.tenants"):
            self._row = (self._conn.synthetic,)
            return

        if "FROM spine.delivery_projections d" in q and "d.page_token = %s" in q:
            tenant_id, token = params
            delivery = next(
                (
                    d for d in self._conn.deliveries.values()
                    if d.tenant_id == tenant_id and d.page_token == token
                ),
                None,
            )
            if delivery is None:
                self._row = None
                return
            notice = self._conn.notices.get(delivery.notice_id)
            if notice is None or notice.tenant_id != delivery.tenant_id:
                self._row = None
                return
            appr = self._join_approval(q, notice)
            self._row = (
                delivery.delivery_id,
                notice.owner_ref,
                notice.expiry,
                notice.state,
                appr.approver_ref if appr else None,
                appr.approved_at if appr else None,
                notice.card_id,
            )
            return

        if q.startswith("SELECT 1 FROM spine.delivery_projections d"):
            self._row = (1,)
            return

        if "FROM spine.delivery_projections d" in q and "d.delivery_id = %s" in q:
            tenant_id, delivery_id = params
            delivery = self._conn.deliveries.get(delivery_id)
            if delivery is None or delivery.tenant_id != tenant_id:
                self._row = None
                return
            notice = self._conn.notices.get(delivery.notice_id)
            if notice is None or notice.tenant_id != delivery.tenant_id:
                self._row = None
                return
            appr = self._join_approval(q, notice)
            self._row = (
                notice.notice_id,
                notice.harm_correction,
                appr.artifact if appr else None,
                appr.rendering_hash if appr else None,
                notice.template_release,
                notice.template_id,
                notice.template_slots,
                notice.instruction,
                list(notice.corrections),
            )
            return

        if q.startswith("WITH ts AS MATERIALIZED") and "UPDATE spine.delivery_projections" in q:
            self._row = (1, datetime(2026, 8, 15, 14, 0, tzinfo=timezone.utc))
            return

        if q.startswith("INSERT INTO spine.event_staging"):
            self._row = None
            return

        raise AssertionError(f"Unexpected SQL in offline witness: {q}")

    def fetchone(self):
        return self._row


class _SqlEvalConn:
    def __init__(
        self,
        *,
        notices: list[_NoticeRow],
        approvals: list[_ApprovalRow],
        deliveries: list[_DeliveryRow],
        session_tenant: str | None = TENANT_ID,
        synthetic: bool = True,
    ):
        self.notices = {n.notice_id: n for n in notices}
        self.approvals = {a.approval_id: a for a in approvals}
        self.deliveries = {d.delivery_id: d for d in deliveries}
        self.session_tenant = session_tenant
        self.synthetic = synthetic
        self.executed: list[tuple[str, object]] = []

    def cursor(self):
        return _SqlEvalCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        yield


class Batch53LAppApprovals3191Test(unittest.TestCase):
    """Offline red-first regression witnesses for #3191 (`app.py` approval joins)."""

    def _run_notice_page(self, conn: _SqlEvalConn, token: str):
        @contextlib.contextmanager
        def _fake_conn():
            yield conn

        client = TestClient(app_mod.app, raise_server_exceptions=True)
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}),
            mock.patch.object(app_mod, "_conn", _fake_conn),
        ):
            return client.get(f"/n/{token}")

    def test_cross_card_approval_never_matches_in_notice_page_or_notice_words(self):
        """F1: An approval from card B (even with matching template/instruction
        and valid hash) must NEVER match card A's notice in either `notice_page`
        or `_NOTICE_WORDS`."""
        now = datetime.now(timezone.utc)
        expiry = now + timedelta(days=2)
        card_a = str(uuid.uuid4())
        card_b = str(uuid.uuid4())
        notice_id = str(uuid.uuid4())
        delivery_id = str(uuid.uuid4())
        token = str(uuid.uuid4())
        other_approval_id = str(uuid.uuid4())

        leaked_words = "Cross-card signed words from card B (must never leak to card A)."
        art, digest = _signed_notice_artifact(rendered_body=leaked_words)

        notice = _NoticeRow(
            tenant_id=TENANT_ID,
            notice_id=notice_id,
            card_id=card_a,
            owner_ref="ops-lead@example.edu",
            expiry=expiry,
            state="notice_active",
            approval_id=other_approval_id,
        )
        cross_card_approval = _ApprovalRow(
            tenant_id=TENANT_ID,
            approval_id=other_approval_id,
            card_id=card_b,
            approver_ref="dean-card-b@example.edu",
            approved_at=now,
            artifact=art,
            rendering_hash=digest,
        )
        delivery = _DeliveryRow(
            tenant_id=TENANT_ID,
            delivery_id=delivery_id,
            notice_id=notice_id,
            page_token=token,
        )
        conn = _SqlEvalConn(
            notices=[notice],
            approvals=[cross_card_approval],
            deliveries=[delivery],
        )

        # 1. Public entry: GET /n/{token}
        with self.assertLogs(APP_LOG, "ERROR") as logged:
            resp = self._run_notice_page(conn, token)
        self.assertEqual(resp.status_code, 200, resp.text)
        body = html.unescape(resp.text)
        self.assertNotIn("dean-card-b@example.edu", body)
        self.assertNotIn("Approved by", body)
        self.assertIn(NO_APPROVAL_LINE, body)
        self.assertNotIn(leaked_words, body)
        self.assertIn(CANNOT_DRAFT, body)
        self.assertTrue(
            any(notice_id in m and "(no_approval)" in m for m in logged.output),
            logged.output,
        )

        # 2. Direct `_notice_words(..., approved=True)` must ALSO refuse via SQL join
        with self.assertLogs(APP_LOG, "ERROR") as direct_log:
            said = app_mod._notice_words(
                conn, TENANT_ID, delivery_id, "notice_active", True
            )
        self.assertIsNone(said.words)
        self.assertEqual(said.withheld, "cannot")
        self.assertTrue(said.fictional)
        self.assertTrue(
            any(notice_id in m and "(no_approval)" in m for m in direct_log.output),
            direct_log.output,
        )

    def test_ride_back_approval_on_same_card_never_matches_in_notice_page_or_notice_words(self):
        """F2: A same-card ride-back approval (`artifact ? 'ride_back'`) must
        NEVER match in either `notice_page` or `_NOTICE_WORDS` — whether it is a
        standard ride-back artifact or a crafted hybrid carrying notice keys."""
        now = datetime.now(timezone.utc)
        expiry = now + timedelta(days=2)

        pure_rb_art = {
            "ride_back": {
                "class": "reporter_ride_back",
                "leaf": "hvac_outage",
                "report_id": str(uuid.uuid4()),
            }
        }
        hybrid_words = "Crafted hybrid ride-back words (must never render as notice)."
        hybrid_rb_art, hybrid_digest = _signed_notice_artifact(
            rendered_body=hybrid_words,
            extra={"ride_back": {"class": "reporter_ride_back", "leaf": "hvac_outage"}},
        )

        cases = (
            ("standard_ride_back", pure_rb_art, b"\xab" * 32, None),
            ("hybrid_ride_back", hybrid_rb_art, hybrid_digest, hybrid_words),
            ("null_value_ride_back_key", {"ride_back": None}, b"\xcd" * 32, None),
        )
        for label, rb_art, rb_digest, forbidden_words in cases:
            with self.subTest(case=label):
                card_id = str(uuid.uuid4())
                notice_id = str(uuid.uuid4())
                delivery_id = str(uuid.uuid4())
                token = str(uuid.uuid4())
                rb_approval_id = str(uuid.uuid4())

                notice = _NoticeRow(
                    tenant_id=TENANT_ID,
                    notice_id=notice_id,
                    card_id=card_id,
                    owner_ref="ops-lead@example.edu",
                    expiry=expiry,
                    state="notice_active",
                    approval_id=rb_approval_id,
                )
                rb_approval = _ApprovalRow(
                    tenant_id=TENANT_ID,
                    approval_id=rb_approval_id,
                    card_id=card_id,
                    approver_ref="dean-ride-back@example.edu",
                    approved_at=now,
                    artifact=rb_art,
                    rendering_hash=rb_digest,
                )
                delivery = _DeliveryRow(
                    tenant_id=TENANT_ID,
                    delivery_id=delivery_id,
                    notice_id=notice_id,
                    page_token=token,
                )
                conn = _SqlEvalConn(
                    notices=[notice],
                    approvals=[rb_approval],
                    deliveries=[delivery],
                )

                # 1. Public entry: GET /n/{token}
                with self.assertLogs(APP_LOG, "ERROR") as logged:
                    resp = self._run_notice_page(conn, token)
                self.assertEqual(resp.status_code, 200, resp.text)
                body = html.unescape(resp.text)
                self.assertNotIn("dean-ride-back@example.edu", body)
                self.assertNotIn("Approved by", body)
                self.assertIn(NO_APPROVAL_LINE, body)
                self.assertIn(CANNOT_DRAFT, body)
                if forbidden_words is not None:
                    self.assertNotIn(forbidden_words, body)
                self.assertTrue(
                    any(notice_id in m and "(no_approval)" in m for m in logged.output),
                    logged.output,
                )
                self.assertFalse(
                    any("(legacy)" in m for m in logged.output),
                    logged.output,
                )

                # 2. Direct `_notice_words(..., approved=True)` must ALSO refuse via SQL join
                with self.assertLogs(APP_LOG, "ERROR") as direct_log:
                    said = app_mod._notice_words(
                        conn, TENANT_ID, delivery_id, "notice_active", True
                    )
                self.assertIsNone(said.words)
                self.assertEqual(said.withheld, "cannot")
                self.assertTrue(said.fictional)
                self.assertTrue(
                    any(notice_id in m and "(no_approval)" in m for m in direct_log.output),
                    direct_log.output,
                )
                self.assertFalse(
                    any("(legacy)" in m for m in direct_log.output),
                    direct_log.output,
                )

    def test_valid_same_card_notice_approval_still_renders_normally(self):
        """Positive control: a valid same-card non-ride-back approval still
        renders the approver triad and verified signed words."""
        now = datetime.now(timezone.utc)
        expiry = now + timedelta(days=2)
        card_id = str(uuid.uuid4())
        notice_id = str(uuid.uuid4())
        delivery_id = str(uuid.uuid4())
        token = str(uuid.uuid4())
        approval_id = str(uuid.uuid4())

        expected_words = (
            "Campus notice about East Hall. Use the west stair until east hall reopens."
        )
        art, digest = _signed_notice_artifact(rendered_body=expected_words)

        notice = _NoticeRow(
            tenant_id=TENANT_ID,
            notice_id=notice_id,
            card_id=card_id,
            owner_ref="ops-lead@example.edu",
            expiry=expiry,
            state="notice_active",
            approval_id=approval_id,
        )
        approval = _ApprovalRow(
            tenant_id=TENANT_ID,
            approval_id=approval_id,
            card_id=card_id,
            approver_ref="dean-rivera@example.edu",
            approved_at=now,
            artifact=art,
            rendering_hash=digest,
        )
        delivery = _DeliveryRow(
            tenant_id=TENANT_ID,
            delivery_id=delivery_id,
            notice_id=notice_id,
            page_token=token,
        )
        conn = _SqlEvalConn(
            notices=[notice],
            approvals=[approval],
            deliveries=[delivery],
        )

        resp = self._run_notice_page(conn, token)
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertIn("Approved by dean-rivera@example.edu on", resp.text)
        self.assertNotIn(NO_APPROVAL_LINE, resp.text)
        self.assertIn(expected_words, resp.text)

        said = app_mod._notice_words(
            conn, TENANT_ID, delivery_id, "notice_active", True
        )
        self.assertIsNone(said.withheld)
        self.assertEqual(said.words, expected_words)
        self.assertTrue(said.fictional)

    def test_corrected_notice_with_bogus_approval_still_reports_corrected_without_approver(self):
        """Because both joins remain LEFT JOIN, a corrected notice pointing at a
        ride-back or cross-card approval still renders 200 with the corrected
        notice state and no false approver attribution."""
        now = datetime.now(timezone.utc)
        expiry = now + timedelta(days=2)
        card_id = str(uuid.uuid4())
        notice_id = str(uuid.uuid4())
        delivery_id = str(uuid.uuid4())
        token = str(uuid.uuid4())
        rb_approval_id = str(uuid.uuid4())

        notice = _NoticeRow(
            tenant_id=TENANT_ID,
            notice_id=notice_id,
            card_id=card_id,
            owner_ref="ops-lead@example.edu",
            expiry=expiry,
            state="notice_active",
            approval_id=rb_approval_id,
            corrections=(str(uuid.uuid4()),),
        )
        rb_approval = _ApprovalRow(
            tenant_id=TENANT_ID,
            approval_id=rb_approval_id,
            card_id=card_id,
            approver_ref="dean-ride-back@example.edu",
            approved_at=now,
            artifact={"ride_back": {"class": "reporter_ride_back", "leaf": "hvac_outage"}},
            rendering_hash=b"\xef" * 32,
        )
        delivery = _DeliveryRow(
            tenant_id=TENANT_ID,
            delivery_id=delivery_id,
            notice_id=notice_id,
            page_token=token,
        )
        conn = _SqlEvalConn(
            notices=[notice],
            approvals=[rb_approval],
            deliveries=[delivery],
        )

        resp = self._run_notice_page(conn, token)
        self.assertEqual(resp.status_code, 200, resp.text)
        body = html.unescape(resp.text)
        self.assertNotIn("dean-ride-back@example.edu", body)
        self.assertIn(NO_APPROVAL_LINE, body)
        self.assertIn(CORRECTED_DRAFT, body)

    def test_every_approvals_join_in_app_py_is_scoped_and_excludes_ride_back(self):
        """F3: Ensure no sibling `JOIN spine.approvals` query in `app.py` was
        overlooked."""
        app_path = pathlib.Path(app_mod.__file__)
        source = app_path.read_text(encoding="utf-8")
        join_hits = re.findall(r"JOIN\s+spine\.approvals", source, re.IGNORECASE)
        self.assertEqual(
            len(join_hits),
            2,
            f"Expected exactly 2 spine.approvals joins in app.py; update #3191 witness if more were added: {join_hits}",
        )
        checks = _parse_approval_join_predicates(app_mod._NOTICE_WORDS)
        self.assertEqual(
            checks,
            (True, True, True, True),
            f"_NOTICE_WORDS missing approval predicates: {app_mod._NOTICE_WORDS}",
        )


if __name__ == "__main__":
    unittest.main()
