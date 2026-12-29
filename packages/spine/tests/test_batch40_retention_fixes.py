"""Batch 40 regression unit tests for `packages/spine/retention.py` (zero-DB).

Covers all five Batch 40 issues:
  1. [P0] #2939 — Floor-2 W6-3 / AC-16 reporter-shield & implicated-subject
                  enforcement across all 4 hold/clock mutators (`place_legal_hold`,
                  `lift_legal_hold`, `pause_retention_clock`,
                  `resume_retention_clock`), with canonical alias expansion over
                  `spine.operators(operator_id, handle)` and zero existence/state
                  oracles.
  2. [P1] #2937 — `_pause_event_info()` authenticates BOTH `spine.events` and
                  unfolded `spine.event_staging WHERE NOT folded` (failing closed
                  on any non-worker row), and `resume_retention_clock()` never
                  clobbers live worker-managed pauses.
  3. [P1] #2938 — Per-report transaction isolation in `_backfill_missing_clocks()`
                  with zero-PII `backfill_errors`, while `WORLD` still propagates
                  and Phase 2 still runs.
  4. [P1] #2940 — `lift_legal_hold()` acquires the canonical EXCL legal-hold
                  advisory lock before `spine.legal_holds FOR UPDATE`, and every
                  `INSERT INTO spine.event_staging` in `retention.py` stamps
                  `created_at = clock_timestamp()`.
  5. [P2] #2941 — Strict `_require_aware_utc(None)` refusal vs `_optional_now_utc`,
                  unhashable `data_class`/`cause` raising `ValueError` (never
                  `TypeError`), and malformed-scope `lift_legal_hold()` falling
                  back to tenant scope for both W6-3 and `retention.hold_lifted`.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import json
import pathlib
import re
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import psycopg

from packages.spine import retention
from packages.spine.tests.staged_rows import staged_rows

T1 = "00000000-0000-4000-8000-000000000001"
CARD_1 = "00000000-0000-4000-8000-0000000000c1"
CARD_2 = "00000000-0000-4000-8000-0000000000c2"
REP_1 = "00000000-0000-4000-8000-0000000000a1"
REP_2 = "00000000-0000-4000-8000-0000000000a2"
REP_3 = "00000000-0000-4000-8000-0000000000a3"
DEK_1 = "00000000-0000-4000-8000-0000000000d1"
CLK_1 = "00000000-0000-4000-8000-0000000000e1"
HOLD_1 = "00000000-0000-4000-8000-0000000000f1"
PAUSE_MANUAL = "00000000-0000-4000-8000-000000000b01"
PAUSE_WORKER = "00000000-0000-4000-8000-000000000b02"
OP_DEAN_ID = "00000000-0000-4000-8000-000000000901"
OP_SHIELD_ID = "00000000-0000-4000-8000-000000000902"

FIXED_T0 = datetime(2026, 11, 1, 12, 0, 0, tzinfo=timezone.utc)


class _ScriptedCursor:
    def __init__(self, handlers, connection=None):
        self.handlers = handlers
        self.connection = connection
        self.executed: list[tuple[str, object]] = []
        self._result: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        norm = " ".join(str(sql).split())
        self.executed.append((norm, params))
        for predicate, action in self.handlers:
            if predicate(norm, params):
                if callable(action):  # once for each event it writes
                    self._result = [
                        row for one in staged_rows(norm, params)
                        for row in action(norm, one) or ()]
                else:
                    self._result = list(action) if action is not None else []
                return
        self._result = []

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
        try:
            yield
        except BaseException:
            self.tx_rolled_back += 1
            raise
        self.tx_committed += 1


def _base_handlers(*, tenant=T1, op_id=OP_DEAN_ID, op_handle="dean-mercer"):
    return [
        (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
        (lambda sql, _p: "spine.current_tenant()" in sql, [(tenant,)]),
        (
            lambda sql, _p: "FROM spine.operators" in sql and "FOR SHARE" in sql,
            [(True, op_id)],
        ),
        (
            lambda sql, _p: "SELECT operator_id, handle FROM spine.operators" in sql,
            [(OP_DEAN_ID, "dean-mercer"), (OP_SHIELD_ID, "shield-officer")],
        ),
        (lambda sql, _p: "pg_try_advisory_xact_lock" in sql, [(True,)]),
        (
            lambda sql, _p: "FROM spine.cards" in sql and "FOR SHARE SKIP LOCKED" in sql,
            [("received", "none")],
        ),
        (lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql, [(DEK_1,)]),
    ]


class Issue2939W63ReporterShieldTest(unittest.TestCase):
    """[P0] #2939: Floor-2 W6-3 / AC-16 across all 4 hold & clock mutators."""

    def _elevated_handler(self, card_id: str, implicated_refs: list[str]):
        return (
            lambda sql, p: "implicated_refs" in sql and "shield_level = 'elevated'" in sql,
            lambda _sql, p: [(card_id, implicated_refs)] if card_id in (p[1] or ()) else [],
        )

    def test_place_legal_hold_card_and_report_scopes_refuse_implicated_with_flat_lookup_and_no_shred_oracle(self):
        """Implicated approver gets flat LookupError (matching nonexistent card/report)
        via handle, NFKC/ZWSP alias, OR operator_id UUID alias — even when shredded."""
        due_t = FIXED_T0 + timedelta(days=1)
        implicated_variants = [
            ["dean-mercer"],
            ["\u200bDEAN-MERCER "],
            [OP_DEAN_ID],
            [f"urn:uuid:{OP_DEAN_ID.upper()}"],
            [f"{{{OP_DEAN_ID.replace('-', '')}}}"],
        ]
        for refs in implicated_variants:
            # (a) card scope on ALREADY SHREDDED elevated card -> flat LookupError, NOT ValueError
            conn_card = _ScriptedConn(
                [
                    self._elevated_handler(CARD_1, refs),
                    (lambda sql, _p: "SELECT card_id FROM spine.cards" in sql, [(CARD_1,)]),
                    (lambda sql, _p: "SELECT DISTINCT person_ref FROM (" in sql, [("reporter-a@example.edu",)]),
                    (lambda sql, _p: "FROM spine.dek_registry" in sql and "FILTER" in sql, [(1, 0)]),
                ]
                + _base_handlers()
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                with self.assertRaises(LookupError) as ctx:
                    retention.place_legal_hold(
                        conn_card,
                        tenant_id=T1,
                        scope={"kind": "card", "card_id": CARD_1},
                        placed_by="dean-mercer",
                        reason="Fictional W6-3 card hold attempt.",
                        now=due_t,
                    )
            self.assertEqual(str(ctx.exception), f"no card {CARD_1!r} in tenant {T1}")
            self.assertFalse(any("INSERT INTO spine.legal_holds" in s for s, _ in conn_card.executed))
            self.assertFalse(any("INSERT INTO spine.event_staging" in s for s, _ in conn_card.executed))

            # (b) report scope on ALREADY SHREDDED elevated card -> flat LookupError, NOT ValueError
            conn_rep = _ScriptedConn(
                [
                    self._elevated_handler(CARD_1, refs),
                    (lambda sql, _p: "SELECT card_id FROM spine.reports" in sql, [(CARD_1,)]),
                    (
                        lambda sql, _p: "COALESCE(NULLIF(reporter_ref, ''), 'anonymous')" in sql,
                        [(CARD_1, "reporter-a@example.edu")],
                    ),
                    (lambda sql, _p: "FROM spine.dek_registry" in sql and "FILTER" in sql, [(1, 0)]),
                ]
                + _base_handlers()
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                with self.assertRaises(LookupError) as ctx_r:
                    retention.place_legal_hold(
                        conn_rep,
                        tenant_id=T1,
                        scope={"kind": "report", "report_id": REP_1},
                        placed_by="dean-mercer",
                        reason="Fictional W6-3 report hold attempt.",
                        now=due_t,
                    )
            self.assertEqual(str(ctx_r.exception), f"no report {REP_1!r} in tenant {T1}")
            self.assertFalse(any("INSERT INTO spine.legal_holds" in s for s, _ in conn_rep.executed))
            self.assertFalse(any("INSERT INTO spine.event_staging" in s for s, _ in conn_rep.executed))

    def test_place_legal_hold_tenant_and_person_scopes_filter_affected_cards_while_staging_coverage(self):
        """tenant/person holds still stage hold_placed on covered cards, but NEVER expose
        elevated cards implicating caller in result['affected_cards']."""
        due_t = FIXED_T0 + timedelta(days=1)
        for scope in (
            {"kind": "tenant"},
            {"kind": "person", "person_ref": "reporter-a@example.edu"},
        ):
            staged_cards: list[str] = []
            conn = _ScriptedConn(
                [
                    self._elevated_handler(CARD_1, [f"uuid:{OP_DEAN_ID}"]),
                    (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
                    (lambda sql, _p: "INSERT INTO spine.legal_holds" in sql, [(HOLD_1, due_t)]),
                    (
                        lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                        lambda _s, p: staged_cards.append(p[1]) or [],
                    ),
                ]
                + _base_handlers()
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                res = retention.place_legal_hold(
                    conn,
                    tenant_id=T1,
                    scope=scope,
                    placed_by="dean-mercer",
                    reason="Fictional broad hold.",
                    now=due_t,
                )
            self.assertEqual(res["affected_cards"], [CARD_2])
            self.assertNotIn(CARD_1, res["affected_cards"])
            # [P0-1] Never pollute caller-attributed hold_placed onto elevated card_1
            self.assertEqual(staged_cards, [CARD_2])

    def test_lift_legal_hold_refuses_implicated_before_lifted_or_timestamp_oracles(self):
        """lift_legal_hold checks W6-3 BEFORE already-lifted and before placed_at timestamp checks
        for card/report holds (even self-placed), malformed holds, and another placer's broad holds
        that have NO visible cards (shielded-only private holds)."""
        for scope, lifted_at, lift_now, placer, rep_rows in (
            # Already lifted hold on elevated card (even self-placed card hold) -> LookupError
            ({"kind": "card", "card_id": CARD_1}, FIXED_T0 + timedelta(hours=1), FIXED_T0 + timedelta(days=1), "dean-mercer", [(CARD_1,), (CARD_2,)]),
            # Self-placed report hold -> LookupError (only broad person/tenant self-lifts preserve + lift)
            ({"kind": "report", "report_id": REP_1}, None, FIXED_T0 + timedelta(days=1), "dean-mercer", [(CARD_1,), (CARD_2,)]),
            # Backdated lift on shield-officer's shielded-only person hold (visible_cards == []) -> LookupError!
            ({"kind": "person", "person_ref": "shielded-only@example.edu"}, None, FIXED_T0 - timedelta(days=1), "shield-officer", [(CARD_1,)]),
            # Already-lifted shield-officer private tenant hold when ONLY elevated card exists -> LookupError!
            ({"kind": "tenant"}, FIXED_T0 + timedelta(hours=1), FIXED_T0 + timedelta(days=1), "shield-officer", [(CARD_1,)]),
            # Malformed scope falls back to tenant -> sees elevated card -> LookupError (even with visible card & self-placed!)
            ({"kind": "corrupt_scope"}, None, FIXED_T0 + timedelta(days=1), "dean-mercer", [(CARD_1,), (CARD_2,)]),
        ):
            conn = _ScriptedConn(
                [
                    self._elevated_handler(CARD_1, [OP_DEAN_ID]),
                    (
                        lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                        [(scope, FIXED_T0, lifted_at, placer)],
                    ),
                    (lambda sql, _p: "SELECT card_id FROM spine.cards" in sql, [(CARD_1,)]),
                    (lambda sql, _p: "FROM spine.reports" in sql, rep_rows),
                ]
                + _base_handlers()
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                with self.assertRaises(LookupError) as ctx:
                    retention.lift_legal_hold(
                        conn,
                        tenant_id=T1,
                        hold_id=HOLD_1,
                        lifted_by="dean-mercer",
                        reason="Fictional W6-3 lift attempt.",
                        now=lift_now,
                    )
            self.assertEqual(str(ctx.exception), f"no legal hold {HOLD_1!r} in tenant {T1}")
            self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn.executed))
            self.assertFalse(any("INSERT INTO spine.event_staging" in s for s, _ in conn.executed))

    def test_p0_1_round3_four_quadrants_zero_surveillance_oracle_and_zero_spoliation(self):
        """[Round 3 P0-1] Broad (`tenant`/`person`) holds with visible_cards non-empty placed
        by shield-officer never flip from ValueError to LookupError after an elevated report
        is filed, and live lifts atomically preserve a protective WORKER_ACTOR_REF card hold
        on every hidden card while returning visible_cards only."""
        due_t = FIXED_T0 + timedelta(days=1)
        prot_hid = "00000000-0000-4000-8000-0000000000fa"

        # (1) Historical already-lifted shield-officer tenant & person holds (visible_cards non-empty)
        #     -> identical ValueError("already lifted"), NEVER LookupError!
        for scope in (
            {"kind": "tenant"},
            {"kind": "person", "person_ref": "student-a@example.edu"},
        ):
            conn_hist = _ScriptedConn(
                [
                    self._elevated_handler(CARD_1, [OP_DEAN_ID]),
                    (
                        lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                        [(scope, FIXED_T0, FIXED_T0 + timedelta(hours=1), "shield-officer")],
                    ),
                    (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
                ]
                + _base_handlers()
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                with self.assertRaisesRegex(ValueError, "already lifted"):
                    retention.lift_legal_hold(
                        conn_hist,
                        tenant_id=T1,
                        hold_id=HOLD_1,
                        lifted_by="dean-mercer",
                        reason="Fictional historical already-lifted probe.",
                        now=due_t,
                    )
            self.assertFalse(any("INSERT INTO spine.legal_holds" in s for s, _ in conn_hist.executed))

        # (2) Backdated probe on active shield-officer tenant hold (visible_cards non-empty)
        #     -> identical ValueError("cannot precede placed_at"), NEVER LookupError!
        conn_back = _ScriptedConn(
            [
                self._elevated_handler(CARD_1, [OP_DEAN_ID]),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, FIXED_T0 + timedelta(hours=2), None, "shield-officer")],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaisesRegex(ValueError, "cannot precede placed_at"):
                retention.lift_legal_hold(
                    conn_back,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="dean-mercer",
                    reason="Fictional backdated probe on shield tenant hold.",
                    now=FIXED_T0,
                )
        self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn_back.executed))

        # (3) Live lift by dean-mercer on active shield-officer broad hold (visible + hidden cards)
        #     -> installs protective WORKER_ACTOR_REF card hold on CARD_1, returns [CARD_2] only!
        inserted_holds: list[tuple] = []
        staged_events: list[tuple[str, str, dict]] = []
        conn_live = _ScriptedConn(
            [
                self._elevated_handler(CARD_1, [OP_DEAN_ID]),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, FIXED_T0, None, "shield-officer")],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.legal_holds" in sql,
                    lambda _s, p: inserted_holds.append(p) or [(p[5], p[4])],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                    lambda s, p: staged_events.append((s, p[1], json.loads(p[2]))) or [],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            res_live = retention.lift_legal_hold(
                conn_live,
                tenant_id=T1,
                hold_id=HOLD_1,
                lifted_by="dean-mercer",
                reason="Fictional lift of active shield tenant hold.",
                now=due_t,
            )
        self.assertEqual(res_live["affected_cards"], [CARD_2])
        self.assertEqual(len(inserted_holds), 1)
        self.assertEqual(json.loads(inserted_holds[0][1]), {"kind": "card", "card_id": CARD_1})
        self.assertEqual(inserted_holds[0][2], retention.WORKER_ACTOR_REF)
        self.assertEqual([e[1] for e in staged_events if "hold_lifted" in e[0]], [CARD_2])

        # (4) GUC-spoofed lift on visible+hidden broad hold ALSO installs protective card hold (zero spoliation!)
        inserted_guc: list[tuple] = []
        conn_guc_vis = _ScriptedConn(
            [
                (
                    lambda sql, _p: "current_setting('app.reader_seat'" in sql,
                    [("dean-mercer", None, None, OP_DEAN_ID)],
                ),
                self._elevated_handler(CARD_1, ["dean-mercer"]),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, FIXED_T0, None, "shield-officer")],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.legal_holds" in sql,
                    lambda _s, p: inserted_guc.append(p) or [(p[5], p[4])],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
            ]
            + _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            res_guc = retention.lift_legal_hold(
                conn_guc_vis,
                tenant_id=T1,
                hold_id=HOLD_1,
                lifted_by="shield-officer",
                reason="Fictional GUC-spoofed broad visible+hidden lift.",
                now=due_t,
            )
        self.assertEqual(res_guc["affected_cards"], [CARD_2])
        self.assertEqual(len(inserted_guc), 1)
        self.assertEqual(inserted_guc[0][2], retention.WORKER_ACTOR_REF)

    def test_p0_1_broad_self_lift_preserves_protective_card_hold_zero_oracle_and_anti_spoof(self):
        """[P0-1] Genuine self-lift of broad (person/tenant) hold covering an elevated card:
        (a) installs an idempotent protective worker.retention card hold before lifting,
        (b) stages hold_lifted ONLY on visible_cards and returns affected_cards=visible_cards,
        (c) second repeated self-lift raises indistinguishable ValueError('already lifted'),
        (d) rejects spoofed self-lift when a W6-3 session GUC names another/implicated seat."""
        due_t = FIXED_T0 + timedelta(days=1)
        prot_hid = "00000000-0000-4000-8000-0000000000f9"

        for scope in (
            {"kind": "tenant"},
            {"kind": "person", "person_ref": "shielded-reporter@example.edu"},
        ):
            inserted_holds: list[tuple] = []
            staged_events: list[tuple[str, str, dict]] = []
            conn = _ScriptedConn(
                [
                    self._elevated_handler(CARD_1, [OP_DEAN_ID]),
                    (
                        lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                        [(scope, FIXED_T0, None, "dean-mercer")],
                    ),
                    (
                        lambda sql, _p: "INSERT INTO spine.legal_holds" in sql,
                        lambda _s, p: inserted_holds.append(p) or [(p[5], p[4])],
                    ),
                    (
                        lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                        lambda s, p: staged_events.append((s, p[1], json.loads(p[2]))) or [],
                    ),
                    (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
                ]
                + _base_handlers()
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                res = retention.lift_legal_hold(
                    conn,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="dean-mercer",
                    reason="Fictional genuine self-lift.",
                    now=due_t,
                )
            self.assertEqual(res["affected_cards"], [CARD_2])
            self.assertNotIn(CARD_1, res["affected_cards"])
            # Protective card hold inserted with placed_by = WORKER_ACTOR_REF for CARD_1
            self.assertEqual(len(inserted_holds), 1)
            self.assertEqual(json.loads(inserted_holds[0][1]), {"kind": "card", "card_id": CARD_1})
            self.assertEqual(inserted_holds[0][2], retention.WORKER_ACTOR_REF)
            # Staged events: neutral system hold_placed on CARD_1, human hold_lifted ONLY on CARD_2
            prot_ev = [e for e in staged_events if e[1] == CARD_1]
            vis_ev = [e for e in staged_events if e[1] == CARD_2]
            self.assertEqual(len(prot_ev), 1)
            self.assertIn("retention.hold_placed", prot_ev[0][0])
            self.assertEqual(prot_ev[0][2]["_actor"], {"type": "system_job", "ref": retention.WORKER_ACTOR_REF})
            self.assertEqual(prot_ev[0][2]["placed_by"], retention.WORKER_ACTOR_REF)
            self.assertNotIn("dean-mercer", json.dumps(prot_ev[0][2]))
            self.assertEqual(len(vis_ev), 1)
            self.assertIn("retention.hold_lifted", vis_ev[0][0])
            self.assertEqual(vis_ev[0][2]["lifted_by"], "dean-mercer")

        # (b) Second repeated self-lift -> indistinguishable ValueError("already lifted"), 0 inserts
        conn_again = _ScriptedConn(
            [
                self._elevated_handler(CARD_1, [OP_DEAN_ID]),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "person", "person_ref": "shielded-reporter@example.edu"}, FIXED_T0, due_t, "dean-mercer")],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaisesRegex(ValueError, "already lifted"):
                retention.lift_legal_hold(
                    conn_again,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="dean-mercer",
                    reason="Fictional second self-lift.",
                    now=due_t + timedelta(hours=1),
                )
        self.assertFalse(any("INSERT INTO spine.legal_holds" in s for s, _ in conn_again.executed))

        # (c) Idempotency: when protective hold for THIS (tenant, hold_id, card_id)
        #     already exists, ON CONFLICT (hold_id) DO NOTHING returns 0 rows and stages
        #     zero duplicate retention.hold_placed events on CARD_1.
        staged_dup: list[tuple[str, str]] = []
        conn_idem = _ScriptedConn(
            [
                self._elevated_handler(CARD_1, [OP_DEAN_ID]),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, FIXED_T0, None, "dean-mercer")],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.legal_holds" in sql,
                    [],  # ON CONFLICT (hold_id) DO NOTHING -> 0 rows returned
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                    lambda s, p: staged_dup.append((s, p[1])) or [],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            res_idem = retention.lift_legal_hold(
                conn_idem,
                tenant_id=T1,
                hold_id=HOLD_1,
                lifted_by="dean-mercer",
                reason="Fictional idempotent self-lift.",
                now=due_t,
            )
        self.assertEqual(res_idem["affected_cards"], [CARD_2])
        self.assertEqual([e for e in staged_dup if e[1] == CARD_1], [])

        # (d) Anti-spoofing: session GUC = dean-mercer + lifted_by = shield-officer on
        #     shielded-only hold (visible_cards == []) -> flat LookupError!
        conn_spoof = _ScriptedConn(
            [
                (
                    lambda sql, _p: "current_setting('app.reader_seat'" in sql,
                    [("dean-mercer", None, None, OP_DEAN_ID)],
                ),
                self._elevated_handler(CARD_1, ["dean-mercer"]),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "person", "person_ref": "shielded-reporter@example.edu"}, FIXED_T0, None, "shield-officer")],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
            ]
            + _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(LookupError) as ctx_s:
                retention.lift_legal_hold(
                    conn_spoof,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="shield-officer",
                    reason="Fictional GUC spoof attempt.",
                    now=due_t,
                )
        self.assertEqual(str(ctx_s.exception), f"no legal hold {HOLD_1!r} in tenant {T1}")
        self.assertFalse(any("UPDATE spine.legal_holds" in s for s, _ in conn_spoof.executed))

    def test_p1_1_all_four_w63_session_gucs_bind_across_all_four_mutators(self):
        """[P1-1] Every one of the 4 PostgreSQL W6-3 session GUCs enforces W6-3 across
        place_legal_hold, lift_legal_hold, pause_retention_clock, and resume_retention_clock
        even when the caller passes non-implicated `shield-officer`."""
        due_t = FIXED_T0 + timedelta(days=1)
        guc_tuples = [
            ("dean-mercer", None, None, None),
            (None, "dean-mercer", None, None),
            (None, None, OP_DEAN_ID, None),
            (None, None, None, f"urn:uuid:{OP_DEAN_ID.upper()}"),
        ]
        for guc_row in guc_tuples:
            guc_h = (lambda sql, _p: "current_setting('app.reader_seat'" in sql, [guc_row])
            base = _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")

            # place_legal_hold(card)
            conn_ph = _ScriptedConn(
                [
                    guc_h,
                    self._elevated_handler(CARD_1, ["dean-mercer"]),
                    (lambda sql, _p: "SELECT card_id FROM spine.cards" in sql, [(CARD_1,)]),
                    (lambda sql, _p: "SELECT DISTINCT person_ref FROM (" in sql, [("reporter-a@example.edu",)]),
                ]
                + base
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                with self.assertRaises(LookupError):
                    retention.place_legal_hold(
                        conn_ph,
                        tenant_id=T1,
                        scope={"kind": "card", "card_id": CARD_1},
                        placed_by="shield-officer",
                        reason="Fictional GUC card hold probe.",
                        now=due_t,
                    )

            # lift_legal_hold
            conn_lh = _ScriptedConn(
                [
                    guc_h,
                    self._elevated_handler(CARD_1, ["dean-mercer"]),
                    (
                        lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                        [({"kind": "tenant"}, FIXED_T0, None, "shield-officer")],
                    ),
                    (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
                ]
                + base
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                with self.assertRaises(LookupError):
                    retention.lift_legal_hold(
                        conn_lh,
                        tenant_id=T1,
                        hold_id=HOLD_1,
                        lifted_by="shield-officer",
                        reason="Fictional GUC lift probe.",
                        now=due_t,
                    )

            # pause_retention_clock
            conn_pc = _ScriptedConn(
                [
                    guc_h,
                    self._elevated_handler(CARD_1, ["dean-mercer"]),
                    (
                        lambda sql, _p: "FROM spine.retention_clocks" in sql,
                        [(f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                    ),
                    (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "reporter-a@example.edu")]),
                ]
                + base
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                with self.assertRaises(LookupError):
                    retention.pause_retention_clock(
                        conn_pc,
                        tenant_id=T1,
                        clock_id=CLK_1,
                        cause="hold",
                        paused_by="shield-officer",
                        reason="Fictional GUC pause probe.",
                        now=due_t,
                    )

            # resume_retention_clock
            conn_rc = _ScriptedConn(
                [
                    guc_h,
                    self._elevated_handler(CARD_1, ["dean-mercer"]),
                    (
                        lambda sql, _p: "FROM spine.retention_clocks" in sql,
                        [(f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "paused")],
                    ),
                    (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "reporter-a@example.edu")]),
                ]
                + base
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                with self.assertRaises(LookupError):
                    retention.resume_retention_clock(
                        conn_rc,
                        tenant_id=T1,
                        clock_id=CLK_1,
                        resumed_by="shield-officer",
                        reason="Fictional GUC resume probe.",
                        now=due_t,
                    )

    def test_pause_and_resume_retention_clock_refuse_implicated_before_shredded_or_pause_oracles(self):
        """pause/resume check W6-3 after _lock_slice and BEFORE already-shredded or no-open-pause ValueErrors."""
        due_t = FIXED_T0 + timedelta(days=1)

        # (a) pause_retention_clock on already-shredded elevated card -> flat LookupError
        conn_p = _ScriptedConn(
            [
                self._elevated_handler(CARD_1, ["dean-mercer"]),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql,
                    [(f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "reporter-a@example.edu")]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql, [(DEK_1, FIXED_T0)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(LookupError) as ctx_p:
                retention.pause_retention_clock(
                    conn_p,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    cause="hold",
                    paused_by="dean-mercer",
                    reason="Fictional W6-3 pause attempt.",
                    now=due_t,
                )
        self.assertEqual(str(ctx_p.exception), f"no retention clock {CLK_1!r} in tenant {T1}")
        self.assertFalse(any("INSERT INTO spine.retention_pauses" in s for s, _ in conn_p.executed))

        # (b) resume_retention_clock on already-shredded elevated card -> flat LookupError
        conn_r = _ScriptedConn(
            [
                self._elevated_handler(CARD_1, [f"urn:uuid:{OP_DEAN_ID}"]),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql,
                    [(f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "paused")],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "reporter-a@example.edu")]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql, [(DEK_1, FIXED_T0)]),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(LookupError) as ctx_r:
                retention.resume_retention_clock(
                    conn_r,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    resumed_by="dean-mercer",
                    reason="Fictional W6-3 resume attempt.",
                    now=due_t,
                )
        self.assertEqual(str(ctx_r.exception), f"no retention clock {CLK_1!r} in tenant {T1}")
        self.assertFalse(any("UPDATE spine.retention_pauses" in s for s, _ in conn_r.executed))

    def test_non_implicated_shield_officer_succeeds_on_elevated_card(self):
        due_t = FIXED_T0 + timedelta(days=1)
        conn = _ScriptedConn(
            [
                self._elevated_handler(CARD_1, ["dean-mercer", OP_DEAN_ID]),
                (lambda sql, _p: "SELECT card_id FROM spine.cards" in sql, [(CARD_1,)]),
                (lambda sql, _p: "SELECT DISTINCT person_ref FROM (" in sql, [("reporter-a@example.edu",)]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FILTER" in sql, [(1, 1)]),
                (lambda sql, _p: "INSERT INTO spine.legal_holds" in sql, [(HOLD_1, due_t)]),
            ]
            + _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            res = retention.place_legal_hold(
                conn,
                tenant_id=T1,
                scope={"kind": "card", "card_id": CARD_1},
                placed_by="shield-officer",
                reason="Fictional authorized shield-officer hold.",
                now=due_t,
            )
        self.assertEqual(res["affected_cards"], [CARD_1])


    def test_w63_locks_cards_ordered_for_share_before_reading_implicated_refs_across_mutators(self):
        """[P1-2] #2939: _elevated_implicated_card_ids locks `spine.cards ... ORDER BY card_id ASC FOR SHARE`
        BEFORE querying `implicated_refs` on place_legal_hold(tenant/person), lift_legal_hold,
        pause_retention_clock, and resume_retention_clock, preserving canonical lock order."""
        due_t = FIXED_T0 + timedelta(days=1)

        def assert_cards_share_before_implicated(executed, label: str):
            sqls = [s for s, _ in executed]
            lock_idx = next(
                (
                    i for i, s in enumerate(sqls)
                    if "FROM spine.cards" in s
                    and "ORDER BY card_id ASC FOR SHARE" in s
                ),
                -1,
            )
            imp_idx = next(
                (
                    i for i, s in enumerate(sqls)
                    if "implicated_refs" in s and "shield_level = 'elevated'" in s
                ),
                -1,
            )
            self.assertGreaterEqual(lock_idx, 0, f"{label}: missing ordered cards FOR SHARE lock")
            self.assertGreater(imp_idx, lock_idx, f"{label}: cards FOR SHARE must precede implicated_refs read")
            return lock_idx

        # (a) place_legal_hold(tenant) with unsorted multi-card list -> locks sorted ASC FOR SHARE
        conn_plh = _ScriptedConn(
            [
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_2,), (CARD_1,)]),
                (lambda sql, _p: "INSERT INTO spine.legal_holds" in sql, [(HOLD_1, due_t)]),
            ]
            + _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            retention.place_legal_hold(
                conn_plh,
                tenant_id=T1,
                scope={"kind": "tenant"},
                placed_by="shield-officer",
                reason="Fictional tenant hold lock-order check.",
                now=due_t,
            )
        plh_lock_idx = assert_cards_share_before_implicated(conn_plh.executed, "place_legal_hold(tenant)")
        self.assertEqual(conn_plh.executed[plh_lock_idx][1], (T1, [CARD_1, CARD_2]))

        # (b) lift_legal_hold -> legal_hold EXCL -> legal_holds FOR UPDATE -> cards ORDER BY card_id ASC FOR SHARE
        conn_lift = _ScriptedConn(
            [
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, FIXED_T0, None)],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_2,), (CARD_1,)]),
            ]
            + _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            retention.lift_legal_hold(
                conn_lift,
                tenant_id=T1,
                hold_id=HOLD_1,
                lifted_by="shield-officer",
                reason="Fictional lift lock-order check.",
                now=due_t,
            )
        lift_lock_idx = assert_cards_share_before_implicated(conn_lift.executed, "lift_legal_hold")
        lift_sqls = [s for s, _ in conn_lift.executed]
        lh_for_upd = next(i for i, s in enumerate(lift_sqls) if "FROM spine.legal_holds" in s and "FOR UPDATE" in s)
        self.assertLess(lh_for_upd, lift_lock_idx)

        # (c) pause_retention_clock -> slice EXCL -> cards ORDER BY card_id ASC FOR SHARE -> dek_registry FOR SHARE -> clock FOR UPDATE
        conn_p = _ScriptedConn(
            [
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql,
                    [(f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "reporter-a@example.edu")]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql, [(DEK_1, None)]),
                (lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql, [(PAUSE_MANUAL, due_t)]),
            ]
            + _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            retention.pause_retention_clock(
                conn_p,
                tenant_id=T1,
                clock_id=CLK_1,
                cause="hold",
                paused_by="shield-officer",
                reason="Fictional pause lock-order check.",
                now=due_t,
            )
        p_lock_idx = assert_cards_share_before_implicated(conn_p.executed, "pause_retention_clock")
        p_sqls = [s for s, _ in conn_p.executed]
        p_sl_idx = next(i for i, s in enumerate(p_sqls) if "pg_advisory_xact_lock(" in s)
        p_dek_idx = next(i for i, s in enumerate(p_sqls) if "FROM spine.dek_registry" in s and "FOR SHARE" in s)
        self.assertLess(p_sl_idx, p_lock_idx)
        self.assertLess(p_lock_idx, p_dek_idx)

        # (d) resume_retention_clock -> slice EXCL -> cards ORDER BY card_id ASC FOR SHARE -> dek_registry FOR SHARE -> clock FOR UPDATE
        conn_r = _ScriptedConn(
            [
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql,
                    [(f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "paused")],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "reporter-a@example.edu")]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql, [(DEK_1, None)]),
                (
                    lambda sql, _p: "FROM spine.retention_pauses" in sql and "FOR UPDATE" in sql,
                    [(PAUSE_MANUAL, "hold", FIXED_T0, None)],
                ),
            ]
            + _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            retention.resume_retention_clock(
                conn_r,
                tenant_id=T1,
                clock_id=CLK_1,
                resumed_by="shield-officer",
                reason="Fictional resume lock-order check.",
                now=due_t,
            )
        r_lock_idx = assert_cards_share_before_implicated(conn_r.executed, "resume_retention_clock")
        r_sqls = [s for s, _ in conn_r.executed]
        r_sl_idx = next(i for i, s in enumerate(r_sqls) if "pg_advisory_xact_lock(" in s)
        r_dek_idx = next(i for i, s in enumerate(r_sqls) if "FROM spine.dek_registry" in s and "FOR SHARE" in s)
        self.assertLess(r_sl_idx, r_lock_idx)
        self.assertLess(r_lock_idx, r_dek_idx)


