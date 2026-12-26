"""Batch 53X (#3232, #3233, #3234, #3235, #3236) — zero-DB offline witnesses.

Fail-first witnesses driving every defect through public entry points:
  1. #3232 [P0] (`packages/spine/notify/correction.py`):
     - `active_correction_holds()` evaluates `spine.events`,
       `spine.event_staging`, `spine.staging_quarantine`, and `spine.notices`
       in ONE single CTE SQL statement so PostgreSQL takes one MVCC snapshot
       even under `READ COMMITTED`, eliminating the `fold_staging()` tear.
     - `active_correction_holds()` and `correction_holds()` bind
       `LEFT JOIN spine.approvals ap` with `ap.card_id = n.card_id` AND
       `NOT (COALESCE(ap.artifact, '{}'::jsonb) ? 'ride_back')`.
     - `correction_holds()` joins `approvals -> impact_snapshots` and selects
       `(n.harm_correction OR n.correction_event_id IS NOT NULL OR
       COALESCE(s.harm_correction, FALSE))` instead of trusting mutable
       `n.harm_correction` alone.
  2. #3233 [P1] (`packages/spine/notify/confession.py`):
     - Exact `type(urgency) is str` at both `URGENCY_FLOOR` checks.
     - Canonical UUID validation (`require_canonical_uuid`) on
       `confession_snapshot_id`, `card_id`, `correction_event_id`, defeating
       reflected-`__ne__` `str`-subclass bypasses.
     - Exact `type(expiry) is datetime` with `utcoffset() is not None`
       normalized into a fresh plain UTC `datetime`, defeating `datetime`
       subclasses overriding `__le__`.
  3. #3234 [P1] (`packages/spine/notify/token.py`):
     - Single-pass materialization of `policy` into exact built-in plain JSON
       types (`dict`/`list`/`str`/`int`/`float`/`bool`/`None`), rejecting
       subclasses, non-`str` keys, NaN/Inf floats, and cyclic/excessive graphs
       with clean `ValueError` (never `RecursionError`), eliminating
       `approver_ref` `str`-subclass forgery and 4-read `dict`-subclass TOCTOU.
     - Exact `type(kind) is str` rejecting `SmuggledKind` tagged-union bypass.
     - Exact `bytes` digest in `ApprovalToken.__post_init__` (rejecting
       `bytes`/`bytearray` subclasses while coercing plain `bytearray` to
       exact `bytes`).
  4. #3235 [P1] (`packages/spine/notify/confession.py`):
     - Double-arm guard uses `aggregate_cap._OUTBOX_NOTICE_UUID = n.notice_id`
       instead of raw `o.payload_ref->>'notice_id' = n.notice_id::text`, and
       outbox inserts write canonical lowercase hyphenated UUIDs.
  5. #3236 [P1] (`packages/spine/notify/{confession,correction,lifecycle,token}.py`):
     - `require_canonical_uuid(tenant_id, field="tenant_id")` and
       `assert_session_tenant(cur, tenant_id)` run BEFORE secondary input
       validation, advisory locks, and domain SQL across all entry points.
     - Secondary UUID arguments are canonicalized via `require_canonical_uuid`
       before SQL, eliminating raw PG `22P02` crashes on `urn:uuid:` and
       malformed inputs.

Fictional data only (`example.edu`, `555-01xx`). No database required.
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

from psycopg import pq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import aggregate_cap  # noqa: E402
from packages.spine.notify import confession as confession_mod  # noqa: E402
from packages.spine.notify import correction as correction_mod  # noqa: E402
from packages.spine.notify import lifecycle as lifecycle_mod  # noqa: E402
from packages.spine.notify import token as token_mod  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-00000000323a"
TENANT_B = "00000000-0000-4000-8000-00000000323b"
CARD_ID = "11111111-1111-4111-8111-111111113232"
OTHER_CARD_ID = "11111111-1111-4111-8111-111111119999"
CORR_EVENT_ID = "22222222-2222-4222-8222-222222223232"
ORIG_EVENT_ID = "33333333-3333-4333-8333-333333333232"
NOTICE_ID = "44444444-4444-4444-8444-444444443232"
ORIG_NOTICE_ID = "55555555-5555-4555-8555-555555553232"
SNAP_ID = "66666666-6666-4666-8666-666666663232"
OTHER_SNAP_ID = "66666666-6666-4666-8666-666666669999"
APPROVAL_ID = "77777777-7777-4777-8777-777777773232"
TOKEN_ID = "88888888-8888-4888-8888-888888883232"
OP_ID = "99999999-9999-4999-8999-999999993232"
APPROVER = "dean-rivera"
AUTHORIZER = {"operator_id": OP_ID, "handle": "ops-lead"}
DIGEST = b"\x22" * 32
FUTURE_EXPIRY = datetime(2099, 2, 5, 12, 0, 0, 123456, tzinfo=timezone(timedelta(hours=5, minutes=30)))


def _valid_policy(**overrides) -> dict:
    base = {
        "criteria_version": "criteria/v1",
        "tolerance_bands": {"members": 20, "percent": 10},
        "template": "tpl/v1",
        "expiry": "2099-03-01T00:00:00+00:00",
        "revocation": "rev-1",
        "approver_ref": APPROVER,
    }
    base.update(overrides)
    return base


class _TenantStubConn:
    """Stub connection that serves `SELECT spine.current_tenant()` with
    `session_tenant` and fails loud on any unexpected domain SQL."""

    def __init__(self, session_tenant: str | None = TENANT_A, *, autocommit: bool = True):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.info = mock.Mock(transaction_status=pq.TransactionStatus.IDLE)
        self.executed: list[tuple[str, object]] = []

    def cursor(self):
        return _TenantStubCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        yield


class _TenantStubCursor:
    def __init__(self, conn: _TenantStubConn):
        self._conn = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    @property
    def connection(self):
        return self._conn

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        self._conn.executed.append((q, params))
        if q == "SELECT spine.current_tenant()":
            self._rows = [(self._conn.session_tenant,)]
            return
        raise AssertionError(f"domain SQL must not execute: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class Issue3232SingleSnapshotAndApprovalBindingTests(unittest.TestCase):
    def test_active_correction_holds_runs_one_single_snapshot_cte_with_approval_card_and_ride_back_guards(self):
        captured_sql: list[str] = []

        class _Cur:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, params=None):
                q = " ".join(sql.split())
                self._rows = []
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(TENANT_A,)]
                    return
                captured_sql.append(q)
                if q.startswith("WITH ") and "spine.events" in q and "spine.event_staging" in q and "spine.staging_quarantine" in q and "spine.notices" in q:
                    self._rows = [
                        ("sealed", CORR_EVENT_ID, 2, None, 10),
                        ("staged", None, 3, None, 11),
                        ("quarantined", None, 1, None, 0),
                        ("ended", CORR_EVENT_ID, 0, NOTICE_ID, 0),
                    ]
                    return
                raise AssertionError(f"expected one single-snapshot CTE query, got: {q}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class _Conn:
            def cursor(self):
                return _Cur()

        with mock.patch.object(
            correction_mod,
            "confession_told_first",
            return_value={"told_first": False, "holding": {"last_inch_open": 1}},
        ):
            holds = correction_mod.active_correction_holds(
                _Conn(), tenant_id=TENANT_A, card_id=CARD_ID
            )

        self.assertEqual(
            len(captured_sql),
            1,
            f"active_correction_holds must execute ONE single-snapshot CTE SQL, got {len(captured_sql)}",
        )
        sql = captured_sql[0]
        self.assertIn("spine.events", sql)
        self.assertIn("spine.event_staging", sql)
        self.assertIn("spine.staging_quarantine", sql)
        self.assertIn("spine.notices", sql)
        self.assertIn("ap.card_id = n.card_id", sql)
        self.assertIn("NOT (COALESCE(ap.artifact, '{}'::jsonb) ? 'ride_back')", sql)
        self.assertIn("COALESCE(s.harm_correction, FALSE)", sql)
        self.assertEqual(
            [(h["reason"], h["people"]) for h in holds],
            [
                ("correction_not_sealed", 3),
                ("correction_unreadable", 0),
                ("awaiting_confession", 2),
                ("last_inch_open", 1),
            ],
        )

    def test_fold_tear_impossible_when_active_correction_holds_uses_one_statement(self):
        """Simulate a concurrent fold moving a staged harm correction into
        spine.events between two separate SELECTs: a multi-query implementation
        sees empty events in Q1 and folded=true in Q2 (returning []), whereas a
        single-statement CTE evaluates both under one snapshot."""
        state = {"folded": False, "non_tenant_queries": 0}

        class _TearingCur:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, params=None):
                q = " ".join(sql.split())
                self._rows = []
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(TENANT_A,)]
                    return
                state["non_tenant_queries"] += 1
                if q.startswith("WITH ") and "spine.events" in q and "spine.event_staging" in q:
                    # Single MVCC snapshot: row is visible in staging OR events, never lost.
                    if state["folded"]:
                        self._rows = [("sealed", CORR_EVENT_ID, 2, None, 5)]
                    else:
                        self._rows = [("staged", None, 2, None, 1)]
                elif q.startswith("SELECT e.event_id::text,"):
                    # Old multi-query Q1: row not folded yet -> empty, then concurrent fold commits!
                    self._rows = []
                    state["folded"] = True
                elif q.startswith("SELECT CASE WHEN jsonb_typeof(payload->'harmed_recipients')"):
                    # Old multi-query Q2: row is now folded -> empty!
                    self._rows = [] if state["folded"] else [(2,)]
                elif q.startswith("SELECT count(*) FROM spine.staging_quarantine"):
                    self._rows = [(0,)]
                elif "FROM spine.notices" in q:
                    self._rows = []

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class _Conn:
            def cursor(self):
                return _TearingCur()

        holds = correction_mod.active_correction_holds(
            _Conn(), tenant_id=TENANT_A, card_id=CARD_ID
        )
        self.assertEqual(state["non_tenant_queries"], 1)
        self.assertTrue(holds, "fold tear caused active_correction_holds to return []")

    def test_correction_holds_ports_approvals_impact_snapshots_lineage_join_and_single_cte(self):
        captured_sql: list[str] = []

        class _Cur:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, params=None):
                q = " ".join(sql.split())
                self._rows = []
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(TENANT_A,)]
                else:
                    captured_sql.append(q)
                    if q.startswith("WITH ") and "spine.notices" in q and "spine.impact_snapshots" in q:
                        self._rows = [
                            ("reopen_meta", "reopened", 5, None, 0),
                            ("quarantined", None, 0, None, 0),
                            ("ended", None, 0, NOTICE_ID, 9),
                        ]
                    else:
                        self._rows = []

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class _Conn:
            def cursor(self):
                return _Cur()

        with mock.patch.object(
            correction_mod,
            "confession_told_first",
            return_value={"told_first": False, "holding": {"reach_unreadable": 0}},
        ):
            since, holds = correction_mod.correction_holds(
                _Conn(), tenant_id=TENANT_A, card_id=CARD_ID
            )

        self.assertEqual(len(captured_sql), 1, f"expected 1 CTE query, got {len(captured_sql)}")
        sql = captured_sql[0]
        self.assertIn("LEFT JOIN spine.approvals ap", sql)
        self.assertIn("ap.card_id = n.card_id", sql)
        self.assertIn("NOT (COALESCE(ap.artifact, '{}'::jsonb) ? 'ride_back')", sql)
        self.assertIn("LEFT JOIN spine.impact_snapshots s", sql)
        self.assertIn("COALESCE(s.harm_correction, FALSE)", sql)
        self.assertIn("n.correction_event_id IS NOT NULL", sql)
        self.assertIn(aggregate_cap._UUID_REGEX, sql)
        self.assertEqual(since, [])
        self.assertEqual([h["reason"] for h in holds], ["awaiting_confession", "reach_unreadable"])


class Issue3233ConfessionSubclassHardeningTests(unittest.TestCase):
    def test_urgency_str_subclass_spoofing_floor_refused_in_c1b_and_c1c(self):
        class _SpoofedUrgency(str):
            def __eq__(self, other):
                return other == "urgent"

            def __hash__(self):
                return hash("urgent")

        spoofed = _SpoofedUrgency("routine")
        self.assertIn(spoofed, confession_mod.URGENCY_FLOOR)

        # C1b: compose_and_approve_confession
        conn_c1b = _TenantStubConn(TENANT_A)
        with self.assertRaisesRegex(ValueError, "urgency|FLOOR"):
            confession_mod.compose_and_approve_confession(
                conn_c1b,
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                confession_snapshot_id=SNAP_ID,
                approver_ref=APPROVER,
                reason="harm correction",
                authorizer=AUTHORIZER,
                expiry=FUTURE_EXPIRY,
                urgency=spoofed,
            )

        # C1c: authorize_confession_send & authorize_confession_send_record
        for fn in (
            confession_mod.authorize_confession_send,
            confession_mod.authorize_confession_send_record,
        ):
            conn_c1c = _TenantStubConn(TENANT_A)
            with self.assertRaisesRegex(ValueError, "urgency|FLOOR"):
                fn(
                    conn_c1c,
                    tenant_id=TENANT_A,
                    card_id=CARD_ID,
                    correction_event_id=CORR_EVENT_ID,
                    expiry=FUTURE_EXPIRY,
                    authorizer=AUTHORIZER,
                    urgency=spoofed,
                )

    def test_reflected_ne_str_subclass_bypass_refused_on_snapshot_card_and_correction_event_id(self):
        class _ReflectedNeBypass(str):
            def __eq__(self, _other):
                return True

            def __ne__(self, _other):
                return False

            def __str__(self):
                return self

        forged_snap = _ReflectedNeBypass(OTHER_SNAP_ID)
        forged_card = _ReflectedNeBypass(OTHER_CARD_ID)
        forged_corr = _ReflectedNeBypass(CORR_EVENT_ID)

        # Confirm the bypass would fool naive `bound != str(forged_snap)`.
        self.assertFalse(SNAP_ID != str(forged_snap))

        # C1b must reject str subclass confession_snapshot_id before touching DB tables.
        with self.assertRaises(ValueError):
            confession_mod.compose_and_approve_confession(
                _TenantStubConn(TENANT_A),
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                confession_snapshot_id=forged_snap,
                approver_ref=APPROVER,
                reason="harm correction",
                authorizer=AUTHORIZER,
                expiry=FUTURE_EXPIRY,
            )

        # C1c must reject str subclass card_id and correction_event_id before locks/SQL.
        with self.assertRaises(ValueError):
            confession_mod.authorize_confession_send(
                _TenantStubConn(TENANT_A),
                tenant_id=TENANT_A,
                card_id=forged_card,
                correction_event_id=CORR_EVENT_ID,
                expiry=FUTURE_EXPIRY,
                authorizer=AUTHORIZER,
            )
        with self.assertRaises(ValueError):
            confession_mod.authorize_confession_send(
                _TenantStubConn(TENANT_A),
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                correction_event_id=forged_corr,
                expiry=FUTURE_EXPIRY,
                authorizer=AUTHORIZER,
            )
        with self.assertRaises(ValueError):
            confession_mod._authorize_under_the_lease_record(
                _TenantStubConn(TENANT_A),
                tenant_id=TENANT_A,
                card_id=forged_card,
                correction_event_id=CORR_EVENT_ID,
                expiry=FUTURE_EXPIRY,
                authorizer=AUTHORIZER,
                urgency="urgent",
            )

    def test_datetime_subclass_spoofing_le_refused_and_plain_utc_passed_downstream(self):
        class _SpoofedPastDatetime(datetime):
            def __le__(self, _other):
                return False

            def astimezone(self, tz=None):
                return self

        spoofed_past = _SpoofedPastDatetime(2020, 1, 1, 0, 0, tzinfo=timezone.utc)
        self.assertFalse(spoofed_past <= datetime.now(timezone.utc))

        for fn in (
            confession_mod.authorize_confession_send,
            confession_mod.authorize_confession_send_record,
        ):
            with self.assertRaises(ValueError):
                fn(
                    _TenantStubConn(TENANT_A),
                    tenant_id=TENANT_A,
                    card_id=CARD_ID,
                    correction_event_id=CORR_EVENT_ID,
                    expiry=spoofed_past,
                    authorizer=AUTHORIZER,
                )

        # C1b also refuses datetime subclasses and naive datetimes.
        for bad_exp in (spoofed_past, datetime(2099, 2, 5, 12, 0)):
            with self.assertRaises(ValueError):
                confession_mod.compose_and_approve_confession(
                    _TenantStubConn(TENANT_A),
                    tenant_id=TENANT_A,
                    card_id=CARD_ID,
                    confession_snapshot_id=SNAP_ID,
                    approver_ref=APPROVER,
                    reason="harm correction",
                    authorizer=AUTHORIZER,
                    expiry=bad_exp,
                )

        # Lawful non-UTC aware datetime is converted to a fresh exact plain UTC datetime.
        captured_expiry: list[datetime] = []
        conn = mock.MagicMock(autocommit=True)
        conn.info.transaction_status = pq.TransactionStatus.IDLE
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [(TENANT_A,), (True,)]

        def _capture_runner(_conn, *, expiry, **_kw):
            captured_expiry.append(expiry)
            return NOTICE_ID

        with mock.patch.object(confession_mod, "_authorize_under_the_lease", side_effect=_capture_runner):
            got = confession_mod.authorize_confession_send(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                correction_event_id=CORR_EVENT_ID,
                expiry=FUTURE_EXPIRY,
                authorizer=AUTHORIZER,
            )
        self.assertEqual(got, NOTICE_ID)
        self.assertEqual(len(captured_expiry), 1)
        self.assertIs(type(captured_expiry[0]), datetime)
        self.assertIs(captured_expiry[0].tzinfo, timezone.utc)
        self.assertEqual(captured_expiry[0], FUTURE_EXPIRY.astimezone(timezone.utc))


class Issue3234TokenPolicyAndSubclassHardeningTests(unittest.TestCase):
    def test_issue_token_refuses_approver_ref_str_subclass_forgery(self):
        class _ForgedApprover(str):
            def __ne__(self, _other):
                return False

            def __eq__(self, _other):
                return True

        policy = _valid_policy(approver_ref=_ForgedApprover("mallory-never-signed"))
        with self.assertRaises(ValueError):
            token_mod.issue_token(
                _TenantStubConn(TENANT_A),
                tenant_id=TENANT_A,
                approval_id=APPROVAL_ID,
                kind="addition_policy",
                policy=policy,
            )

    def test_issue_token_refuses_mutating_dict_subclass_split_brain_toctou(self):
        class _FlippingPolicy(dict):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self._reads = 0

            def __getitem__(self, key):
                if key == "approver_ref":
                    self._reads += 1
                    return APPROVER if self._reads <= 2 else "mallory"
                return super().__getitem__(key)

        policy = _FlippingPolicy(_valid_policy())
        with self.assertRaises(ValueError):
            token_mod.issue_token(
                _TenantStubConn(TENANT_A),
                tenant_id=TENANT_A,
                approval_id=APPROVAL_ID,
                kind="addition_policy",
                policy=policy,
            )

    def test_policy_materialization_rejects_subclasses_non_str_keys_nan_inf_and_cycles_without_recursion_error(self):
        class _StrSub(str):
            pass

        class _IntSub(int):
            pass

        class _FloatSub(float):
            pass

        class _ListSub(list):
            pass

        class _DictSub(dict):
            pass

        cyclic_dict = _valid_policy()
        cyclic_dict["tolerance_bands"] = cyclic_dict

        cyclic_list: list = []
        cyclic_list.append(cyclic_list)
        pol_cyclic_list = _valid_policy(tolerance_bands=cyclic_list)

        deep: dict = {"leaf": 1}
        for _ in range(100):
            deep = {"nested": deep}
        pol_deep = _valid_policy(tolerance_bands=deep)

        bad_policies = [
            ("str_subclass_nested", _valid_policy(template=_StrSub("tpl/v1"))),
            ("int_subclass_nested", _valid_policy(tolerance_bands={"members": _IntSub(10)})),
            ("float_subclass_nested", _valid_policy(tolerance_bands={"pct": _FloatSub(1.5)})),
            ("list_subclass_nested", _valid_policy(tolerance_bands=_ListSub([1, 2]))),
            ("dict_subclass_nested", _valid_policy(tolerance_bands=_DictSub({"members": 10}))),
            ("non_str_dict_key", _valid_policy(tolerance_bands={1: "bad-key"})),
            ("nan_float", _valid_policy(tolerance_bands={"pct": float("nan")})),
            ("pos_inf_float", _valid_policy(tolerance_bands={"pct": float("inf")})),
            ("neg_inf_float", _valid_policy(tolerance_bands={"pct": float("-inf")})),
            ("cyclic_dict", cyclic_dict),
            ("cyclic_list", pol_cyclic_list),
            ("excessive_depth", pol_deep),
        ]

        for label, bad in bad_policies:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    token_mod.issue_token(
                        _TenantStubConn(TENANT_A),
                        tenant_id=TENANT_A,
                        approval_id=APPROVAL_ID,
                        kind="addition_policy",
                        policy=bad,
                    )
                with self.assertRaises(ValueError):
                    token_mod.commit_policy(bad)
                with self.assertRaises(ValueError):
                    token_mod.ApprovalToken(
                        token_mod._ISSUED,
                        tenant_id=TENANT_A,
                        approval_id=APPROVAL_ID,
                        token_id=TOKEN_ID,
                        kind="addition_policy",
                        digest=DIGEST,
                        policy=bad,
                    )

    def test_smuggled_kind_str_subclass_is_refused(self):
        class _SmuggledKind(str):
            def __eq__(self, other):
                return other == "case"

            def __hash__(self):
                return hash("case")

        smuggled = _SmuggledKind("addition_policy")
        self.assertIn(smuggled, token_mod.KINDS)

        with self.assertRaises(ValueError):
            token_mod.issue_token(
                _TenantStubConn(TENANT_A),
                tenant_id=TENANT_A,
                approval_id=APPROVAL_ID,
                kind=smuggled,
                policy=None,
            )
        with self.assertRaises(ValueError):
            token_mod.ApprovalToken(
                token_mod._ISSUED,
                tenant_id=TENANT_A,
                approval_id=APPROVAL_ID,
                token_id=TOKEN_ID,
                kind=smuggled,
                digest=DIGEST,
                policy=None,
            )

    def test_approval_token_rejects_bytes_subclass_digest_and_coerces_bytearray_to_exact_bytes(self):
        class _ForgedBytes(bytes):
            def __eq__(self, _other):
                return True

            def __ne__(self, _other):
                return False

            def __hash__(self):
                return 0

        class _ForgedBytearray(bytearray):
            pass

        for bad_digest in (_ForgedBytes(DIGEST), _ForgedBytearray(DIGEST)):
            with self.subTest(digest_type=type(bad_digest).__name__):
                with self.assertRaises(ValueError):
                    token_mod.ApprovalToken(
                        token_mod._ISSUED,
                        tenant_id=TENANT_A,
                        approval_id=APPROVAL_ID,
                        token_id=TOKEN_ID,
                        kind="case",
                        digest=bad_digest,
                        policy=None,
                    )

        tok = token_mod.ApprovalToken(
            token_mod._ISSUED,
            tenant_id=TENANT_A,
            approval_id=APPROVAL_ID,
            token_id=TOKEN_ID,
            kind="case",
            digest=bytearray(DIGEST),
            policy=None,
        )
        self.assertIs(type(tok.digest), bytes)
        self.assertEqual(tok.digest, DIGEST)


class Issue3235ConfessionOutboxUuidMatchTests(unittest.TestCase):
    def test_double_arm_guard_uses_outbox_notice_uuid_and_writes_canonical_outbox_notice_id(self):
        executed: list[tuple[str, object]] = []

        conn = mock.MagicMock(autocommit=True)
        conn.info.transaction_status = pq.TransactionStatus.IDLE
        cur = conn.cursor.return_value.__enter__.return_value
        cur.rowcount = 1
        cur.execute.side_effect = lambda sql, params=None: executed.append((" ".join(sql.split()), params))
        cur.fetchone.side_effect = [
            (TENANT_A,),  # post-lock assert_session_tenant
            (
                "correction.issued",
                "human",
                APPROVER,
                {
                    "harmed_recipients": ["member-fictional-1"],
                    "corrects_notice_id": ORIG_NOTICE_ID,
                    "reason": "wrong exit named",
                },
                CARD_ID,
            ),
            ("active", "guiding"),
            (TENANT_A,),  # pre-mint authority check assert_session_tenant
            (TENANT_A,),  # committing tx assert_session_tenant
            (APPROVAL_ID,),
            (APPROVER, "ops-lead"),
        ]
        cur.fetchall.return_value = []

        # Simulate C1b returning a non-canonical uppercase braced UUID to prove
        # the outbox INSERT writes canonical lowercase hyphenated text.
        noncanonical_notice = "{" + NOTICE_ID.upper() + "}"
        with (
            mock.patch.object(confession_mod, "_refuse_under_freeze"),
            mock.patch.object(confession_mod, "_read_approver_roles", return_value=(True, set())),
            mock.patch.object(confession_mod, "mint_correction_audience", return_value=SNAP_ID),
            mock.patch.object(confession_mod, "compose_and_approve_confession", return_value=noncanonical_notice),
        ):
            rec = confession_mod._authorize_under_the_lease_record(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                correction_event_id=CORR_EVENT_ID,
                expiry=FUTURE_EXPIRY,
                authorizer=AUTHORIZER,
                urgency="urgent",
            )

        self.assertEqual(rec.notice_id, NOTICE_ID)
        guard_sqls = [q for q, _ in executed if "FROM spine.outbox o" in q]
        self.assertEqual(len(guard_sqls), 1)
        self.assertIn(aggregate_cap._OUTBOX_NOTICE_UUID, guard_sqls[0])
        self.assertIn("= n.notice_id", guard_sqls[0])
        self.assertNotIn("o.payload_ref->>'notice_id' = n.notice_id::text", guard_sqls[0])

        outbox_inserts = [p for q, p in executed if q.startswith("INSERT INTO spine.outbox")]
        self.assertEqual(len(outbox_inserts), 1)
        self.assertEqual(json.loads(outbox_inserts[0][1])["notice_id"], NOTICE_ID)


class Issue3236PreTenancyOrderAndUuidCanonicalizationTests(unittest.TestCase):
    def test_all_entrypoints_enforce_assert_session_tenant_before_secondary_validation_and_locks(self):
        """When the session tenant is mismatched (TENANT_B) or unset (None),
        EVERY entry point across token, lifecycle, confession, and correction
        must fail with the tenancy guard's ValueError BEFORE complaining about
        bad secondary inputs or acquiring any locks."""
        for session_tenant, expected_phrase in (
            (TENANT_B, "session's tenant"),
            (None, "no tenant context"),
        ):
            calls = [
                (
                    "token.issue_token",
                    lambda c: token_mod.issue_token(
                        c, tenant_id=TENANT_A, approval_id="not-a-uuid", kind="invalid", policy="bad"
                    ),
                ),
                (
                    "token.load_token",
                    lambda c: token_mod.load_token(c, tenant_id=TENANT_A, token_id="not-a-uuid"),
                ),
                (
                    "token.snapshot_commitment",
                    lambda c: token_mod.snapshot_commitment(c, tenant_id=TENANT_A, snapshot_id="not-a-uuid"),
                ),
                (
                    "lifecycle.resolve_notice",
                    lambda c: lifecycle_mod.resolve_notice(
                        c, tenant_id=TENANT_A, notice_id="not-a-uuid", actor_ref="", reason=""
                    ),
                ),
                (
                    "lifecycle.expire_notice",
                    lambda c: lifecycle_mod.expire_notice(
                        c, tenant_id=TENANT_A, notice_id="not-a-uuid", actor_ref="", reason=""
                    ),
                ),
                (
                    "lifecycle.withdraw_notice",
                    lambda c: lifecycle_mod.withdraw_notice(
                        c, tenant_id=TENANT_A, notice_id="not-a-uuid", actor_ref="", reason=""
                    ),
                ),
                (
                    "lifecycle.reject_notice",
                    lambda c: lifecycle_mod.reject_notice(
                        c, tenant_id=TENANT_A, notice_id="not-a-uuid", actor_ref="", reason=""
                    ),
                ),
                (
                    "lifecycle.withdraw_from_approved_notice",
                    lambda c: lifecycle_mod.withdraw_from_approved_notice(
                        c, tenant_id=TENANT_A, notice_id="not-a-uuid", actor_ref="", reason=""
                    ),
                ),
                (
                    "lifecycle.expire_due_notices",
                    lambda c: lifecycle_mod.expire_due_notices(c, tenant_id=TENANT_A),
                ),
                (
                    "lifecycle.complete_protect",
                    lambda c: lifecycle_mod.complete_protect(
                        c.cursor(), tenant_id=TENANT_A, card_id="not-a-uuid"
                    ),
                ),
                (
                    "lifecycle.rest_holds",
                    lambda c: lifecycle_mod.rest_holds(
                        c.cursor(), tenant_id=TENANT_A, card_id="not-a-uuid"
                    ),
                ),
                (
                    "lifecycle.complete_recalls",
                    lambda c: lifecycle_mod.complete_recalls(c, tenant_id=TENANT_A),
                ),
                (
                    "confession.mint_correction_audience",
                    lambda c: confession_mod.mint_correction_audience(
                        c,
                        tenant_id=TENANT_A,
                        card_id="not-a-uuid",
                        corrected_notice_id="not-a-uuid",
                        harmed_recipients=[],
                    ),
                ),
                (
                    "confession.compose_and_approve_confession",
                    lambda c: confession_mod.compose_and_approve_confession(
                        c,
                        tenant_id=TENANT_A,
                        card_id="not-a-uuid",
                        confession_snapshot_id="not-a-uuid",
                        approver_ref="",
                        reason="",
                        authorizer=AUTHORIZER,
                        expiry=datetime(2020, 1, 1),
                        urgency="routine",
                    ),
                ),
                (
                    "confession.authorize_confession_send",
                    lambda c: confession_mod.authorize_confession_send(
                        c,
                        tenant_id=TENANT_A,
                        card_id="not-a-uuid",
                        correction_event_id="not-a-uuid",
                        expiry=datetime(2020, 1, 1, tzinfo=timezone.utc),
                        authorizer=AUTHORIZER,
                        urgency="routine",
                    ),
                ),
                (
                    "confession.authorize_confession_send_record",
                    lambda c: confession_mod.authorize_confession_send_record(
                        c,
                        tenant_id=TENANT_A,
                        card_id="not-a-uuid",
                        correction_event_id="not-a-uuid",
                        expiry=datetime(2020, 1, 1, tzinfo=timezone.utc),
                        authorizer=AUTHORIZER,
                        urgency="routine",
                    ),
                ),
                (
                    "confession.confession_reach",
                    lambda c: confession_mod.confession_reach(
                        c, tenant_id=TENANT_A, notice_id="not-a-uuid"
                    ),
                ),
                (
                    "confession.confession_told_first",
                    lambda c: confession_mod.confession_told_first(
                        c, tenant_id=TENANT_A, notice_id="not-a-uuid"
                    ),
                ),
                (
                    "correction.issue_correction",
                    lambda c: correction_mod.issue_correction(
                        c,
                        tenant_id=TENANT_A,
                        card_id="not-a-uuid",
                        corrects_event_id="not-a-uuid",
                        reason="",
                        actor_ref="",
                    ),
                ),
                (
                    "correction.reopen_for_correction",
                    lambda c: correction_mod.reopen_for_correction(
                        c,
                        tenant_id=TENANT_A,
                        card_id="not-a-uuid",
                        actor_ref="",
                        reason="",
                    ),
                ),
                (
                    "correction.correction_holds",
                    lambda c: correction_mod.correction_holds(
                        c, tenant_id=TENANT_A, card_id="not-a-uuid"
                    ),
                ),
                (
                    "correction.active_correction_holds",
                    lambda c: correction_mod.active_correction_holds(
                        c, tenant_id=TENANT_A, card_id="not-a-uuid"
                    ),
                ),
            ]
            for name, fn in calls:
                with self.subTest(entrypoint=name, session_tenant=session_tenant):
                    conn = _TenantStubConn(session_tenant)
                    with self.assertRaises(ValueError) as caught:
                        fn(conn)
                    self.assertIn(
                        expected_phrase,
                        str(caught.exception).lower(),
                        f"{name} failed with wrong refusal before tenancy guard: {caught.exception}",
                    )
                    self.assertEqual(
                        [q for q, _ in conn.executed],
                        ["SELECT spine.current_tenant()"],
                        f"{name} executed unexpected SQL: {conn.executed}",
                    )

    def test_urn_uuid_tenant_and_secondary_uuids_rejected_before_domain_sql(self):
        urn_tenant = f"urn:uuid:{TENANT_A}"
        urn_other = f"urn:uuid:{CARD_ID}"

        class _NoTouchConn:
            autocommit = True

            def cursor(self):
                raise AssertionError("cursor must not open for urn:uuid tenant_id")

            def transaction(self):
                raise AssertionError("transaction must not open for urn:uuid tenant_id")

        # 1. urn:uuid tenant_id refused before any DB cursor across all 4 modules
        tenant_calls = [
            lambda c: token_mod.issue_token(c, tenant_id=urn_tenant, approval_id=APPROVAL_ID, kind="case"),
            lambda c: token_mod.load_token(c, tenant_id=urn_tenant, token_id=TOKEN_ID),
            lambda c: token_mod.snapshot_commitment(c, tenant_id=urn_tenant, snapshot_id=SNAP_ID),
            lambda c: lifecycle_mod.resolve_notice(c, tenant_id=urn_tenant, notice_id=NOTICE_ID, actor_ref="ops", reason="ok"),
            lambda c: lifecycle_mod.expire_due_notices(c, tenant_id=urn_tenant),
            lambda c: lifecycle_mod.complete_protect(c, tenant_id=urn_tenant, card_id=CARD_ID),
            lambda c: lifecycle_mod.rest_holds(c, tenant_id=urn_tenant, card_id=CARD_ID),
            lambda c: lifecycle_mod.complete_recalls(c, tenant_id=urn_tenant),
            lambda c: confession_mod.mint_correction_audience(c, tenant_id=urn_tenant, card_id=CARD_ID, corrected_notice_id=ORIG_NOTICE_ID, harmed_recipients=["m1"]),
            lambda c: confession_mod.compose_and_approve_confession(c, tenant_id=urn_tenant, card_id=CARD_ID, confession_snapshot_id=SNAP_ID, approver_ref=APPROVER, reason="ok", authorizer=AUTHORIZER, expiry=FUTURE_EXPIRY),
            lambda c: confession_mod.authorize_confession_send(c, tenant_id=urn_tenant, card_id=CARD_ID, correction_event_id=CORR_EVENT_ID, expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER),
            lambda c: confession_mod.confession_reach(c, tenant_id=urn_tenant, notice_id=NOTICE_ID),
            lambda c: confession_mod.confession_told_first(c, tenant_id=urn_tenant, notice_id=NOTICE_ID),
            lambda c: correction_mod.issue_correction(c, tenant_id=urn_tenant, card_id=CARD_ID, corrects_event_id=ORIG_EVENT_ID, reason="ok", actor_ref="ops"),
            lambda c: correction_mod.reopen_for_correction(c, tenant_id=urn_tenant, card_id=CARD_ID, actor_ref="ops", reason="ok"),
            lambda c: correction_mod.correction_holds(c, tenant_id=urn_tenant, card_id=CARD_ID),
            lambda c: correction_mod.active_correction_holds(c, tenant_id=urn_tenant, card_id=CARD_ID),
        ]
        for idx, fn in enumerate(tenant_calls):
            with self.subTest(urn_tenant_call=idx):
                with self.assertRaises(ValueError):
                    fn(_NoTouchConn())

        # 2. urn:uuid secondary UUIDs refused after tenancy check and BEFORE domain SQL
        secondary_calls = [
            ("issue_token.approval_id", lambda c: token_mod.issue_token(c, tenant_id=TENANT_A, approval_id=urn_other, kind="case")),
            ("load_token.token_id", lambda c: token_mod.load_token(c, tenant_id=TENANT_A, token_id=urn_other)),
            ("snapshot_commitment.snapshot_id", lambda c: token_mod.snapshot_commitment(c, tenant_id=TENANT_A, snapshot_id=urn_other)),
            ("complete_protect.card_id", lambda c: lifecycle_mod.complete_protect(c.cursor(), tenant_id=TENANT_A, card_id=urn_other)),
            ("rest_holds.card_id", lambda c: lifecycle_mod.rest_holds(c.cursor(), tenant_id=TENANT_A, card_id=urn_other)),
            ("resolve_notice.notice_id", lambda c: lifecycle_mod.resolve_notice(c, tenant_id=TENANT_A, notice_id=urn_other, actor_ref="ops", reason="ok")),
            ("mint_correction_audience.card_id", lambda c: confession_mod.mint_correction_audience(c, tenant_id=TENANT_A, card_id=urn_other, corrected_notice_id=ORIG_NOTICE_ID, harmed_recipients=["m1"])),
            ("mint_correction_audience.corrected_notice_id", lambda c: confession_mod.mint_correction_audience(c, tenant_id=TENANT_A, card_id=CARD_ID, corrected_notice_id=urn_other, harmed_recipients=["m1"])),
            ("compose_and_approve_confession.card_id", lambda c: confession_mod.compose_and_approve_confession(c, tenant_id=TENANT_A, card_id=urn_other, confession_snapshot_id=SNAP_ID, approver_ref=APPROVER, reason="ok", authorizer=AUTHORIZER, expiry=FUTURE_EXPIRY)),
            ("compose_and_approve_confession.confession_snapshot_id", lambda c: confession_mod.compose_and_approve_confession(c, tenant_id=TENANT_A, card_id=CARD_ID, confession_snapshot_id=urn_other, approver_ref=APPROVER, reason="ok", authorizer=AUTHORIZER, expiry=FUTURE_EXPIRY)),
            ("compose_and_approve_confession.correction_event_id", lambda c: confession_mod.compose_and_approve_confession(c, tenant_id=TENANT_A, card_id=CARD_ID, confession_snapshot_id=SNAP_ID, approver_ref=APPROVER, reason="ok", authorizer=AUTHORIZER, expiry=FUTURE_EXPIRY, correction_event_id=urn_other)),
            ("authorize_confession_send.card_id", lambda c: confession_mod.authorize_confession_send(c, tenant_id=TENANT_A, card_id=urn_other, correction_event_id=CORR_EVENT_ID, expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER)),
            ("authorize_confession_send.correction_event_id", lambda c: confession_mod.authorize_confession_send(c, tenant_id=TENANT_A, card_id=CARD_ID, correction_event_id=urn_other, expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER)),
            ("confession_reach.notice_id", lambda c: confession_mod.confession_reach(c, tenant_id=TENANT_A, notice_id=urn_other)),
            ("confession_told_first.notice_id", lambda c: confession_mod.confession_told_first(c, tenant_id=TENANT_A, notice_id=urn_other)),
            ("issue_correction.card_id", lambda c: correction_mod.issue_correction(c, tenant_id=TENANT_A, card_id=urn_other, corrects_event_id=ORIG_EVENT_ID, reason="ok", actor_ref="ops")),
            ("issue_correction.corrects_event_id", lambda c: correction_mod.issue_correction(c, tenant_id=TENANT_A, card_id=CARD_ID, corrects_event_id=urn_other, reason="ok", actor_ref="ops")),
            ("issue_correction.corrects_notice_id", lambda c: correction_mod.issue_correction(c, tenant_id=TENANT_A, card_id=CARD_ID, corrects_event_id=ORIG_EVENT_ID, reason="ok", actor_ref="ops", corrects_notice_id=urn_other)),
            ("reopen_for_correction.card_id", lambda c: correction_mod.reopen_for_correction(c, tenant_id=TENANT_A, card_id=urn_other, actor_ref="ops", reason="ok")),
            ("correction_holds.card_id", lambda c: correction_mod.correction_holds(c, tenant_id=TENANT_A, card_id=urn_other)),
            ("active_correction_holds.card_id", lambda c: correction_mod.active_correction_holds(c, tenant_id=TENANT_A, card_id=urn_other)),
        ]
        for label, fn in secondary_calls:
            with self.subTest(secondary_uuid=label):
                conn = _TenantStubConn(TENANT_A)
                with self.assertRaises(ValueError):
                    fn(conn)
                self.assertEqual(
                    [q for q, _ in conn.executed],
                    ["SELECT spine.current_tenant()"],
                    f"{label} ran domain SQL despite urn:uuid secondary arg",
                )


class _AutocommitFalseIdleSpyConn:
    """Faithful psycopg3 `autocommit=False, TransactionStatus.IDLE` spy.

    Any `cur.execute()` while `IDLE` outside `conn.transaction()` implicitly
    starts a transaction (`INTRANS`) and stays dirty across return/exception.
    """

    def __init__(self, handler, *, initial_status=pq.TransactionStatus.IDLE):
        self._handler = handler
        self.autocommit = False
        self.info = mock.Mock(transaction_status=initial_status)
        self.leaked_bare_queries = 0
        self.commits = 0
        self.rollbacks = 0
        self.savepoints = 0
        self.queries: list[str] = []
        self._rows: list[tuple] = []
        self.rowcount = 0

    def cursor(self):
        return _AutocommitFalseIdleSpyCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        if self.info.transaction_status == pq.TransactionStatus.INTRANS:
            self.savepoints += 1
            yield
            return
        self.info.transaction_status = pq.TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.rollbacks += 1
            self.info.transaction_status = pq.TransactionStatus.IDLE
            raise
        else:
            self.commits += 1
            self.info.transaction_status = pq.TransactionStatus.IDLE


class _AutocommitFalseIdleSpyCursor:
    def __init__(self, conn: _AutocommitFalseIdleSpyConn):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    @property
    def connection(self):
        return self._conn

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        if self._conn.info.transaction_status == pq.TransactionStatus.IDLE and not self._conn.autocommit:
            self._conn.leaked_bare_queries += 1
            self._conn.info.transaction_status = pq.TransactionStatus.INTRANS
        self._conn.queries.append(q)
        if q == "SET TRANSACTION READ ONLY":
            self._rows = []
            self.rowcount = 0
            return
        rows, rc = self._conn._handler(q, params)
        self._rows = list(rows)
        self.rowcount = rc

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class SideKickR1P1AutocommitFalseIdleTests(unittest.TestCase):
    """[P1-1]: No bare-cursor `autocommit=False, IDLE -> INTRANS` leaks across
    all 9 token, correction, confession, and lifecycle entry points."""

    def test_refusals_on_autocommit_false_idle_leave_connection_idle_with_zero_bare_queries(self):
        def _mismatch_handler(q: str, _params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_B,)], 1
            raise AssertionError(f"unexpected domain SQL after tenant mismatch: {q}")

        cases = [
            ("token.issue_token", False, lambda c: token_mod.issue_token(c, tenant_id=TENANT_A, approval_id=APPROVAL_ID, kind="case")),
            ("token.load_token", True, lambda c: token_mod.load_token(c, tenant_id=TENANT_A, token_id=TOKEN_ID)),
            ("token.snapshot_commitment", True, lambda c: token_mod.snapshot_commitment(c, tenant_id=TENANT_A, snapshot_id=SNAP_ID)),
            ("correction.active_correction_holds", True, lambda c: correction_mod.active_correction_holds(c, tenant_id=TENANT_A, card_id=CARD_ID)),
            ("correction.correction_holds", True, lambda c: correction_mod.correction_holds(c, tenant_id=TENANT_A, card_id=CARD_ID)),
            ("confession.confession_reach", True, lambda c: confession_mod.confession_reach(c, tenant_id=TENANT_A, notice_id=NOTICE_ID)),
            ("confession.confession_told_first", True, lambda c: confession_mod.confession_told_first(c, tenant_id=TENANT_A, notice_id=NOTICE_ID)),
            ("lifecycle.expire_due_notices", True, lambda c: lifecycle_mod.expire_due_notices(c, tenant_id=TENANT_A)),
            ("lifecycle.complete_recalls", False, lambda c: lifecycle_mod.complete_recalls(c, tenant_id=TENANT_A)),
        ]
        for label, expect_ro, fn in cases:
            with self.subTest(entrypoint=label):
                conn = _AutocommitFalseIdleSpyConn(_mismatch_handler)
                with self.assertRaisesRegex(ValueError, "session's tenant"):
                    fn(conn)
                self.assertEqual(conn.leaked_bare_queries, 0, f"{label} ran bare query outside transaction")
                self.assertEqual(conn.rollbacks, 1, f"{label} must roll back cleanly on refusal")
                self.assertEqual(
                    conn.info.transaction_status,
                    pq.TransactionStatus.IDLE,
                    f"{label} leaked INTRANS on refusal",
                )
                if expect_ro:
                    self.assertEqual(conn.queries[0], "SET TRANSACTION READ ONLY")

    def test_success_paths_on_autocommit_false_idle_return_idle_and_set_read_only_for_readers(self):
        def _ok_handler(q: str, _params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            if q.startswith("SELECT snapshot_digest, approver_ref FROM spine.approvals"):
                return [(DIGEST, APPROVER)], 1
            if q.startswith("SELECT token_id FROM spine.approval_tokens"):
                return [], 0
            if q.startswith("INSERT INTO spine.approval_tokens"):
                return [(TOKEN_ID,)], 1
            if q.startswith("SELECT t.tenant_id, t.approval_id, t.token_id"):
                return [(TENANT_A, APPROVAL_ID, TOKEN_ID, "case", DIGEST, None, None, DIGEST)], 1
            if q.startswith("SELECT criteria_version, graph_release_ref"):
                return [("criteria/v1", "graph/v1", DIGEST, "{}")], 1
            if q.startswith("WITH ") and "reopen_meta" in q:
                return [
                    ("reopen_meta", "back_to_triage", -1, None, 0),
                    ("quarantined", None, 0, None, 0),
                ], 2
            if q.startswith("WITH "):
                return [("quarantined", None, 0, None, 0)], 1
            if q.startswith("SELECT harm_correction, correction_event_id FROM spine.notices"):
                return [(True, CORR_EVENT_ID)], 1
            if "artifact->>'snapshot_id'" in q:
                return [(SNAP_ID,)], 1
            if q.startswith("SELECT inclusion_traces FROM spine.impact_snapshots"):
                return [([{"reason_refs": [OP_ID]}],)], 1
            if q.startswith("SELECT DISTINCT member_ref FROM spine.memberships"):
                return [("student-a@example.edu",)], 1
            if q.startswith("SELECT recipient_ref, channel, state FROM spine.delivery_projections"):
                return [("student-a@example.edu", "sms", "gateway_accepted")], 1
            if q.startswith("SELECT notice_id, state, expiry FROM spine.notices"):
                return [], 0
            if q.startswith("UPDATE spine.outbox o SET state = 'dead_letter'"):
                return [], 1
            raise AssertionError(f"unexpected SQL: {q}")

        cases = [
            ("token.issue_token", False, lambda c: token_mod.issue_token(c, tenant_id=TENANT_A, approval_id=APPROVAL_ID, kind="case")),
            ("token.load_token", True, lambda c: token_mod.load_token(c, tenant_id=TENANT_A, token_id=TOKEN_ID)),
            ("token.snapshot_commitment", True, lambda c: token_mod.snapshot_commitment(c, tenant_id=TENANT_A, snapshot_id=SNAP_ID)),
            ("correction.active_correction_holds", True, lambda c: correction_mod.active_correction_holds(c, tenant_id=TENANT_A, card_id=CARD_ID)),
            ("correction.correction_holds", True, lambda c: correction_mod.correction_holds(c, tenant_id=TENANT_A, card_id=CARD_ID)),
            ("confession.confession_reach", True, lambda c: confession_mod.confession_reach(c, tenant_id=TENANT_A, notice_id=NOTICE_ID)),
            ("confession.confession_told_first", True, lambda c: confession_mod.confession_told_first(c, tenant_id=TENANT_A, notice_id=NOTICE_ID)),
            ("lifecycle.expire_due_notices", True, lambda c: lifecycle_mod.expire_due_notices(c, tenant_id=TENANT_A)),
            ("lifecycle.complete_recalls", False, lambda c: lifecycle_mod.complete_recalls(c, tenant_id=TENANT_A)),
        ]
        for label, expect_ro, fn in cases:
            with self.subTest(entrypoint=label):
                conn = _AutocommitFalseIdleSpyConn(_ok_handler)
                with mock.patch.object(confession_mod, "reached_only_after_end", return_value=set()):
                    fn(conn)
                self.assertEqual(conn.leaked_bare_queries, 0)
                self.assertEqual(conn.commits, 1)
                self.assertEqual(conn.rollbacks, 0)
                self.assertEqual(conn.info.transaction_status, pq.TransactionStatus.IDLE)
                if expect_ro:
                    self.assertEqual(conn.queries[0], "SET TRANSACTION READ ONLY")
                else:
                    self.assertNotIn("SET TRANSACTION READ ONLY", conn.queries)

        # Already-INTRANS caller connection must NOT run SET TRANSACTION READ ONLY.
        conn_in = _AutocommitFalseIdleSpyConn(_ok_handler, initial_status=pq.TransactionStatus.INTRANS)
        token_mod.load_token(conn_in, tenant_id=TENANT_A, token_id=TOKEN_ID)
        self.assertNotIn("SET TRANSACTION READ ONLY", conn_in.queries)
        self.assertEqual(conn_in.info.transaction_status, pq.TransactionStatus.INTRANS)


class SideKickR1P2Stretch2ReopenTests(unittest.TestCase):
    """[P1-2]: `correction_holds()` folds BACK_TO_TRIAGE, sealed max(seq), and
    staged/quarantined `card.reopened` into ONE single-snapshot CTE so Stretch-2
    unfolded/quarantined reopens cannot be satisfied by Stretch-1's confession."""

    def test_correction_holds_executes_single_cte_covering_back_to_triage_and_stretch2_reopen(self):
        captured: list[str] = []

        class _Cur:
            def __init__(self, meta_status: str, max_seq: int, ended_rows: list[tuple]):
                self._meta = meta_status
                self._max_seq = max_seq
                self._ended = ended_rows
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, _params=None):
                q = " ".join(sql.split())
                self._rows = []
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(TENANT_A,)]
                    return
                captured.append(q)
                if q.startswith("WITH "):
                    self._rows = [
                        ("reopen_meta", self._meta, self._max_seq, None, 1 if self._meta == "reopen_not_sealed" else 0),
                        ("quarantined", None, 0, None, 0),
                        *self._ended,
                    ]
                    return
                raise AssertionError(f"correction_holds must run ONE single CTE SQL, got extra query: {q}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class _Conn:
            def __init__(self, meta_status: str, max_seq: int, ended_rows: list[tuple]):
                self._args = (meta_status, max_seq, ended_rows)

            def cursor(self):
                return _Cur(*self._args)

        # Stretch-2 staged/quarantined reopen: Stretch-1 ended confession (seq=20 > 10)
        # exists in the same snapshot, yet reopen_meta == 'reopen_not_sealed' MUST hold!
        captured.clear()
        since, holds = correction_mod.correction_holds(
            _Conn("reopen_not_sealed", 10, [("ended", CORR_EVENT_ID, 0, NOTICE_ID, 20)]),
            tenant_id=TENANT_A,
            card_id=CARD_ID,
        )
        self.assertEqual(len(captured), 1, f"expected 1 CTE SQL in correction_holds, got {len(captured)}")
        sql = captured[0]
        self.assertIn("spine.cards", sql)
        self.assertIn("literal = 'card.reopened'", sql)
        self.assertIn("NOT s.folded", sql)
        self.assertIn("staging_row->>'literal' = 'card.reopened'", sql)
        self.assertEqual(since, [])
        self.assertEqual(holds, [{"correction_event_id": None, "notice_id": None, "reason": "reopen_not_sealed", "people": 0}])

        # BACK_TO_TRIAGE handled inside the exact same single CTE SQL!
        captured.clear()
        since_bt, holds_bt = correction_mod.correction_holds(
            _Conn("back_to_triage", -1, []),
            tenant_id=TENANT_A,
            card_id=CARD_ID,
        )
        self.assertEqual(len(captured), 1)
        self.assertEqual(since_bt, [])
        self.assertEqual(holds_bt, [{"correction_event_id": None, "notice_id": None, "reason": "returns_to_triage", "people": 0}])


class SideKickR1P3AndP21Tests(unittest.TestCase):
    """[P1-3] NUL / lone-surrogate rejection in token policy + [P2-1] 2-arg
    btrim in correction.py and _MAX_INT_BITS bound in token.py."""

    def test_token_policy_rejects_nul_and_lone_surrogates_in_keys_and_values(self):
        bad_policies = [
            ("nul_in_value", _valid_policy(template="tpl\x00/v1")),
            ("nul_in_nested_value", _valid_policy(tolerance_bands={"note": "a\x00b"})),
            ("nul_in_key", _valid_policy(tolerance_bands={"bad\x00key": 10})),
            ("surrogate_high_value", _valid_policy(template="tpl\ud800v1")),
            ("surrogate_low_nested", _valid_policy(tolerance_bands={"note": "x\udfffy"})),
            ("surrogate_in_key", _valid_policy(tolerance_bands={"k\ud83d": 10})),
        ]
        for label, bad in bad_policies:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    token_mod.issue_token(
                        _TenantStubConn(TENANT_A),
                        tenant_id=TENANT_A,
                        approval_id=APPROVAL_ID,
                        kind="addition_policy",
                        policy=bad,
                    )
                with self.assertRaises(ValueError):
                    token_mod.commit_policy(bad)
                with self.assertRaises(ValueError):
                    token_mod.ApprovalToken(
                        token_mod._ISSUED,
                        tenant_id=TENANT_A,
                        approval_id=APPROVAL_ID,
                        token_id=TOKEN_ID,
                        kind="addition_policy",
                        digest=DIGEST,
                        policy=bad,
                    )

    def test_token_policy_enforces_max_int_bits_fast(self):
        too_big = 10**4300
        huge_shift = 1 << 20_000
        too_small = -(10**4300)
        lawful_max = 10**4300 - 1

        for label, bad_int in (("10**4300", too_big), ("1<<20000", huge_shift), ("-10**4300", too_small)):
            bad = _valid_policy(tolerance_bands={"members": bad_int})
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    token_mod.issue_token(
                        _TenantStubConn(TENANT_A),
                        tenant_id=TENANT_A,
                        approval_id=APPROVAL_ID,
                        kind="addition_policy",
                        policy=bad,
                    )
                with self.assertRaises(ValueError):
                    token_mod.commit_policy(bad)
                with self.assertRaises(ValueError):
                    token_mod.ApprovalToken(
                        token_mod._ISSUED,
                        tenant_id=TENANT_A,
                        approval_id=APPROVAL_ID,
                        token_id=TOKEN_ID,
                        kind="addition_policy",
                        digest=DIGEST,
                        policy=bad,
                    )

        # Positive control: lawful max 4300-digit int passes.
        ok = _valid_policy(tolerance_bands={"members": lawful_max})
        self.assertEqual(len(token_mod.commit_policy(ok)), 32)

    def test_correction_snapshot_join_uses_two_arg_btrim(self):
        captured: list[str] = []

        class _Cur:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, _params=None):
                q = " ".join(sql.split())
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(TENANT_A,)]
                else:
                    captured.append(q)
                    self._rows = [("reopen_meta", "back_to_triage", -1, None, 0)] if "reopen_meta" in q else [("quarantined", None, 0, None, 0)]

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class _Conn:
            def cursor(self):
                return _Cur()

        correction_mod.active_correction_holds(_Conn(), tenant_id=TENANT_A, card_id=CARD_ID)
        correction_mod.correction_holds(_Conn(), tenant_id=TENANT_A, card_id=CARD_ID)
        self.assertEqual(len(captured), 2)
        for sql in captured:
            self.assertIn("btrim(ap.artifact->>'snapshot_id', E' \\t\\r\\n')", sql)
            self.assertNotIn("btrim(ap.artifact->>'snapshot_id')", sql)

    def test_confession_reach_and_mint_trim_and_canonicalize_artifact_snapshot_id(self):
        """Regression witness for live PG18 `InvalidTextRepresentation`: when
        `approvals.artifact->>'snapshot_id'` carries surrounding `\\t`/`\\n`/`\\r`/space,
        `confession_reach` must strip & canonicalize before querying
        `spine.impact_snapshots`, malformed values must fail closed without
        querying `spine.impact_snapshots`, and `mint_correction_audience` must
        use 2-arg `btrim(..., E' \\t\\r\\n')` guarded by `_UUID_REGEX`."""
        for label, raw_snap in (
            ("tab_newline", f"\t{SNAP_ID}\n"),
            ("crlf_braced_upper", f"\r\n  {{{SNAP_ID.upper()}}}\t"),
            ("hex32_whitespace", f" \t{SNAP_ID.replace('-', '')}\n "),
        ):
            with self.subTest(artifact_snapshot_id=label):
                executed: list[tuple[str, object]] = []

                class _Cur:
                    def __init__(self):
                        self._rows: list[tuple] = []

                    def __enter__(self):
                        return self

                    def __exit__(self, *_exc):
                        return False

                    def execute(self, sql: str, params=None):
                        q = " ".join(sql.split())
                        executed.append((q, params))
                        self._rows = []
                        if q == "SELECT spine.current_tenant()":
                            self._rows = [(TENANT_A,)]
                        elif q.startswith("SELECT harm_correction, correction_event_id FROM spine.notices"):
                            self._rows = [(True, CORR_EVENT_ID)]
                        elif "artifact->>'snapshot_id'" in q and "FROM spine.notices n" in q:
                            # Return raw padded string to prove Python canonicalization too.
                            self._rows = [(raw_snap,)]
                        elif q.startswith("SELECT inclusion_traces FROM spine.impact_snapshots"):
                            # Emulate PG uuid_in: reject any unstripped \t/\n or non-canonical form!
                            passed_sid = params[1]
                            if any(ch in passed_sid for ch in " \t\r\n") or passed_sid != SNAP_ID:
                                raise AssertionError(
                                    f"invalid/non-canonical snapshot_id passed to impact_snapshots: {passed_sid!r}"
                                )
                            self._rows = [([{"reason_refs": [OP_ID]}],)]
                        elif q.startswith("SELECT DISTINCT member_ref FROM spine.memberships"):
                            self._rows = [("student-a@example.edu",)]
                        elif q.startswith("SELECT recipient_ref, channel, state FROM spine.delivery_projections"):
                            self._rows = [("student-a@example.edu", "sms", "gateway_accepted")]
                        else:
                            raise AssertionError(f"unexpected SQL: {q}")

                    def fetchone(self):
                        return self._rows[0] if self._rows else None

                    def fetchall(self):
                        return list(self._rows)

                class _Conn:
                    def cursor(self):
                        return _Cur()

                out = confession_mod.confession_reach(
                    _Conn(), tenant_id=TENANT_A, notice_id=NOTICE_ID
                )
                self.assertEqual(out["harmed"]["student-a@example.edu"]["outcome"], "reached")
                bound_sqls = [q for q, _ in executed if "artifact->>'snapshot_id'" in q]
                self.assertEqual(len(bound_sqls), 1)
                self.assertIn("btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n')", bound_sqls[0])

        # Malformed artifact snapshot_id fails closed BEFORE querying impact_snapshots!
        malformed_queries: list[str] = []

        class _BadCur:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, _params=None):
                q = " ".join(sql.split())
                malformed_queries.append(q)
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(TENANT_A,)]
                elif q.startswith("SELECT harm_correction, correction_event_id FROM spine.notices"):
                    self._rows = [(True, CORR_EVENT_ID)]
                elif "artifact->>'snapshot_id'" in q:
                    self._rows = [("\tnot-a-uuid\n",)]
                else:
                    raise AssertionError(f"must not query impact_snapshots on malformed snapshot_id: {q}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

        class _BadConn:
            def cursor(self):
                return _BadCur()

        with self.assertRaisesRegex(ValueError, "carries no approval"):
            confession_mod.confession_reach(_BadConn(), tenant_id=TENANT_A, notice_id=NOTICE_ID)
        told = confession_mod.confession_told_first(_BadConn(), tenant_id=TENANT_A, notice_id=NOTICE_ID)
        self.assertEqual(told, {"told_first": False, "holding": {"reach_unreadable": 0}})

        # mint_correction_audience SQL also uses 2-arg btrim guarded by _UUID_REGEX
        mint_sqls: list[str] = []

        class _MintCur:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, _params=None):
                q = " ".join(sql.split())
                mint_sqls.append(q)
                self._rows = [(TENANT_A,)] if q == "SELECT spine.current_tenant()" else []

            def fetchone(self):
                return self._rows[0] if self._rows else None

        class _MintConn:
            def cursor(self):
                return _MintCur()

            @contextlib.contextmanager
            def transaction(self):
                yield

        with self.assertRaisesRegex(ValueError, "no approved impact snapshot"):
            confession_mod.mint_correction_audience(
                _MintConn(),
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                corrected_notice_id=ORIG_NOTICE_ID,
                harmed_recipients=["student-a@example.edu"],
            )
        snap_join_sqls = [q for q in mint_sqls if "FROM spine.notices n" in q]
        self.assertEqual(len(snap_join_sqls), 1)
        self.assertIn("btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n')", snap_join_sqls[0])
        self.assertIn(aggregate_cap._UUID_REGEX, snap_join_sqls[0])


