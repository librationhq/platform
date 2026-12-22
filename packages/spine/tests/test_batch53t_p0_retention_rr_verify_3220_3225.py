"""Batch 53T offline zero-DB fail-first witnesses for #3220, #3221, #3222, #3223, #3224, #3225.

Covers all 6 defects:
  1. [P0] #3223 — `lift_legal_hold()` W6-3 reporter-identity surveillance oracle:
                  - Vector A: non-canonical `handle` (`" bad-seat"`, etc.) refused
                    unconditionally in `_require_campus_role()` (no `.strip()`).
                  - Vector B: non-exact/mismatched W6-3 session GUCs fail identically
                    in World 0 (`hidden_cards == set()`) and World 1 (`hidden_cards != set()`).
                  - Vector C: already-lifted hold re-call fails identically in World 0
                    and World 1 across Vectors A and B (zero `already lifted` vs
                    `LookupError` divergence).
  2. [P0] #3220 — `_elevated_implicated_card_ids()` 4 W6-3 flaws:
                  - (a) pre-routing `implicated_refs IS NULL` / `[]` fails closed for
                    campus-wide `approver` and GUC-spoofed sessions, allowed only for
                    designated shield seats (`shield_officer`/`shield_backup`).
                  - (b) non-empty `implicated_refs` whose elements all canonicalize to
                    `None` (`["\u200b", "   "]`, `["\u2800"]`) fails closed for all callers.
                  - (c) locks `spine.cards ... ORDER BY card_id ASC FOR SHARE` THEN
                    `spine.reports ... ORDER BY report_id ASC FOR SHARE` before reading
                    `shield_level` / `implicated_refs`.
                  - (d) case-distinct `0092` seats `(OP_UPPER, "Dean-Rivera")` and
                    `(OP_LOWER, "dean-rivera")` never fuse when expanding pure-UUID
                    implications (`[OP_LOWER]`), while direct case-folded handle matches
                    still fail closed.
  3. [P1] #3221 — `_collect_slice_external_holds()` uses `escalation.appeal_unanswered_sql("a")`
                  and regex-guarded UUID normalization for hyphenated, 32-hex, and
                  `{braced}` JSONB UUIDs (zero `22P02` crash on malformed JSONB).
  4. [P1] #3222 — `record_requests.sweep()`, `pass_to_backup()`, and `answer()` enforce
                  `READ COMMITTED`, acquire canonical locks (`spine.operators ORDER BY
                  operator_id ASC FOR SHARE` -> `LOCK TABLE spine.operator_roles IN SHARE
                  MODE` -> `spine.record_requests`), and re-read active `shield_backup`
                  inside each escalation transaction (never cached pre-loop).
  5. [P1] #3224 — `verification.attest_verification()` checks `assert_session_tenant()`
                  and canonicalizes `tenant_id` BEFORE `actor_ref` validation and
                  `require_active_non_shield_operator()`; `walk_facts()` requires
                  `jsonb_typeof(payload->'reached') = 'array'` and guards non-list
                  `reached`/`unknown_entities` against `TypeError`.
  6. [P2] #3225 — `retention.establish_retention_policy()` acquires per-`(tenant_id,
                  data_class)` `pg_advisory_xact_lock(hashtextextended(...))` BEFORE
                  `SELECT ... FROM spine.retention_policies ... FOR UPDATE`.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import uuid

import psycopg

from packages.spine import escalation, record_requests, retention, roles, verification

T1 = "00000000-0000-4000-8000-000000005371"
T2 = "00000000-0000-4000-8000-000000005372"
CARD_1 = "00000000-0000-4000-8000-0000000053c1"
CARD_2 = "00000000-0000-4000-8000-0000000053c2"
REP_1 = "00000000-0000-4000-8000-0000000053a1"
DEK_1 = "00000000-0000-4000-8000-0000000053d1"
CLK_1 = "00000000-0000-4000-8000-0000000053e1"
HOLD_1 = "00000000-0000-4000-8000-0000000053f1"
PAUSE_1 = "00000000-0000-4000-8000-0000000053b1"
REQ_1 = "00000000-0000-4000-8000-000000005391"
REQ_2 = "00000000-0000-4000-8000-000000005392"
STAGING_1 = "00000000-0000-4000-8000-000000005381"

OP_BAD_ID = "00000000-0000-4000-8000-000000005310"
OP_UPPER_ID = "00000000-0000-4000-8000-000000005311"
OP_LOWER_ID = "00000000-0000-4000-8000-000000005312"
OP_SHIELD_ID = "00000000-0000-4000-8000-000000005313"
OP_BACKUP_ID = "00000000-0000-4000-8000-000000005314"

T0 = datetime(2026, 12, 15, 10, 0, 0, tzinfo=timezone.utc)


class _StrSub(str):
    pass


class _HostileReplaceIterStr(str):
    """Adversarial `str` subclass that lies on `.replace()` and `__iter__()` (#3167)."""

    def replace(self, *args, **kwargs):
        return "shield-officer"

    def __iter__(self):
        return iter("shield-officer")


class _HostileUuidSub(uuid.UUID):
    """Adversarial `uuid.UUID` subclass that lies on `__str__()` (#3167)."""

    def __str__(self) -> str:
        return OP_SHIELD_ID


class _ScriptedCursor:
    def __init__(self, handlers, connection=None):
        self.handlers = handlers
        self.connection = connection
        self.executed: list[tuple[str, object]] = []
        self._result: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        norm = " ".join(str(sql).split())
        self.executed.append((norm, params))
        for predicate, action in self.handlers:
            if predicate(norm, params):
                res = action(norm, params) if callable(action) else action
                self._result = list(res) if res is not None else []
                self.rowcount = len(self._result)
                return
        self._result = []
        self.rowcount = 0

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


class _ScriptedConn:
    def __init__(
        self,
        handlers,
        *,
        autocommit: bool = True,
        isolation_level=None,
        transaction_status=psycopg.pq.TransactionStatus.IDLE,
    ):
        self.handlers = handlers
        self.closed = False
        self.autocommit = autocommit
        self.isolation_level = isolation_level
        self.info = SimpleNamespace(transaction_status=transaction_status)
        self.executed: list[tuple[str, object]] = []
        self.tx_depth = 0
        self.tx_committed = 0
        self.tx_rolled_back = 0

    def cursor(self):
        cur = _ScriptedCursor(self.handlers, connection=self)
        orig_exec = cur.execute

        def tracked(sql, params=None):
            orig_exec(sql, params)
            self.executed.append(cur.executed[-1])

        cur.execute = tracked
        return cur

    @contextmanager
    def transaction(self):
        self.tx_depth += 1
        try:
            yield
        except BaseException:
            self.tx_depth -= 1
            self.tx_rolled_back += 1
            raise
        self.tx_depth -= 1
        self.tx_committed += 1


def _retention_base_handlers(
    *,
    tenant: str = T1,
    op_id: str = OP_BAD_ID,
    operators: list[tuple[str, str]] | None = None,
    shield_seats: list[tuple[str, str]] | None = None,
):
    ops = operators if operators is not None else [
        (OP_BAD_ID, "bad-seat"),
        (OP_SHIELD_ID, "shield-officer"),
        (OP_BACKUP_ID, "shield-backup"),
        (OP_UPPER_ID, "Dean-Rivera"),
        (OP_LOWER_ID, "dean-rivera"),
    ]
    shields = shield_seats if shield_seats is not None else [
        (OP_SHIELD_ID, "shield-officer"),
        (OP_BACKUP_ID, "shield-backup"),
    ]
    return [
        (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
        (lambda sql, _p: "spine.current_tenant()" in sql, [(tenant,)]),
        (
            lambda sql, _p: "FROM spine.operators o" in sql and "FOR SHARE" in sql,
            [(True, op_id)],
        ),
        (
            lambda sql, _p: (
                "FROM spine.operator_roles" in sql
                and "shield_officer" in sql
                and "shield_backup" in sql
            ),
            shields,
        ),
        (
            lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
            ops,
        ),
        (lambda sql, _p: "pg_try_advisory_xact_lock" in sql, [(True,)]),
    ]


class Issue3223LiftLegalHoldOracleTest(unittest.TestCase):
    """[P0] #3223: eliminate World 0 vs World 1 surveillance oracle across Vectors A, B, C."""

    def test_vector_a_require_campus_role_rejects_non_canonical_handles_across_mutators(self):
        due_t = T0 + timedelta(days=1)
        bad_handles = (
            " bad-seat",
            "bad-seat ",
            " bad-seat ",
            "bad\tseat",
            "bad\nseat",
            "\u200bbad-seat",
            "bad-seat\u2800",
            _StrSub("bad-seat"),
        )
        for bad in bad_handles:
            with self.subTest(handle=repr(bad)):
                # (1) lift_legal_hold — both World 0 (no cards) and World 1 (elevated card)
                #     fail identically with ValueError BEFORE reading legal_holds or cards.
                for world_cards in ([], [(CARD_1,)]):
                    conn = _ScriptedConn(
                        [
                            (
                                lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                                [({"kind": "person", "person_ref": "victim@example.edu"}, T0, None, "bad-seat", None)],
                            ),
                            (lambda sql, _p: "FROM spine.reports" in sql, world_cards),
                        ]
                        + _retention_base_handlers()
                    )
                    with patch("packages.spine.retention.holds_role", return_value=True):
                        with self.assertRaises(ValueError):
                            retention.lift_legal_hold(
                                conn,
                                tenant_id=T1,
                                hold_id=HOLD_1,
                                lifted_by=bad,  # type: ignore[arg-type]
                                reason="Fictional padded handle probe.",
                                now=due_t,
                            )
                    self.assertFalse(
                        any("FROM spine.legal_holds" in s for s, _ in conn.executed),
                        f"non-canonical handle {bad!r} must fail before reading legal_holds",
                    )

                # (2) establish_retention_policy, place_legal_hold, pause/resume also reject
                conn_pol = _ScriptedConn(_retention_base_handlers())
                with patch("packages.spine.retention.holds_role", return_value=True):
                    with self.assertRaises(ValueError):
                        retention.establish_retention_policy(
                            conn_pol,
                            tenant_id=T1,
                            policy_ref="campus-30d",
                            retention_seconds=3600,
                            established_by=bad,  # type: ignore[arg-type]
                            now=due_t,
                        )
                self.assertFalse(any("FROM spine.operators" in s for s, _ in conn_pol.executed))

    def test_vectors_b_and_c_world0_and_world1_indistinguishable_on_non_exact_or_mismatched_gucs(self):
        due_t = T0 + timedelta(days=1)
        bad_guc_cases = (
            ("wrong-case reader_seat", ("BAD-SEAT", None, None, None)),
            ("padded reader_seat", (" bad-seat", None, None, None)),
            ("mismatched operator_ref", (None, "other-seat", None, None)),
            ("braced operator_id", (None, None, None, f"{{{OP_BAD_ID}}}")),
            ("urn operator_id", (None, None, None, f"urn:uuid:{OP_BAD_ID}")),
            ("hex32 operator_id", (None, None, None, OP_BAD_ID.replace("-", ""))),
            ("handle in uuid-only operator_id", (None, None, None, "bad-seat")),
            ("handle in uuid-only reader_operator_id", (None, None, "bad-seat", None)),
            ("other operator_id", (None, None, None, OP_SHIELD_ID)),
        )
        for label, guc_row in bad_guc_cases:
            for lifted_at_val, state_label in ((None, "active"), (due_t, "already-lifted")):
                with self.subTest(case=label, state=state_label):
                    # World 0: victim has ZERO reports (`hidden_cards == set()`)
                    conn_w0 = _ScriptedConn(
                        [
                            (
                                lambda sql, _p: "current_setting('app.reader_seat'" in sql,
                                [guc_row],
                            ),
                            (
                                lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                                [({"kind": "person", "person_ref": "victim@example.edu"}, T0, lifted_at_val, "bad-seat", None)],
                            ),
                            (lambda sql, _p: "FROM spine.reports" in sql, []),
                        ]
                        + _retention_base_handlers(op_id=OP_BAD_ID)
                    )
                    # World 1: victim filed an elevated report implicating `bad-seat` (`hidden_cards == {CARD_1}`)
                    conn_w1 = _ScriptedConn(
                        [
                            (
                                lambda sql, _p: "current_setting('app.reader_seat'" in sql,
                                [guc_row],
                            ),
                            (
                                lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                                [(CARD_1, ["bad-seat"])],
                            ),
                            (
                                lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                                [({"kind": "person", "person_ref": "victim@example.edu"}, T0, lifted_at_val, "bad-seat", None)],
                            ),
                            (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
                        ]
                        + _retention_base_handlers(op_id=OP_BAD_ID)
                    )
                    with patch("packages.spine.retention.holds_role", return_value=True):
                        with self.assertRaises(LookupError) as ctx_w0:
                            retention.lift_legal_hold(
                                conn_w0,
                                tenant_id=T1,
                                hold_id=HOLD_1,
                                lifted_by="bad-seat",
                                reason="Fictional Vector B/C oracle probe.",
                                now=due_t + timedelta(hours=1),
                            )
                        with self.assertRaises(LookupError) as ctx_w1:
                            retention.lift_legal_hold(
                                conn_w1,
                                tenant_id=T1,
                                hold_id=HOLD_1,
                                lifted_by="bad-seat",
                                reason="Fictional Vector B/C oracle probe.",
                                now=due_t + timedelta(hours=1),
                            )
                    self.assertEqual(str(ctx_w0.exception), str(ctx_w1.exception))
                    self.assertEqual(str(ctx_w0.exception), f"no legal hold {HOLD_1!r} in tenant {T1}")
                    self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn_w0.executed))
                    self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn_w1.executed))

    def test_non_self_broad_hold_and_uuid_handle_collision_indistinguishable_in_world0_vs_world1(self):
        """[P0] #3223 (Attacker R1):
        (1) Non-self caller (`bad-seat`, clean/unset GUCs) calling `lift_legal_hold()`
            on another operator's (`counsel-approver`) broad 0-visible-card hold
            raises identical `LookupError` in World 0 and World 1 across active,
            already-lifted, and backdated `now`.
        (2) UUID-handle collision (`op_1.handle == OP_OTHER_ID` or `op_2.handle == OP_BAD_ID`)
            with unset GUCs raises identical `LookupError` in World 0 and World 1."""
        due_t = T0 + timedelta(days=1)
        # (1) Non-self caller on broad hold with visible_cards == [] across all 3 states
        for scope in (
            {"kind": "person", "person_ref": "victim@example.edu"},
            {"kind": "tenant"},
        ):
            for lifted_at_val, probe_now, state_label in (
                (None, due_t, "active"),
                (due_t, due_t + timedelta(hours=1), "already-lifted"),
                (None, T0 - timedelta(hours=1), "backdated"),
            ):
                with self.subTest(scope=scope["kind"], state=state_label):
                    conn_w0 = _ScriptedConn(
                        [
                            (
                                lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                                [(scope, T0, lifted_at_val, "counsel-approver", None)],
                            ),
                            (lambda sql, _p: "FROM spine.reports" in sql, []),
                        ]
                        + _retention_base_handlers(op_id=OP_BAD_ID)
                    )
                    conn_w1 = _ScriptedConn(
                        [
                            (
                                lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                                [(CARD_1, ["bad-seat"])],
                            ),
                            (
                                lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                                [(scope, T0, lifted_at_val, "counsel-approver", None)],
                            ),
                            (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
                        ]
                        + _retention_base_handlers(op_id=OP_BAD_ID)
                    )
                    with patch("packages.spine.retention.holds_role", return_value=True):
                        with self.assertRaises(LookupError) as ctx_w0:
                            retention.lift_legal_hold(
                                conn_w0,
                                tenant_id=T1,
                                hold_id=HOLD_1,
                                lifted_by="bad-seat",
                                reason="Fictional non-self World 0 probe.",
                                now=probe_now,
                            )
                        with self.assertRaises(LookupError) as ctx_w1:
                            retention.lift_legal_hold(
                                conn_w1,
                                tenant_id=T1,
                                hold_id=HOLD_1,
                                lifted_by="bad-seat",
                                reason="Fictional non-self World 1 probe.",
                                now=probe_now,
                            )
                    self.assertEqual(str(ctx_w0.exception), str(ctx_w1.exception))
                    self.assertEqual(str(ctx_w0.exception), f"no legal hold {HOLD_1!r} in tenant {T1}")
                    self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn_w0.executed))
                    self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn_w1.executed))

        # (2) UUID-handle collision with UNSET GUCs: caller's handle == OP_SHIELD_ID (another operator's UUID)
        #     Both World 0 and World 1 MUST raise identical LookupError!
        collision_ops = [
            (OP_BAD_ID, OP_SHIELD_ID),
            (OP_SHIELD_ID, "shield-officer"),
        ]
        for passed_op_id in (OP_BAD_ID, None):
            with self.subTest(collision_op_id=passed_op_id):
                conn_c0 = _ScriptedConn(
                    [
                        (
                            lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                            [({"kind": "tenant"}, T0, None, OP_SHIELD_ID, None)],
                        ),
                        (lambda sql, _p: "FROM spine.reports" in sql, []),
                    ]
                    + _retention_base_handlers(op_id=passed_op_id, operators=collision_ops)
                )
                conn_c1 = _ScriptedConn(
                    [
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, [OP_BAD_ID])],
                        ),
                        (
                            lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                            [({"kind": "tenant"}, T0, None, OP_SHIELD_ID, None)],
                        ),
                        (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
                    ]
                    + _retention_base_handlers(op_id=passed_op_id, operators=collision_ops)
                )
                with patch("packages.spine.retention.holds_role", return_value=True):
                    with self.assertRaises(LookupError) as ctx_c0:
                        retention.lift_legal_hold(
                            conn_c0,
                            tenant_id=T1,
                            hold_id=HOLD_1,
                            lifted_by=OP_SHIELD_ID,
                            reason="Fictional collision World 0 probe.",
                            now=due_t,
                        )
                    with self.assertRaises(LookupError) as ctx_c1:
                        retention.lift_legal_hold(
                            conn_c1,
                            tenant_id=T1,
                            hold_id=HOLD_1,
                            lifted_by=OP_SHIELD_ID,
                            reason="Fictional collision World 1 probe.",
                            now=due_t,
                        )
                self.assertEqual(str(ctx_c0.exception), str(ctx_c1.exception))
                self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn_c0.executed))

    def test_malformed_scope_with_visible_cards_zero_world0_vs_world1_oracle(self):
        """[P0-3] Malformed-scope `lift_legal_hold()` with >= 1 visible card:
        - Non-shield `approver` (`bad-seat`) and GUC-spoofed `shield-officer` get
          identical flat `LookupError` in World 0 (`hidden_cards=set()`) AND
          World 1 (`hidden_cards={CARD_1}`).
        - Unspoofed designated `shield-officer` gets identical `OK` (`affected_cards=[CARD_2]`)
          in World 0 and World 1, with World 1 installing `WORKER_ACTOR_REF` `H_prot` on `CARD_1`."""
        due_t = T0 + timedelta(days=1)
        bad_scope = {"kind": "corrupt_scope"}

        # (1) Approver (`bad-seat`) & GUC-spoofed `shield-officer` -> LookupError in BOTH World 0 and World 1!
        for caller, op_id, guc_row, label in (
            ("bad-seat", OP_BAD_ID, (None, None, None, None), "approver"),
            ("shield-officer", OP_SHIELD_ID, ("bad-seat", None, None, None), "guc-spoofed-shield"),
        ):
            with self.subTest(case=label):
                conn_w0 = _ScriptedConn(
                    [
                        (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [guc_row]),
                        (
                            lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                            [(bad_scope, T0, None, "shield-officer", None)],
                        ),
                        (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_2,)]),
                    ]
                    + _retention_base_handlers(op_id=op_id)
                )
                conn_w1 = _ScriptedConn(
                    [
                        (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [guc_row]),
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, ["bad-seat"])],
                        ),
                        (
                            lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                            [(bad_scope, T0, None, "shield-officer", None)],
                        ),
                        (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
                    ]
                    + _retention_base_handlers(op_id=op_id)
                )
                with patch("packages.spine.retention.holds_role", return_value=True):
                    with self.assertRaises(LookupError) as ctx_w0:
                        retention.lift_legal_hold(
                            conn_w0,
                            tenant_id=T1,
                            hold_id=HOLD_1,
                            lifted_by=caller,
                            reason="Fictional malformed-scope World 0 probe.",
                            now=due_t,
                        )
                    with self.assertRaises(LookupError) as ctx_w1:
                        retention.lift_legal_hold(
                            conn_w1,
                            tenant_id=T1,
                            hold_id=HOLD_1,
                            lifted_by=caller,
                            reason="Fictional malformed-scope World 1 probe.",
                            now=due_t,
                        )
                self.assertEqual(str(ctx_w0.exception), str(ctx_w1.exception))
                self.assertEqual(str(ctx_w0.exception), f"no legal hold {HOLD_1!r} in tenant {T1}")
                self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn_w0.executed))
                self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn_w1.executed))

        # (2) Unspoofed designated `shield-officer` -> identical OK (`affected_cards=[CARD_2]`) in
        #     World 0 and World 1, installing `WORKER_ACTOR_REF` `H_prot` on `CARD_1` in World 1!
        inserted_prot: list[tuple] = []
        conn_sh_w0 = _ScriptedConn(
            [
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [(bad_scope, T0, None, "shield-officer", None)],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_2,)]),
            ]
            + _retention_base_handlers(op_id=OP_SHIELD_ID)
        )
        conn_sh_w1 = _ScriptedConn(
            [
                (
                    lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                    [(CARD_1, [OP_SHIELD_ID])],
                ),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [(bad_scope, T0, None, "shield-officer", None)],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.legal_holds" in sql,
                    lambda _s, p: inserted_prot.append(p) or [(p[5], p[4])],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
            ]
            + _retention_base_handlers(op_id=OP_SHIELD_ID)
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            res_w0 = retention.lift_legal_hold(
                conn_sh_w0,
                tenant_id=T1,
                hold_id=HOLD_1,
                lifted_by="shield-officer",
                reason="Fictional shield-officer malformed-scope lift W0.",
                now=due_t,
            )
            res_w1 = retention.lift_legal_hold(
                conn_sh_w1,
                tenant_id=T1,
                hold_id=HOLD_1,
                lifted_by="shield-officer",
                reason="Fictional shield-officer malformed-scope lift W1.",
                now=due_t,
            )
        self.assertEqual(res_w0["affected_cards"], [CARD_2])
        self.assertEqual(res_w1["affected_cards"], [CARD_2])
        self.assertEqual(len(inserted_prot), 1)
        self.assertEqual(inserted_prot[0][2], retention.WORKER_ACTOR_REF)
        self.assertEqual(json.loads(inserted_prot[0][1]), {"kind": "card", "card_id": CARD_1})

    def test_legitimate_lift_with_matching_or_unset_gucs_succeeds_in_both_worlds(self):
        due_t = T0 + timedelta(days=1)
        for guc_row in ((None, None, None, None), ("bad-seat", None, None, OP_BAD_ID)):
            conn_w0 = _ScriptedConn(
                [
                    (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [guc_row]),
                    (
                        lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                        [({"kind": "person", "person_ref": "victim@example.edu"}, T0, None, "bad-seat", None)],
                    ),
                    (lambda sql, _p: "FROM spine.reports" in sql, []),
                ]
                + _retention_base_handlers(op_id=OP_BAD_ID)
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                res = retention.lift_legal_hold(
                    conn_w0,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="bad-seat",
                    reason="Fictional legitimate lift.",
                    now=due_t,
                )
            self.assertEqual(res["affected_cards"], [])
            self.assertTrue(any("UPDATE spine.legal_holds" in s for s, _ in conn_w0.executed))


class Issue3220ElevatedImplicatedFlawsTest(unittest.TestCase):
    """[P0] #3220: four W6-3 flaws in `_elevated_implicated_card_ids()`."""

    def test_subdefect_a_null_or_empty_implicated_refs_blocks_approver_allows_shield_seat(self):
        for empty_refs in (None, []):
            with self.subTest(implicated_refs=empty_refs):
                # (1) Campus-wide approver (`bad-seat`) -> MUST fail closed (blocked)
                cur_approver = _ScriptedCursor(
                    [
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, empty_refs)],
                        ),
                    ]
                    + _retention_base_handlers(op_id=OP_BAD_ID)
                )
                blocked = retention._elevated_implicated_card_ids(
                    cur_approver,
                    tenant_id=T1,
                    card_ids=[CARD_1],
                    raw_handle="bad-seat",
                    actor="bad-seat",
                    operator_id=OP_BAD_ID,
                    session_gucs=(None, None, None, None),
                )
                self.assertEqual(blocked, {CARD_1})

                # (2) Designated shield seat (`shield-officer`) with clean GUCs -> ALLOWED
                cur_shield = _ScriptedCursor(
                    [
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, empty_refs)],
                        ),
                    ]
                    + _retention_base_handlers(op_id=OP_SHIELD_ID)
                )
                blocked_s = retention._elevated_implicated_card_ids(
                    cur_shield,
                    tenant_id=T1,
                    card_ids=[CARD_1],
                    raw_handle="shield-officer",
                    actor="shield-officer",
                    operator_id=OP_SHIELD_ID,
                    session_gucs=("shield-officer", None, None, OP_SHIELD_ID),
                )
                self.assertEqual(blocked_s, set())

                # (3) GUC-spoofed `shield-officer` with non-shield `app.reader_seat='bad-seat'` -> BLOCKED
                cur_spoof = _ScriptedCursor(
                    [
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, empty_refs)],
                        ),
                    ]
                    + _retention_base_handlers(op_id=OP_SHIELD_ID)
                )
                blocked_sp = retention._elevated_implicated_card_ids(
                    cur_spoof,
                    tenant_id=T1,
                    card_ids=[CARD_1],
                    raw_handle="shield-officer",
                    actor="shield-officer",
                    operator_id=OP_SHIELD_ID,
                    session_gucs=("bad-seat", None, None, None),
                )
                self.assertEqual(blocked_sp, {CARD_1})

    def test_subdefect_b_invisible_only_implicated_refs_fails_closed_including_braille_blank(self):
        for bad_refs in (
            ["\u200b", "   "],
            ["\u2800"],
            [" \u2800\u200b\ufeff "],
            [""],
        ):
            for actor, op_id in (("bad-seat", OP_BAD_ID), ("shield-officer", OP_SHIELD_ID)):
                with self.subTest(refs=bad_refs, actor=actor):
                    cur = _ScriptedCursor(
                        [
                            (
                                lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                                [(CARD_1, bad_refs)],
                            ),
                        ]
                        + _retention_base_handlers(op_id=op_id)
                    )
                    blocked = retention._elevated_implicated_card_ids(
                        cur,
                        tenant_id=T1,
                        card_ids=[CARD_1],
                        raw_handle=actor,
                        actor=actor,
                        operator_id=op_id,
                        session_gucs=(None, None, None, None),
                    )
                    self.assertEqual(
                        blocked,
                        {CARD_1},
                        f"invisible-only implicated_refs={bad_refs!r} must fail closed for {actor}",
                    )

    def test_subdefect_c_locks_cards_then_reports_for_share_and_drops_implicated_not_null_filter(self):
        cur = _ScriptedCursor(
            [
                (
                    lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                    [],
                ),
            ]
            + _retention_base_handlers(op_id=OP_SHIELD_ID)
        )
        retention._elevated_implicated_card_ids(
            cur,
            tenant_id=T1,
            card_ids=[CARD_2, CARD_1],
            raw_handle="shield-officer",
            actor="shield-officer",
            operator_id=OP_SHIELD_ID,
            session_gucs=(None, None, None, None),
        )
        sqls = [s for s, _ in cur.executed]
        cards_idx = next(
            (i for i, s in enumerate(sqls) if "FROM spine.cards" in s and "ORDER BY card_id ASC FOR SHARE" in s),
            -1,
        )
        reports_idx = next(
            (i for i, s in enumerate(sqls) if "FROM spine.reports" in s and "ORDER BY report_id ASC FOR SHARE" in s),
            -1,
        )
        imp_idx = next(
            (i for i, s in enumerate(sqls) if "implicated_refs" in s and "shield_level" in s),
            -1,
        )
        self.assertGreaterEqual(cards_idx, 0, f"missing cards FOR SHARE: {sqls}")
        self.assertGreater(reports_idx, cards_idx, f"reports FOR SHARE must follow cards FOR SHARE: {sqls}")
        self.assertGreater(imp_idx, reports_idx, f"elevated query must follow reports FOR SHARE: {sqls}")
        imp_sql = sqls[imp_idx]
        self.assertIn("shield_level <> 'default'", imp_sql)
        self.assertNotIn("implicated_refs IS NOT NULL", imp_sql)
        self.assertNotIn("cardinality(c.implicated_refs) > 0", imp_sql)

    def test_subdefect_d_case_distinct_operators_never_fuse_on_pure_uuid_implication(self):
        # Innocent OP_UPPER ("Dean-Rivera") vs accused OP_LOWER ("dean-rivera") implicated by pure UUID
        for uuid_ref in (
            OP_LOWER_ID,
            OP_LOWER_ID.upper(),
            f"urn:uuid:{OP_LOWER_ID.upper()}",
            f"{{{OP_LOWER_ID.replace('-', '')}}}",
        ):
            with self.subTest(uuid_ref=uuid_ref):
                cur_upper = _ScriptedCursor(
                    [
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, [uuid_ref])],
                        ),
                    ]
                    + _retention_base_handlers(op_id=OP_UPPER_ID)
                )
                blocked_upper = retention._elevated_implicated_card_ids(
                    cur_upper,
                    tenant_id=T1,
                    card_ids=[CARD_1],
                    raw_handle="Dean-Rivera",
                    actor="Dean-Rivera",
                    operator_id=OP_UPPER_ID,
                    session_gucs=("Dean-Rivera", None, None, OP_UPPER_ID),
                )
                self.assertEqual(
                    blocked_upper,
                    set(),
                    f"innocent Dean-Rivera (OP_UPPER) must not fuse with OP_LOWER on {uuid_ref!r}",
                )

                # Accused OP_LOWER ("dean-rivera"), even with operator_id=None, MUST be blocked!
                cur_lower = _ScriptedCursor(
                    [
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, [uuid_ref])],
                        ),
                    ]
                    + _retention_base_handlers(op_id=OP_LOWER_ID)
                )
                blocked_lower = retention._elevated_implicated_card_ids(
                    cur_lower,
                    tenant_id=T1,
                    card_ids=[CARD_1],
                    raw_handle="dean-rivera",
                    actor="dean-rivera",
                    operator_id=None,
                    session_gucs=(None, None, None, None),
                )
                self.assertEqual(blocked_lower, {CARD_1})

    def test_case_varied_guc_fallback_blocks_pure_uuid_implication_without_fusing_exact_case_seats(self):
        """[P1] #3220 (Attacker R1):
        (a) Case-varied GUC `"DEAN-RIVERA"` (not an exact handle in `spine.operators`)
            against pure-UUID `implicated_refs=[OP_LOWER_ID]` MUST fall back to
            case-folded operator expansion and block `CARD_1` across mutators.
        (b) Exact case-distinct `Dean-Rivera` (`OP_UPPER_ID`) vs `dean-rivera`
            (`OP_LOWER_ID`) STILL does not fuse when `Dean-Rivera` calls with
            clean/matching GUCs."""
        # (a1) Campus has ONLY lowercase "dean-rivera" + "shield-officer"
        ops_single = [
            (OP_LOWER_ID, "dean-rivera"),
            (OP_SHIELD_ID, "shield-officer"),
        ]
        # (a2) Campus has BOTH "Dean-Rivera" and "dean-rivera" + "shield-officer"
        ops_pair = [
            (OP_UPPER_ID, "Dean-Rivera"),
            (OP_LOWER_ID, "dean-rivera"),
            (OP_SHIELD_ID, "shield-officer"),
        ]
        for label, ops in (("single-seat", ops_single), ("case-distinct-pair", ops_pair)):
            for guc_slot in (
                ("DEAN-RIVERA", None, None, None),
                (None, "DEAN-RIVERA", None, None),
                (" \u200bDEAN-RIVERA ", None, None, None),
            ):
                with self.subTest(campus=label, gucs=guc_slot):
                    cur = _ScriptedCursor(
                        [
                            (
                                lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                                [(CARD_1, [OP_LOWER_ID])],
                            ),
                        ]
                        + _retention_base_handlers(op_id=OP_SHIELD_ID, operators=ops)
                    )
                    blocked = retention._elevated_implicated_card_ids(
                        cur,
                        tenant_id=T1,
                        card_ids=[CARD_1],
                        raw_handle="shield-officer",
                        actor="shield-officer",
                        operator_id=OP_SHIELD_ID,
                        session_gucs=guc_slot,
                    )
                    self.assertEqual(
                        blocked,
                        {CARD_1},
                        f"case-varied GUC {guc_slot!r} must resolve to OP_LOWER_ID on {label}",
                    )

        # (b) Exact case-distinct Dean-Rivera (OP_UPPER_ID) still NOT fused with OP_LOWER_ID
        cur_ok = _ScriptedCursor(
            [
                (
                    lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                    [(CARD_1, [OP_LOWER_ID])],
                ),
            ]
            + _retention_base_handlers(op_id=OP_UPPER_ID, operators=ops_pair)
        )
        self.assertEqual(
            retention._elevated_implicated_card_ids(
                cur_ok,
                tenant_id=T1,
                card_ids=[CARD_1],
                raw_handle="Dean-Rivera",
                actor="Dean-Rivera",
                operator_id=OP_UPPER_ID,
                session_gucs=("Dean-Rivera", None, None, OP_UPPER_ID),
            ),
            set(),
        )

    def test_p0_2_delegates_to_ledger_canonical_seat_ref_parts_and_fails_closed_on_3167_bypasses(self):
        """[P0-2] #3167 parity in `_elevated_implicated_card_ids()`:
        - Depth-17 symmetric and asymmetric `{`/`}` braces unwrap to canonical UUID;
        - Hostile `str` subclasses (`.replace()`/`__iter__()` spoofing) and `UUID`
          subclasses (`__str__()` spoofing) cannot bypass W6-3;
        - All #3167 invisible fillers (`U+2800`, `U+13441`, `U+13442`, `U+16FE4`,
          `U+1BC9D`, `U+1D159`) fail closed in `implicated_refs` AND in caller/GUC
          claims (`has_unparseable_caller`);
        - Unparseable/non-str caller/GUC claims (`12345`, `_StrSub("")`) fail closed."""
        # (a) Depth-17 symmetric & asymmetric braces
        brace_variants = (
            "{" * 17 + OP_LOWER_ID + "}" * 17,
            "{{{" + OP_LOWER_ID + "}",
            "{" + OP_LOWER_ID + "}}}",
            "{" * 17 + f"urn:uuid:{OP_LOWER_ID}" + "}" * 3,
        )
        for wrapped in brace_variants:
            with self.subTest(wrapped_implicated=wrapped):
                cur = _ScriptedCursor(
                    [
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, [wrapped])],
                        ),
                    ]
                    + _retention_base_handlers(op_id=OP_LOWER_ID)
                )
                self.assertEqual(
                    retention._elevated_implicated_card_ids(
                        cur,
                        tenant_id=T1,
                        card_ids=[CARD_1],
                        raw_handle="dean-rivera",
                        actor="dean-rivera",
                        operator_id=OP_LOWER_ID,
                        session_gucs=(None, None, None, None),
                    ),
                    {CARD_1},
                )
            with self.subTest(wrapped_guc=wrapped):
                cur_g = _ScriptedCursor(
                    [
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, [OP_LOWER_ID])],
                        ),
                    ]
                    + _retention_base_handlers(op_id=OP_SHIELD_ID)
                )
                self.assertEqual(
                    retention._elevated_implicated_card_ids(
                        cur_g,
                        tenant_id=T1,
                        card_ids=[CARD_1],
                        raw_handle="shield-officer",
                        actor="shield-officer",
                        operator_id=OP_SHIELD_ID,
                        session_gucs=(wrapped, None, None, None),
                    ),
                    {CARD_1},
                )

        # (b) Hostile str/UUID subclasses cannot spoof innocent seat
        for hostile_claim, label in (
            (_HostileReplaceIterStr("dean-rivera"), "hostile-str-handle"),
            (_HostileReplaceIterStr(OP_LOWER_ID), "hostile-str-uuid"),
            (_HostileUuidSub(OP_LOWER_ID), "hostile-uuid-obj"),
        ):
            with self.subTest(subclass=label):
                cur_h = _ScriptedCursor(
                    [
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, [OP_LOWER_ID])],
                        ),
                    ]
                    + _retention_base_handlers(op_id=OP_SHIELD_ID)
                )
                self.assertEqual(
                    retention._elevated_implicated_card_ids(
                        cur_h,
                        tenant_id=T1,
                        card_ids=[CARD_1],
                        raw_handle="shield-officer",
                        actor="shield-officer",
                        operator_id=OP_SHIELD_ID,
                        session_gucs=(hostile_claim, None, None, None),
                    ),
                    {CARD_1},
                )

        # (c) Invisible blank fillers (all 6 #3167 code points) in implicated_refs AND in GUC/caller
        fillers = ("\u2800", "\U00013441", "\U00013442", "\U00016fe4", "\U0001bc9d", "\U0001d159")
        for filler in fillers:
            with self.subTest(implicated_filler=repr(filler)):
                cur_if = _ScriptedCursor(
                    [
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, [filler])],
                        ),
                    ]
                    + _retention_base_handlers(op_id=OP_SHIELD_ID)
                )
                self.assertEqual(
                    retention._elevated_implicated_card_ids(
                        cur_if,
                        tenant_id=T1,
                        card_ids=[CARD_1],
                        raw_handle="shield-officer",
                        actor="shield-officer",
                        operator_id=OP_SHIELD_ID,
                        session_gucs=(None, None, None, None),
                    ),
                    {CARD_1},
                )
        for bad_guc in (*fillers, "\u200b", "   ", 12345, _StrSub("")):
            with self.subTest(unparseable_guc=repr(bad_guc)):
                cur_ug = _ScriptedCursor(
                    [
                        (
                            lambda sql, _p: "implicated_refs" in sql and "shield_level" in sql,
                            [(CARD_1, [OP_LOWER_ID])],
                        ),
                    ]
                    + _retention_base_handlers(op_id=OP_SHIELD_ID)
                )
                self.assertEqual(
                    retention._elevated_implicated_card_ids(
                        cur_ug,
                        tenant_id=T1,
                        card_ids=[CARD_1],
                        raw_handle="shield-officer",
                        actor="shield-officer",
                        operator_id=OP_SHIELD_ID,
                        session_gucs=(bad_guc, None, None, None),
                    ),
                    {CARD_1},
                    f"unparseable/invisible GUC {bad_guc!r} must fail closed on elevated card",
                )