class Issue2937PauseEventAuthAndWorkerProtectionTest(unittest.TestCase):
    """[P1] #2937: `_pause_event_info` atomic UNION ALL & `resume_retention_clock` worker protection."""

    def test_pause_event_info_queries_events_and_unfolded_staging_in_one_atomic_union_all(self):
        def union_handler(rows):
            return [
                (
                    lambda sql, _p: (
                        "UNION ALL" in sql
                        and "FROM spine.events" in sql
                        and "FROM spine.event_staging" in sql
                    ),
                    rows,
                )
            ]

        # (a) Authentic worker row -> (True, True), executed in EXACTLY ONE UNION ALL SQL statement!
        conn_one = _ScriptedConn(
            union_handler([("system_job", retention.WORKER_ACTOR_REF, retention.WORKER_ACTOR_REF)])
        )
        with conn_one.cursor() as cur:
            self.assertEqual(
                retention._pause_event_info(cur, T1, CARD_1, PAUSE_WORKER),
                (True, True),
            )
        self.assertEqual(
            len(conn_one.executed),
            1,
            f"_pause_event_info must issue ONE atomic UNION ALL query, got {len(conn_one.executed)}",
        )
        union_sql, union_params = conn_one.executed[0]
        self.assertIn("UNION ALL", union_sql)
        self.assertIn("FROM spine.events", union_sql)
        self.assertIn("FROM spine.event_staging", union_sql)
        self.assertIn("NOT folded", union_sql)
        self.assertIn("actor_type", union_sql)
        self.assertIn("actor_ref", union_sql)
        self.assertIn("payload->'_actor'->>'type'", union_sql)
        self.assertIn("payload->'_actor'->>'ref'", union_sql)
        self.assertNotIn("LIMIT 1", union_sql)
        self.assertEqual(union_params, (T1, CARD_1, PAUSE_WORKER, T1, CARD_1, PAUSE_WORKER))

        # (b) Spoofed managed_by or mixed worker + non-worker rows -> (True, False) (fail closed!)
        for combined_rows in (
            [("human", "dean-mercer", retention.WORKER_ACTOR_REF)],
            [("system_job", "other.worker", retention.WORKER_ACTOR_REF)],
            [
                ("system_job", retention.WORKER_ACTOR_REF, retention.WORKER_ACTOR_REF),
                ("human", "dean-mercer", None),
            ],
            [
                ("human", "dean-mercer", None),
                ("system_job", retention.WORKER_ACTOR_REF, retention.WORKER_ACTOR_REF),
            ],
        ):
            conn_bad = _ScriptedConn(union_handler(combined_rows))
            with conn_bad.cursor() as cur:
                self.assertEqual(
                    retention._pause_event_info(cur, T1, CARD_1, PAUSE_WORKER),
                    (True, False),
                    f"must fail closed for combined rows={combined_rows!r}",
                )
            self.assertEqual(len(conn_bad.executed), 1)

        # (c) No rows in either table -> (False, False)
        conn_none = _ScriptedConn(union_handler([]))
        with conn_none.cursor() as cur:
            self.assertEqual(
                retention._pause_event_info(cur, T1, CARD_1, PAUSE_WORKER),
                (False, False),
            )
        self.assertEqual(len(conn_none.executed), 1)

    def test_resume_retention_clock_skips_worker_pauses_on_none_and_refuses_explicit_worker_pause_id(self):
        nominal = FIXED_T0 + timedelta(days=7)
        resume_t = FIXED_T0 + timedelta(days=10)
        resumed_updates: list[str] = []
        staged_payloads: list[dict] = []

        def pause_events_handler(sql, params):
            if params and params[2] == PAUSE_WORKER:
                return [("system_job", retention.WORKER_ACTOR_REF, retention.WORKER_ACTOR_REF)]
            if params and params[2] == PAUSE_MANUAL:
                return [("human", "shield-officer", None)]
            return []

        def make_conn(pauses):
            return _ScriptedConn(
                [
                    (
                        lambda sql, _p: "FROM spine.retention_clocks" in sql,
                        [(f"report:{REP_1}", "report_content", "pol-7d", nominal, "paused")],
                    ),
                    (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "reporter-a@example.edu")]),
                    (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql, [(DEK_1, None)]),
                    (lambda sql, _p: "FROM spine.retention_pauses" in sql and "FOR UPDATE" in sql, pauses),
                    (lambda sql, _p: "FROM spine.events" in sql, pause_events_handler),
                    (lambda sql, _p: "FROM spine.event_staging" in sql, []),
                    (
                        lambda sql, _p: "UPDATE spine.retention_pauses SET resumed_at" in sql,
                        lambda _s, p: resumed_updates.append(p[2]) or [],
                    ),
                    (
                        lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                        lambda _s, p: staged_payloads.append(json.loads(p[2])) or [],
                    ),
                ]
                + _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")
            )

        # (a) pause_id=None with manual + worker pause -> resumes ONLY manual, keeps state='paused'
        conn_mix = make_conn([
            (PAUSE_MANUAL, "discovery", FIXED_T0 + timedelta(days=8), None),
            (PAUSE_WORKER, "hold", FIXED_T0 + timedelta(days=7), None),
        ])
        with patch("packages.spine.retention.holds_role", return_value=True):
            out = retention.resume_retention_clock(
                conn_mix,
                tenant_id=T1,
                clock_id=CLK_1,
                resumed_by="shield-officer",
                reason="Fictional manual pause release.",
                pause_id=None,
                now=resume_t,
            )
        self.assertEqual(out["resumed_pause_ids"], [PAUSE_MANUAL])
        self.assertEqual(resumed_updates, [PAUSE_MANUAL])
        self.assertEqual(out["state"], "paused")
        # Only manual pause [T0+8d, T0+10d] = +2d (NOT worker pause +3d)
        self.assertEqual(out["effective_expires_at"], nominal + timedelta(days=2))
        self.assertEqual([p["pause_id"] for p in staged_payloads], [PAUSE_MANUAL])

        # (b) Explicit pause_id naming worker pause -> ValueError, writes nothing
        resumed_updates.clear()
        conn_exp = make_conn([(PAUSE_WORKER, "hold", FIXED_T0 + timedelta(days=7), None)])
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaisesRegex(ValueError, "worker"):
                retention.resume_retention_clock(
                    conn_exp,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    resumed_by="shield-officer",
                    reason="Fictional attempt to resume worker pause.",
                    pause_id=PAUSE_WORKER,
                    now=resume_t,
                )
        self.assertEqual(resumed_updates, [])

        # (c) pause_id=None when ONLY a worker pause exists -> ValueError, writes nothing
        conn_only_w = make_conn([(PAUSE_WORKER, "hold", FIXED_T0 + timedelta(days=7), None)])
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(ValueError):
                retention.resume_retention_clock(
                    conn_only_w,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    resumed_by="shield-officer",
                    reason="Fictional resume with only worker pause open.",
                    pause_id=None,
                    now=resume_t,
                )
        self.assertEqual(resumed_updates, [])


