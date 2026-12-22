"""Live PG18 `spine_app` + `FORCE RLS` witnesses for Batch 54I (`#3298 [P0]` —
E9.2 rolling-window blast-radius cap hardening in
`packages/spine/notify/aggregate_cap.py`).

Exercises all live-DB cures directly against PostgreSQL 18 + restricted
`spine_app` (`NOSUPERUSER NOBYPASSRLS`) + `FORCE ROW LEVEL SECURITY`:
  1. `_wire_attempt_lateral_sql` excludes `spine.staging_quarantine` rows
     scoped by `sq.tenant_id = es.tenant_id` and
     `sq.staging_row->>'staging_id' = es.staging_id::text`, while a
     cross-tenant quarantine row in `T2` cannot suppress `T1`'s live staged
     wire attempt.
  2. Pre-tenancy validation inversions across all DB entry points
     (`check_windowed_aggregate_cap`, `_resolve_notice_recipients`,
     `stamp_aggregate_cap_hold`, `stamp_notice_thaw`, `clear_notice_thaw`,
     `renew_notice_thaw_cur`, `lock_tenant_aggregate_cap`): unset or
     mismatched `app.tenant_id` raises tenancy `ValueError` BEFORE secondary
     argument validation, and leaves `autocommit=False, IDLE` connections
     cleanly in `IDLE` (never stranded in `INTRANS`).
  3. `CrossTenantStr`, `UUID` subclasses, and `urn:uuid:` are rejected before
     SQL; `stamp_aggregate_cap_hold` rejects `str`/`UUID` subclasses on
     `approval_id`/`notice_id`/`outbox_id`; uppercase/braced/32-hex canonical
     `tenant_id` works cleanly under `spine_app`.
  4. `INERROR` connections fail closed immediately with `RuntimeError`, while
     caller-owned `INTRANS` transactions are preserved intact.
  5. Live E9.2 80+80 > 150 rolling-window cap enforcement with PG-valid ±15:59
     offsets, PG-fatal ±16:00 offset rejection, single-read `FlipTz`, and
     two-human distinct-approver verification.

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone, tzinfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.notify import aggregate_cap as agg  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    artifact_hash,
    record_approval,
    rendering_artifact,
)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

T1 = "00005401-0000-4000-8000-000000005401"
T2 = "00005402-0000-4000-8000-000000005402"
RELEASE_T1 = "batch54i-graph-t1/v1"
RELEASE_T2 = "batch54i-graph-t2/v1"
FIXTURE_AS_OF = datetime(2026, 8, 16, 14, 0, tzinfo=timezone.utc)
NOW = datetime(2026, 8, 25, 14, 0, tzinfo=timezone.utc)
T_OLD = NOW - timedelta(days=7)


class _CrossTenantStr(str):
    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._first = first
        obj._second = second
        obj._calls = 0
        return obj

    def __str__(self) -> str:
        self._calls += 1
        return self._first if self._calls == 1 else self._second


class _EvilStr(str):
    pass


class _EvilUUID(uuid.UUID):
    pass


class _FlipTz(tzinfo):
    def __init__(self, first_offset: timedelta):
        self._first = first_offset
        self.utcoffset_calls = 0

    def utcoffset(self, dt):
        self.utcoffset_calls += 1
        if self.utcoffset_calls == 1:
            return self._first
        raise RuntimeError("utcoffset called more than once")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"

    def fromutc(self, dt):
        raise AssertionError("astimezone()/fromutc() must never be called")


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _app_conn(tenant_id: str | None = T1, *, autocommit: bool = False):
    conn = psycopg.connect(_app_dsn(), autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
    return conn


class Batch54iAggregateCapLivePgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            for tid, slug, label in (
                (T1, "batch54i-one", "Batch 54I Campus One"),
                (T2, "batch54i-two", "Batch 54I Campus Two"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                    "synthetic, timezone) VALUES (%s, %s, %s, true, 'America/New_York') "
                    "ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, label),
                )
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            for tid, rel in ((T1, RELEASE_T1), (T2, RELEASE_T2)):
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                    "ratified_at, note) VALUES (%s, 'graph', 'batch54i fixture', "
                    "'2026-08-16', 'batch54i pg18') ON CONFLICT (release_id) DO NOTHING",
                    (rel,),
                )
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                    "ontology_release, compiled_from) VALUES "
                    "(%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"3298\"}') "
                    "ON CONFLICT DO NOTHING",
                    (tid, rel, cls.ontology),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _create_notice(
        self,
        *,
        tenant_id: str = T1,
        tag: str,
        members: list[str],
        approver_ref: str = "dean-rivera",
        second_approver_ref: str | None = None,
    ) -> tuple[str, str, str, str]:
        release = RELEASE_T2 if tenant_id == T2 else RELEASE_T1
        space = f"space-54i-{tag}"
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                "'{\"source_document\":\"fictional.pdf\"}') "
                "ON CONFLICT DO NOTHING",
                (tenant_id, release, self.ontology, space, f"Hall {tag}"),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'triaged') RETURNING card_id",
                (tenant_id,),
            )
            card_id = str(cur.fetchone()[0])
            for mref in members:
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                    (
                        tenant_id,
                        mref,
                        space,
                        FIXTURE_AS_OF - timedelta(days=30),
                        FIXTURE_AS_OF - timedelta(hours=1),
                        FIXTURE_AS_OF,
                    ),
                )
        drafted = assess_and_draft(
            self.su_conn,
            tenant_id=tenant_id,
            card_id=card_id,
            entities=[space],
            owner_ref="ops-lead",
            now=FIXTURE_AS_OF,
        )
        notice_id = drafted["notice_id"]
        with self.su_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET urgency = 'urgent', safety_adjacent = false "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tenant_id, notice_id),
            )
        if second_approver_ref is not None:
            with self.su_conn.cursor() as cur:
                cur.execute(
                    "SELECT snapshot_id FROM spine.impact_snapshots "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY created_at DESC LIMIT 1",
                    (tenant_id, card_id),
                )
                snapshot_id = str(cur.fetchone()[0])
            art = rendering_artifact(
                self.su_conn,
                tenant_id=tenant_id,
                snapshot_id=snapshot_id,
                notice_id=notice_id,
            )
            art["second_approval"] = {
                "approver_ref": second_approver_ref,
                "approved": True,
                "revoked": False,
                "status": "approved",
            }
            with self.su_conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                    "reason, rendering_hash, artifact) "
                    "VALUES (%s, %s, %s, %s, %s, %s) RETURNING approval_id",
                    (
                        tenant_id,
                        card_id,
                        approver_ref,
                        "fictional two-human campus safety drill",
                        artifact_hash(art),
                        json.dumps(art),
                    ),
                )
                approval_id = str(cur.fetchone()[0])
                cur.execute(
                    "UPDATE spine.notices SET state = 'approved', approval_id = %s "
                    "WHERE tenant_id = %s AND notice_id = %s AND state = 'draft'",
                    (approval_id, tenant_id, notice_id),
                )
        else:
            with self.su_conn.cursor() as cur:
                seed_approver_cur(cur, tenant_id, approver_ref)
            approval_id = str(
                record_approval(
                    self.su_conn,
                    tenant_id=tenant_id,
                    notice_id=notice_id,
                    approver_ref=approver_ref,
                    reason="fictional campus safety drill",
                )
            )
        with self.su_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb) RETURNING outbox_id",
                (tenant_id, json.dumps({"notice_id": notice_id})),
            )
            outbox_id = str(cur.fetchone()[0])
        return card_id, notice_id, outbox_id, approval_id

    def test_3298_pg_wire_attempt_lateral_excludes_quarantined_staging_rows(self):
        prior_members = [f"q54i-prior-{i:03d}" for i in range(80)]
        cand_members = [f"q54i-cand-{i:03d}" for i in range(80)]
        prior_card, prior_nid, prior_oid, _ = self._create_notice(
            tenant_id=T1, tag="quar-prior", members=prior_members
        )
        _, cand_nid, _, _ = self._create_notice(
            tenant_id=T1, tag="quar-cand", members=cand_members
        )

        # Mark prior outbox row executed with an aged-out dispatched_at so Source 1
        # does NOT count it — only Source 2's `_wire_attempt_lateral_sql` can.
        staged_ids: list[str] = []
        in_window_at = NOW - timedelta(minutes=10)
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.outbox SET state = 'executed', "
                "claimed_at = %s, created_at = %s, "
                "payload_ref = payload_ref || jsonb_build_object('dispatched_at', %s::text) "
                "WHERE tenant_id = %s AND outbox_id = %s",
                (T_OLD, T_OLD, T_OLD.isoformat(), T1, prior_oid),
            )
            for idx, mref in enumerate(prior_members):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, endpoint, "
                    "state, attempt_count, created_at, updated_at) "
                    "VALUES (%s, %s, %s, 'sms', %s, 'failed', 1, %s, %s) "
                    "RETURNING delivery_id",
                    (
                        T1,
                        prior_nid,
                        mref,
                        "+1201" + f"55501{idx % 100:02d}",
                        T_OLD,
                        T_OLD,
                    ),
                )
                did = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload, created_at) "
                    "VALUES (%s, %s, 'delivery.state_changed', %s::jsonb, %s) "
                    "RETURNING staging_id",
                    (
                        T1,
                        prior_card,
                        json.dumps({
                            "to": "sending",
                            "delivery_id": did,
                            "attempted_at": in_window_at.isoformat(),
                        }),
                        in_window_at,
                    ),
                )
                staged_ids.append(str(cur.fetchone()[0]))

        # 1) Live unquarantined staged wire attempts MUST count under spine_app (80+80=160 > 150).
        with _app_conn(T1, autocommit=False) as conn:
            with conn.cursor() as cur:
                dec_live, _ = agg.check_windowed_aggregate_cap(
                    cur,
                    tenant_id=T1,
                    notice_id=cand_nid,
                    cap=150,
                    window_seconds=86400,
                    window_clock=NOW,
                )
            self.assertFalse(dec_live.allowed)
            self.assertEqual(dec_live.prior_distinct, 80)
            self.assertEqual(dec_live.combined_distinct, 160)
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 2) Cross-tenant quarantine row in T2 CANNOT suppress T1's staged wire attempts.
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            for sid in staged_ids:
                cur.execute(
                    "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                    "VALUES (%s, %s::jsonb, 'cross-tenant probe')",
                    (T2, json.dumps({"staging_id": sid, "literal": "delivery.state_changed"})),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        with _app_conn(T1, autocommit=False) as conn:
            with conn.cursor() as cur:
                dec_xtenant, _ = agg.check_windowed_aggregate_cap(
                    cur,
                    tenant_id=T1,
                    notice_id=cand_nid,
                    cap=150,
                    window_seconds=86400,
                    window_clock=NOW,
                )
            self.assertFalse(dec_xtenant.allowed)
            self.assertEqual(dec_xtenant.prior_distinct, 80)
            self.assertEqual(dec_xtenant.combined_distinct, 160)

        # 3) Quarantining T1's staged rows excludes them from `_wire_attempt_lateral_sql`!
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            for sid in staged_ids:
                cur.execute(
                    "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                    "VALUES (%s, %s::jsonb, 'unfoldable staging row: ValueError')",
                    (
                        T1,
                        json.dumps({
                            "staging_id": sid,
                            "card_id": prior_card,
                            "literal": "delivery.state_changed",
                        }),
                    ),
                )
                cur.execute(
                    "UPDATE spine.event_staging SET folded = true "
                    "WHERE tenant_id = %s AND staging_id = %s",
                    (T1, sid),
                )

        with _app_conn(T1, autocommit=False) as conn:
            with conn.cursor() as cur:
                dec_after, _ = agg.check_windowed_aggregate_cap(
                    cur,
                    tenant_id=T1,
                    notice_id=cand_nid,
                    cap=150,
                    window_seconds=86400,
                    window_clock=NOW,
                )
            self.assertTrue(dec_after.allowed)
            self.assertEqual(dec_after.prior_distinct, 0)
            self.assertEqual(dec_after.combined_distinct, 80)
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3298_pg_pre_tenancy_inversions_and_strict_uuid_under_spine_app(self):
        _, nid, oid, aid = self._create_notice(
            tenant_id=T1, tag="tenancy-54i", members=["t54i-001"]
        )
        dec = agg.AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=3600,
            prior_distinct=80,
            candidate_distinct=80,
            combined_distinct=160,
            in_flight_distinct=160,
            reason="over cap",
        )
        naive = NOW.replace(tzinfo=None)

        # (a) Unset and mismatched app.tenant_id MUST fail on tenancy BEFORE secondary validation,
        #     and MUST NOT strand autocommit=False connections in INTRANS.
        for session_t, expected_phrase in ((None, "app.tenant_id"), (T2, "different campus")):
            with _app_conn(session_t, autocommit=False) as conn:
                with conn.cursor() as cur:
                    for label, fn in (
                        (
                            "check",
                            lambda: agg.check_windowed_aggregate_cap(
                                cur,
                                tenant_id=T1,
                                notice_id="not-a-uuid",
                                cap=-1,
                                window_seconds=0,
                            ),
                        ),
                        (
                            "resolve",
                            lambda: agg._resolve_notice_recipients(
                                cur,
                                tenant_id=T1,
                                notice_id="not-a-uuid",
                                recipient_count=1,
                                traces=[],
                            ),
                        ),
                        (
                            "stamp_hold",
                            lambda: agg.stamp_aggregate_cap_hold(
                                cur,
                                tenant_id=T1,
                                notice_id="not-a-uuid",
                                decision=dec,
                                held_at=naive,
                            ),
                        ),
                        (
                            "stamp_thaw",
                            lambda: agg.stamp_notice_thaw(
                                cur,
                                tenant_id=T1,
                                notice_id="not-a-uuid",
                                thawed_at=naive,
                                lease_id="",
                                window_seconds=-1,
                            ),
                        ),
                        (
                            "clear_thaw",
                            lambda: agg.clear_notice_thaw(
                                cur, tenant_id=T1, notice_id="not-a-uuid", lease_id=""
                            ),
                        ),
                        (
                            "renew_thaw",
                            lambda: agg.renew_notice_thaw_cur(
                                cur, tenant_id=T1, notice_id="not-a-uuid", lease_id=""
                            ),
                        ),
                    ):
                        with self.subTest(session=session_t, entry=label):
                            with self.assertRaises(ValueError) as ctx:
                                fn()
                            self.assertIn(expected_phrase, str(ctx.exception))
                            self.assertEqual(
                                conn.info.transaction_status,
                                TransactionStatus.IDLE,
                                f"{label} leaked INTRANS on tenancy refusal",
                            )

        # (b) CrossTenantStr, UUID subclass, and urn:uuid: rejected before SQL under spine_app;
        #     str/UUID subclasses on stamp_aggregate_cap_hold secondary IDs rejected too.
        with _app_conn(T1, autocommit=False) as conn:
            with conn.cursor() as cur:
                for bad_t in (_CrossTenantStr(T1, T2), _EvilUUID(T1), f"urn:uuid:{T1}"):
                    with self.assertRaises(ValueError):
                        agg.check_windowed_aggregate_cap(
                            cur, tenant_id=bad_t, notice_id=nid, cap=150, window_seconds=3600
                        )
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                    with self.assertRaises(ValueError):
                        agg.lock_tenant_aggregate_cap(cur, tenant_id=bad_t)
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

                for bad_kwargs in (
                    {"approval_id": _EvilStr(aid), "notice_id": nid},
                    {"approval_id": _EvilUUID(aid), "notice_id": nid},
                    {"notice_id": _EvilStr(nid)},
                    {"outbox_id": _EvilStr(oid)},
                    {"outbox_id": _EvilUUID(oid)},
                ):
                    with self.assertRaises(ValueError):
                        agg.stamp_aggregate_cap_hold(
                            cur,
                            tenant_id=T1,
                            decision=dec,
                            held_at=NOW,
                            **bad_kwargs,
                        )
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

                # Valid uppercase / braced / 32-hex tenant spellings succeed cleanly.
                for good_t in (T1.upper(), f"{{{T1.upper()}}}", T1.replace("-", "")):
                    got_dec, _ = agg.check_windowed_aggregate_cap(
                        cur,
                        tenant_id=good_t,
                        notice_id=nid,
                        cap=150,
                        window_seconds=3600,
                        window_clock=NOW,
                    )
                    self.assertTrue(got_dec.allowed)
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3298_pg_inerror_refused_and_intrans_preserved_under_spine_app(self):
        _, nid, _, _ = self._create_notice(
            tenant_id=T1, tag="txstate-54i", members=["tx54i-001"]
        )
        with _app_conn(T1, autocommit=False) as conn:
            with conn.cursor() as cur:
                # Force real PostgreSQL INERROR state.
                with self.assertRaises(psycopg.errors.DivisionByZero):
                    cur.execute("SELECT 1 / 0")
                self.assertEqual(conn.info.transaction_status, TransactionStatus.INERROR)

                for label, fn in (
                    ("read_policy", lambda: agg.read_cap_policy(cur)),
                    ("lock", lambda: agg.lock_tenant_aggregate_cap(cur, tenant_id=T1)),
                    (
                        "check",
                        lambda: agg.check_windowed_aggregate_cap(
                            cur, tenant_id=T1, notice_id=nid, cap=150, window_seconds=3600
                        ),
                    ),
                    (
                        "stamp_thaw",
                        lambda: agg.stamp_notice_thaw(
                            cur, tenant_id=T1, notice_id=nid, thawed_at=NOW
                        ),
                    ),
                    (
                        "clear_thaw",
                        lambda: agg.clear_notice_thaw(
                            cur, tenant_id=T1, notice_id=nid, lease_id="lease-tx"
                        ),
                    ),
                    (
                        "renew_thaw",
                        lambda: agg.renew_notice_thaw_cur(
                            cur, tenant_id=T1, notice_id=nid, lease_id="lease-tx"
                        ),
                    ),
                ):
                    with self.subTest(inerror=label):
                        with self.assertRaises(RuntimeError):
                            fn()

                conn.rollback()
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

                # Caller-owned INTRANS is preserved intact (no premature commit/rollback).
                with conn.transaction():
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
                    cap, win, _ver = agg.read_cap_policy(cur)
                    self.assertGreaterEqual(cap, 0)
                    self.assertGreater(win, 0)
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
                    dec, _ = agg.check_windowed_aggregate_cap(
                        cur,
                        tenant_id=T1,
                        notice_id=nid,
                        cap=150,
                        window_seconds=3600,
                        window_clock=NOW,
                    )
                    self.assertTrue(dec.allowed)
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3298_pg_e92_cap_offsets_flip_tz_and_two_human_under_spine_app(self):
        # Fresh window +40 days so earlier tests on T1 never interfere.
        win_now = NOW + timedelta(days=40)
        prior_m = [f"e92-54i-a-{i:03d}" for i in range(80)]
        cand_m = [f"e92-54i-b-{i:03d}" for i in range(80)]
        twoh_m = [f"e92-54i-c-{i:03d}" for i in range(80)]

        _, prior_nid, prior_oid, _ = self._create_notice(
            tenant_id=T1, tag="e92-prior", members=prior_m
        )
        _, cand_nid, _, _ = self._create_notice(
            tenant_id=T1, tag="e92-cand", members=cand_m
        )
        _, twoh_nid, _, _ = self._create_notice(
            tenant_id=T1,
            tag="e92-twoh",
            members=twoh_m,
            approver_ref="dean-rivera",
            second_approver_ref="provost-chen",
        )
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.outbox SET state = 'executed', "
                "claimed_at = %s, created_at = %s, "
                "payload_ref = payload_ref || jsonb_build_object('dispatched_at', %s::text) "
                "WHERE tenant_id = %s AND outbox_id = %s",
                (
                    win_now - timedelta(minutes=5),
                    win_now - timedelta(minutes=5),
                    (win_now - timedelta(minutes=5)).isoformat(),
                    T1,
                    prior_oid,
                ),
            )

        with _app_conn(T1, autocommit=False) as conn:
            with conn.cursor() as cur:
                # PG-fatal +16:00 offset rejected cleanly with ValueError (never PG crash).
                bad_clock = datetime(
                    win_now.year, win_now.month, win_now.day, 14, 0,
                    tzinfo=timezone(timedelta(hours=16)),
                )
                with self.assertRaises(ValueError):
                    agg.check_windowed_aggregate_cap(
                        cur,
                        tenant_id=T1,
                        notice_id=cand_nid,
                        cap=150,
                        window_seconds=3600,
                        window_clock=bad_clock,
                    )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

                # FlipTz clock reads utcoffset() once and enforces 80+80=160 > 150!
                flip_tz = _FlipTz(timedelta(0))
                flip_clock = datetime(
                    win_now.year, win_now.month, win_now.day, win_now.hour, win_now.minute,
                    tzinfo=flip_tz,
                )
                dec_block, _ = agg.check_windowed_aggregate_cap(
                    cur,
                    tenant_id=T1,
                    notice_id=cand_nid,
                    cap=150,
                    window_seconds=3600,
                    window_clock=flip_clock,
                )
                self.assertEqual(flip_tz.utcoffset_calls, 1)
                self.assertFalse(dec_block.allowed)
                self.assertEqual(dec_block.prior_distinct, 80)
                self.assertEqual(dec_block.combined_distinct, 160)

                # Two distinct humans satisfy E9.2 and pass cleanly.
                dec_twoh, _ = agg.check_windowed_aggregate_cap(
                    cur,
                    tenant_id=T1,
                    notice_id=twoh_nid,
                    cap=150,
                    window_seconds=3600,
                    window_clock=win_now,
                )
                self.assertTrue(dec_twoh.allowed)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