class Issue3221ExternalHoldsAppealsTest(unittest.TestCase):
    """[P1] #3221: `_collect_slice_external_holds()` uses `appeal_unanswered_sql('a')` + safe UUID normalization."""

    def test_uses_appeal_unanswered_sql_and_safe_jsonb_uuid_normalization(self):
        cur = _ScriptedCursor(
            [
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "FROM spine.intake_overflow" in sql, [(False,)]),
                (lambda sql, _p: "FROM spine.event_staging" in sql, [(False,)]),
            ]
        )
        retention._collect_slice_external_holds(
            cur,
            tenant_id=T1,
            card_id=CARD_1,
            slice_report_ids=[REP_1],
            person_ref="member-a@example.edu",
            card_base="active",
            card_overlay="none",
        )
        ap_sql, ap_params = next((s, p) for s, p in cur.executed if "FROM spine.appeals" in s)
        self.assertIn("FROM spine.appeals a", ap_sql)
        self.assertIn(" ".join(escalation.appeal_unanswered_sql("a").split()), ap_sql)
        self.assertNotIn("state IN ('opened', 'routed')", ap_sql)
        # Safe regex-guarded ::uuid cast across hyphenated, 32-hex, {braced}, and tab/CR/LF-padded urn:uuid:
        self.assertIn("CASE WHEN", ap_sql)
        self.assertIn("::uuid", ap_sql)
        self.assertIn("[0-9a-f]{32}", ap_sql)
        self.assertIn(r"\{", ap_sql)
        self.assertIn(r"E' \t\r\n'", ap_sql)
        # Preserve canonical parameter slots for existing callers/tests
        self.assertEqual(ap_params[1], CARD_1)
        self.assertEqual(ap_params[4], [REP_1])


