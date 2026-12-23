"""Red-first zero-DB witnesses for Batch 53C (#3156, #3157, #3158, #3159, #3160).

Failure modes proved without a database:
  #3156  `escalation.resolve_stale_task` must run `assert_session_tenant` and
         `require_active_non_shield_operator` INSIDE `conn.transaction()`
         BEFORE `require_visible_single_line(reason, ...)`, so Ruling-140
         shield seats always receive `ShieldSeatRefused` (`PermissionError`)
         and cross-tenant/unset-tenant/non-READ-COMMITTED/inactive/unknown
         sessions fail before any `reason` `ValueError`.
  #3157  `verification.attest_verification` must run `assert_session_tenant`
         and `require_active_non_shield_operator` INSIDE `conn.transaction()`
         BEFORE `_canonical_card_id(card_id)`, so Ruling-140 shield seats
         always receive `ShieldSeatRefused` (`PermissionError`) and bad
         tenancy/isolation/operator calls fail before any `card_id`
         `ValueError`.
  #3158  `escalation._sealed_answer_row_sql`, `sealed_appeal_answer_sql`, and
         `appeal_unanswered_sql` must validate exact-`str` SQL identifiers
         (`^[A-Za-z_][A-Za-z0-9_]*$`, bounded for PG's 63-byte identifier
         limit), reject equal aliases and inner-subquery alias collisions
         (`_ans`, `_ans_op`, `_ans_q`, `_ans_ev`, `{stage_alias}_q`,
         `{stage_alias}_ev`), and rewrite aliases in a single `re.sub()` pass
         with a callable replacement so sequential passes never collapse
         `_ans.tenant_id = a.tenant_id` into `s.tenant_id = s.tenant_id`.
  #3159  `paging._operational_seat_eligible_sql` enforces active non-shield
         operator eligibility (`spine.operators.active = true` AND NOT in
         `roles.SHIELD_SEATS`) across non-appeal paging cascade, escalation,
         retry, bound backup delivery, try-1 primary/backup routing (direct
         failover to eligible backup or `manual_required` when unroutable),
         and locked `_attempt_open` admission.
  #3160  `record_requests.hash_of` returns `None` and
         `consent_commands.is_stop_all` returns `False` for any non-exact
         `str` input (including `None`, `int`, `bytes`, `list`, and `str`
         subclasses) without raising `TypeError` / `AttributeError`.

Fictional data only: `+12015550181`, `+12015550182`, fictional handles.
"""
from __future__ import annotations

import pathlib
import sys
import unittest
import uuid
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import (  # noqa: E402
    consent_commands,
    escalation,
    page_delivery,
    paging,
    record_requests,
    roles,
    verification,
)

TENANT = "00000000-0000-4000-8000-000000005301"
OTHER_TENANT = "00000000-0000-4000-8000-000000005302"
CARD_ID = "11111111-1111-4111-8111-111111115301"
TASK_ID = "22222222-2222-4222-8222-222222225301"
PAGE_ID = uuid.UUID("33333333-3333-4333-8333-333333335301")

EP_PRIMARY = "+12015550181"
EP_BACKUP = "+12015550182"
VALID_REASON = "Fictional: reviewed at the operations desk."
VALID_EVIDENCE = "Fictional: tested breaker and logged reading."
VALID_CODE = "reporter_unavailable"


class _StrSub(str):
    pass


class _SpoofTokenStr(str):
    def __len__(self):
        return record_requests.TOKEN_LENGTH

    def isascii(self):
        return True

    def encode(self, encoding="utf-8", errors="strict"):
        return b"A" * record_requests.TOKEN_LENGTH


class _SpoofStopStr(str):
    def strip(self, chars=None):
        return "STOP ALL"


class _UuidSub(uuid.UUID):
    def __str__(self):
        return "SPOOFED-UUID-53C"


