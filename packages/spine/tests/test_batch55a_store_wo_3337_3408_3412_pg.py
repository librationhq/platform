"""Batch 55A-Store + #3337 — Live PG18 (`spine_app` + `FORCE RLS`) Integration Witnesses.

Verifies `#3408 [P1]`, `#3409 [P1]`, `#3411 [P2]`, `#3412 [P1]`, and `#3337 [P2]`
end-to-end against real PostgreSQL 18 under `spine_app` (`NOSUPERUSER`,
`rolbypassrls = false`, `FORCE ROW LEVEL SECURITY`):
  1. [P1] #3409 (`packages/spine/store/fold.py::fold_staging`):
     Validates `spine.chain_state` `(head_seq, head_hash)` against `spine.events`
     before folding any staging row: fails closed on negative `head_seq`,
     `head_seq == 0` with non-NULL `head_hash`, `head_seq > 0` with NULL
     `head_hash`, missing `spine.events` head row, mismatched `row_hash`, and
     any pre-existing `spine.events` row ahead of `head_seq` (`seq > head_seq`),
     while folding cleanly and advancing `chain_state` once consistent.
  2. [P1] #3408 (`packages/spine/store/fold.py::HUMAN_ACT_LITERALS` / `fold_staging`):
     Verifies `redirect.handoff_progress` from `0127` SQL folds faithfully for
     both explicit `system_job/emergency_handoff_worker` (`discovered`, P-5)
     and named human `owner_claimed` (`claim_handoff`), while `0127`'s
     `eh_staging_guard` refuses raw uncaptured staging rows and `fold_staging`
     enforces `redirect.handoff_progress in HUMAN_ACT_LITERALS`.
  3. [P2] #3411 (`packages/spine/store/fold.py::_canonical` & `store/envelope.py`):
     Verifies every event sealed by `fold_staging()` on live PG18 produces
     `canonical_bytes` matching both `proof/verify.py::_canonical` and
     `verifier/verify_libration_export.py::canonical` byte-for-byte, while
     `_canonical()` refuses `NaN`/`Infinity`/NUL/lone-surrogates and
     `content_commitment()` refuses `EvilSalt`/`EvilStr`/surrogates against a
     real `ensure_envelope()` salt.
  4. [P1] #3412 & [P2] #3337:
     Live OpenSSL + PG18 sanity witness for `_validate_ca_file()` single
     `os.fspath()` / no-`TypeError` `verify_reply()` contract and immutable
     `CONFLICT_MATRIX` / collision-free `idempotency_key` / `StubbedVendor`.

Fictional data only (`@example.edu`, `555-01xx`).
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import os
import pathlib
import shutil
import sys
import tempfile
from types import MappingProxyType
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.proof import verify as proof_verify  # noqa: E402
from packages.spine.store import anchor, envelope, fold  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.triage import handoff  # noqa: E402
from packages.spine.workorder import contract as wo_contract  # noqa: E402
from packages.spine.workorder.stub import StubbedVendor  # noqa: E402
from verifier import verify_libration_export as cli_verify  # noqa: E402

T_DEFAULT = db_util.TENANT
T0 = datetime(2026, 12, 16, 7, 30, 0, tzinfo=timezone.utc)


class Batch55AStoreWorkOrderLivePgWitness(unittest.TestCase):
    """End-to-end PG18 witness under `spine_app` (NOSUPERUSER, FORCE RLS)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'b55a-store-test'")
        cls.addClassCleanup(cls._revoke_app_login)
        cls.work_dir = tempfile.mkdtemp(prefix="libration-b55a-pg-")
        cls.addClassCleanup(shutil.rmtree, cls.work_dir, True)
        cls.tsa_dir = os.path.join(cls.work_dir, "tsa")
        os.makedirs(cls.tsa_dir, exist_ok=True)
        _generate_local_tsa(cls.tsa_dir, name="Fictional B55A PG TSA")
        cls.tsa_ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        cls.tsa_sign = staticmethod(anchor.local_tsa_signer(cls.tsa_dir))

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str, *, autocommit: bool = True):
        conn = psycopg.connect(
            f"postgresql://spine_app:b55a-store-test@127.0.0.1:"
            f"{db_util.PORT}/postgres",
            autocommit=autocommit,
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
            return cur.fetchall() if cur.description else []

    def _seed_campus(self, tenant_id: str, slug: str, handle: str = "ops-b55a") -> WitnessedOperator:
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, %s, %s, crypt('meridian-sandbox', gen_salt('bf'))) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (tenant_id, handle, f"{handle} (fictional)"),
            )
            cur.execute(
                "SELECT operator_id, handle, display_name FROM spine.operators "
                "WHERE tenant_id = %s AND handle = %s",
                (tenant_id, handle),
            )
            op_id, op_handle, op_display = cur.fetchone()
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_DEFAULT,))
        return WitnessedOperator(
            operator_id=str(op_id),
            handle=op_handle,
            display_name=op_display,
            tenant_id=tenant_id,
            campus=slug,
        )

    def _seed_report(self, conn, tenant_id: str, text: str) -> dict:
        return intake_report(
            conn,
            tenant_id=tenant_id,
            source_channel="member_web",
            reporter_ref="member-b55a@example.edu",
            verification_tier="authenticated_member",
            content_text=text,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )

    # ── [P1] #3409 ──────────────────────────────────────────────────────────

    def test_pg_3409_fold_staging_validates_chain_state_against_events(self):
        t = "00000000-0000-4000-8000-0000000b5509"
        self._seed_campus(t, "b55a-fold-3409")
        app = self._app_conn(t, autocommit=True)

        self._seed_report(app, t, "Fictional south stairwell railing is loose.")
        self._q(
            app,
            "INSERT INTO spine.chain_state (tenant_id, head_seq, head_hash) "
            "VALUES (%s, 0, NULL) ON CONFLICT (tenant_id) DO NOTHING",
            t,
        )

        # 1. Corrupt pre-genesis chain_state states MUST all fail closed with
        #    zero rows inserted into INSERT-only spine.events.
        corrupt_pre_genesis = [
            ("seq0_with_hash", 0, b"\xab" * 32),
            ("negative_seq", -2, None),
            ("pos_seq_null_hash", 5, None),
            ("pos_seq_missing_event", 3, b"\x33" * 32),
            ("pos_seq_short_hash", 1, b"\x11" * 16),
        ]
        for label, bad_seq, bad_hash in corrupt_pre_genesis:
            with self.subTest(corrupt=label):
                self._q(
                    app,
                    "UPDATE spine.chain_state SET head_seq = %s, head_hash = %s "
                    "WHERE tenant_id = %s",
                    bad_seq,
                    bad_hash,
                    t,
                )
                with self.assertRaises(ValueError):
                    fold.fold_staging(app, tenant_id=t)
                self.assertEqual(
                    self._q(app, "SELECT count(*) FROM spine.events WHERE tenant_id = %s", t)[0][0],
                    0,
                )
                self.assertEqual(
                    self._q(
                        app,
                        "SELECT count(*) FROM spine.staging_quarantine WHERE tenant_id = %s",
                        t,
                    )[0][0],
                    0,
                )

        # 2. Restore honest genesis state (0, NULL) -> folds seq=1 cleanly.
        self._q(
            app,
            "UPDATE spine.chain_state SET head_seq = 0, head_hash = NULL WHERE tenant_id = %s",
            t,
        )
        out1 = fold.fold_staging(app, tenant_id=t)
        self.assertEqual(out1, {"sealed": 1, "quarantined": 0})
        seq1, prev1, hash1 = self._q(
            app,
            "SELECT seq, prev_hash, row_hash FROM spine.events "
            "WHERE tenant_id = %s ORDER BY seq ASC",
            t,
        )[0]
        self.assertEqual(seq1, 1)
        self.assertIsNone(prev1)
        hash1 = bytes(hash1)

        # 3. Stage a second event and test post-genesis corruptions:
        #    (a) head_hash mismatch at seq=1, (b) head_seq=0 behind seq=1.
        self._seed_report(app, t, "Fictional east ramp sign is dark.")
        self._q(
            app,
            "UPDATE spine.chain_state SET head_seq = 1, head_hash = %s WHERE tenant_id = %s",
            b"\xff" * 32,
            t,
        )
        with self.assertRaises(ValueError):
            fold.fold_staging(app, tenant_id=t)
        self.assertEqual(
            self._q(app, "SELECT count(*) FROM spine.events WHERE tenant_id = %s", t)[0][0],
            1,
        )

        self._q(
            app,
            "UPDATE spine.chain_state SET head_seq = 0, head_hash = NULL WHERE tenant_id = %s",
            t,
        )
        with self.assertRaises(ValueError):
            fold.fold_staging(app, tenant_id=t)
        self.assertEqual(
            self._q(app, "SELECT count(*) FROM spine.events WHERE tenant_id = %s", t)[0][0],
            1,
        )

        # 4. Restore honest (1, hash1) -> folds seq=2 linked to hash1.
        self._q(
            app,
            "UPDATE spine.chain_state SET head_seq = 1, head_hash = %s WHERE tenant_id = %s",
            hash1,
            t,
        )
        out2 = fold.fold_staging(app, tenant_id=t)
        self.assertEqual(out2, {"sealed": 1, "quarantined": 0})
        rows = self._q(
            app,
            "SELECT seq, prev_hash, row_hash FROM spine.events "
            "WHERE tenant_id = %s ORDER BY seq ASC",
            t,
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][0], 2)
        self.assertEqual(bytes(rows[1][1]), hash1)

        # 5. Rewinding chain_state to (1, hash1) when seq=2 already exists MUST fail closed
        #    even with zero pending staging rows.
        self._q(
            app,
            "UPDATE spine.chain_state SET head_seq = 1, head_hash = %s WHERE tenant_id = %s",
            hash1,
            t,
        )
        with self.assertRaises(ValueError):
            fold.fold_staging(app, tenant_id=t)

    # ── [P1] #3408 ──────────────────────────────────────────────────────────

    def test_pg_3408_redirect_handoff_progress_machine_and_human_actor_binding(self):
        t = "00000000-0000-4000-8000-0000000b5508"
        op = self._seed_campus(t, "b55a-fold-3408", handle="ops-b55a-handoff")
        app = self._app_conn(t, autocommit=True)

        self.assertIn("redirect.handoff_progress", fold.HUMAN_ACT_LITERALS)

        rep = self._seed_report(app, t, "Fictional smoke smell near Cedar annex.")
        card_id = rep["card_id"]
        self.assertEqual(fold.fold_staging(app, tenant_id=t), {"sealed": 1, "quarantined": 0})

        # 1. Real 0127 episode discovery stages explicit system_job actor -> folds cleanly (P-5).
        episode_id = str(
            self._q(
                app,
                "INSERT INTO spine.emergency_handoffs (tenant_id, card_id) "
                "VALUES (%s, %s::uuid) RETURNING episode_id",
                t,
                card_id,
            )[0][0]
        )
        self.assertEqual(fold.fold_staging(app, tenant_id=t), {"sealed": 1, "quarantined": 0})

        # 2. Real 0127 human claim_handoff stages explicit human actor -> folds cleanly.
        handoff.claim_handoff(
            app,
            tenant_id=t,
            operator=op,
            episode_id=episode_id,
            body={
                "request_id": str(uuid.uuid4()),
                "reason": "Fictional B55A PG owner claim verification.",
            },
        )
        self.assertEqual(fold.fold_staging(app, tenant_id=t), {"sealed": 1, "quarantined": 0})

        progress_seals = self._q(
            app,
            "SELECT literal, actor_type, actor_ref FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal = 'redirect.handoff_progress' ORDER BY seq ASC",
            t,
            card_id,
        )
        self.assertEqual(
            progress_seals,
            [
                ("redirect.handoff_progress", "system_job", "emergency_handoff_worker"),
                ("redirect.handoff_progress", "human", op.handle),
            ],
        )

        # 3. Raw uncaptured redirect.handoff_progress insert without _actor is
        #    refused at DB layer by 0127's ENABLE ALWAYS eh_staging_guard.
        with self.assertRaises(psycopg.errors.CheckViolation) as ctx:
            self._q(
                app,
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s::uuid, 'redirect.handoff_progress', '{}'::jsonb)",
                t,
                card_id,
            )
        self.assertEqual(ctx.exception.diag.constraint_name, "eh_progress_binding")

    # ── [P2] #3411, [P1] #3412, [P2] #3337 ──────────────────────────────────

    def test_pg_3411_3412_3337_canonical_commitment_ca_file_and_workorder_hardening(self):
        t = "00000000-0000-4000-8000-0000000b5511"
        self._seed_campus(t, "b55a-canon-3411")
        app = self._app_conn(t, autocommit=True)

        rep = self._seed_report(app, t, "Fictional stairwell lighting out in Elm Hall.")
        card_id = rep["card_id"]
        self.assertEqual(fold.fold_staging(app, tenant_id=t), {"sealed": 1, "quarantined": 0})

        # 1. Stored canonical_bytes on live PG18 match both verifiers byte-for-byte.
        ev = self._q(
            app,
            "SELECT tenant_id::text, seq, card_id::text, literal, actor_type, "
            "actor_ref, payload, canonical_bytes FROM spine.events "
            "WHERE tenant_id = %s ORDER BY seq ASC",
            t,
        )[0]
        env = {
            "tenant_id": ev[0],
            "seq": ev[1],
            "card_id": ev[2],
            "literal": ev[3],
            "actor": {"type": ev[4], "ref": ev[5]},
            "payload": ev[6],
        }
        stored_canon = bytes(ev[7])
        self.assertEqual(stored_canon, fold._canonical(env))
        self.assertEqual(stored_canon, proof_verify._canonical(env))
        self.assertEqual(stored_canon, cli_verify.canonical(env))

        # 2. fold._canonical refuses NaN/Infinity/NUL/lone-surrogates.
        for bad in ({"a": float("nan")}, {"a": float("inf")}, {"a": "x\x00y"}, {"a": "\ud800"}):
            with self.assertRaises(ValueError):
                fold._canonical(bad)

        # 3. envelope.content_commitment with real PG18 DEK salt rejects subclasses & surrogates.
        _dek_id, real_salt = envelope.ensure_envelope(
            app,
            tenant_id=t,
            person_ref="member-b55a@example.edu",
            data_class="report_content",
            card_id=card_id,
        )

        class EvilSalt(bytes):
            def __add__(self, other):
                return b"FORGED"

        class EvilStr(str):
            def encode(self, *args, **kwargs):
                return b"FORGED"

        with self.assertRaises(ValueError):
            envelope.content_commitment(EvilSalt(real_salt), "real")
        with self.assertRaises(ValueError):
            envelope.content_commitment(real_salt, EvilStr("real"))
        with self.assertRaises(ValueError):
            envelope.content_commitment(real_salt, "\ud800")

        # 4. #3412 live OpenSSL check: verify_reply returns False on BadPathLike / BytesPathLike.
        q = anchor.make_query(hashlib.sha256(b"b55a-pg-anchor").digest())
        r = self.tsa_sign(q)
        self.assertTrue(anchor.verify_reply(q, r, self.tsa_ca_path))

        class BadPathLike:
            def __fspath__(self):
                return 123

        self.assertFalse(anchor.verify_reply(q, r, BadPathLike()))

        # 5. #3337 immutable CONFLICT_MATRIX, collision-free idempotency_key, StubbedVendor guard.
        self.assertIsInstance(wo_contract.CONFLICT_MATRIX, MappingProxyType)
        with self.assertRaises(TypeError):
            wo_contract.CONFLICT_MATRIX["impact"] = "theirs"  # type: ignore[index]
        with self.assertRaises(ValueError):
            wo_contract.idempotency_key("tenant:a", "card", 0)
        with self.assertRaises(ValueError):
            wo_contract.idempotency_key(t, card_id, True)  # type: ignore[arg-type]

        class EvilVersion(str):
            def __ne__(self, other):
                return False

        pkt = wo_contract.RedactedPacketView(
            card_id=card_id,
            locations=("asset-opener-aspen-w",),
            priority="normal",
            received_at="2026-12-16T07:30:00Z",
            report_count=1,
            graph_release="meridian-ridge/v1",
            elevated=False,
        )
        stub = StubbedVendor()
        with self.assertRaises(ValueError):
            stub.create(
                wo_contract.CreateRequest(
                    idempotency_key=wo_contract.idempotency_key(t, card_id, 0),
                    packet=pkt,
                    contract_version=EvilVersion("contract/v99"),
                )
            )
        self.assertEqual(stub.would_have_crossed, [])


if __name__ == "__main__":
    unittest.main()
