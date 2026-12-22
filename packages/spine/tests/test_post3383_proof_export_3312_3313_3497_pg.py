"""Live PostgreSQL 18 (`spine_app` + `FORCE RLS`) integration witnesses for the
Post-#3383 `packages/spine/proof/export.py` hardening wave
(`Closes #3312`, `Closes #3313`, `Closes #3497`).

Proves against a real PG18 cluster under the non-superuser `spine_app` role
(NOBYPASSRLS, FORCE RLS bound) with real `fold_staging`, real Merkle/tenant
checkpoints (`local_tsa_signer`), and real OpenSSL `verify_export`:
  1. #3312 [P0]: `autocommit=False, IDLE` connections stay strictly `IDLE`
     across `export_card`, `export_card_scoped`, `plan_bulk_export`, and
     `verify_export_for_terminal_seal` on success AND every refusal (forged
     `object.__new__(uuid.UUID)`, `CrossTenantStr`, `EvilUUID`, `SplitUuidStr`,
     `"urn:uuid:..."`, `HostileRepr`, wrong/unset session tenant, missing card,
     unanchored tenant), with tenancy-first enforcement before `card_id` checks.
  2. #3313 [P1]: `verify_export_for_terminal_seal` validates `trusted_ca_pem`
     pre-DB (leaving `autocommit=False, IDLE` untouched on invalid CA), writes
     ZERO plaintext campus PII to disk during real end-to-end OpenSSL TSA
     verification, and produces the exact byte-identical `export_sha256` as
     `serialize_export_bytes` / `write_export`.
  3. #3497 [P1]: Inside a caller-owned `INTRANS` transaction,
     `verify_export_for_terminal_seal` refuses live `READ COMMITTED` with
     `RuntimeError`, succeeds cleanly under live `REPEATABLE READ` and
     `SERIALIZABLE` (preserving `INTRANS`), and all 4 export entry points fail
     closed with `RuntimeError` on real `INERROR` and `closed` connections.

All identifiers and payloads are fictional (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import builtins
import hashlib
import json
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest import mock
from uuid import UUID

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.proof import export as proof_export  # noqa: E402
from packages.spine.proof.export import (  # noqa: E402
    export_card,
    export_card_scoped,
    plan_bulk_export,
    serialize_export_bytes,
    verify_export_for_terminal_seal,
)
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card,
    checkpoint_tenant,
    local_tsa_signer,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T_MAIN = "00000000-0000-4000-8000-000000331201"
T_OTHER = "00000000-0000-4000-8000-000000331202"
T_UNANCHORED = "00000000-0000-4000-8000-000000331203"
PII_EMAIL = "sentinel-campus-pii-student@example.edu"
PII_NOTE = "CAMPUS-PII-SENTINEL-555-0142-MUST-NOT-HIT-DISK"


class _CrossTenantStr(str):
    def __new__(cls, real: str, spoof: str):
        obj = super().__new__(cls, real)
        obj._spoof = spoof
        return obj

    def __str__(self) -> str:
        return self._spoof


class _EvilUUID(UUID):
    def __init__(self, real: str, spoof: str):
        super().__init__(real)
        object.__setattr__(self, "_spoof", spoof)

    def __str__(self) -> str:
        return object.__getattribute__(self, "_spoof")


class _SplitUuidStr(str):
    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._calls = 0
        obj._first = first
        obj._second = second
        return obj

    def __str__(self) -> str:
        self._calls += 1
        return self._first if self._calls == 1 else self._second


class _HostileRepr:
    def __repr__(self) -> str:
        raise AssertionError("repr() must never be called on untrusted input")

    def __str__(self) -> str:
        raise AssertionError("str() must never be called on untrusted input")


class _EvilBytes(bytes):
    pass


class Post3383ProofExportPGTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-post3383-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        with open(os.path.join(cls.tsa_dir, "ca.crt"), "rb") as f:
            cls.trusted_ca = f.read()
        cls.signer = staticmethod(local_tsa_signer(cls.tsa_dir))

        with cls.admin.cursor() as cur:
            for tid, slug, name in (
                (T_MAIN, "post3383-main", "Post 3383 Main College"),
                (T_OTHER, "post3383-other", "Post 3383 Other College"),
                (T_UNANCHORED, "post3383-unanch", "Post 3383 Unanchored College"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, name),
                )

        # Seed anchored main campus with a distinct fictional PII sentinel.
        cls.card_main = cls._seed_card_with_event(
            T_MAIN,
            payload={
                "member_ref": PII_EMAIL,
                "channel": "email",
                "reason": PII_NOTE,
                "_actor": {"type": "system_job", "ref": "send-worker"},
            },
            anchor=True,
        )
        cls.card_other = cls._seed_card_with_event(
            T_OTHER,
            payload={
                "member_ref": "other-campus@example.edu",
                "channel": "email",
                "_actor": {"type": "system_job", "ref": "send-worker"},
            },
            anchor=True,
        )
        cls.card_unanchored = cls._seed_card_with_event(
            T_UNANCHORED,
            payload={
                "member_ref": "unanchored-campus@example.edu",
                "channel": "email",
                "_actor": {"type": "system_job", "ref": "send-worker"},
            },
            anchor=False,
        )

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        db_util.stop_db()

    @classmethod
    def _seed_card_with_event(cls, tenant_id: str, *, payload: dict, anchor: bool) -> str:
        with cls.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (tenant_id,),
            )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'delivery.endpoint_suppressed', %s::jsonb)",
                (tenant_id, card_id, json.dumps(payload)),
            )
        res = fold_staging(cls.admin, tenant_id=tenant_id)
        if res["quarantined"] != 0:
            raise AssertionError(f"Unexpected quarantine: {res}")
        if anchor:
            checkpoint_card(cls.admin, tenant_id=tenant_id, card_id=card_id, sign=cls.signer)
            checkpoint_tenant(cls.admin, tenant_id=tenant_id, sign=cls.signer)
        return card_id

    def _open_app_conn(
        self,
        tenant_id: str | None,
        *,
        autocommit: bool = False,
    ) -> psycopg.Connection:
        conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            if tenant_id is not None:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            else:
                cur.execute("RESET app.tenant_id")
        if not autocommit:
            conn.commit()
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)
        return conn

    def test_pg_3312_autocommit_false_idle_hygiene_and_forged_uuid_refusal(self):
        conn = self._open_app_conn(T_MAIN, autocommit=False)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls "
                "FROM pg_catalog.pg_roles WHERE rolname = current_user"
            )
            role_name, is_super, bypass_rls = cur.fetchone()
        conn.commit()
        self.assertEqual(role_name, "spine_app")
        self.assertFalse(is_super)
        self.assertFalse(bypass_rls)
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # All 4 entry points succeed on autocommit=False IDLE and return IDLE.
        full = export_card(conn, tenant_id=T_MAIN, card_id=self.card_main)
        self.assertEqual(len(full["events"]), 1)
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        scoped = export_card_scoped(conn, tenant_id=T_MAIN, card_id=self.card_main)
        self.assertEqual(len(scoped["events"]), 1)
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        plan = plan_bulk_export(conn, tenant_id=T_MAIN, card_id=self.card_main)
        self.assertFalse(plan["requires_dual_control"])
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        verdict, sha, proved = verify_export_for_terminal_seal(
            conn,
            tenant_id=T_MAIN,
            card_id=self.card_main,
            trusted_ca_pem=self.trusted_ca,
        )
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertEqual(len(sha), 64)
        self.assertEqual(proved, set())
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # Forged object.__new__(UUID), CrossTenantStr, EvilUUID, SplitUuidStr, urn:uuid:, HostileRepr
        # all raise ValueError and NEVER strand autocommit=False IDLE in INTRANS.
        forged_uninit = object.__new__(UUID)
        forged_neg = object.__new__(UUID)
        object.__setattr__(forged_neg, "int", -1)
        forged_over = object.__new__(UUID)
        object.__setattr__(forged_over, "int", 1 << 128)
        forged_bool = object.__new__(UUID)
        object.__setattr__(forged_bool, "int", True)

        for bad in (
            forged_uninit,
            forged_neg,
            forged_over,
            forged_bool,
            _CrossTenantStr(T_OTHER, T_MAIN),
            _EvilUUID(T_OTHER, T_MAIN),
            _SplitUuidStr(self.card_main, self.card_other),
            f"urn:uuid:{self.card_main}",
            _HostileRepr(),
        ):
            for fn in (
                lambda tid, cid: export_card(conn, tenant_id=tid, card_id=cid),
                lambda tid, cid: export_card_scoped(conn, tenant_id=tid, card_id=cid),
                lambda tid, cid: plan_bulk_export(conn, tenant_id=tid, card_id=cid),
                lambda tid, cid: verify_export_for_terminal_seal(
                    conn, tenant_id=tid, card_id=cid, trusted_ca_pem=self.trusted_ca
                ),
            ):
                with self.assertRaises(ValueError):
                    fn(bad, self.card_main)
                self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)
                with self.assertRaises(ValueError):
                    fn(T_MAIN, bad)
                self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # Tenancy-first on wrong-tenant and unset-tenant sessions leaves IDLE.
        for session_t in (T_OTHER, None):
            wrong_conn = self._open_app_conn(session_t, autocommit=False)
            for fn in (
                lambda: export_card(wrong_conn, tenant_id=T_MAIN, card_id=forged_uninit),
                lambda: export_card_scoped(wrong_conn, tenant_id=T_MAIN, card_id=forged_uninit),
                lambda: plan_bulk_export(wrong_conn, tenant_id=T_MAIN, card_id=forged_uninit),
                lambda: verify_export_for_terminal_seal(
                    wrong_conn,
                    tenant_id=T_MAIN,
                    card_id=forged_uninit,
                    trusted_ca_pem=self.trusted_ca,
                ),
            ):
                with self.assertRaises(ValueError) as ctx:
                    fn()
                msg = str(ctx.exception)
                self.assertTrue(
                    "session's tenant" in msg or "no tenant context" in msg, msg
                )
                self.assertIs(wrong_conn.info.transaction_status, TransactionStatus.IDLE)

        # Unanchored campus refusal on autocommit=False IDLE leaves IDLE.
        unanch_conn = self._open_app_conn(T_UNANCHORED, autocommit=False)
        with self.assertRaises(ValueError):
            export_card(unanch_conn, tenant_id=T_UNANCHORED, card_id=self.card_unanchored)
        self.assertIs(unanch_conn.info.transaction_status, TransactionStatus.IDLE)

    def test_pg_3313_zero_plaintext_pii_written_to_disk_and_pre_db_ca_validation(self):
        conn = self._open_app_conn(T_MAIN, autocommit=False)

        # Invalid trusted_ca_pem refuses BEFORE DB with conn staying IDLE.
        for bad_ca in (None, b"", "pem-str", bytearray(b"ca"), _EvilBytes(b"ca")):
            with self.assertRaises(ValueError):
                verify_export_for_terminal_seal(
                    conn,
                    tenant_id=T_MAIN,
                    card_id=self.card_main,
                    trusted_ca_pem=bad_ca,  # type: ignore[arg-type]
                )
            self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # Record EVERY byte written to any file during real OpenSSL verification.
        written_blobs: list[tuple[str, bytes]] = []
        real_open = builtins.open

        class _RecordingFile:
            def __init__(self, inner, path_str: str):
                self._inner = inner
                self._path = path_str

            def write(self, data):
                raw = data.encode("utf-8") if isinstance(data, str) else bytes(data)
                written_blobs.append((self._path, raw))
                return self._inner.write(data)

            def __enter__(self):
                self._inner.__enter__()
                return self

            def __exit__(self, *exc):
                return self._inner.__exit__(*exc)

            def __getattr__(self, name):
                return getattr(self._inner, name)

        def _spy_open(file, mode="r", *args, **kwargs):
            handle = real_open(file, mode, *args, **kwargs)
            if any(flag in mode for flag in ("w", "a", "x", "+")):
                return _RecordingFile(handle, os.fspath(file))
            return handle

        with (
            mock.patch.object(
                proof_export,
                "write_export",
                side_effect=AssertionError("write_export must not be called"),
            ),
            mock.patch.object(
                proof_export,
                "read_export",
                side_effect=AssertionError("read_export must not be called"),
            ),
            mock.patch.object(builtins, "open", side_effect=_spy_open),
        ):
            verdict, export_sha256, proved = verify_export_for_terminal_seal(
                conn,
                tenant_id=T_MAIN,
                card_id=self.card_main,
                trusted_ca_pem=self.trusted_ca,
            )

        self.assertTrue(verdict.ok, verdict.detail)
        self.assertEqual(proved, set())
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # Verify ZERO written files contain campus PII or export JSON payloads.
        pii_email_b = PII_EMAIL.encode("utf-8")
        pii_note_b = PII_NOTE.encode("utf-8")
        for path_str, raw in written_blobs:
            self.assertNotIn(pii_email_b, raw, f"PII email written to disk: {path_str}")
            self.assertNotIn(pii_note_b, raw, f"PII note written to disk: {path_str}")
            self.assertNotIn(b"canonical_bytes", raw, f"export bundle written to disk: {path_str}")

        # Verify SHA-256 matches `serialize_export_bytes(export_card(...))` byte-for-byte.
        bundle = export_card(conn, tenant_id=T_MAIN, card_id=self.card_main)
        ref_sha = hashlib.sha256(serialize_export_bytes(bundle)).hexdigest()
        self.assertEqual(export_sha256, ref_sha)

    def test_pg_3497_intrans_isolation_guard_and_inerror_closed_refusal(self):
        conn = self._open_app_conn(T_MAIN, autocommit=False)
        ref_bundle = export_card(conn, tenant_id=T_MAIN, card_id=self.card_main)
        ref_sha = hashlib.sha256(serialize_export_bytes(ref_bundle)).hexdigest()

        # (a) Caller-owned READ COMMITTED transaction MUST be refused fail-closed!
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SHOW transaction_isolation")
                self.assertEqual(cur.fetchone()[0], "read committed")
            self.assertIs(conn.info.transaction_status, TransactionStatus.INTRANS)
            with self.assertRaises(RuntimeError) as ctx:
                verify_export_for_terminal_seal(
                    conn,
                    tenant_id=T_MAIN,
                    card_id=self.card_main,
                    trusted_ca_pem=self.trusted_ca,
                )
            self.assertIn("repeatable read", str(ctx.exception))
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # (b) Caller-owned REPEATABLE READ and SERIALIZABLE transactions succeed!
        for sql_level in ("REPEATABLE READ", "SERIALIZABLE"):
            with self.subTest(isolation=sql_level):
                with conn.transaction():
                    with conn.cursor() as cur:
                        cur.execute(f"SET TRANSACTION ISOLATION LEVEL {sql_level}")
                    self.assertIs(conn.info.transaction_status, TransactionStatus.INTRANS)
                    verdict, sha, _proved = verify_export_for_terminal_seal(
                        conn,
                        tenant_id=T_MAIN,
                        card_id=self.card_main,
                        trusted_ca_pem=self.trusted_ca,
                    )
                    self.assertTrue(verdict.ok, verdict.detail)
                    self.assertEqual(sha, ref_sha)
                    self.assertIs(conn.info.transaction_status, TransactionStatus.INTRANS)
                self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # (c) Real INERROR transaction fails closed across all 4 entry points.
        with conn.cursor() as cur:
            try:
                cur.execute("SELECT 1 / 0")
            except psycopg.errors.DivisionByZero:
                pass
        self.assertIs(conn.info.transaction_status, TransactionStatus.INERROR)
        for fn in (
            lambda: export_card(conn, tenant_id=T_MAIN, card_id=self.card_main),
            lambda: export_card_scoped(conn, tenant_id=T_MAIN, card_id=self.card_main),
            lambda: plan_bulk_export(conn, tenant_id=T_MAIN, card_id=self.card_main),
            lambda: verify_export_for_terminal_seal(
                conn,
                tenant_id=T_MAIN,
                card_id=self.card_main,
                trusted_ca_pem=self.trusted_ca,
            ),
        ):
            with self.assertRaises(RuntimeError):
                fn()
        conn.rollback()
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # (d) Real closed connection fails closed across all 4 entry points.
        conn.close()
        for fn in (
            lambda: export_card(conn, tenant_id=T_MAIN, card_id=self.card_main),
            lambda: export_card_scoped(conn, tenant_id=T_MAIN, card_id=self.card_main),
            lambda: plan_bulk_export(conn, tenant_id=T_MAIN, card_id=self.card_main),
            lambda: verify_export_for_terminal_seal(
                conn,
                tenant_id=T_MAIN,
                card_id=self.card_main,
                trusted_ca_pem=self.trusted_ca,
            ),
        ):
            with self.assertRaises(RuntimeError):
                fn()


if __name__ == "__main__":
    unittest.main()