class _FakeCursor:
    def __init__(self, state):
        self._state = state
        self._next = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self._state["queries"].append((sql, params, self._state["tx_depth"]))
        upper = " ".join(sql.split()).upper()
        if (
            upper.startswith("INSERT INTO ")
            or upper.startswith("UPDATE ")
            or upper.startswith("DELETE ")
        ):
            self._state["writes"].append((sql, params))
        self._next = self._state["handler"](sql, params, self._state)
        return self

    def fetchone(self):
        return self._next

    def fetchall(self):
        if isinstance(self._next, tuple) and self._next and self._next[0] == "__rows__":
            return list(self._next[1])
        return list(self._next or [])


class _FakeTx:
    def __init__(self, state, conn):
        self._state = state
        self._conn = conn

    def __enter__(self):
        self._state["tx_depth"] += 1
        self._conn.info.transaction_status = TransactionStatus.INTRANS
        return self

    def __exit__(self, exc_type, exc, tb):
        self._state["tx_depth"] -= 1
        if self._state["tx_depth"] == 0:
            self._conn.info.transaction_status = TransactionStatus.IDLE
        return False


class _FakeConn:
    def __init__(self, handler):
        self.closed = False
        self.autocommit = True
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.state = {
            "queries": [],
            "writes": [],
            "card_locks": [],
            "tx_depth": 0,
            "handler": handler,
        }

    def cursor(self):
        return _FakeCursor(self.state)

    def transaction(self):
        return _FakeTx(self.state, self)


def _directory_conn(
    *,
    session_tenant: str | None = TENANT,
    isolation: str = "read committed",
):
    directory = {
        "dean-rivera": {"active": True, "shield": False},
        "shield-officer": {"active": True, "shield": True},
        "shield-backup": {"active": True, "shield": True},
        "fictional-retired": {"active": False, "shield": False},
    }

    def handler(sql, params, state):
        compact = " ".join(sql.split())
        upper = compact.upper()
        if compact == "SELECT spine.current_tenant()":
            return (session_tenant,)
        if upper == "SHOW TRANSACTION_ISOLATION":
            return (isolation,)
        if "LOCK TABLE SPINE.OPERATOR_ROLES IN SHARE MODE" in upper:
            return None
        if "FROM SPINE.OPERATOR_ROLES" in upper and "SHIELD_OFFICER" in upper:
            handle = params["h"]
            entry = directory.get(handle)
            return (bool(entry and entry["shield"]),)
        if "FROM SPINE.OPERATORS" in upper:
            handle = params["h"]
            entry = directory.get(handle)
            return None if entry is None else (entry["active"],)
        if compact.startswith("SELECT base, resolve FROM spine.cards"):
            state["card_locks"].append(params)
            return ("active", "work_done")
        if compact.startswith("UPDATE spine.escalation_tasks"):
            return (CARD_ID,)
        raise AssertionError(f"Unexpected SQL: {compact}")

    return _FakeConn(handler)


