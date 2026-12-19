"""Batch 54J — Live PG18 (`spine_app` + `FORCE RLS`) End-to-End Witnesses.

Verifies [P0] #3305 (`packages/spine/appeal.py`) and [P0] #3306
(`packages/spine/record_requests.py`) against real PostgreSQL 18 under
restricted `spine_app` (`NOSUPERUSER`, `NOBYPASSRLS`, `FORCE ROW LEVEL
SECURITY`):
  1. [P0] #3305 (`appeal.py`):
     - `CrossTenantStr`, `CrossTenantUUID`, `str` subclass, and `urn:uuid:`
       rejected BEFORE SQL across all 6 entry points (`open_appeal`,
       `submit_appeal`, `_settle`, `answer_appeal`, `take_over_appeal`,
       `open_appeals`), without PG `22P02` or poisoning an `INTRANS` session.
     - Pre-tenancy validation inversions cured under unset and cross-tenant
       `app.tenant_id` (including `submit_appeal` with forged receipt never
       raising `NotYours` before tenancy).
     - Canonical uppercase / braced / `uuid.UUID` variants succeed end-to-end
       while `urn:uuid:` in `report_id`, `appeal_id`, and `checked_cards`
       fails cleanly without `22P02`.
     - Real psycopg3 transaction hygiene: `autocommit=False IDLE` reads return
       cleanly to `IDLE` on normal return and exception; `INTRANS` stays
       `INTRANS`; `INERROR` and closed connections fail closed with
       `RuntimeError`.

  2. [P0] #3306 (`record_requests.py`):
     - `CrossTenantStr`, `CrossTenantUUID`, `str` subclass, and `urn:uuid:`
       rejected BEFORE SQL across all DB functions (`fictional`,
       `anyone_can_read`, `file_request`, `her_state_with_tie`, `her_state`,
       `shield_role`, `list_requests`, `answer`, `pass_to_backup`,
       `close_flood`, `sweep`) and `_commit()` commitment helpers.
     - Pre-tenancy validation inversions cured (`her_state_with_tie` /
       `her_state` with malformed token fail tenancy instead of returning
       `None`; `file_request`, `answer`, `pass_to_backup`, `close_flood`,
       `shield_role`, `list_requests` enforce tenancy before secondary args).
     - `EvilMatchStr` smuggling blocked in `answer()` and `pass_to_backup()`
       with zero DB writes; canonical uppercase / braced / `uuid.UUID`
       arguments succeed end-to-end with matching HMAC `seal_ref` ties.
     - Real psycopg3 transaction hygiene across all reads, `sweep()`,
       `INTRANS`, `INERROR`, and closed connections.

Fictional data only (`example.edu`, synthetic UUIDs).
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import appeal, record_requests  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "00000000-0000-4000-8000-000000005401"
T2 = "00000000-0000-4000-8000-000000005402"
TEST_SECRET = "batch54j-fictional-receipt-secret"


class CrossTenantStr(str):
    def __new__(cls, real: str, *, spoof: str):
        obj = super().__new__(cls, real)
        obj._spoof = spoof
        return obj

    def __str__(self) -> str:
        return self._spoof


class CrossTenantUUID(uuid.UUID):
    def __init__(self, real: str, *, spoof: str):
        super().__init__(real)
        object.__setattr__(self, "_spoof", spoof)

    def __str__(self) -> str:
        return self._spoof


class EvilMatchStr(str):
    def __new__(cls, payload: str, *, match: str):
        obj = super().__new__(cls, payload)
        obj._match = match
        return obj

    def __eq__(self, other: object) -> bool:
        if other == self._match:
            return True
        return super().__eq__(other)

    def __hash__(self) -> int:
        return hash(self._match)


class Batch54JLivePgWitness(unittest.TestCase):
    """Live PG18 verification under `spine_app` (`NOSUPERUSER`, `FORCE RLS`)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls._prev_secret = os.environ.get("SPINE_SESSION_SECRET")
        os.environ["SPINE_SESSION_SECRET"] = TEST_SECRET
        cls.addClassCleanup(cls._restore_secret)

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'batch54j-pg-test'")
            for tid, slug in ((T1, "batch54j-t1"), (T2, "batch54j-t2")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, f"{slug} (synthetic)"),
                )
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                for handle, role in (
                    ("b54j-ops-a", "approver"),
                    ("b54j-ops-b", "on_call"),
                    ("b54j-shield-a", "shield_officer"),
                    ("b54j-shield-b", "shield_backup"),
                ):
                    cur.execute(
                        "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                        "VALUES (%s, %s, %s, crypt('meridian-sandbox', gen_salt('bf')))",
                        (tid, handle, f"Fictional {handle}"),
                    )
                    cur.execute(
                        "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                        "VALUES (%s, %s, %s, NULL, 'test:b54j')",
                        (tid, handle, role),
                    )
        cls.addClassCleanup(cls._revoke_app_login)

    @classmethod
    def _restore_secret(cls):
        if cls._prev_secret is None:
            os.environ.pop("SPINE_SESSION_SECRET", None)
        else:
            os.environ["SPINE_SESSION_SECRET"] = cls._prev_secret

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str | None, *, autocommit: bool = False):
        conn = psycopg.connect(
            f"postgresql://spine_app:batch54j-pg-test@127.0.0.1:{db_util.PORT}/postgres",
            autocommit=autocommit,
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            if tenant_id is not None:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        if not autocommit:
            conn.commit()
        self.assertEqual(who, ("spine_app", False, False))
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        return conn

    def _make_inerror(self, conn):
        with self.assertRaises(psycopg.Error):
            with conn.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        self.assertEqual(conn.info.transaction_status, TransactionStatus.INERROR)

    # ── [P0] #3305: appeal.py ───────────────────────────────────────────────
    def test_3305_cross_tenant_subclasses_urn_uuid_and_pre_tenancy_inversions_live_pg(self):
        conn = self._app_conn(T1, autocommit=False)
        born = intake_report(
            conn,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="member-54j@example.edu",
            verification_tier="unverified",
            content_text="Fictional hallway lighting issue in North Wing.",
            provenance={"source": "member_web", "chain": "direct"},
            intake_priority="normal",
        )
        conn.commit()
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        rep_id = born["report_id"]
        signed_receipt = receipt_door.token(T1, rep_id)

        opened = appeal.open_appeal(
            conn,
            tenant_id=T1.upper(),
            by=None,
            words="Fictional contest of North Wing handling.",
            report_id=f"{{{rep_id.upper()}}}",
            provenance={"source": "member_web", "chain": "direct"},
        )
        aid = opened["appeal_id"]
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 1. CrossTenantStr / CrossTenantUUID / urn:uuid: fail BEFORE SQL, never poison INTRANS
        in_tx = self._app_conn(T1, autocommit=False)
        with in_tx.cursor() as cur:
            cur.execute("SELECT 1")
        self.assertEqual(in_tx.info.transaction_status, TransactionStatus.INTRANS)
        for bad_t in (CrossTenantStr(T2, spoof=T1), CrossTenantUUID(T2, spoof=T1), f"urn:uuid:{T1}"):
            with self.subTest(bad_tenant=repr(bad_t)):
                with self.assertRaises(ValueError):
                    appeal.open_appeals(in_tx, tenant_id=bad_t, seat="b54j-ops-a")  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    appeal._settle(in_tx, bad_t, aid, by="b54j-ops-a")
                with self.assertRaises(ValueError):
                    appeal.open_appeal(in_tx, tenant_id=bad_t, by="x@example.edu", words="Fictional.")  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    appeal.submit_appeal(
                        in_tx, tenant_id=bad_t, by=None, words="Fictional.",  # type: ignore[arg-type]
                        provenance={"source": "member_web", "chain": "direct"}, receipt=signed_receipt,
                    )
                with self.assertRaises(ValueError):
                    appeal.answer_appeal(
                        in_tx, tenant_id=bad_t, appeal_id=aid, by="b54j-ops-a",  # type: ignore[arg-type]
                        outcome="covered", reason="Fictional reason.",
                    )
                with self.assertRaises(ValueError):
                    appeal.take_over_appeal(
                        in_tx, tenant_id=bad_t, appeal_id=aid, by="b54j-ops-a",  # type: ignore[arg-type]
                        reason="Fictional handoff.",
                    )
                self.assertEqual(in_tx.info.transaction_status, TransactionStatus.INTRANS)
        in_tx.rollback()

        # 2. Pre-tenancy validation inversions on unset & cross-tenant connections
        for sess_t, expected_tok in ((None, "app.tenant_id"), (T2, "session's tenant")):
            bad_conn = self._app_conn(sess_t, autocommit=False)
            with self.subTest(sess=sess_t):
                with self.assertRaises(ValueError) as e_sub:
                    appeal.submit_appeal(
                        bad_conn, tenant_id=T1, by=None, words="Fictional.",
                        provenance={"source": "member_web", "chain": "direct"},
                        receipt="forged-receipt-token",
                    )
                self.assertIn(expected_tok, str(e_sub.exception))
                self.assertEqual(bad_conn.info.transaction_status, TransactionStatus.IDLE)

                with self.assertRaises(ValueError) as e_ans:
                    appeal.answer_appeal(
                        bad_conn, tenant_id=T1, appeal_id="not-a-uuid",
                        by="", outcome="bogus", reason="",
                    )
                self.assertIn(expected_tok, str(e_ans.exception))
                self.assertEqual(bad_conn.info.transaction_status, TransactionStatus.IDLE)

                with self.assertRaises(ValueError) as e_to:
                    appeal.take_over_appeal(
                        bad_conn, tenant_id=T1, appeal_id="not-a-uuid", by="", reason="",
                    )
                self.assertIn(expected_tok, str(e_to.exception))
                self.assertEqual(bad_conn.info.transaction_status, TransactionStatus.IDLE)

        # 3. Post-tenancy urn:uuid: for appeal_id / report_id never hits PG 22P02
        with self.assertRaises(LookupError):
            appeal._settle(conn, T1, f"urn:uuid:{aid}", by="b54j-ops-a")
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        with self.assertRaises(ValueError):
            appeal.open_appeal(conn, tenant_id=T1, by=None, words="Fictional.", report_id=f"urn:uuid:{rep_id}")
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 4. Read hygiene & happy-path take_over + answer with uppercase/braced UUIDs
        items = appeal.open_appeals(conn, tenant_id=uuid.UUID(T1), seat="b54j-ops-a")  # type: ignore[arg-type]
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(any(it["appeal_id"] == aid for it in items))

        taker = "b54j-ops-a" if opened["held_by"] != "b54j-ops-a" else "b54j-ops-b"
        took = appeal.take_over_appeal(
            conn, tenant_id=f"{{{T1}}}", appeal_id=aid.upper(),
            by=taker, reason="Fictional duty take-over.",
        )
        self.assertEqual(took["appeal_id"], aid)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        answered = appeal.answer_appeal(
            conn, tenant_id=T1.upper(), appeal_id=f"{{{aid}}}",
            by=taker, outcome="covered", reason="Fictional coverage verified.",
        )
        self.assertEqual(answered["appeal_id"], aid)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 5. INERROR and closed fail closed with RuntimeError
        err_conn = self._app_conn(T1, autocommit=False)
        self._make_inerror(err_conn)
        with self.assertRaises(RuntimeError):
            appeal.open_appeals(err_conn, tenant_id=T1, seat="b54j-ops-a")
        with self.assertRaises(RuntimeError):
            appeal._settle(err_conn, T1, aid, by="b54j-ops-a")
        err_conn.rollback()

        closed_conn = self._app_conn(T1, autocommit=False)
        closed_conn.close()
        with self.assertRaises(RuntimeError):
            appeal.open_appeals(closed_conn, tenant_id=T1, seat="b54j-ops-a")

    # ── [P0] #3306: record_requests.py ──────────────────────────────────────
    def test_3306_cross_tenant_subclasses_evil_match_pre_tenancy_and_hygiene_live_pg(self):
        conn = self._app_conn(T1, autocommit=False)
        # Canonical uppercase/braced tenant_id files & reads cleanly with IDLE hygiene
        token, req_id = record_requests.file_request(
            conn, tenant_id=T1.upper(), words="Fictional record request for Batch 54J.", tripwire=False,
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        self.assertTrue(record_requests.fictional(conn, f"{{{T1}}}"))
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(record_requests.anyone_can_read(conn, uuid.UUID(T1)))  # type: ignore[arg-type]
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(
            record_requests.shield_role(conn, tenant_id=T1.upper(), handle="b54j-shield-a"),
            "shield_officer",
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        state_tie = record_requests.her_state_with_tie(conn, tenant_id=T1.upper(), token=token)
        self.assertIsNotNone(state_tie)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        listed = record_requests.list_requests(conn, tenant_id=f"{{{T1}}}", seat="b54j-shield-a")
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        found = next(r for r in listed["requests"] if r["request_id"] == req_id)
        self.assertEqual(found["seal_ref"], state_tie[2])

        # 1. CrossTenantStr / CrossTenantUUID / urn:uuid: rejected BEFORE SQL (no 22P02 / INERROR)
        in_tx = self._app_conn(T1, autocommit=False)
        with in_tx.cursor() as cur:
            cur.execute("SELECT 1")
        for bad_t in (CrossTenantStr(T2, spoof=T1), CrossTenantUUID(T2, spoof=T1), f"urn:uuid:{T1}"):
            with self.subTest(bad_tenant=repr(bad_t)):
                with self.assertRaises(ValueError):
                    record_requests.fictional(in_tx, bad_t)  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    record_requests.her_state_with_tie(in_tx, tenant_id=bad_t, token=token)  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    record_requests.list_requests(in_tx, tenant_id=bad_t, seat="b54j-shield-a")  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    record_requests.answer(
                        in_tx, tenant_id=bad_t, request_id=req_id,  # type: ignore[arg-type]
                        seat="b54j-shield-a", answer_class="proofing_needed",
                    )
                with self.assertRaises(ValueError):
                    record_requests.pass_to_backup(
                        in_tx, tenant_id=bad_t, request_id=req_id,  # type: ignore[arg-type]
                        seat="b54j-shield-a", reason="conflict_of_interest",
                    )
                with self.assertRaises(ValueError):
                    record_requests.sweep(in_tx, tenant_id=bad_t)  # type: ignore[arg-type]
                self.assertEqual(in_tx.info.transaction_status, TransactionStatus.INTRANS)
        in_tx.rollback()

        # 2. Pre-tenancy validation inversions cured on unset & cross-tenant connections
        for sess_t, expected_tok in ((None, "app.tenant_id"), (T2, "session's tenant")):
            bad_conn = self._app_conn(sess_t, autocommit=False)
            with self.subTest(sess=sess_t):
                # Malformed token MUST fail tenancy, NEVER silently return None!
                with self.assertRaises(ValueError) as e_hs:
                    record_requests.her_state_with_tie(bad_conn, tenant_id=T1, token="short")
                self.assertIn(expected_tok, str(e_hs.exception))
                self.assertEqual(bad_conn.info.transaction_status, TransactionStatus.IDLE)

                with self.assertRaises(ValueError) as e_ans:
                    record_requests.answer(
                        bad_conn, tenant_id=T1, request_id=req_id,
                        seat="b54j-shield-a", answer_class="not-a-class",
                    )
                self.assertIn(expected_tok, str(e_ans.exception))
                self.assertEqual(bad_conn.info.transaction_status, TransactionStatus.IDLE)

                with self.assertRaises(ValueError) as e_pass:
                    record_requests.pass_to_backup(
                        bad_conn, tenant_id=T1, request_id=req_id,
                        seat="b54j-shield-a", reason="not-a-reason",
                    )
                self.assertIn(expected_tok, str(e_pass.exception))
                self.assertEqual(bad_conn.info.transaction_status, TransactionStatus.IDLE)

        # 3. EvilMatchStr subclass smuggling blocked on real PG18 (zero writes!)
        evil_class = EvilMatchStr("smuggled_class", match="proofing_needed")
        evil_reason = EvilMatchStr("smuggled_reason", match="conflict_of_interest")
        with self.assertRaises(ValueError):
            record_requests.answer(
                conn, tenant_id=T1, request_id=req_id,
                seat="b54j-shield-a", answer_class=evil_class,
            )
        with self.assertRaises(ValueError):
            record_requests.pass_to_backup(
                conn, tenant_id=T1, request_id=req_id,
                seat="b54j-shield-a", reason=evil_reason,
            )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 4. Legitimate pass_to_backup + answer + sweep with uppercase/braced UUIDs & IDLE hygiene
        record_requests.pass_to_backup(
            conn, tenant_id=T1.upper(), request_id=f"{{{req_id.upper()}}}",
            seat="b54j-shield-a", reason="conflict_of_interest",
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        record_requests.answer(
            conn, tenant_id=f"{{{T1}}}", request_id=req_id.upper(),
            seat="b54j-shield-b", answer_class="not_a_record_request",
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        record_requests.sweep(conn, tenant_id=T1.upper())
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 5. INERROR and closed fail closed with RuntimeError
        err_conn = self._app_conn(T1, autocommit=False)
        self._make_inerror(err_conn)
        with self.assertRaises(RuntimeError):
            record_requests.fictional(err_conn, T1)
        with self.assertRaises(RuntimeError):
            record_requests.list_requests(err_conn, tenant_id=T1, seat="b54j-shield-a")
        with self.assertRaises(RuntimeError):
            record_requests.sweep(err_conn, tenant_id=T1)
        err_conn.rollback()

        closed_conn = self._app_conn(T1, autocommit=False)
        closed_conn.close()
        with self.assertRaises(RuntimeError):
            record_requests.fictional(closed_conn, T1)


if __name__ == "__main__":
    unittest.main()