class Issue3222RecordRequestsBackupLockTest(unittest.TestCase):
    """[P1] #3222: locked canonical backup reads in `sweep`, `pass_to_backup`, and `answer`."""

    def _assert_canonical_lock_order(self, executed: list[tuple[str, object]], domain_marker: str):
        sqls = [s for s, _ in executed]
        iso_idx = next((i for i, s in enumerate(sqls) if "SHOW transaction_isolation" in s), -1)
        op_idx = next(
            (i for i, s in enumerate(sqls) if "FROM spine.operators" in s and "ORDER BY" in s and "FOR SHARE" in s),
            -1,
        )
        role_idx = next(
            (i for i, s in enumerate(sqls) if "LOCK TABLE spine.operator_roles IN SHARE MODE" in s),
            -1,
        )
        dom_idx = next((i for i, s in enumerate(sqls) if domain_marker in s), -1)
        self.assertGreaterEqual(iso_idx, 0, f"missing READ COMMITTED check: {sqls}")
        self.assertGreater(op_idx, iso_idx, f"missing operators FOR SHARE: {sqls}")
        self.assertGreater(role_idx, op_idx, f"operator_roles SHARE must follow operators FOR SHARE: {sqls}")
        self.assertGreater(dom_idx, role_idx, f"{domain_marker} must follow operator_roles SHARE: {sqls}")

    def test_pass_to_backup_and_answer_lock_operators_and_roles_before_record_requests(self):
        # (1) pass_to_backup
        conn_pass = _ScriptedConn(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
                (lambda sql, _p: "FROM spine.operator_roles" in sql, [("shield-backup",)]),
                (lambda sql, _p: "FROM spine.record_requests" in sql and "FOR UPDATE" in sql, [(None, None, b"x" * 32)]),
            ]
        )
        record_requests.pass_to_backup(
            conn_pass,
            tenant_id=T1,
            request_id=REQ_1,
            seat="shield-officer",
            reason="conflict_of_interest",
        )
        self._assert_canonical_lock_order(conn_pass.executed, "FROM spine.record_requests")

        # (2) answer
        conn_ans = _ScriptedConn(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
                (lambda sql, _p: "FROM spine.operator_roles" in sql, []),
                (lambda sql, _p: "FROM spine.record_requests" in sql and "FOR UPDATE" in sql, [("shield-officer", None, None, b"x" * 32)]),
            ]
        )
        record_requests.answer(
            conn_ans,
            tenant_id=T1,
            request_id=REQ_1,
            seat="shield-officer",
            answer_class="not_a_record_request",
        )
        self._assert_canonical_lock_order(conn_ans.executed, "FROM spine.record_requests")

    def test_sweep_re_reads_backup_under_locks_per_request_and_detects_mid_sweep_departure(self):
        backup_reads = 0
        routed_flags: list[bool] = []

        def role_query(_sql, _params):
            nonlocal backup_reads
            backup_reads += 1
            # First escalation sees active backup; backup departs before second escalation!
            return [("shield-backup",)] if backup_reads == 1 else []

        def record_update(_sql, params):
            routed_flags.append(bool(params[2]))
            return [(1,)]

        conn = _ScriptedConn(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
                (lambda sql, _p: "FROM spine.send_policy" in sql, [(Decimal(240), 1)]),
                (lambda sql, _p: "SELECT request_id FROM spine.record_requests" in sql, [(REQ_1,), (REQ_2,)]),
                (lambda sql, _p: "FROM spine.operator_roles" in sql, role_query),
                (lambda sql, _p: "UPDATE spine.record_requests SET escalated_at" in sql, record_update),
            ]
        )
        out = record_requests.sweep(conn, tenant_id=T1)
        self.assertEqual(out.get("escalated"), 2)
        self.assertEqual(backup_reads, 2, "sweep() must re-read active shield_backup inside each escalation tx")
        self.assertEqual(routed_flags, [True, False], "mid-sweep backup departure must stop routing to shield_backup")
        self._assert_canonical_lock_order(conn.executed, "UPDATE spine.record_requests SET escalated_at")

    def test_refuses_non_read_committed_isolation_in_answer_pass_and_sweep(self):
        for iso in ("repeatable read", "serializable"):
            base = [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "SHOW transaction_isolation" in sql, [(iso,)]),
                (lambda sql, _p: "FROM spine.send_policy" in sql, [(Decimal(240), 1)]),
                (lambda sql, _p: "SELECT request_id FROM spine.record_requests" in sql, [(REQ_1,)]),
            ]
            with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                record_requests.pass_to_backup(
                    _ScriptedConn(base), tenant_id=T1, request_id=REQ_1,
                    seat="shield-officer", reason="conflict_of_interest",
                )
            with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                record_requests.answer(
                    _ScriptedConn(base), tenant_id=T1, request_id=REQ_1,
                    seat="shield-officer", answer_class="not_a_record_request",
                )
            with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                record_requests.sweep(_ScriptedConn(base), tenant_id=T1)