class Issue3156ResolveStaleOrderingTest(unittest.TestCase):
    """#3156: tenancy + Ruling-140 shield guard run BEFORE reason validation."""

    BAD_REASONS = (
        ("empty", ""),
        ("spaces", "   "),
        ("zwsp", "\u200b"),
        ("newline", "ok\nline"),
        ("bidi_rlo", "ok\u202ereversed"),
        ("surrogate", "ok\ud800tail"),
        ("none", None),
        ("int", 123),
        ("subclass", _StrSub(VALID_REASON)),
    )

    def test_shield_seats_get_shield_refused_before_reason_validation(self):
        for seat in ("shield-officer", "shield-backup"):
            for label, bad_reason in self.BAD_REASONS:
                with self.subTest(seat=seat, reason=label):
                    conn = _directory_conn()
                    with self.assertRaises(roles.ShieldSeatRefused):
                        escalation.resolve_stale_task(
                            conn,
                            tenant_id=TENANT,
                            task_id=TASK_ID,
                            actor_ref=seat,
                            reason=bad_reason,
                        )
                    self.assertEqual(conn.state["writes"], [])

    def test_unset_and_cross_tenant_fail_tenancy_before_reason_validation(self):
        for bad_tenant in (None, OTHER_TENANT):
            for label, bad_reason in (("empty", ""), ("none", None), ("newline", "a\nb")):
                with self.subTest(session_tenant=bad_tenant, reason=label):
                    conn = _directory_conn(session_tenant=bad_tenant)
                    with self.assertRaises(ValueError) as caught:
                        escalation.resolve_stale_task(
                            conn,
                            tenant_id=TENANT,
                            task_id=TASK_ID,
                            actor_ref="dean-rivera",
                            reason=bad_reason,
                        )
                    msg = str(caught.exception).lower()
                    self.assertNotIn("recorded reason", msg)
                    self.assertNotIn("single", msg)
                    self.assertTrue(
                        "tenant" in msg or "campus" in msg or "session" in msg,
                        msg,
                    )
                    self.assertEqual(conn.state["writes"], [])

    def test_non_read_committed_and_inactive_fail_before_reason_validation(self):
        conn_iso = _directory_conn(isolation="repeatable read")
        with self.assertRaises(ValueError) as caught:
            escalation.resolve_stale_task(
                conn_iso,
                tenant_id=TENANT,
                task_id=TASK_ID,
                actor_ref="dean-rivera",
                reason="",
            )
        self.assertIn("READ COMMITTED", str(caught.exception))
        self.assertEqual(conn_iso.state["writes"], [])

        for bad_op in ("fictional-retired", "fictional-ghost"):
            with self.subTest(actor=bad_op):
                conn_op = _directory_conn()
                with self.assertRaises(ValueError) as caught:
                    escalation.resolve_stale_task(
                        conn_op,
                        tenant_id=TENANT,
                        task_id=TASK_ID,
                        actor_ref=bad_op,
                        reason="",
                    )
                self.assertIn("spine.operators", str(caught.exception))
                self.assertEqual(conn_op.state["writes"], [])

    def test_active_non_shield_still_fails_invalid_reason_before_update(self):
        for label, bad_reason in self.BAD_REASONS:
            with self.subTest(reason=label):
                conn = _directory_conn()
                with self.assertRaises(ValueError):
                    escalation.resolve_stale_task(
                        conn,
                        tenant_id=TENANT,
                        task_id=TASK_ID,
                        actor_ref="dean-rivera",
                        reason=bad_reason,
                    )
                self.assertEqual(conn.state["writes"], [])