class Issue2938BackfillIsolationTest(unittest.TestCase):
    """[P1] #2938: Per-report backfill isolation with zero-PII errors and Phase 2 continuity."""

    def test_boundary_received_at_isolated_healthy_backfills_and_phase2_succeed(self):
        ten_years = retention.MAX_RETENTION_SECONDS
        boundary_ts = datetime(9995, 1, 1, tzinfo=timezone.utc)
        inserted_subjects: list[str] = []
        due_t = FIXED_T0 + timedelta(days=1)

        conn = _ScriptedConn(
            [
                (
                    lambda sql, _p: "FROM spine.retention_policies" in sql,
                    [("pol-10y", ten_years)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r WHERE r.tenant_id" in sql,
                    [
                        (REP_1, FIXED_T0, FIXED_T0.isoformat()),
                        (REP_2, boundary_ts, None),  # 9995-01-01 + 10y -> ValueError!
                        (REP_3, FIXED_T0 + timedelta(hours=1), None),
                    ],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_clocks" in sql,
                    lambda _s, p: inserted_subjects.append(p[1]) or [(CLK_1,)],
                ),
                # Phase 2 candidate slice ready to shred
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "reporter-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "healthy report words", "received", "none")],
                ),
                (lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql, [(CLK_1,)]),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-10y", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "FROM spine.intake_overflow" in sql, [(False,)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            with self.assertRaises(retention.RetentionSweepPartial) as cm:
                retention.sweep_retention(conn, tenant_id=T1, now=due_t)
        res = cm.exception.report

        # Both healthy reports backfilled; poisoned REP_2 isolated with zero PII; Phase 2 shredded!
        self.assertEqual(inserted_subjects, [f"report:{REP_1}", f"report:{REP_3}"])
        self.assertEqual(res.get("attached"), 2)
        self.assertEqual(res.get("failed_backfills"), 1)
        self.assertEqual(
            res.get("backfill_errors"),
            [{"report_id": REP_2, "error_type": "ValueError"}],
        )
        self.assertEqual(res.get("shredded"), 1)
        mock_shred.assert_called_once_with(conn, tenant_id=T1, dek_id=DEK_1)

    def test_backfill_world_error_propagates(self):
        conn = _ScriptedConn(
            [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, [("pol-7d", 7 * 86400)]),
                (
                    lambda sql, _p: "FROM spine.reports r WHERE r.tenant_id" in sql,
                    [(REP_1, FIXED_T0, None)],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_clocks" in sql,
                    lambda _s, _p: (_ for _ in ()).throw(OSError("simulated DB drop")),
                ),
            ]
            + _base_handlers()
        )
        with self.assertRaises(OSError):
            retention._backfill_missing_clocks(conn, tenant_id=T1, errors=[])


class Issue2940CausalityAndStagingTimestampsTest(unittest.TestCase):
    """[P1] #2940: `lift_legal_hold` EXCL lock + `created_at = clock_timestamp()` everywhere."""

    def test_lift_legal_hold_acquires_excl_advisory_lock_before_legal_holds_for_update(self):
        due_t = FIXED_T0 + timedelta(days=1)
        conn = _ScriptedConn(
            [
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, FIXED_T0, None)],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
            ]
            + _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            retention.lift_legal_hold(
                conn,
                tenant_id=T1.upper(),
                hold_id=HOLD_1,
                lifted_by="shield-officer",
                reason="Fictional causality test lift.",
                now=due_t,
            )
        sqls = [s for s, _ in conn.executed]
        adv_idx = next(
            (i for i, (s, p) in enumerate(conn.executed)
             if "pg_advisory_xact_lock(" in s and p == (f"retention:legal_hold:{T1}",)),
            -1,
        )
        hold_idx = next(
            (i for i, s in enumerate(sqls) if "FROM spine.legal_holds" in s and "FOR UPDATE" in s),
            -1,
        )
        self.assertGreaterEqual(adv_idx, 0, "lift_legal_hold must acquire canonical EXCL legal_hold advisory lock")
        self.assertGreater(hold_idx, adv_idx)

    def test_every_event_staging_insert_in_retention_passes_clock_timestamp(self):
        src_path = pathlib.Path(retention.__file__).resolve()
        src = src_path.read_text(encoding="utf-8")
        # Extract each cur.execute(... "INSERT INTO spine.event_staging" ...) block
        blocks = re.findall(
            r'INSERT INTO spine\.event_staging.*?\)\s*,',
            src,
            flags=re.DOTALL,
        )
        self.assertGreaterEqual(len(blocks), 9, f"expected >=9 event_staging inserts, got {len(blocks)}")
        for i, blk in enumerate(blocks):
            self.assertIn("created_at", blk, f"staging insert #{i} missing created_at column: {blk}")
            self.assertIn("clock_timestamp()", blk, f"staging insert #{i} missing clock_timestamp(): {blk}")


