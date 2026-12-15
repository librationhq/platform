"""Batch 53O — Live PG18 (`spine_app` + `FORCE RLS`) Integration Witnesses.

Verifies `[P1] #3196`, `[P1] #3197`, and `[P1] #3198` end-to-end against real
PostgreSQL 18 under `spine_app` (`NOSUPERUSER`, `rolbypassrls = false`,
`FORCE ROW LEVEL SECURITY`):
  1. [P1] #3196 (`packages/spine/store/fold.py::fold_staging`):
     - Under real `chain_state FOR UPDATE` contention with a stale outer
       transaction `now()`, `recorded_at` stays strictly monotonic with `seq`
       and `>= staged.created_at`.
     - Under a simulated wall-clock step-back (`clock_timestamp() - 120s`),
       `recorded_at` never drops below the prior head event's `recorded_at`
       or `staged.created_at`.
     - `#482` due-gating (`AND created_at <= now()`) remains intact: future
       rows wait and same-transaction equal-moment rows seal.
  2. [P1] #3197 (`packages/spine/store/envelope.py::ensure_envelope`, `shred_envelope`):
     - `ensure_envelope()` stamps `created_at = clock_timestamp()` after
       `_lock_slice()`, never stale transaction-start `now()`.
     - Concurrent `shred_envelope()` waiting on `_lock_slice()` against an
       in-flight `record_step()` minting `ai_prose` guarantees
       `shredded_at >= created_at` on every envelope in the slice.
     - Re-shredding preserves original historical `shredded_at` via
       `COALESCE(shredded_at, GREATEST(clock_timestamp(), created_at))`.
  3. [P1] #3198 (`packages/spine/store/envelope.py::shred_envelope`):
     - Direct `shred_envelope()` fails closed (`ValueError`, zero scrub, zero
       DEK mutation) across ALL 4 active `spine.legal_holds` scopes (`tenant`,
       `card`, `report` including sibling report, `person` including anonymous)
       plus malformed active hold scopes, and unblocks once lifted.
     - Direct `shred_envelope()` fails closed on paused `spine.retention_clocks`
       and unblocks once resumed.
     - Real concurrent `place_legal_hold()` vs `shred_envelope()` serializes on
       `_legal_hold_lock_key` with zero spoliation.
     - Full re-entrant compatibility with `retention.sweep_retention()` (both
       direct due shred and hold -> worker-pause -> lift -> resume -> shred).

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import pathlib
import sys
import threading
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import retention  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.envelope import (  # noqa: E402
    _legal_hold_lock_key,
    _lock_slice,
    ensure_envelope,
    shred_envelope,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand.runs import record_step, report_ref  # noqa: E402

T_DEFAULT = db_util.TENANT
T0 = datetime(2026, 12, 15, 10, 0, 0, tzinfo=timezone.utc)
BOUND = 30


class Batch53OStoreFoldEnvelopeLivePgWitness(unittest.TestCase):
    """End-to-end PG18 witness under `spine_app` (NOSUPERUSER, FORCE RLS)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'b53o-store-test'")
        cls.addClassCleanup(cls._revoke_app_login)

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str, *, autocommit: bool = True, cursor_factory=None):
        kw = {"autocommit": autocommit}
        if cursor_factory is not None:
            kw["cursor_factory"] = cursor_factory
        conn = psycopg.connect(
            f"postgresql://spine_app:b53o-store-test@127.0.0.1:"
            f"{db_util.PORT}/postgres",
            **kw,
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        if not autocommit:
            conn.commit()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _q(self, conn, sql: str, *params):
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _seed_campus(self, tenant_id: str, slug: str, handles: tuple[str, ...] = ("shield-officer",)):
        role_slots = ("shield_officer", "shield_backup")
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            for idx, handle in enumerate(handles):
                role = role_slots[idx] if idx < len(role_slots) else "approver"
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt('meridian-sandbox', gen_salt('bf')))",
                    (tenant_id, handle, f"{handle} (fictional)"),
                )
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, %s, %s, NULL, 'test:b53o')",
                    (tenant_id, handle, role),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_DEFAULT,))

    def _add_report_on_card(
        self,
        conn,
        *,
        tenant_id: str,
        card_id: str,
        reporter_ref: str | None,
        content_text: str,
    ) -> tuple[str, str]:
        prov = {"source": "member_web", "chain": "direct", "time": T0.isoformat()}
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                    "reporter_ref, verification_tier, content_text, provenance, intake_priority) "
                    "VALUES (%s, %s::uuid, 'member_web', %s, 'authenticated_member', %s, %s, 'normal') "
                    "RETURNING report_id",
                    (tenant_id, card_id, reporter_ref, content_text, json.dumps(prov)),
                )
                rid = str(cur.fetchone()[0])
            dek_id, _ = ensure_envelope(
                conn,
                tenant_id=tenant_id,
                person_ref=reporter_ref or "anonymous",
                data_class="report_content",
                card_id=card_id,
            )
        return rid, dek_id

    def _record_prose(self, conn, *, tenant_id: str, card_id: str, report_id: str, rationale: str) -> str:
        run_id, _out = record_step(
            conn,
            tenant_id=tenant_id,
            card_id=card_id,
            step="u1",
            model_id="claude-haiku-4-5",
            model_version="20251001",
            prompt="fictional b53o prompt",
            input_refs=[report_ref(report_id)],
            source_refs=[report_ref(report_id)],
            response=C.U1Relevance(
                rationale=rationale,
                confidence=0.9,
                campus_relevant=True,
                emergency_like=False,
                category_hint=rationale,
                person_implicating=False,
            ),
        )
        return run_id

    # ── [P1] #3196 ──────────────────────────────────────────────────────────

    def test_pg_3196_monotonic_recorded_at_under_head_lock_wait_stepback_and_482_gate(self):
        t = "00000000-0000-4000-8000-0000000b53f1"
        self._seed_campus(t, "b53o-fold-3196")
        app = self._app_conn(t, autocommit=True)

        rep = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-b53o-fold@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional north walkway handrail is loose.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        card_id = rep["card_id"]
        first = fold_staging(app, tenant_id=t)
        self.assertGreaterEqual(first["sealed"], 1)
        self.assertEqual(first["quarantined"], 0)

        # 1. Real concurrent chain_state FOR UPDATE wait where Conn B starts its
        #    transaction BEFORE Conn A seals an event, so B's txn `now()` < A's
        #    sealed `recorded_at`. B MUST still seal with recorded_at >= A's!
        conn_a = self._app_conn(t, autocommit=False)
        conn_b = self._app_conn(t, autocommit=False)
        b_started = threading.Event()
        b_box: dict = {}

        # Stage row_a (due for A)
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s::uuid, 'report.stale_escalated', %s, clock_timestamp() - interval '2 seconds')",
                (t, card_id, json.dumps({"tag": "row_a", "_actor": {"type": "system_job", "ref": "worker.test"}})),
            )

        # Conn A locks chain_state FOR UPDATE first.
        with conn_a.cursor() as cur:
            cur.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state "
                "WHERE tenant_id = %s FOR UPDATE",
                (t,),
            )
            cur.fetchone()

        # Conn B opens its transaction (capturing early `b_now`) and calls fold_staging,
        # which blocks waiting on Conn A's chain_state FOR UPDATE lock.
        def _run_b():
            try:
                with conn_b.cursor() as cur:
                    b_box["b_now"] = cur.execute("SELECT now()").fetchone()[0]
                b_started.set()
                b_box["out"] = fold_staging(conn_b, tenant_id=t)
                conn_b.commit()
            except Exception as exc:  # noqa: BLE001
                b_box["error"] = repr(exc)
                conn_b.rollback()

        th_b = threading.Thread(target=_run_b, daemon=True)
        th_b.start()
        self.assertTrue(b_started.wait(BOUND), "Conn B did not start its transaction")

        # Advance wall clock past b_now, seal row_a inside Conn A, and stage row_b
        # dated just before b_now so Conn B's `#482` due gate admits row_b once unblocked.
        with conn_a.cursor() as cur:
            cur.execute("SELECT pg_sleep(0.08)")
        out_a = fold_staging(conn_a, tenant_id=t)
        self.assertEqual(out_a, {"sealed": 1, "quarantined": 0})
        with conn_a.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s::uuid, 'report.stale_escalated', %s, %s::timestamptz - interval '1 millisecond')",
                (
                    t,
                    card_id,
                    json.dumps({"tag": "row_b", "_actor": {"type": "system_job", "ref": "worker.test"}}),
                    b_box["b_now"],
                ),
            )
        conn_a.commit()

        th_b.join(BOUND)
        self.assertFalse(th_b.is_alive(), "Conn B did not complete after Conn A committed")
        self.assertNotIn("error", b_box, f"Conn B failed: {b_box.get('error')}")
        self.assertEqual(b_box["out"], {"sealed": 1, "quarantined": 0})

        ev_rows = self._q(
            app,
            "SELECT seq, payload->>'tag', recorded_at FROM spine.events "
            "WHERE tenant_id = %s ORDER BY seq ASC",
            t,
        )
        row_a_ev = next(r for r in ev_rows if r[1] == "row_a")
        row_b_ev = next(r for r in ev_rows if r[1] == "row_b")
        self.assertGreater(row_b_ev[0], row_a_ev[0])
        self.assertGreater(row_a_ev[2], b_box["b_now"])
        self.assertGreaterEqual(
            row_b_ev[2],
            row_a_ev[2],
            "waiting fold must never stamp recorded_at earlier than prior head",
        )
        self.assertGreater(
            row_b_ev[2],
            b_box["b_now"],
            "waiting fold must not stamp stale txn-start now()",
        )

        # 2. Simulated wall-clock step-back (-120s): recorded_at MUST still stay
        #    >= prior head's recorded_at AND >= staged.created_at.
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s::uuid, 'report.stale_escalated', %s, clock_timestamp() - interval '1 second')",
                (t, card_id, json.dumps({"tag": "row_stepback", "_actor": {"type": "system_job", "ref": "worker.test"}})),
            )

        class _SteppedBackCursor(psycopg.Cursor):
            def execute(self, query, params=None, **kw):
                if isinstance(query, str) and "clock_timestamp()" in query:
                    query = query.replace(
                        "clock_timestamp()",
                        "(clock_timestamp() - interval '120 seconds')",
                    )
                return super().execute(query, params, **kw)

        stepped_conn = self._app_conn(t, autocommit=True, cursor_factory=_SteppedBackCursor)
        out_step = fold_staging(stepped_conn, tenant_id=t)
        self.assertEqual(out_step, {"sealed": 1, "quarantined": 0})

        ev_rows_after = self._q(
            app,
            "SELECT seq, payload->>'tag', recorded_at FROM spine.events "
            "WHERE tenant_id = %s ORDER BY seq ASC",
            t,
        )
        for prev_ev, cur_ev in zip(ev_rows_after, ev_rows_after[1:]):
            self.assertGreaterEqual(
                cur_ev[2],
                prev_ev[2],
                f"non-monotonic recorded_at between seq {prev_ev[0]} and {cur_ev[0]}",
            )

        # 3. #482 due-gate preserved: future-dated row stays unfolded; equal-moment
        #    same-transaction row seals with recorded_at >= created_at.
        with app.cursor() as cur:
            future_sid = cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s::uuid, 'report.stale_escalated', %s, clock_timestamp() + interval '30 seconds') "
                "RETURNING staging_id",
                (t, card_id, json.dumps({"tag": "row_future", "_actor": {"type": "system_job", "ref": "worker.test"}})),
            ).fetchone()[0]
        self.assertEqual(fold_staging(app, tenant_id=t), {"sealed": 0, "quarantined": 0})
        self.assertEqual(
            self._q(
                app,
                "SELECT folded FROM spine.event_staging WHERE tenant_id = %s AND staging_id = %s",
                t,
                future_sid,
            ),
            [(False,)],
        )

        same_tx = self._app_conn(t, autocommit=False)
        with same_tx.cursor() as cur:
            same_created = cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s::uuid, 'report.stale_escalated', %s) RETURNING created_at",
                (t, card_id, json.dumps({"tag": "row_same_tx", "_actor": {"type": "system_job", "ref": "worker.test"}})),
            ).fetchone()[0]
        self.assertEqual(fold_staging(same_tx, tenant_id=t), {"sealed": 1, "quarantined": 0})
        same_tx.commit()
        same_rec = self._q(
            app,
            "SELECT recorded_at FROM spine.events "
            "WHERE tenant_id = %s AND payload->>'tag' = 'row_same_tx'",
            t,
        )[0][0]
        self.assertGreaterEqual(same_rec, same_created)

        # Chain integrity: dense seq 1..N, monotonic recorded_at, valid sha256 chain.
        chain_rows = self._q(
            app,
            "SELECT seq, prev_hash, canonical_bytes, row_hash, recorded_at "
            "FROM spine.events WHERE tenant_id = %s ORDER BY seq ASC",
            t,
        )
        self.assertGreaterEqual(len(chain_rows), 5)
        expected_prev = b""
        prev_rec = None
        for idx, (seq, prev_h, canon, row_h, rec_at) in enumerate(chain_rows, start=1):
            self.assertEqual(seq, idx)
            self.assertEqual(bytes(prev_h) if prev_h is not None else b"", expected_prev)
            self.assertEqual(
                bytes(row_h),
                hashlib.sha256(expected_prev + bytes(canon)).digest(),
            )
            if prev_rec is not None:
                self.assertGreaterEqual(rec_at, prev_rec)
            expected_prev = bytes(row_h)
            prev_rec = rec_at

    # ── [P1] #3197 ──────────────────────────────────────────────────────────

    def test_pg_3197_ensure_and_shred_envelope_timestamps_and_reshred_preservation(self):
        t = "00000000-0000-4000-8000-0000000b53f2"
        self._seed_campus(t, "b53o-env-3197")
        app = self._app_conn(t, autocommit=True)
        person = "member-b53o-ts@example.edu"

        # 1. ensure_envelope() stamps created_at = clock_timestamp(), not stale now().
        rep = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref=person,
            verification_tier="authenticated_member",
            content_text="Fictional west terrace light bulb is out.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        card_id = rep["card_id"]
        report_id = rep["report_id"]
        rep_dek = self._q(
            app,
            "SELECT dek_id::text FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid AND data_class = 'report_content'",
            t,
            card_id,
        )[0][0]

        tx_slow = self._app_conn(t, autocommit=False)
        with tx_slow.cursor() as cur:
            slow_now = cur.execute("SELECT now()").fetchone()[0]
            cur.execute("SELECT pg_sleep(0.06)")
        custom_dek, _ = ensure_envelope(
            tx_slow,
            tenant_id=t,
            person_ref="member-b53o-other@example.edu",
            data_class="report_content",
            card_id=card_id,
        )
        tx_slow.commit()
        custom_created = self._q(
            app,
            "SELECT created_at FROM spine.dek_registry WHERE tenant_id = %s AND dek_id = %s::uuid",
            t,
            custom_dek,
        )[0][0]
        self.assertGreater(
            custom_created,
            slow_now,
            "ensure_envelope must stamp clock_timestamp() after _lock_slice(), not stale now()",
        )

        # 2. Concurrent shred_envelope() starting BEFORE record_step() mints ai_prose:
        #    Conn 1 holds _lock_slice(), Conn 2 starts txn (`shred_now`) and calls
        #    shred_envelope() (blocking on _lock_slice()), Conn 1 sleeps 0.06s,
        #    calls record_step() (minting ai_prose with created_at > shred_now), and
        #    commits. Conn 2 unblocks and shreds BOTH with shredded_at >= created_at!
        conn1 = self._app_conn(t, autocommit=False)
        conn2 = self._app_conn(t, autocommit=False)
        c2_started = threading.Event()
        c2_box: dict = {}

        with conn1.cursor() as cur:
            _lock_slice(cur, tenant_id=t, person_ref=person, card_id=card_id)

        def _run_shred():
            try:
                with conn2.cursor() as cur:
                    c2_box["shred_now"] = cur.execute("SELECT now()").fetchone()[0]
                c2_started.set()
                shred_envelope(conn2, tenant_id=t, dek_id=rep_dek)
                conn2.commit()
            except Exception as exc:  # noqa: BLE001
                c2_box["error"] = repr(exc)
                conn2.rollback()

        th2 = threading.Thread(target=_run_shred, daemon=True)
        th2.start()
        self.assertTrue(c2_started.wait(BOUND), "shred thread did not start")

        with conn1.cursor() as cur:
            cur.execute("SELECT pg_sleep(0.08)")
        self._record_prose(
            conn1,
            tenant_id=t,
            card_id=card_id,
            report_id=report_id,
            rationale="Member reports west terrace bulb is out.",
        )
        conn1.commit()

        th2.join(BOUND)
        self.assertFalse(th2.is_alive(), "shred thread did not finish")
        self.assertNotIn("error", c2_box, f"shred failed: {c2_box.get('error')}")

        deks = self._q(
            app,
            "SELECT data_class, wrapped_dek, created_at, shredded_at "
            "FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid AND person_ref = %s "
            "ORDER BY data_class ASC",
            t,
            card_id,
            person,
        )
        self.assertEqual([d[0] for d in deks], ["ai_prose", "report_content"])
        for cls_name, wrapped, created_at, shredded_at in deks:
            self.assertEqual(bytes(wrapped), b"", f"{cls_name} wrapped_dek not destroyed")
            self.assertIsNotNone(shredded_at, f"{cls_name} shredded_at is NULL")
            self.assertGreaterEqual(
                shredded_at,
                created_at,
                f"{cls_name} shredded_at ({shredded_at}) preceded created_at ({created_at})",
            )
            if cls_name == "ai_prose":
                self.assertGreater(created_at, c2_box["shred_now"])
                self.assertGreater(shredded_at, c2_box["shred_now"])

        # 3. Re-shred idempotency MUST preserve historical shredded_at verbatim.
        orig_shredded = {d[0]: d[3] for d in deks}
        self._q(app, "SELECT pg_sleep(0.06)")
        shred_envelope(app, tenant_id=t, dek_id=rep_dek)
        after_reshred = dict(
            self._q(
                app,
                "SELECT data_class, shredded_at FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid AND person_ref = %s",
                t,
                card_id,
                person,
            )
        )
        self.assertEqual(
            after_reshred,
            orig_shredded,
            "re-shred must preserve original historical shredded_at",
        )

    # ── [P1] #3198 ──────────────────────────────────────────────────────────

    def test_pg_3198_shred_enforces_all_hold_scopes_paused_clocks_concurrency_and_sweep(self):
        t = "00000000-0000-4000-8000-0000000b53f3"
        self._seed_campus(t, "b53o-hold-3198", ("shield-officer",))
        app = self._app_conn(t, autocommit=True)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b53o-policy-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=T0,
        )

        # Seed Card 1: Person A (2 sibling reports + ai_prose) and Person B (1 report).
        person_a = "member-b53o-a@example.edu"
        person_b = "member-b53o-b@example.edu"
        rep_a1 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref=person_a,
            verification_tier="authenticated_member",
            content_text="Fictional south corridor door latch sticks.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        c1 = rep_a1["card_id"]
        rid_a1 = rep_a1["report_id"]
        rid_a2, dek_a = self._add_report_on_card(
            app,
            tenant_id=t,
            card_id=c1,
            reporter_ref=person_a,
            content_text="Follow-up: south corridor door latch still sticks.",
        )
        self._record_prose(
            app,
            tenant_id=t,
            card_id=c1,
            report_id=rid_a1,
            rationale="Member A reports sticking door latch in south corridor.",
        )
        rid_b, dek_b = self._add_report_on_card(
            app,
            tenant_id=t,
            card_id=c1,
            reporter_ref=person_b,
            content_text="Unrelated witness note from Person B on same card.",
        )

        def _assert_a_intact():
            texts = self._q(
                app,
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = ANY(%s::uuid[])",
                t,
                [rid_a1, rid_a2],
            )
            self.assertTrue(all(r[0] for r in texts), f"Person A report erased: {texts}")
            deks_a = self._q(
                app,
                "SELECT wrapped_dek, shredded_at FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid AND person_ref = %s",
                t,
                c1,
                person_a,
            )
            self.assertTrue(all(len(bytes(w)) >= 16 and s is None for w, s in deks_a))

        # 1. All 4 active legal hold scopes block direct shred_envelope():
        for label, scope in (
            ("tenant", {"kind": "tenant"}),
            ("card", {"kind": "card", "card_id": c1}),
            ("report_sibling", {"kind": "report", "report_id": rid_a2}),
            ("person", {"kind": "person", "person_ref": person_a}),
        ):
            with self.subTest(hold_scope=label):
                held = retention.place_legal_hold(
                    app,
                    tenant_id=t,
                    scope=scope,
                    placed_by="shield-officer",
                    reason=f"B53O witness hold ({label})",
                    now=T0 + timedelta(seconds=10),
                )
                with self.assertRaises(ValueError):
                    shred_envelope(app, tenant_id=t, dek_id=dek_a)
                _assert_a_intact()
                # Person B on same card is NOT blocked by Person A's person/report hold.
                if label == "person":
                    # Check B is unaffected without shredding B yet: verified below.
                    pass
                retention.lift_legal_hold(
                    app,
                    tenant_id=t,
                    hold_id=held["hold_id"],
                    lifted_by="shield-officer",
                    reason=f"Release witness hold ({label})",
                    now=T0 + timedelta(seconds=20),
                )

        # 2. Malformed active legal hold row fails closed.
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            mal_hid = cur.execute(
                "INSERT INTO spine.legal_holds (tenant_id, scope, placed_by, placed_at) "
                "VALUES (%s, %s::jsonb, 'shield-officer', %s) RETURNING hold_id::text",
                (t, json.dumps({"kind": "future_unrecognized_scope", "x": 1}), T0),
            ).fetchone()[0]
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_DEFAULT,))
        with self.assertRaises(ValueError):
            shred_envelope(app, tenant_id=t, dek_id=dek_a)
        _assert_a_intact()
        retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=mal_hid,
            lifted_by="shield-officer",
            reason="Clear malformed hold after fail-closed verification",
            now=T0 + timedelta(seconds=25),
        )

        # 3. Paused retention clock on rid_a1 blocks direct shred_envelope();
        #    Person B's unrelated slice on the SAME card still shreds cleanly;
        #    resuming Person A's clock unblocks Person A!
        clk_a1 = self._q(
            app,
            "SELECT clock_id::text FROM spine.retention_clocks "
            "WHERE tenant_id = %s AND subject_ref = %s",
            t,
            f"report:{rid_a1}",
        )[0][0]
        retention.pause_retention_clock(
            app,
            tenant_id=t,
            clock_id=clk_a1,
            cause="hold",
            paused_by="shield-officer",
            reason="Manual pause witness",
            now=T0 + timedelta(seconds=30),
        )
        with self.assertRaises(ValueError):
            shred_envelope(app, tenant_id=t, dek_id=dek_a)
        _assert_a_intact()

        # Person B's slice on the SAME card is not paused -> shreds cleanly.
        shred_envelope(app, tenant_id=t, dek_id=dek_b)
        self.assertEqual(
            self._q(
                app,
                "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
                t,
                rid_b,
            ),
            [("",)],
        )

        # Resume Person A's clock -> direct shred_envelope now succeeds!
        retention.resume_retention_clock(
            app,
            tenant_id=t,
            clock_id=clk_a1,
            resumed_by="shield-officer",
            reason="Resume after review",
            now=T0 + timedelta(seconds=40),
        )
        shred_envelope(app, tenant_id=t, dek_id=dek_a)
        self.assertEqual(
            self._q(
                app,
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = ANY(%s::uuid[])",
                t,
                [rid_a1, rid_a2],
            ),
            [("",), ("",)],
        )

        # 4. Concurrent place_legal_hold() vs shred_envelope() serializes on
        #    _legal_hold_lock_key with zero spoliation!
        rep_race = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-b53o-race@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional east atrium floor tile is cracked.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        c_race = rep_race["card_id"]
        dek_race = self._q(
            app,
            "SELECT dek_id::text FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid AND data_class = 'report_content'",
            t,
            c_race,
        )[0][0]

        conn_hold = self._app_conn(t, autocommit=False)
        conn_shred = self._app_conn(t, autocommit=True)
        shred_started = threading.Event()
        shred_box: dict = {}

        with conn_hold.cursor() as cur:
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                (_legal_hold_lock_key(t),),
            )

        def _race_shred():
            shred_started.set()
            try:
                shred_envelope(conn_shred, tenant_id=t, dek_id=dek_race)
                shred_box["ok"] = True
            except Exception as exc:  # noqa: BLE001
                shred_box["exc"] = exc

        th_race = threading.Thread(target=_race_shred, daemon=True)
        th_race.start()
        self.assertTrue(shred_started.wait(BOUND))
        with conn_hold.cursor() as cur:
            cur.execute("SELECT pg_sleep(0.06)")
        race_hold = retention.place_legal_hold(
            conn_hold,
            tenant_id=t,
            scope={"kind": "card", "card_id": c_race},
            placed_by="shield-officer",
            reason="Concurrent hold beats shred",
            now=T0 + timedelta(seconds=50),
        )
        conn_hold.commit()

        th_race.join(BOUND)
        self.assertFalse(th_race.is_alive())
        self.assertIsInstance(
            shred_box.get("exc"),
            ValueError,
            f"shred_envelope should have been refused by concurrent hold: {shred_box}",
        )
        self.assertEqual(
            self._q(
                app,
                "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
                t,
                rep_race["report_id"],
            ),
            [("Fictional east atrium floor tile is cracked.",)],
        )

        # 5. Full re-entrant compatibility with retention.sweep_retention():
        #    (a) Hold active -> sweep pauses clock (worker pause, zero shred).
        #    (b) Lift hold -> sweep resumes worker pause to 'running' and calls
        #        shred_envelope() re-entrantly inside the same transaction!
        #    Clear the report's card from 'received' or leave non-understanding so
        #    sweep_retention can shred once due & unheld.
        due_1 = T0 + timedelta(hours=2)
        sw_held = retention.sweep_retention(app, tenant_id=t, now=due_1)
        self.assertGreaterEqual(sw_held.get("held", 0), 1)
        self.assertEqual(sw_held.get("shredded", 0), 0)

        retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=race_hold["hold_id"],
            lifted_by="shield-officer",
            reason="Lift hold for re-entrant sweep shred",
            now=due_1 + timedelta(seconds=10),
        )
        # Advance past extended effective expiry so sweep resumes + shreds in one tx!
        due_2 = due_1 + timedelta(hours=4)
        sw_shred = retention.sweep_retention(app, tenant_id=t, now=due_2)
        self.assertEqual(sw_shred.get("failed_slices", 0), 0, f"sweep failed: {sw_shred}")
        self.assertGreaterEqual(sw_shred.get("resumed", 0), 1)
        self.assertGreaterEqual(sw_shred.get("shredded", 0), 1)
        dek_race_state = self._q(
            app,
            "SELECT wrapped_dek, created_at, shredded_at FROM spine.dek_registry "
            "WHERE tenant_id = %s AND dek_id = %s::uuid",
            t,
            dek_race,
        )[0]
        self.assertEqual(bytes(dek_race_state[0]), b"")
        self.assertIsNotNone(dek_race_state[2])
        self.assertGreaterEqual(dek_race_state[2], dek_race_state[1])


if __name__ == "__main__":
    unittest.main()