class Issue3157AttestVerificationOrderingTest(unittest.TestCase):
    """#3157: tenancy + Ruling-140 shield guard run BEFORE card_id validation."""

    BAD_CARD_IDS = (
        ("empty", ""),
        ("malformed", "not-a-uuid-sentinel"),
        ("urn", f"urn:uuid:{CARD_ID}"),
        ("trailing_newline", f"{CARD_ID}\n"),
        ("none", None),
        ("int", 999),
        ("str_subclass", _StrSub(CARD_ID)),
        ("uuid_subclass", _UuidSub(CARD_ID)),
    )

    def test_shield_seats_get_shield_refused_before_card_id_validation(self):
        for seat in ("shield-officer", "shield-backup"):
            for label, bad_id in self.BAD_CARD_IDS:
                with self.subTest(seat=seat, card_id=label):
                    conn = _directory_conn()
                    with mock.patch("packages.spine.verification.commit_action") as m_commit:
                        with self.assertRaises(roles.ShieldSeatRefused):
                            verification.attest_verification(
                                conn,
                                tenant_id=TENANT,
                                card_id=bad_id,
                                actor_ref=seat,
                                reason_code=VALID_CODE,
                                evidence=VALID_EVIDENCE,
                            )
                    self.assertEqual(conn.state["writes"], [])
                    self.assertEqual(conn.state["card_locks"], [])
                    m_commit.assert_not_called()

    def test_unset_and_cross_tenant_fail_tenancy_before_card_id_validation(self):
        for bad_tenant in (None, OTHER_TENANT):
            for label, bad_id in (("empty", ""), ("malformed", "bad-card"), ("none", None)):
                with self.subTest(session_tenant=bad_tenant, card_id=label):
                    conn = _directory_conn(session_tenant=bad_tenant)
                    with self.assertRaises(ValueError) as caught:
                        verification.attest_verification(
                            conn,
                            tenant_id=TENANT,
                            card_id=bad_id,
                            actor_ref="dean-rivera",
                            reason_code=VALID_CODE,
                            evidence=VALID_EVIDENCE,
                        )
                    msg = str(caught.exception).lower()
                    self.assertNotIn("card_id", msg)
                    self.assertTrue(
                        "tenant" in msg or "campus" in msg or "session" in msg,
                        msg,
                    )
                    self.assertEqual(conn.state["writes"], [])
                    self.assertEqual(conn.state["card_locks"], [])

    def test_non_read_committed_and_inactive_fail_before_card_id_validation(self):
        conn_iso = _directory_conn(isolation="serializable")
        with self.assertRaises(ValueError) as caught:
            verification.attest_verification(
                conn_iso,
                tenant_id=TENANT,
                card_id="bad-card",
                actor_ref="dean-rivera",
                reason_code=VALID_CODE,
                evidence=VALID_EVIDENCE,
            )
        self.assertIn("READ COMMITTED", str(caught.exception))
        self.assertEqual(conn_iso.state["card_locks"], [])

        for bad_op in ("fictional-retired", "fictional-ghost"):
            with self.subTest(actor=bad_op):
                conn_op = _directory_conn()
                with self.assertRaises(ValueError) as caught:
                    verification.attest_verification(
                        conn_op,
                        tenant_id=TENANT,
                        card_id="bad-card",
                        actor_ref=bad_op,
                        reason_code=VALID_CODE,
                        evidence=VALID_EVIDENCE,
                    )
                self.assertIn("spine.operators", str(caught.exception))
                self.assertEqual(conn_op.state["card_locks"], [])

    def test_active_non_shield_still_fails_bad_card_id_before_card_lock(self):
        for label, bad_id in self.BAD_CARD_IDS:
            with self.subTest(card_id=label):
                conn = _directory_conn()
                with self.assertRaises(ValueError) as caught:
                    verification.attest_verification(
                        conn,
                        tenant_id=TENANT,
                        card_id=bad_id,
                        actor_ref="dean-rivera",
                        reason_code=VALID_CODE,
                        evidence=VALID_EVIDENCE,
                    )
                self.assertIn("card_id must be a valid UUID", str(caught.exception))
                self.assertNotIn("not-a-uuid-sentinel", str(caught.exception))
                self.assertEqual(conn.state["card_locks"], [])
                self.assertEqual(conn.state["writes"], [])