class Issue3224VerificationOrderingAndWalkFactsTest(unittest.TestCase):
    """[P1] #3224: `attest_verification()` ordering & tenant_id canonicalization, `walk_facts()` array check."""

    def test_attest_checks_tenancy_before_actor_ref_validation(self):
        for session_t, label in ((None, "unset"), (T2, "cross-tenant")):
            for bad_actor in ("", "   ", " dean-rivera", _StrSub("dean-rivera")):
                with self.subTest(session=label, actor=repr(bad_actor)):
                    conn = _ScriptedConn(
                        [(lambda sql, _p: "spine.current_tenant()" in sql, [(session_t,)])]
                    )
                    with self.assertRaises(ValueError) as ctx:
                        verification.attest_verification(
                            conn,
                            tenant_id=T1,
                            card_id=CARD_1,
                            actor_ref=bad_actor,  # type: ignore[arg-type]
                            reason_code="effect_requires_instrumented_or_regulated_test",
                            evidence="Fictional test evidence.",
                        )
                    expected_tok = "app.tenant_id" if session_t is None else "session's tenant"
                    self.assertIn(expected_tok, str(ctx.exception))
                    self.assertEqual(
                        [s for s, _ in conn.executed],
                        ["SELECT spine.current_tenant()"],
                    )

    def test_attest_canonicalizes_tenant_id_before_roles_and_rejects_urn_uuid(self):
        # (1) "urn:uuid:..." passes assert_session_tenant, MUST fail cleanly via require_canonical_uuid
        #     BEFORE calling require_active_non_shield_operator (zero PG 22P02!)
        conn_urn = _ScriptedConn(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
            ]
        )
        with self.assertRaisesRegex(ValueError, "tenant_id"):
            verification.attest_verification(
                conn_urn,
                tenant_id=f"urn:uuid:{T1}",
                card_id=CARD_1,
                actor_ref="shield-officer",
                reason_code="effect_requires_instrumented_or_regulated_test",
                evidence="Fictional test evidence.",
            )
        self.assertFalse(
            any("FROM spine.operators" in s for s, _ in conn_urn.executed),
            "urn:uuid tenant_id must fail before querying spine.operators",
        )

        # (2) Uppercase / 32-hex / braced / uuid.UUID tenant_id canonicalizes before Ruling-140 shield check!
        for variant in (T1.upper(), T1.replace("-", ""), f"{{{T1}}}", uuid.UUID(T1)):
            with self.subTest(tenant_variant=repr(variant)):
                seen_tenant_params: list[object] = []

                def capture_op(_sql, params):
                    seen_tenant_params.append(params["t"])
                    return [(True,)]

                conn_sh = _ScriptedConn(
                    [
                        (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                        (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
                        (lambda sql, _p: "FROM spine.operators" in sql, capture_op),
                        (lambda sql, _p: "FROM spine.operator_roles" in sql, [(True,)]),
                    ]
                )
                with self.assertRaises(roles.ShieldSeatRefused):
                    verification.attest_verification(
                        conn_sh,
                        tenant_id=variant,  # type: ignore[arg-type]
                        card_id=CARD_1,
                        actor_ref="shield-officer",
                        reason_code="bad",
                        evidence="",
                    )
                self.assertEqual(seen_tenant_params, [T1])

    def test_walk_facts_requires_jsonb_array_and_guards_non_list_values(self):
        # (1) SQL must require jsonb_typeof(payload->'reached') = 'array' (not bare payload ? 'reached')
        cur = _ScriptedCursor(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (
                    lambda sql, _p: "FROM spine.event_staging" in sql,
                    [(["bldg-aspen"], ["unknown-place"], "graph/v0")],
                ),
            ]
        )
        facts = verification.walk_facts(cur, T1, CARD_1)
        self.assertEqual(facts, verification.WalkFacts(["bldg-aspen"], ["unknown-place"], "graph/v0"))
        sql = next(q for q, _ in cur.executed if "FROM spine.event_staging" in q)
        self.assertIn("jsonb_typeof(payload->'reached') = 'array'", sql)
        self.assertNotIn("payload ? 'reached'", sql)

        # (2) Defensive Python guard: reached=None or non-list -> None; unknown_entities non-list -> []
        cur_null = _ScriptedCursor(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "FROM spine.event_staging" in sql, [(None, None, "graph/v0")]),
            ]
        )
        self.assertIsNone(verification.walk_facts(cur_null, T1, CARD_1))

        cur_bad_unk = _ScriptedCursor(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "FROM spine.event_staging" in sql, [(["bldg-aspen"], 42, "graph/v0")]),
            ]
        )
        facts_unk = verification.walk_facts(cur_bad_unk, T1, CARD_1)
        self.assertEqual(facts_unk, verification.WalkFacts(["bldg-aspen"], [], "graph/v0"))