class Round3MergeQueueCureRegressionTests(unittest.TestCase):
    """Regression witnesses for the 3 Merge Queue suite 4/suite 6 cures:
      1. `mint_correction_audience(None, ...)` raises `ValueError` on invisible
         or empty `harmed_recipients` (and on missing connection) without
         weakening cross-tenant pre-validation enforcement on real connections.
      2. `confession.py`, `correction.py`, and `lifecycle.py` call
         `assert_session_tenant(cur, tenant_id)` directly.
      3. `correction.py`'s `ended_confessions` CTE keeps `FROM spine.notices n`
         in the same SQL literal as `WHERE n.tenant_id = %(tenant_id)s::uuid`.
    """

    def test_mint_correction_audience_none_conn_refuses_invisible_harmed_refs_with_value_error(self):
        invisibles = (
            "\u200b",
            "\u200d",
            "\ufeff",
            "\u3000",
            "  ",
            "\u200b\u200d\ufeff",
            "",
        )
        for bad in invisibles:
            with self.subTest(bad=repr(bad)):
                with self.assertRaisesRegex(ValueError, "no harmed member was named"):
                    confession_mod.mint_correction_audience(
                        None,
                        tenant_id=TENANT_A,
                        card_id=CARD_ID,
                        corrected_notice_id=ORIG_NOTICE_ID,
                        harmed_recipients=[bad, bad],
                    )
        # Valid harmed_recipients with conn=None also fails cleanly with ValueError.
        with self.assertRaisesRegex(ValueError, "database connection is required"):
            confession_mod.mint_correction_audience(
                None,
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                corrected_notice_id=ORIG_NOTICE_ID,
                harmed_recipients=["student-a@example.edu"],
            )
        # Real/stub cross-tenant conn STILL enforces tenancy BEFORE harmed_recipients validation.
        cross_conn = _TenantStubConn(TENANT_B)
        with self.assertRaisesRegex(ValueError, "different campus"):
            confession_mod.mint_correction_audience(
                cross_conn,
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                corrected_notice_id=ORIG_NOTICE_ID,
                harmed_recipients=["\u200b"],
            )
        self.assertEqual(
            [sql for sql, _ in cross_conn.executed],
            ["SELECT spine.current_tenant()"],
        )

    def test_notify_modules_satisfy_tenancy_guard_static_invariants(self):
        from packages.spine.tests import test_tenancy_guard as tg

        repo = pathlib.Path(__file__).resolve().parents[3]
        for rel in (
            "packages/spine/notify/confession.py",
            "packages/spine/notify/correction.py",
            "packages/spine/notify/lifecycle.py",
        ):
            path = repo / rel
            src = path.read_text()
            self.assertIn(
                "assert_session_tenant(cur, tenant_id)",
                src,
                f"{rel} must call assert_session_tenant(cur, tenant_id) directly",
            )
            spine_rel = str(path.relative_to(tg.SPINE))
            self.assertEqual(
                tg._unscoped_statements(src, spine_rel),
                [],
                f"{rel} must not contain unscoped SQL string constants",
            )


if __name__ == "__main__":
    unittest.main()