class Issue3158AliasValidationAndRewriteTest(unittest.TestCase):
    """#3158: strict alias validation, collision rejection, single-pass rewrite."""

    INVALID_ALIASES = (
        ("none", None),
        ("int", 42),
        ("bytes", b"ap"),
        ("list", ["ap"]),
        ("str_subclass", _StrSub("ap")),
        ("empty", ""),
        ("leading_digit", "1a"),
        ("space", "a b"),
        ("hyphen", "a-b"),
        ("dot", "a.b"),
        ("newline", "a\n"),
        ("sql_injection", "a OR 1=1 --"),
        ("backref", r"\1"),
        ("named_backref", r"\g<0>"),
        ("non_ascii", "á"),
        ("too_long_64", "a" * 64),
    )

    def test_rejects_invalid_and_non_str_aliases_across_all_three_helpers(self):
        for label, bad in self.INVALID_ALIASES:
            with self.subTest(alias=label):
                with self.assertRaises(ValueError):
                    escalation.sealed_appeal_answer_sql(bad)
                with self.assertRaises(ValueError):
                    escalation.appeal_unanswered_sql(bad)
                with self.assertRaises(ValueError):
                    escalation._sealed_answer_row_sql(bad, "s")
                with self.assertRaises(ValueError):
                    escalation._sealed_answer_row_sql("ap", bad)

        # stage_alias > 60 chars would exceed PG's 63-byte identifier limit once `_ev` is appended.
        with self.assertRaises(ValueError):
            escalation._sealed_answer_row_sql("ap", "s" * 61)

    def test_rejects_equal_aliases_and_inner_subquery_collisions(self):
        for same_a, same_s in (
            ("a", "a"),
            ("s", "s"),
            ("_ans", "_ans"),
            ("ap", "ap"),
            ("S", "s"),
            ("Ap", "aP"),
        ):
            with self.subTest(equal=(same_a, same_s)):
                with self.assertRaises(ValueError):
                    escalation._sealed_answer_row_sql(same_a, same_s)

        for inner in ("_ans", "_ans_op", "_ans_q", "_ans_ev", "_ANS", "_Ans_Op", "_ANS_Q", "_ANS_EV"):
            with self.subTest(sealed_inner=inner):
                with self.assertRaises(ValueError):
                    escalation.sealed_appeal_answer_sql(inner)
                with self.assertRaises(ValueError):
                    escalation.appeal_unanswered_sql(inner)

        for ap_alias, st_alias in (
            ("_ans_q", "_ans"),
            ("_ans_ev", "_ans"),
            ("s_q", "s"),
            ("s_ev", "s"),
            ("S_Q", "s"),
            ("S_EV", "s"),
            ("a_q", "a"),
            ("a_ev", "a"),
        ):
            with self.subTest(row_collision=(ap_alias, st_alias)):
                with self.assertRaises(ValueError):
                    escalation._sealed_answer_row_sql(ap_alias, st_alias)

    def test_single_pass_rewrite_never_collapses_overlapping_aliases(self):
        # Sequential re.sub previously turned `_ans.tenant_id = a.tenant_id`
        # into `s.tenant_id = s.tenant_id` when appeal_alias="_ans", stage_alias="s".
        swapped = escalation._sealed_answer_row_sql("_ans", "s")
        self.assertIn("s.tenant_id = _ans.tenant_id", swapped)
        self.assertNotIn("s.tenant_id = s.tenant_id", swapped)
        self.assertIn("FROM spine.staging_quarantine s_q", swapped)
        self.assertIn("s_q.tenant_id = s.tenant_id", swapped)
        self.assertIn("FROM spine.events s_ev", swapped)
        self.assertIn("s_ev.tenant_id = s.tenant_id", swapped)
        self.assertIn("s_ev.actor_ref = _ans.answered_by", swapped)

        # Swapping `a` into stage_alias also rewrites cleanly in one pass.
        swapped_a = escalation._sealed_answer_row_sql("ap", "a")
        self.assertIn("a.tenant_id = ap.tenant_id", swapped_a)
        self.assertNotIn("a.tenant_id = a.tenant_id", swapped_a)
        self.assertIn("FROM spine.staging_quarantine a_q", swapped_a)
        self.assertIn("FROM spine.events a_ev", swapped_a)

        # Standard aliases still rewrite identically.
        std = escalation.sealed_appeal_answer_sql("ap")
        self.assertIn("ap.state = 'answered'", std)
        self.assertIn("_ans_op.tenant_id = ap.tenant_id", std)
        self.assertIn("_ans.tenant_id = ap.tenant_id", std)
        self.assertEqual(
            escalation.appeal_unanswered_sql("ap"),
            "(NOT " + std + ")",
        )