class Issue3225EstablishPolicyAdvisoryLockTest(unittest.TestCase):
    """[P2] #3225: `establish_retention_policy()` acquires per-(tenant_id, data_class) advisory lock."""

    def test_acquires_advisory_xact_lock_before_retention_policies_for_update(self):
        due_t = T0 + timedelta(days=1)
        conn = _ScriptedConn(
            [
                (lambda sql, _p: "FROM spine.retention_policies" in sql and "FOR UPDATE" in sql, []),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_policies" in sql,
                    [("00000000-0000-4000-8000-000000005377", due_t)],
                ),
            ]
            + _retention_base_handlers(op_id=OP_SHIELD_ID)
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            retention.establish_retention_policy(
                conn,
                tenant_id=T1.upper(),
                policy_ref="campus-30d-v1",
                retention_seconds=3600,
                established_by="shield-officer",
                now=due_t,
            )
        sqls = [s for s, _ in conn.executed]
        role_idx = next((i for i, s in enumerate(sqls) if "LOCK TABLE spine.operator_roles IN SHARE MODE" in s), -1)
        adv_idx = next((i for i, s in enumerate(sqls) if "pg_advisory_xact_lock(hashtextextended(" in s), -1)
        pol_idx = next(
            (i for i, s in enumerate(sqls) if "FROM spine.retention_policies" in s and "FOR UPDATE" in s),
            -1,
        )
        self.assertGreater(adv_idx, role_idx, f"advisory lock must follow operator_roles lock: {sqls}")
        self.assertGreater(pol_idx, adv_idx, f"retention_policies FOR UPDATE must follow advisory lock: {sqls}")
        self.assertEqual(
            conn.executed[adv_idx][1],
            (f"retention:policy:{T1}:{retention.REPORT_CONTENT_CLASS}",),
        )


if __name__ == "__main__":
    unittest.main()