class Issue2941InputValidationAndMalformedScopeLiftTest(unittest.TestCase):
    """[P2] #2941: strict `_require_aware_utc`, unhashable inputs, malformed-scope lift."""

    def test_require_aware_utc_rejects_none_and_optional_now_utc_defaults(self):
        with self.assertRaises(ValueError):
            retention._require_aware_utc(None, "started_at")
        with self.assertRaises(ValueError):
            retention.effective_expiry(None, [])  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            retention._merged_pause_span([(None, FIXED_T0)])  # type: ignore[list-item]

        conn_unused = _ScriptedConn(_base_handlers())
        with self.assertRaises(ValueError):
            retention.attach_report_clock(
                conn_unused,
                tenant_id=T1,
                report_id=REP_1,
                started_at=None,  # type: ignore[arg-type]
            )
        self.assertEqual(conn_unused.executed, [])

        # _optional_now_utc(None) returns aware UTC; rejects naive
        defaulted = retention._optional_now_utc(None, "now")
        self.assertIsInstance(defaulted, datetime)
        self.assertEqual(defaulted.utcoffset(), timedelta(0))
        with self.assertRaises(ValueError):
            retention._optional_now_utc(datetime(2026, 11, 1, 12, 0), "now")

    def test_unhashable_data_class_and_cause_raise_value_error_never_type_error(self):
        conn_unused = _ScriptedConn(_base_handlers())
        for bad in (["report_content"], {"a": 1}, None, 123):
            with self.assertRaises(ValueError, msg=f"_validate_data_class({bad!r})"):
                retention._validate_data_class(bad)
            with self.assertRaises(ValueError, msg=f"establish_retention_policy(data_class={bad!r})"):
                retention.establish_retention_policy(
                    conn_unused,
                    tenant_id=T1,
                    policy_ref="pol-7d",
                    retention_seconds=7 * 86400,
                    established_by="dean-mercer",
                    data_class=bad,  # type: ignore[arg-type]
                    now=FIXED_T0,
                )
            with self.assertRaises(ValueError, msg=f"active_retention_policy(data_class={bad!r})"):
                retention.active_retention_policy(
                    conn_unused,
                    tenant_id=T1,
                    data_class=bad,  # type: ignore[arg-type]
                )
            with self.assertRaises(ValueError, msg=f"pause_retention_clock(cause={bad!r})"):
                retention.pause_retention_clock(
                    conn_unused,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    cause=bad,  # type: ignore[arg-type]
                    paused_by="shield-officer",
                    reason="Fictional bad cause.",
                    now=FIXED_T0,
                )
        self.assertEqual(conn_unused.executed, [])

    def test_lift_legal_hold_malformed_scope_falls_back_to_tenant_cards_and_stages_events(self):
        due_t = FIXED_T0 + timedelta(days=1)
        for bad_scope in (
            {"kind": "unknown_kind"},
            {"kind": "card", "card_id": "not-a-uuid"},
            {"kind": "tenant", "extra": True},
            "not-even-a-dict",
        ):
            staged_cards: list[str] = []
            conn = _ScriptedConn(
                [
                    (
                        lambda sql, _p: "FROM spine.operator_roles" in sql and "shield_officer" in sql,
                        [(OP_SHIELD_ID, "shield-officer")],
                    ),
                    (
                        lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                        [(bad_scope, FIXED_T0, None)],
                    ),
                    (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
                    (
                        lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                        lambda _s, p: staged_cards.append(p[1]) or [],
                    ),
                ]
                + _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                res = retention.lift_legal_hold(
                    conn,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="shield-officer",
                    reason="Fictional malformed-scope lift.",
                    now=due_t,
                )
            self.assertEqual(res["affected_cards"], [CARD_1, CARD_2])
            self.assertEqual(staged_cards, [CARD_1, CARD_2])


class TestP03115ProtectiveHoldPreservation(unittest.TestCase):
    """[P0] #3115: Independent protective card holds on shielded elevated cards
    (zero spoliation when unrelated active card holds exist, zero future-now
    shield-officer lockout, and two_person_review preservation)."""

    def _elevated_handler(self, card_id: str, implicated: list[str]):
        return (
            lambda sql, _p: "implicated_refs" in sql and "shield_level = 'elevated'" in sql,
            [(card_id, implicated)],
        )

    def test_3115_part1a_unrelated_active_card_hold_does_not_suppress_protective_hold(self):
        """[P0 #3115 Part 1a] Lifting broad hold H_broad (Matter #2) while an unrelated
        active kind='card' hold H_card_1 (Matter #1) exists on shielded card_elev MUST
        still install an independent WORKER_ACTOR_REF protective hold tied to H_broad,
        and lifting a second distinct broad hold H_broad_2 MUST produce a distinct
        protective hold ID (keyed strictly on source hold_id + card_id)."""
        due_t = FIXED_T0 + timedelta(days=1)
        hold_2 = "00000000-0000-4000-8000-000000000089"

        for scope in (
            {"kind": "tenant"},
            {"kind": "person", "person_ref": "shielded-reporter@example.edu"},
        ):
            prot_ids_by_source: list[str] = []
            for src_hold_id in (HOLD_1, hold_2):
                inserted_holds: list[tuple[str, tuple]] = []
                staged_events: list[tuple[str, str, dict]] = []
                conn = _ScriptedConn(
                    [
                        self._elevated_handler(CARD_1, [OP_DEAN_ID]),
                        (
                            lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                            [(scope, FIXED_T0, None, "shield-officer", None)],
                        ),
                        # Unrelated active Matter #1 kind='card' hold on CARD_1 exists!
                        # The buggy over-broad dedup query would match this and skip INSERT.
                        (
                            lambda sql, _p: (
                                "FROM spine.legal_holds" in sql
                                and "jsonb_build_object('kind', 'card', 'card_id', %s::text)" in sql
                            ),
                            [(1,)],
                        ),
                        (
                            lambda sql, _p: "INSERT INTO spine.legal_holds" in sql,
                            lambda s, p: inserted_holds.append((s, p))
                            or [(p[-1] if len(p) >= 6 else "00000000-0000-4000-8000-0000000000fa", FIXED_T0)],
                        ),
                        (
                            lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                            lambda s, p: staged_events.append((s, p[1], json.loads(p[2]))) or [],
                        ),
                        (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
                    ]
                    + _base_handlers()
                )
                with patch("packages.spine.retention.holds_role", return_value=True):
                    res = retention.lift_legal_hold(
                        conn,
                        tenant_id=T1,
                        hold_id=src_hold_id,
                        lifted_by="dean-mercer",
                        reason="Fictional lift of Matter #2 broad hold while Matter #1 card hold is active.",
                        now=due_t,
                    )
                self.assertEqual(res["affected_cards"], [CARD_2])
                # Must NEVER issue the over-broad kind='card' dedup SELECT!
                self.assertFalse(
                    any(
                        "FROM spine.legal_holds" in s
                        and "jsonb_build_object('kind', 'card', 'card_id', %s::text)" in s
                        for s, _ in conn.executed
                    ),
                    "lift_legal_hold must never deduplicate against unrelated active kind='card' holds",
                )
                # Independent protective hold MUST be inserted despite active H_card_1!
                self.assertEqual(
                    len(inserted_holds),
                    1,
                    f"expected independent protective hold for source hold {src_hold_id}",
                )
                ins_sql, ins_params = inserted_holds[0]
                self.assertIn("ON CONFLICT (hold_id) DO NOTHING", ins_sql)
                self.assertEqual(json.loads(ins_params[1]), {"kind": "card", "card_id": CARD_1})
                self.assertEqual(ins_params[2], retention.WORKER_ACTOR_REF)
                prot_hid = ins_params[5]
                prot_ids_by_source.append(prot_hid)

                # Protective hold_placed event staged on CARD_1 with source hold reference & zero dean-mercer leak
                prot_ev = [e for e in staged_events if e[1] == CARD_1]
                self.assertEqual(len(prot_ev), 1)
                self.assertIn("retention.hold_placed", prot_ev[0][0])
                self.assertEqual(prot_ev[0][2]["hold_id"], prot_hid)
                self.assertEqual(prot_ev[0][2]["preserved_from_hold_id"], src_hold_id)
                self.assertNotIn("dean-mercer", json.dumps(prot_ev[0][2]))

            # Two distinct lifted broad holds MUST produce two distinct protective hold IDs
            self.assertNotEqual(prot_ids_by_source[0], prot_ids_by_source[1])

        # Strict idempotency on the SAME (tenant_id, source_hold_id, card_id):
        # when ON CONFLICT (hold_id) DO NOTHING returns 0 rows, zero hold_placed event is staged.
        staged_idem: list[tuple[str, str, dict]] = []
        conn_idem = _ScriptedConn(
            [
                self._elevated_handler(CARD_1, [OP_DEAN_ID]),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, FIXED_T0, None, "shield-officer", None)],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.legal_holds" in sql,
                    [],  # ON CONFLICT (hold_id) DO NOTHING -> 0 rows returned
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                    lambda s, p: staged_idem.append((s, p[1], json.loads(p[2]))) or [],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            res_idem = retention.lift_legal_hold(
                conn_idem,
                tenant_id=T1,
                hold_id=HOLD_1,
                lifted_by="dean-mercer",
                reason="Fictional idempotent conflict replay.",
                now=due_t,
            )
        self.assertEqual(res_idem["affected_cards"], [CARD_2])
        self.assertEqual([e for e in staged_idem if e[1] == CARD_1], [])

    def test_3115_part1b_future_lift_now_preserves_original_placed_at_and_two_person_review(self):
        """[P0 #3115 Part 1b] When implicated caller lifts H_broad with a future `now`
        (e.g. 2050-01-01Z), H_prot MUST preserve H_broad.placed_at (never caller's `at`)
        and H_broad.two_person_review (never NULL), so shield-officer can lift H_prot
        at real time without lockout."""
        future_attack_now = datetime(2050, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
        real_lift_now = FIXED_T0 + timedelta(days=2)
        orig_tpr = {"reviewer": "counsel-reed@example.edu", "matter": "M2-2026", "approved": True}

        inserted_holds: list[tuple[str, tuple]] = []
        staged_events: list[tuple[str, str, dict]] = []
        conn = _ScriptedConn(
            [
                self._elevated_handler(CARD_1, [OP_DEAN_ID]),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, FIXED_T0, None, "shield-officer", orig_tpr)],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.legal_holds" in sql,
                    lambda s, p: inserted_holds.append((s, p))
                    or [(p[5] if len(p) >= 6 else "00000000-0000-4000-8000-0000000000fb", p[4] if len(p) >= 5 else p[3])],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                    lambda s, p: staged_events.append((s, p[1], json.loads(p[2]))) or [],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            res = retention.lift_legal_hold(
                conn,
                tenant_id=T1,
                hold_id=HOLD_1,
                lifted_by="dean-mercer",
                reason="Fictional future-timestamp lift attempt.",
                now=future_attack_now,
            )
        self.assertEqual(res["affected_cards"], [CARD_2])
        self.assertEqual(len(inserted_holds), 1)
        ins_sql, ins_params = inserted_holds[0]

        # SELECT ... FOR UPDATE must have fetched two_person_review
        select_hold_sqls = [
            s for s, _ in conn.executed if "FROM spine.legal_holds" in s and "FOR UPDATE" in s
        ]
        self.assertEqual(len(select_hold_sqls), 1)
        self.assertIn("two_person_review", select_hold_sqls[0])

        # INSERT must NOT hardcode NULL for two_person_review and MUST preserve both
        # H_broad.two_person_review and H_broad.placed_at (NEVER future_attack_now!)
        self.assertNotIn(", NULL, ", ins_sql)
        self.assertEqual(json.loads(ins_params[1]), {"kind": "card", "card_id": CARD_1})
        self.assertEqual(ins_params[2], retention.WORKER_ACTOR_REF)
        self.assertEqual(json.loads(ins_params[3]), orig_tpr)
        self.assertEqual(ins_params[4], FIXED_T0)
        self.assertNotEqual(ins_params[4], future_attack_now)

        # Staged protective hold_placed event on CARD_1 uses FIXED_T0, never 2050-01-01Z
        prot_ev = [e for e in staged_events if e[1] == CARD_1]
        self.assertEqual(len(prot_ev), 1)
        self.assertEqual(prot_ev[0][2]["placed_at"], FIXED_T0.isoformat())
        self.assertNotIn("2050", json.dumps(prot_ev[0][2]))
        self.assertNotIn("dean-mercer", json.dumps(prot_ev[0][2]))

        # shield-officer lifting H_prot at real time (2026-11-03, well before 2050) SUCCEEDS!
        prot_hid = ins_params[5]
        prot_placed_at = ins_params[4]
        conn_shield = _ScriptedConn(
            [
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "card", "card_id": CARD_1}, prot_placed_at, None, retention.WORKER_ACTOR_REF, orig_tpr)],
                ),
                (lambda sql, _p: "SELECT card_id FROM spine.cards" in sql, [(CARD_1,)]),
            ]
            + _base_handlers(op_id=OP_SHIELD_ID, op_handle="shield-officer")
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            lifted_prot = retention.lift_legal_hold(
                conn_shield,
                tenant_id=T1,
                hold_id=prot_hid,
                lifted_by="shield-officer",
                reason="Fictional Matter #2 real-time lift by shield-officer.",
                now=real_lift_now,
            )
        self.assertEqual(lifted_prot["hold_id"], prot_hid)
        self.assertEqual(lifted_prot["affected_cards"], [CARD_1])

        # Also verify two_person_review=None on H_broad stays None (SQL NULL) on H_prot
        inserted_none: list[tuple[str, tuple]] = []
        conn_none = _ScriptedConn(
            [
                self._elevated_handler(CARD_1, [OP_DEAN_ID]),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, FIXED_T0, None, "shield-officer", None)],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.legal_holds" in sql,
                    lambda s, p: inserted_none.append((s, p)) or [(p[5], p[4])],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,), (CARD_2,)]),
            ]
            + _base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            retention.lift_legal_hold(
                conn_none,
                tenant_id=T1,
                hold_id=HOLD_1,
                lifted_by="dean-mercer",
                reason="Fictional lift of broad hold without two_person_review.",
                now=future_attack_now,
            )
        self.assertEqual(len(inserted_none), 1)
        self.assertIsNone(inserted_none[0][1][3])
        self.assertEqual(inserted_none[0][1][4], FIXED_T0)


if __name__ == "__main__":
    unittest.main()