class Issue3159OperationalSeatEligibilityTest(unittest.TestCase):
    """#3159: non-appeal paging/delivery enforces active non-shield seats."""

    def test_operational_seat_eligible_sql_checks_active_operator_and_shield_roles(self):
        pred = paging._operational_seat_eligible_sql("r.seat_ref")
        self.assertIn("FROM spine.operators o", pred)
        self.assertIn("o.tenant_id = %(t)s", pred)
        self.assertIn("o.handle = r.seat_ref", pred)
        self.assertIn("o.active", pred)
        self.assertIn("spine.operator_roles", pred)
        self.assertIn("'shield_officer', 'shield_backup'", pred)
        self.assertIn("r.seat_ref NOT IN", pred)

        # Appeal predicate still extends operational eligibility with contested check.
        appeal_pred = paging._appeal_seat_eligible_sql("r.seat_ref", "p.subject_id")
        self.assertIn(pred, appeal_pred)
        self.assertIn("FROM spine.appeals ap", appeal_pred)

    def test_cascade_non_appeal_enforces_operational_eligibility_and_backup_exclusion(self):
        seen = []

        def handler(sql, params, state):
            seen.append((" ".join(sql.split()), params))
            return None

        conn = _FakeConn(handler)
        with conn.cursor() as cur:
            res = paging._cascade(
                cur,
                TENANT,
                subject_kind="escalation_task",
                subject_id=TASK_ID,
                page_id=PAGE_ID,
            )
        self.assertEqual(res, "none_configured")
        self.assertEqual(len(seen), 1)
        sql, params = seen[0]
        self.assertIn("FROM spine.operators o", sql)
        self.assertIn("o.active", sql)
        self.assertIn("spine.operator_roles", sql)
        self.assertIn("'shield_officer', 'shield_backup'", sql)
        self.assertIn("FROM spine.page_delivery_attempts a", sql)
        self.assertIn("a.slot = 'backup'", sql)
        self.assertEqual(params["t"], TENANT)
        self.assertEqual(params["page_id"], PAGE_ID)

    def test_escalate_one_non_appeal_enforces_operational_eligibility_and_falls_to_manual(self):
        queries = []
        inserts = []

        def handler(sql, params, state):
            compact = " ".join(sql.split())
            queries.append((compact, params))
            if compact == "SELECT spine.current_tenant()":
                return (TENANT,)
            if compact in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                return ("read committed",)
            if compact.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
                return ("escalation_task", TASK_ID, None, None, None)
            if compact.startswith("SELECT acked_at, stale_sealed_at FROM spine.pages"):
                return (None, "2026-12-15T00:00:00+00:00")
            if compact.startswith("SELECT o.operator_id FROM spine.operators o") or compact == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                return None
            if compact.startswith("SELECT r.revision, r.endpoint FROM spine.pages p"):
                # Departed or shield backup -> no eligible backup row returned.
                return None
            if compact.startswith("SELECT s.payload->>'cascade' FROM spine.event_staging"):
                return ("__rows__", [("backup",)])
            if compact.startswith("INSERT INTO spine.page_deliveries"):
                inserts.append((compact, params))
                return (PAGE_ID,)
            raise AssertionError(f"Unexpected SQL: {compact}")

        conn = _FakeConn(handler)
        with conn.cursor() as cur:
            outcome = page_delivery._escalate_one(cur, TENANT, PAGE_ID)

        self.assertEqual(outcome, "manual")
        backup_selects = [
            q for q, _ in queries
            if q.startswith("SELECT r.revision, r.endpoint FROM spine.pages p")
        ]
        self.assertEqual(len(backup_selects), 1)
        self.assertIn("FROM spine.operators o", backup_selects[0])
        self.assertIn("o.active", backup_selects[0])
        self.assertIn("'shield_officer', 'shield_backup'", backup_selects[0])
        self.assertEqual(len(inserts), 1)
        self.assertIn("'manual_required'", inserts[0][0])

    def test_deliver_due_non_appeal_sql_and_routing_for_ineligible_primary_and_backup(self):
        class _RecordingWire:
            wire = "fake"

            def __init__(self):
                self.sent = []

            def send(self, *, endpoint, body, client_ref):
                self.sent.append((endpoint, body, client_ref))
                return "SM-53c-ok-1"

        # Case 1: primary ineligible, backup eligible -> routes try 1 directly to backup.
        seen_sqls = []
        attempt_calls = []

        def handler_backup_failover(sql, params, state):
            compact = " ".join(sql.split())
            seen_sqls.append(compact)
            if compact.upper().startswith("SET TRANSACTION "):
                return None
            if compact == "SELECT spine.current_tenant()":
                return (TENANT,)
            if compact in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                return ("read committed",)
            if "r.slot = d.backup_slot" in compact:
                return ("__rows__", [])
            if compact.startswith("SELECT a.attempt_id FROM spine.page_delivery_attempts"):
                return ("__rows__", [])
            if compact.startswith("SELECT a.page_id, a.slot, a.roster_revision"):
                return ("__rows__", [])
            if compact.startswith("SELECT d.page_id, d.roster_revision, r.endpoint"):
                return ("__rows__", [])
            if compact.startswith("SELECT r.revision, r.seat_ref, r.endpoint"):
                return (1, "departed-primary", EP_PRIMARY)
            if compact.startswith("SELECT r.seat_ref, r.endpoint"):
                return ("active-backup", EP_BACKUP)
            if compact.startswith("SELECT p.page_id, p.subject_kind, p.contact_ref"):
                return ("__rows__", [(PAGE_ID, "escalation_task", "departed-primary", None, False, True)])
            raise AssertionError(f"Unexpected SQL: {compact}")

        conn1 = _FakeConn(handler_backup_failover)
        wire1 = _RecordingWire()
        with mock.patch.object(page_delivery, "send_frozen", return_value=(False, False)), \
                mock.patch.object(
                    page_delivery,
                    "_attempt",
                    side_effect=lambda *a, **kw: attempt_calls.append(kw),
                ):
            page_delivery.deliver_due(conn1, tenant_id=TENANT, wire=wire1)

        self.assertEqual(len(attempt_calls), 1)
        self.assertEqual(attempt_calls[0]["slot"], "backup")
        self.assertEqual(attempt_calls[0]["endpoint"], EP_BACKUP)

        # Verify all three _deliver_due SQL queries remove the non-appeal TRUE bypass.
        retry_sql = next(s for s in seen_sqls if "SELECT a.page_id, a.slot, a.roster_revision" in s)
        bound_backup_sql = next(s for s in seen_sqls if "SELECT d.page_id, d.roster_revision, r.endpoint" in s)
        try1_sql = next(s for s in seen_sqls if "SELECT p.page_id, p.subject_kind, p.contact_ref" in s)

        for label, q in (("retry", retry_sql), ("bound_backup", bound_backup_sql)):
            with self.subTest(query=label):
                self.assertNotIn("p.subject_kind <> %(appeal_kind)s OR", q)
                self.assertIn("ELSE (EXISTS (SELECT 1 FROM spine.operators o", q)
                self.assertIn("'shield_officer', 'shield_backup'", q)

        self.assertNotIn("ELSE TRUE END", try1_sql)
        self.assertNotIn("ELSE FALSE END", try1_sql)
        self.assertEqual(try1_sql.count("ELSE (EXISTS (SELECT 1 FROM spine.operators o"), 2)

        # Case 2: neither primary nor backup eligible -> zero SMS, moves to manual_required.
        manual_calls = []

        def handler_unroutable(sql, params, state):
            compact = " ".join(sql.split())
            if compact.upper().startswith("SET TRANSACTION "):
                return None
            if "r.slot = d.backup_slot" in compact:
                return ("__rows__", [])
            if compact.startswith("SELECT a.attempt_id FROM spine.page_delivery_attempts"):
                return ("__rows__", [])
            if compact.startswith("SELECT a.page_id, a.slot, a.roster_revision"):
                return ("__rows__", [])
            if compact.startswith("SELECT d.page_id, d.roster_revision, r.endpoint"):
                return ("__rows__", [])
            if compact.startswith("SELECT r.revision, r.seat_ref, r.endpoint"):
                return (1, "shield-officer", EP_PRIMARY)
            if compact.startswith("SELECT r.seat_ref, r.endpoint"):
                return ("departed-backup", EP_BACKUP)
            if compact.startswith("SELECT p.page_id, p.subject_kind, p.contact_ref"):
                return ("__rows__", [(PAGE_ID, "escalation_task", "shield-officer", None, False, False)])
            if compact == "SELECT spine.current_tenant()":
                return (TENANT,)
            if compact in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                return ("read committed",)
            if compact.startswith("SELECT acked_at, stale_sealed_at FROM spine.pages"):
                return (None, None)
            if compact.startswith("INSERT INTO spine.page_deliveries"):
                manual_calls.append(compact)
                return (PAGE_ID,)
            raise AssertionError(f"Unexpected SQL: {compact}")

        conn2 = _FakeConn(handler_unroutable)
        wire2 = _RecordingWire()
        with mock.patch.object(page_delivery, "send_frozen", return_value=(False, False)):
            out2 = page_delivery.deliver_due(conn2, tenant_id=TENANT, wire=wire2)

        self.assertEqual(wire2.sent, [])
        self.assertEqual(out2["sent"], 0)
        self.assertEqual(out2["manual"], 1)
        self.assertEqual(len(manual_calls), 1)
        self.assertIn("'manual_required'", manual_calls[0])

    def test_attempt_open_enforces_operational_eligibility_for_non_appeal_pages(self):
        seen_insert = []

        class _OpenWire:
            def send(self):
                raise AssertionError("wire.send must not run when attempt INSERT refuses")

            def close(self):
                pass

        def handler(sql, params, state):
            compact = " ".join(sql.split())
            if compact in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                return ("read committed",)
            if compact.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
                return ("escalation_task", TASK_ID, None, None, None)
            if compact.startswith("SELECT acked_at, stale_sealed_at FROM spine.pages"):
                return (None, None)
            if compact.startswith("SELECT o.operator_id FROM spine.operators o") or compact == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                return None
            if compact.startswith("INSERT INTO spine.page_delivery_attempts"):
                seen_insert.append(compact)
                return None  # refused by seat eligibility gate
            raise AssertionError(f"Unexpected SQL: {compact}")

        conn = _FakeConn(handler)
        out = page_delivery._counts()
        with mock.patch.object(page_delivery, "send_frozen", return_value=(False, False)):
            page_delivery._attempt_open(
                conn,
                out,
                tenant_id=TENANT,
                wire_open=_OpenWire(),
                wire_name="fake",
                page_id=PAGE_ID,
                slot="primary",
                try_no=1,
                revision=1,
                client_ref=uuid.uuid4(),
                attempt_id=uuid.uuid4(),
                lease_token=uuid.uuid4(),
                judgment=page_delivery.Judgment(),
                opened_for=0.0,
                refusal=None,
            )

        self.assertEqual(len(seen_insert), 1)
        self.assertNotIn("p.subject_kind <> %(appeal_kind)s OR", seen_insert[0])
        self.assertIn("ELSE (EXISTS (SELECT 1 FROM spine.operators o", seen_insert[0])
        self.assertEqual(out["sent"], 0)


class Issue3160ExactStrGuardsTest(unittest.TestCase):
    """#3160: `hash_of` and `is_stop_all` guard against non-exact `str` inputs."""

    def test_hash_of_returns_none_for_non_exact_str_and_hashes_valid_token(self):
        token, expected = record_requests.new_token()
        self.assertEqual(record_requests.hash_of(token), expected)
        self.assertIsNone(record_requests.hash_of("too-short"))
        self.assertIsNone(record_requests.hash_of("é" * record_requests.TOKEN_LENGTH))

        bad_inputs = (
            ("none", None),
            ("int", 123),
            ("float", 1.5),
            ("bytes", token.encode("ascii")),
            ("bytearray", bytearray(token.encode("ascii"))),
            ("list", list(token)),
            ("dict", {"token": token}),
            ("str_subclass", _StrSub(token)),
            ("spoof_str_subclass", _SpoofTokenStr("short")),
        )
        for label, bad in bad_inputs:
            with self.subTest(token=label):
                self.assertIsNone(record_requests.hash_of(bad))

    def test_is_stop_all_returns_false_for_non_exact_str_and_keeps_valid_forms(self):
        for good in ("STOP ALL", "  stop\t all!! ", "Stop\u00a0All.", "stop\r\nall!"):
            with self.subTest(good=repr(good)):
                self.assertTrue(consent_commands.is_stop_all(good))
        for report in ("", "STOP", "please stop all leaks in hall", "STOP ALL NOW"):
            with self.subTest(report=repr(report)):
                self.assertFalse(consent_commands.is_stop_all(report))

        bad_inputs = (
            ("none", None),
            ("int", 123),
            ("bytes", b"STOP ALL"),
            ("bytearray", bytearray(b"STOP ALL")),
            ("list", ["STOP", "ALL"]),
            ("dict", {"body": "STOP ALL"}),
            ("str_subclass", _StrSub("STOP ALL")),
            ("spoof_str_subclass", _SpoofStopStr("ignored")),
        )
        for label, bad in bad_inputs:
            with self.subTest(body=label):
                self.assertFalse(consent_commands.is_stop_all(bad))


if __name__ == "__main__":
    unittest.main()
