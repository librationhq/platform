"""Phase 3 Track P3-5 — End-to-End Deletion Drill ("Proof without hostage data").

Keeps `3_Engineering.md` section 7's promise:
  *"Proof without hostage data: content can be destroyed, proof stays — kept;
  OWED before going live: the deletion drill."*

This module drives Libration's real production erasure primitives end to end on
isolated synthetic campuses and proves that destroying person-content destroys
the content and key/salt material completely while leaving the genesis-rooted
chain, Merkle roots, salted commitments, and RFC-3161 TSA anchors intact and
independently verifiable by the standalone zero-producer CLI
`verifier/verify_libration_export.py`.

Kill table — failure modes refused by this drill:
  1. Salted content commitment degenerates to a bare content hash or remains
     recomputable after the envelope's salt is zeroed (`b""`).
     -> Refused by `DeletionDrillOfflineContract`
        (`test_salted_commitment_dies_with_salt_and_resists_bare_hash_oracle`).
  2. Standalone zero-producer verifier CLI fails to verify a format-v2 export
     carrying only a salted commitment (no plaintext canary) under pinned CA
     and head, or fails to reject a 1-byte tamper.
     -> Refused by `DeletionDrillOfflineContract`
        (`test_standalone_verifier_verifies_salted_commitment_bundle_and_refuses_tamper`).
  3. Plaintext report or AI paraphrase canary leaks into `spine.events`,
     `spine.ai_runs`, `spine.notices`, or the sealed proof export before or
     after erasure.
     -> Refused by `DeletionDrillLivePg`
        (`test_full_deletion_drill_destroys_content_and_preserves_verified_proof`).
  4. `shred_envelope` leaves plaintext in `spine.reports.content_text`,
     `spine.ai_prose.prose`, operator console reads (`read_queue`,
     `read_evidence`), or leaves live salt bytes in `spine.dek_registry`.
     -> Refused by `DeletionDrillLivePg`
        (`test_full_deletion_drill_destroys_content_and_preserves_verified_proof`).
  5. Destroying content breaks or mutates the sealed proof export, Merkle root,
     chain hashes, RFC-3161 TSA anchor, or standalone CLI verification (exit 0
     with pinned CA and head), or a post-deletion tampered export passes CLI
     verification.
     -> Refused by `DeletionDrillLivePg`
        (`test_full_deletion_drill_destroys_content_and_preserves_verified_proof`).
  6. Shredding Person A's slice damages an independent Sibling B's envelopes,
     reports, AI prose, or console views (either on an independent card or on
     the same shared card), or re-shredding an already-shredded envelope is
     non-idempotent, or a post-shred `record_step` crashes / re-stores prose.
     -> Refused by `DeletionDrillLivePg`
        (`test_full_deletion_drill_destroys_content_and_preserves_verified_proof`,
        `test_same_card_sibling_isolation_and_post_shred_re_shred_idempotency`).
  7. Record-request retention scrub (`record_requests.sweep`) either scrubs
     prematurely (bypassing migration `0147`'s DB trigger), fails to destroy
     `words` / `words_key` / `seal_salt` and sever the HMAC tie (`seal_ref`)
     once retention elapses, or breaks the tenant-anchored proof export.
     -> Refused by `DeletionDrillLivePg`
        (`test_record_request_retention_scrub_destroys_words_and_salt_while_proof_stays_green`).
  8. Institutional retention lifecycle (`packages.spine.retention`: policy
     establishment, legal-hold gating, legal-hold release, `sweep_retention()`
     shredding, and `retention.shredded` chain continuation) fails to preserve
     held content while a legal hold is active, fails to shred after release,
     or breaks standalone CLI verification of the extended hash chain.
     -> Refused by `DeletionDrillLivePg`
        (`test_live_retention_policy_legal_hold_and_sweep_shred_chain_continuation`).
  9. Erasure, reads, or proof export silently rely on superuser `rolbypassrls`
     instead of working under `SET LOCAL ROLE spine_app` (`NOSUPERUSER
     NOBYPASSRLS`, FORCE RLS), or plaintext canaries leak into any dynamically
     discovered tenant-scoped table/column (including `spine.intake_overflow`,
     `spine.pipeline_claims`, `spine.record_requests`, `spine.appeals`,
     `spine.reports.provenance`, `spine.events.actor_ref`).
     -> Refused by `DeletionDrillLivePg`
        (`test_full_deletion_drill_destroys_content_and_preserves_verified_proof`,
        `test_same_card_sibling_isolation_and_post_shred_re_shred_idempotency`,
        `test_live_retention_policy_legal_hold_and_sweep_shred_chain_continuation`).

Honest scope note (production coverage):
  - `packages/spine/retention.py` (`#854`/`#2958`, migration
    `0156_institutional_retention_schedule.sql`) is live and exercised end to
    end here: `establish_retention_policy`, automatic intake clock attachment,
    `place_legal_hold`, `lift_legal_hold`, `sweep_retention`, and sealing
    `retention.shredded` onto the verifiable hash chain.
  - `envelope.ensure_envelope` currently stores salt bytes in `wrapped_dek`
    under DEV-IDENTITY wrap mode (pre-KMS ceremony).

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402 — D-081.4: a missing dep fails loudly, never skips
from psycopg import sql  # noqa: E402

from packages.spine import record_requests, retention  # noqa: E402
from packages.spine.console.queue import (  # noqa: E402
    read_evidence, read_queue,
)
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.proof.export import (  # noqa: E402
    export_card, read_export, write_export,
)
from packages.spine.proof.verify import (  # noqa: E402
    FORMAT_VERSION, _canonical, verify_export,
)
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, checkpoint_digest, checkpoint_tenant,
    local_tsa_signer, make_query, tenant_root,
)
from packages.spine.store.envelope import (  # noqa: E402
    content_commitment, shred_envelope,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand.runs import record_step, report_ref  # noqa: E402

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
VERIFIER_CLI = str(REPO_ROOT / "verifier" / "verify_libration_export.py")

# Unclaimed isolated synthetic tenants for each live drill leg.
DRILL_TENANT = "00000000-0000-4000-8000-00000000dd05"
SIBLING_TENANT = "00000000-0000-4000-8000-00000000dd06"
REQUEST_TENANT = "00000000-0000-4000-8000-00000000dd07"
RETENTION_TENANT = "00000000-0000-4000-8000-00000000dd08"

DRILL_RELEASE = "deletion-drill-graph/v1"
DRILL_SPACE_NODE = "space-dd-west-wing"

# Fixed deterministic clocks safely in the past for freshness guards.
NOW = datetime(2026, 8, 20, 4, 0, tzinfo=timezone.utc)
ARRIVED_AT = datetime(2026, 8, 20, 3, 45, tzinfo=timezone.utc)

PERSON_A = "maya.chen@example.edu"
PERSON_B = "devon.park@example.edu"
OWNER_REF = "ops-lead"
APPROVER_REF = "dean-rivera"
SHIELD_SEAT = "shield-officer"

CANARY_A = "fictional-canary-west-wing-boiler-leak-9371"
CANARY_B = "fictional-sibling-east-quad-elevator-4829"
CANARY_ASK = "fictional-ask-canary-north-hall-keycard-7412"
CANARY_RET = "fictional-retention-west-annex-steam-6194"

_REQUIRED_CANARY_TABLES = frozenset(
    {
        "spine.reports",
        "spine.ai_prose",
        "spine.ai_runs",
        "spine.events",
        "spine.event_staging",
        "spine.staging_quarantine",
        "spine.notices",
        "spine.dek_registry",
        "spine.intake_overflow",
        "spine.pipeline_claims",
        "spine.record_requests",
        "spine.appeals",
    }
)
_REQUIRED_CANARY_COLUMNS = frozenset(
    {
        ("spine.reports", "content_text"),
        ("spine.reports", "provenance"),
        ("spine.events", "payload"),
        ("spine.events", "actor_ref"),
        ("spine.events", "canonical_bytes"),
        ("spine.intake_overflow", "payload"),
        ("spine.record_requests", "words"),
        ("spine.appeals", "concerns"),
    }
)


def _head_pin_from_export(export_obj: dict) -> tuple[str, dict]:
    """Return (CLI `--head` arg, in-process `expected_head` dict) from export."""
    tip = max(export_obj["events"], key=lambda e: e["seq"])
    row_hash_bytes = base64.b64decode(tip["row_hash"])
    return (
        f"{tip['seq']}:{row_hash_bytes.hex()}",
        {"seq": tip["seq"], "row_hash": row_hash_bytes},
    )


def _run_standalone_verifier(
    bundle_path: str, ca_path: str, head_arg: str
) -> subprocess.CompletedProcess:
    """Invoke the zero-producer published CLI verifier in isolated mode (`-I`)
    outside the repository root with PYTHONPATH stripped."""
    isolated_env = {
        k: v for k, v in os.environ.items() if k != "PYTHONPATH"
    }
    return subprocess.run(
        [
            sys.executable,
            "-I",
            VERIFIER_CLI,
            bundle_path,
            "--ca",
            ca_path,
            "--head",
            head_arg,
        ],
        cwd=os.path.dirname(os.path.abspath(bundle_path)),
        env=isolated_env,
        capture_output=True,
        text=True,
        timeout=120,
    )


class DeletionDrillOfflineContract(unittest.TestCase):
    """Zero-DB witness for commitment destruction and standalone CLI control."""

    def test_salted_commitment_dies_with_salt_and_resists_bare_hash_oracle(self):
        salt_live = b"\x3a" * 32
        salt_other = b"\x7c" * 32
        report_text = f"Boiler valve leaking near room 104: {CANARY_A}"

        sealed = content_commitment(salt_live, report_text)
        self.assertEqual(sealed["alg"], "sha256-salted-v1")
        self.assertEqual(sealed, content_commitment(salt_live, report_text))

        # Never a bare content hash (bare hash stays a confirmation oracle).
        bare = hashlib.sha256(report_text.encode("utf-8")).hexdigest()
        self.assertNotEqual(sealed["hex"], bare)

        # Once shred_envelope zeroes wrapped_dek to b"", the sealed commitment
        # cannot be recomputed from the destroyed salt or from another salt.
        destroyed = content_commitment(b"", report_text)
        self.assertNotEqual(destroyed["hex"], sealed["hex"])
        self.assertNotEqual(
            content_commitment(salt_other, report_text)["hex"], sealed["hex"]
        )
        self.assertNotIn(CANARY_A, json.dumps(sealed))

    def test_standalone_verifier_verifies_salted_commitment_bundle_and_refuses_tamper(
        self,
    ):
        """Drive the real local TSA + standalone CLI verifier with zero DB."""
        tsa_dir = tempfile.mkdtemp(prefix="libration-dd-offline-tsa-")
        work_dir = tempfile.mkdtemp(prefix="libration-dd-offline-work-")
        self.addCleanup(shutil.rmtree, tsa_dir, True)
        self.addCleanup(shutil.rmtree, work_dir, True)

        _generate_local_tsa(tsa_dir, name="Offline Deletion Drill TSA")
        ca_path = os.path.join(tsa_dir, "ca.crt")
        sign = local_tsa_signer(tsa_dir)

        salt_live = b"\x5e" * 32
        report_text = f"Offline canary check: {CANARY_A}"
        commitment = content_commitment(salt_live, report_text)
        card_id = "00000000-0000-4000-8000-00000000aa01"
        event_id = "00000000-0000-4000-8000-00000000ee01"
        cp_id = "00000000-0000-4000-8000-00000000cc01"
        dek_id = "00000000-0000-4000-8000-00000000dd99"

        payload = {
            "channel": "member_web",
            "tier": "authenticated_member",
            "content_commitment": {**commitment, "dek_ref": dek_id},
        }
        envelope = {
            "tenant_id": DRILL_TENANT,
            "seq": 1,
            "card_id": card_id,
            "literal": "report.received",
            "actor": {"type": "human", "ref": PERSON_A},
            "payload": payload,
        }
        canon = _canonical(envelope)
        row_hash = hashlib.sha256(b"" + canon).digest()
        leaf = leaf_hash(row_hash)
        root = merkle_root([leaf])
        token_der = sign(make_query(checkpoint_digest(root, 1, 1)))

        t_root = tenant_root([row_hash])
        t_token_der = sign(make_query(checkpoint_digest(t_root, 1, 1)))

        bundle = {
            "format_version": FORMAT_VERSION,
            "events": [
                {
                    "event_id": event_id,
                    "tenant_id": DRILL_TENANT,
                    "seq": 1,
                    "card_id": card_id,
                    "literal": "report.received",
                    "actor_type": "human",
                    "actor_ref": PERSON_A,
                    "payload": payload,
                    "canonical_bytes": base64.b64encode(canon).decode("ascii"),
                    "prev_hash": None,
                    "row_hash": base64.b64encode(row_hash).decode("ascii"),
                }
            ],
            "card_merkle": [
                {
                    "card_id": card_id,
                    "event_id": event_id,
                    "leaf_hash": base64.b64encode(leaf).decode("ascii"),
                }
            ],
            "checkpoints": [
                {
                    "checkpoint_id": cp_id,
                    "root_hash": base64.b64encode(root).decode("ascii"),
                    "tsa1_ref": base64.b64encode(token_der).decode("ascii"),
                    "seq_from": 1,
                    "seq_to": 1,
                },
                {
                    "checkpoint_id": "00000000-0000-4000-8000-00000000cc02",
                    "root_hash": base64.b64encode(t_root).decode("ascii"),
                    "tsa1_ref": base64.b64encode(t_token_der).decode("ascii"),
                    "seq_from": 1,
                    "seq_to": 1,
                },
            ],
        }
        bundle_path = os.path.join(work_dir, "offline_proof.json")
        write_export(bundle_path, bundle)

        raw_bytes = pathlib.Path(bundle_path).read_bytes()
        self.assertNotIn(CANARY_A.encode("utf-8"), raw_bytes)

        head_arg, _expected_head = _head_pin_from_export(bundle)
        ok_res = _run_standalone_verifier(bundle_path, ca_path, head_arg)
        self.assertEqual(
            ok_res.returncode,
            0,
            f"offline standalone verifier rejected honest export: "
            f"{ok_res.stdout}{ok_res.stderr}",
        )
        self.assertIn("GREEN:", ok_res.stdout)
        self.assertIn("head pinned and reached", ok_res.stdout)

        # Fail-closed tamper control: 1-byte flip in sealed row_hash -> RED.
        tampered_path = os.path.join(work_dir, "offline_tampered.json")
        with open(bundle_path, encoding="utf-8") as fh:
            tampered = json.load(fh)
        rh = tampered["events"][0]["row_hash"]
        tampered["events"][0]["row_hash"] = ("B" if rh[0] != "B" else "A") + rh[1:]
        write_export(tampered_path, tampered)

        bad_res = _run_standalone_verifier(tampered_path, ca_path, head_arg)
        self.assertNotEqual(
            bad_res.returncode,
            0,
            "standalone verifier failed to reject 1-byte tampered export",
        )
        self.assertIn("RED [chain]", bad_res.stdout)


class DeletionDrillLivePg(unittest.TestCase):
    """Live PostgreSQL 18 end-to-end deletion drill ("proof without hostage data")."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-dd-tsa-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir, name="Deletion Drill TSA")
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        cls.ca_pem = pathlib.Path(cls.ca_path).read_bytes()

        with cls.conn.cursor() as cur:
            for tid, slug, name in (
                (DRILL_TENANT, "deletion-drill", "Deletion Drill College"),
                (SIBLING_TENANT, "deletion-drill-sib", "Sibling Drill College"),
                (REQUEST_TENANT, "deletion-drill-ask", "Record Ask Drill College"),
                (
                    RETENTION_TENANT,
                    "deletion-drill-ret",
                    "Retention Drill College",
                ),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                    "synthetic) VALUES (%s, %s, %s, true) "
                    "ON CONFLICT DO NOTHING",
                    (tid, slug, name),
                )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (RETENTION_TENANT,),
            )
            cur.execute(
                "INSERT INTO spine.operators "
                "(tenant_id, handle, display_name, password_hash) VALUES "
                "(%s, %s, 'Dean Rivera (fictional)', "
                " crypt('deletion-drill-sandbox', gen_salt('bf'))), "
                "(%s, %s, 'Shield Officer (fictional)', "
                " crypt('deletion-drill-sandbox', gen_salt('bf'))) "
                "ON CONFLICT DO NOTHING",
                (RETENTION_TENANT, APPROVER_REF, RETENTION_TENANT, SHIELD_SEAT),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles "
                "(tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, %s, 'approver', NULL, 'deletion-drill'), "
                "(%s, %s, 'shield_officer', NULL, 'deletion-drill') "
                "ON CONFLICT DO NOTHING",
                (RETENTION_TENANT, APPROVER_REF, RETENTION_TENANT, SHIELD_SEAT),
            )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (DRILL_TENANT,),
            )
            seed_approver_cur(cur, DRILL_TENANT, APPROVER_REF)
            cur.execute(
                "SELECT release_id FROM spine.ontology_types "
                "WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', "
                "'founder (P3-5 deletion drill)', '2026-08-20', "
                "'fictional deletion drill campus') ON CONFLICT DO NOTHING",
                (DRILL_RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s)",
                (
                    DRILL_TENANT,
                    DRILL_RELEASE,
                    cls.ontology,
                    '{"source":"synthetic fixture","ingestion_run":"dd"}',
                ),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s, %s, %s, %s, 'space', "
                "'West Wing Hall', 'asserted_fact', "
                "'{\"source_document\":\"fictional-floorplan.pdf\"}')",
                (DRILL_TENANT, DRILL_RELEASE, cls.ontology, DRILL_SPACE_NODE),
            )

    def _set_tenant(self, tenant_id: str) -> None:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )

    def _q(self, sql: str, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _record_u1_prose(
        self,
        *,
        tenant_id: str,
        card_id: str,
        report_id: str,
        rationale: str,
        conn=None,
    ) -> str:
        run_id, _out = record_step(
            conn or self.conn,
            tenant_id=tenant_id,
            card_id=card_id,
            step="u1",
            model_id="claude-haiku-4-5",
            model_version="20251001",
            prompt=f"fictional deletion drill prompt for {report_id}",
            input_refs=[report_ref(report_id)],
            source_refs=[report_ref(report_id)],
            response=C.U1Relevance(
                rationale=rationale,
                confidence=0.92,
                campus_relevant=True,
                emergency_like=False,
                category_hint=rationale,
                person_implicating=False,
            ),
        )
        return run_id

    def _assert_spine_app_role(self, cur) -> None:
        cur.execute(
            "SELECT current_user, rolsuper, rolbypassrls "
            "FROM pg_catalog.pg_roles WHERE rolname = current_user"
        )
        role_name, is_super, bypass_rls = cur.fetchone()
        self.assertEqual(role_name, "spine_app")
        self.assertFalse(is_super, "spine_app must be NOSUPERUSER")
        self.assertFalse(bypass_rls, "spine_app must be NOBYPASSRLS")

    def _open_spine_app_session(self, tenant_id: str):
        """Open a dedicated autocommit session with `SET ROLE spine_app`
        (`NOSUPERUSER NOBYPASSRLS`) without modifying `pg_authid`."""
        app_conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(app_conn.close)
        with app_conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
            self._assert_spine_app_role(cur)
        return app_conn

    def _slice_envelopes(
        self, tenant_id: str, person_ref: str, card_id: str
    ) -> dict[str, tuple[str, bytes, object, bytes]]:
        rows = self._q(
            "SELECT data_class, dek_id, wrapped_dek, shredded_at, salt_commitment "
            "FROM spine.dek_registry "
            "WHERE tenant_id = %s AND person_ref = %s AND card_id = %s::uuid",
            tenant_id,
            person_ref,
            card_id,
        )
        return {
            dc: (str(did), bytes(wdek), shredded_at, bytes(scom))
            for dc, did, wdek, shredded_at, scom in rows
        }

    def _discover_tenant_text_columns(
        self,
    ) -> dict[str, list[tuple[str, str, str, str, str]]]:
        """Dynamically discover all tenant-scoped text/varchar/jsonb/array/bytea
        columns across every non-system schema via `information_schema.columns`."""
        rows = self._q(
            "SELECT c.table_schema, c.table_name, c.column_name, "
            "       c.data_type, c.udt_name "
            "FROM information_schema.columns c "
            "JOIN information_schema.tables t "
            "  ON t.table_schema = c.table_schema "
            " AND t.table_name = c.table_name "
            "WHERE t.table_type = 'BASE TABLE' "
            "  AND c.table_schema NOT IN ('pg_catalog', 'information_schema') "
            "  AND c.table_schema NOT LIKE %s "
            "  AND EXISTS ("
            "      SELECT 1 FROM information_schema.columns tc "
            "      WHERE tc.table_schema = c.table_schema "
            "        AND tc.table_name = c.table_name "
            "        AND tc.column_name = 'tenant_id'"
            "  ) "
            "  AND ("
            "      c.data_type IN ('text', 'character varying', 'character', "
            "                      'json', 'jsonb', 'bytea') "
            "      OR c.udt_name IN ('_text', '_varchar', '_bpchar', "
            "                        '_jsonb', '_json')"
            "  ) "
            "ORDER BY c.table_schema, c.table_name, c.ordinal_position",
            "pg\\_%",
        )
        grouped: dict[str, list[tuple[str, str, str, str, str]]] = {}
        discovered_cols: set[tuple[str, str]] = set()
        for sch, tbl, col, dtype, udt in rows:
            fq = f"{sch}.{tbl}"
            grouped.setdefault(fq, []).append((sch, tbl, col, dtype, udt))
            discovered_cols.add((fq, col))
        missing_tables = _REQUIRED_CANARY_TABLES - set(grouped)
        self.assertEqual(
            missing_tables,
            set(),
            f"dynamic canary scan missed required tenant tables: {missing_tables}",
        )
        missing_cols = _REQUIRED_CANARY_COLUMNS - discovered_cols
        self.assertEqual(
            missing_cols,
            set(),
            f"dynamic canary scan missed required columns: {missing_cols}",
        )
        return grouped

    def _count_canary_matches(self, tenant_id: str, needle: str) -> dict[str, int]:
        """Dynamically scan every tenant-scoped text/jsonb/varchar/array/bytea
        column across all application schemas for plaintext canary leakage."""
        grouped = self._discover_tenant_text_columns()
        counts: dict[str, int] = {}
        with self.conn.cursor() as cur:
            for fq, cols in grouped.items():
                sch, tbl = cols[0][0], cols[0][1]
                predicates = []
                params: list[object] = [tenant_id]
                for _sch, _tbl, col, dtype, _udt in cols:
                    ident = sql.Identifier(col)
                    if dtype == "bytea":
                        predicates.append(
                            sql.SQL(
                                "position(convert_to(%s, 'UTF8') in "
                                "COALESCE({}, ''::bytea)) > 0"
                            ).format(ident)
                        )
                    elif dtype in ("text", "character varying", "character"):
                        predicates.append(
                            sql.SQL("strpos(COALESCE({}, ''), %s) > 0").format(
                                ident
                            )
                        )
                    else:
                        predicates.append(
                            sql.SQL(
                                "strpos(COALESCE({}::text, ''), %s) > 0"
                            ).format(ident)
                        )
                    params.append(needle)
                query = sql.SQL(
                    "SELECT count(*) FROM {}.{} WHERE tenant_id = %s AND ({})"
                ).format(
                    sql.Identifier(sch),
                    sql.Identifier(tbl),
                    sql.SQL(" OR ").join(predicates),
                )
                cur.execute(query, params)
                counts[fq] = cur.fetchone()[0]
        return counts

    def test_full_deletion_drill_destroys_content_and_preserves_verified_proof(
        self,
    ):
        """Legs 1-5 end to end: live lifecycle -> pre-shred export & CLI verify
        -> single-act cryptographic slice erasure -> total content/DEK destruction
        -> byte-identical post-shred export & CLI verify -> tamper refusal ->
        sibling isolation."""
        self._set_tenant(DRILL_TENANT)
        workdir = tempfile.mkdtemp(prefix="libration-dd-full-")
        self.addCleanup(shutil.rmtree, workdir, True)
        sign = local_tsa_signer(self.tsa_dir)

        # ── LEG 1: Full live lifecycle before erasure ────────────────────────
        report_text_a = f"Boiler valve leaking near room 104: {CANARY_A}"
        prose_text_a = (
            f"Reporter describes West Wing boiler valve leak ({CANARY_A})."
        )
        out_a = intake_report(
            self.conn,
            tenant_id=DRILL_TENANT,
            source_channel="member_web",
            reporter_ref=PERSON_A,
            verification_tier="authenticated_member",
            content_text=report_text_a,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=ARRIVED_AT,
        )
        card_a, report_a = out_a["card_id"], out_a["report_id"]
        run_a = self._record_u1_prose(
            tenant_id=DRILL_TENANT,
            card_id=card_a,
            report_id=report_a,
            rationale=prose_text_a,
        )

        # Seed real fictional memberships, draft a notice, and approve it.
        with self.conn.cursor() as cur:
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, %s, 'residence', %s, "
                    "'sis.housing', %s, %s)",
                    (
                        DRILL_TENANT,
                        f"dd-resident-{i}@example.edu",
                        DRILL_SPACE_NODE,
                        NOW - timedelta(days=30),
                        NOW - timedelta(hours=1),
                        NOW,
                    ),
                )
        drafted_a = assess_and_draft(
            self.conn,
            tenant_id=DRILL_TENANT,
            card_id=card_a,
            entities=[DRILL_SPACE_NODE],
            owner_ref=OWNER_REF,
            now=NOW,
        )
        self.assertIsNotNone(drafted_a["notice_id"])
        self.assertEqual(drafted_a["recipient_count"], 3)
        approval_a = record_approval(
            self.conn,
            tenant_id=DRILL_TENANT,
            notice_id=drafted_a["notice_id"],
            approver_ref=APPROVER_REF,
            reason="West Wing heating outage requires resident guidance",
        )
        self.assertTrue(approval_a)

        # Seed Sibling B in the SAME tenant with independent card & canary.
        report_text_b = f"East Quad elevator stalled on floor 2: {CANARY_B}"
        prose_text_b = (
            f"Reporter notes East Quad elevator outage ({CANARY_B})."
        )
        out_b = intake_report(
            self.conn,
            tenant_id=DRILL_TENANT,
            source_channel="member_web",
            reporter_ref=PERSON_B,
            verification_tier="authenticated_member",
            content_text=report_text_b,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=ARRIVED_AT,
        )
        card_b, report_b = out_b["card_id"], out_b["report_id"]
        run_b = self._record_u1_prose(
            tenant_id=DRILL_TENANT,
            card_id=card_b,
            report_id=report_b,
            rationale=prose_text_b,
        )

        # Fold staging and anchor both cards + tenant chain with real RFC-3161 TSA.
        folded = fold_staging(self.conn, tenant_id=DRILL_TENANT)
        self.assertEqual(folded["quarantined"], 0, folded)
        self.assertGreaterEqual(folded["sealed"], 7, folded)

        cp_a = checkpoint_card(
            self.conn, tenant_id=DRILL_TENANT, card_id=card_a, sign=sign
        )
        cp_b = checkpoint_card(
            self.conn, tenant_id=DRILL_TENANT, card_id=card_b, sign=sign
        )
        cp_tenant = checkpoint_tenant(
            self.conn, tenant_id=DRILL_TENANT, sign=sign
        )
        self.assertTrue(cp_a and cp_b and cp_tenant)

        # Pre-deletion export + verification via standalone zero-producer CLI.
        pre_export = export_card(
            self.conn, tenant_id=DRILL_TENANT, card_id=card_a
        )
        pre_path = os.path.join(workdir, "pre_deletion_proof.json")
        write_export(pre_path, pre_export)
        pre_bytes = pathlib.Path(pre_path).read_bytes()
        pre_sha256 = hashlib.sha256(pre_bytes).hexdigest()
        head_arg, expected_head = _head_pin_from_export(pre_export)

        pre_inproc = verify_export(
            read_export(pre_path),
            trusted_ca_pem=self.ca_pem,
            expected_head=expected_head,
        )
        self.assertTrue(
            pre_inproc.ok, f"pre-deletion in-process verify failed: {pre_inproc}"
        )
        pre_cli = _run_standalone_verifier(pre_path, self.ca_path, head_arg)
        self.assertEqual(
            pre_cli.returncode,
            0,
            f"pre-deletion CLI verify failed: {pre_cli.stdout}{pre_cli.stderr}",
        )
        self.assertIn("GREEN:", pre_cli.stdout)
        self.assertIn("head pinned and reached", pre_cli.stdout)

        # Confirm Canary A IS recoverable before deletion (DB + console views),
        # and its sealed commitments recompute from the live envelope salts.
        pre_envs_a = self._slice_envelopes(DRILL_TENANT, PERSON_A, card_a)
        pre_envs_b = self._slice_envelopes(DRILL_TENANT, PERSON_B, card_b)
        self.assertEqual(set(pre_envs_a), {"report_content", "ai_prose"})
        self.assertEqual(set(pre_envs_b), {"report_content", "ai_prose"})

        dek_a_report, salt_a_report, sh_a_rep, salt_com_a_report = pre_envs_a[
            "report_content"
        ]
        dek_a_prose, salt_a_prose, sh_a_pr, salt_com_a_prose = pre_envs_a[
            "ai_prose"
        ]
        dek_b_report, salt_b_report, sh_b_rep, salt_com_b_report = pre_envs_b[
            "report_content"
        ]
        dek_b_prose, salt_b_prose, sh_b_pr, salt_com_b_prose = pre_envs_b[
            "ai_prose"
        ]
        for label, salt, sh, scom in (
            ("A/report", salt_a_report, sh_a_rep, salt_com_a_report),
            ("A/prose", salt_a_prose, sh_a_pr, salt_com_a_prose),
            ("B/report", salt_b_report, sh_b_rep, salt_com_b_report),
            ("B/prose", salt_b_prose, sh_b_pr, salt_com_b_prose),
        ):
            self.assertEqual(len(salt), 32, f"{label} expected 32-byte salt")
            self.assertIsNone(sh, f"{label} unexpectedly shredded pre-drill")
            self.assertEqual(scom, hashlib.sha256(salt).digest())

        pre_counts_a = self._count_canary_matches(DRILL_TENANT, CANARY_A)
        self.assertEqual(pre_counts_a["spine.reports"], 1)
        self.assertEqual(pre_counts_a["spine.ai_prose"], 1)
        # Canary A MUST NEVER appear in any other tenant-scoped table across
        # the database (events, event_staging, staging_quarantine, ai_runs,
        # notices, dek_registry, intake_overflow, pipeline_claims,
        # record_requests, appeals, etc.) or in the sealed proof export file.
        non_content_pre_a = {
            k: v
            for k, v in pre_counts_a.items()
            if k not in ("spine.reports", "spine.ai_prose")
        }
        self.assertEqual(
            non_content_pre_a,
            {k: 0 for k in non_content_pre_a},
            f"Canary A leaked outside shreddable tables pre-erasure: "
            f"{non_content_pre_a}",
        )
        self.assertNotIn(CANARY_A.encode("utf-8"), pre_bytes)
        self.assertNotIn(CANARY_B.encode("utf-8"), pre_bytes)

        # Verify pre-shred commitments match live salts.
        sealed_a_event = next(
            e
            for e in pre_export["events"]
            if e["card_id"] == card_a and e["literal"] == "report.received"
        )
        sealed_com_a = sealed_a_event["payload"]["content_commitment"]
        self.assertEqual(sealed_com_a["alg"], "sha256-salted-v1")
        self.assertEqual(sealed_com_a["dek_ref"], dek_a_report)
        self.assertEqual(
            sealed_com_a["hex"],
            content_commitment(salt_a_report, report_text_a)["hex"],
        )

        pre_prose_row_a = self._q(
            "SELECT prose FROM spine.ai_prose "
            "WHERE tenant_id = %s AND run_id = %s::uuid",
            DRILL_TENANT,
            run_a,
        )[0][0]
        sealed_prose_com_a = self._q(
            "SELECT output->'_prose_commitment' FROM spine.ai_runs "
            "WHERE tenant_id = %s AND run_id = %s::uuid",
            DRILL_TENANT,
            run_a,
        )[0][0]
        self.assertEqual(sealed_prose_com_a["alg"], "sha256-salted-v1")
        self.assertEqual(sealed_prose_com_a["dek_ref"], dek_a_prose)
        self.assertEqual(
            sealed_prose_com_a["hex"],
            content_commitment(
                salt_a_prose, json.dumps(pre_prose_row_a, sort_keys=True)
            )["hex"],
        )

        # Operator console sees Canary A BEFORE erasure.
        pre_q_rows = {
            r.card_id: r
            for r in read_queue(self.conn, tenant_id=DRILL_TENANT).rows
        }
        self.assertFalse(pre_q_rows[card_a].content_shredded)
        self.assertIn(CANARY_A, pre_q_rows[card_a].content_text or "")
        pre_ev_a = read_evidence(
            self.conn, tenant_id=DRILL_TENANT, card_id=card_a
        )
        self.assertEqual(len(pre_ev_a), 1)
        self.assertFalse(pre_ev_a[0].evidence_withheld)
        self.assertIn(CANARY_A, pre_ev_a[0].claim["_prose"]["rationale"])

        # Confirm DRILL_TENANT has zero active legal holds before direct
        # slice erasure (full live retention.py policy + legal hold gating +
        # sweep_retention() chain continuation is proved on RETENTION_TENANT).
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.legal_holds WHERE tenant_id = %s",
                DRILL_TENANT,
            )[0][0],
            0,
        )

        # ── LEG 2: Execute real cryptographic slice erasure under spine_app ──
        # Prove pre-shred reads, single-act slice erasure, re-shred
        # idempotency, post-shred reads, and cross-tenant FORCE RLS isolation
        # ALL hold under `SET LOCAL ROLE spine_app` (NOSUPERUSER NOBYPASSRLS).
        with psycopg.connect(db_util.DSN, autocommit=False) as app_conn:
            with app_conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                self._assert_spine_app_role(cur)
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)",
                    (DRILL_TENANT,),
                )
                cur.execute(
                    "SELECT content_text FROM spine.reports "
                    "WHERE report_id = %s::uuid",
                    (report_a,),
                )
                self.assertEqual(cur.fetchone(), (report_text_a,))
                cur.execute(
                    "SELECT prose->>'rationale' FROM spine.ai_prose "
                    "WHERE run_id = %s::uuid",
                    (run_a,),
                )
                self.assertEqual(cur.fetchone(), (prose_text_a,))

            # One act on A's report_content dek_id destroys the whole
            # (tenant x person_a x card_a) slice (report_content + ai_prose).
            shred_envelope(app_conn, tenant_id=DRILL_TENANT, dek_id=dek_a_report)

            # Re-shred idempotency: calling shred_envelope again succeeds
            # cleanly without error and preserves scrubbed state.
            shred_envelope(app_conn, tenant_id=DRILL_TENANT, dek_id=dek_a_report)

            with app_conn.cursor() as cur:
                cur.execute(
                    "SELECT content_text FROM spine.reports "
                    "WHERE report_id = %s::uuid",
                    (report_a,),
                )
                self.assertEqual(cur.fetchone(), ("",))
                cur.execute(
                    "SELECT prose FROM spine.ai_prose "
                    "WHERE run_id = %s::uuid",
                    (run_a,),
                )
                self.assertEqual(cur.fetchone(), ({},))
            app_conn.commit()

        # ── LEG 3: Prove content & key material are truly destroyed ──────────
        post_envs_a = self._slice_envelopes(DRILL_TENANT, PERSON_A, card_a)
        for cls_name, expected_salt_com in (
            ("report_content", salt_com_a_report),
            ("ai_prose", salt_com_a_prose),
        ):
            _did, wrapped, shredded_at, salt_com = post_envs_a[cls_name]
            self.assertEqual(
                wrapped,
                b"",
                f"A/{cls_name} wrapped_dek key/salt material was not destroyed",
            )
            self.assertIsNotNone(
                shredded_at, f"A/{cls_name} shredded_at was not stamped"
            )
            self.assertEqual(
                salt_com,
                expected_salt_com,
                "salt_commitment stays as proof of which salt died",
            )

        # Re-deriving sealed commitments using post-shred key material FAILS.
        self.assertNotEqual(
            content_commitment(
                post_envs_a["report_content"][1], report_text_a
            )["hex"],
            sealed_com_a["hex"],
        )
        self.assertNotEqual(
            content_commitment(
                post_envs_a["ai_prose"][1],
                json.dumps(pre_prose_row_a, sort_keys=True),
            )["hex"],
            sealed_prose_com_a["hex"],
        )

        # Backing domain tables are scrubbed empty (rows stay, words gone).
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                DRILL_TENANT,
                report_a,
            ),
            [("",)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                DRILL_TENANT,
                run_a,
            ),
            [({},)],
        )

        # Operator console reads reflect erasure and fail closed on evidence.
        post_q_rows = {
            r.card_id: r
            for r in read_queue(self.conn, tenant_id=DRILL_TENANT).rows
        }
        self.assertTrue(post_q_rows[card_a].content_shredded)
        self.assertEqual(post_q_rows[card_a].content_text, "")
        self.assertNotIn(CANARY_A, post_q_rows[card_a].content_text or "")

        post_ev_a = read_evidence(
            self.conn, tenant_id=DRILL_TENANT, card_id=card_a
        )
        self.assertEqual(len(post_ev_a), 1)
        self.assertTrue(post_ev_a[0].evidence_withheld)
        self.assertIsNone(post_ev_a[0].claim)
        self.assertIsNone(post_ev_a[0].prompt_hash)

        # Whole-tenant scan: Canary A appears in ZERO tables.
        post_counts_a = self._count_canary_matches(DRILL_TENANT, CANARY_A)
        self.assertEqual(
            post_counts_a,
            {k: 0 for k in post_counts_a},
            f"Canary A survived erasure in tenant tables: {post_counts_a}",
        )

        # ── LEG 4: Prove proof stays 100% intact after destruction ───────────
        # Run post-erasure export AND cross-tenant FORCE RLS isolation probes
        # under `SET LOCAL ROLE spine_app` (NOSUPERUSER NOBYPASSRLS).
        with psycopg.connect(db_util.DSN, autocommit=False) as app_conn:
            with app_conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                self._assert_spine_app_role(cur)
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)",
                    (DRILL_TENANT,),
                )
            post_export = export_card(
                app_conn, tenant_id=DRILL_TENANT, card_id=card_a
            )
            with app_conn.cursor() as cur:
                # Cross-tenant FORCE RLS isolation: switching app.tenant_id to
                # SIBLING_TENANT or empty string must see zero DRILL_TENANT rows.
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)",
                    (SIBLING_TENANT,),
                )
                for tbl in (
                    "reports",
                    "ai_prose",
                    "dek_registry",
                    "events",
                    "cards",
                ):
                    cur.execute(
                        sql.SQL(
                            "SELECT count(*) FROM spine.{} "
                            "WHERE tenant_id = %s"
                        ).format(sql.Identifier(tbl)),
                        (DRILL_TENANT,),
                    )
                    self.assertEqual(
                        cur.fetchone()[0],
                        0,
                        f"spine_app under SIBLING_TENANT leaked spine.{tbl} "
                        "rows from DRILL_TENANT",
                    )
            with self.assertRaises(ValueError):
                export_card(app_conn, tenant_id=DRILL_TENANT, card_id=card_a)
            with app_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', '', true)")
                cur.execute("SELECT count(*) FROM spine.reports")
                self.assertEqual(cur.fetchone()[0], 0)
                cur.execute("SELECT count(*) FROM spine.events")
                self.assertEqual(cur.fetchone()[0], 0)
                cur.execute("SELECT count(*) FROM spine.dek_registry")
                self.assertEqual(cur.fetchone()[0], 0)
            app_conn.rollback()
        post_path = os.path.join(workdir, "post_deletion_proof.json")
        write_export(post_path, post_export)
        post_bytes = pathlib.Path(post_path).read_bytes()
        post_sha256 = hashlib.sha256(post_bytes).hexdigest()

        # Export bytes, Merkle leaves, chain hashes, and TSA checkpoints are
        # byte-for-byte identical before and after content destruction.
        self.assertEqual(
            post_sha256,
            pre_sha256,
            "content destruction mutated the sealed proof export bytes",
        )
        self.assertEqual(post_bytes, pre_bytes)
        self.assertEqual(post_export["events"], pre_export["events"])
        self.assertEqual(post_export["card_merkle"], pre_export["card_merkle"])
        self.assertEqual(post_export["checkpoints"], pre_export["checkpoints"])
        self.assertNotIn(CANARY_A.encode("utf-8"), post_bytes)

        # Both post-deletion and pre-deletion exports verify exit 0 via the
        # standalone zero-producer CLI with the SAME pinned CA and chain head.
        post_inproc = verify_export(
            read_export(post_path),
            trusted_ca_pem=self.ca_pem,
            expected_head=expected_head,
        )
        self.assertTrue(
            post_inproc.ok,
            f"post-deletion in-process verify failed: {post_inproc}",
        )
        post_cli = _run_standalone_verifier(post_path, self.ca_path, head_arg)
        self.assertEqual(
            post_cli.returncode,
            0,
            f"post-deletion CLI verify failed: {post_cli.stdout}{post_cli.stderr}",
        )
        self.assertIn("GREEN:", post_cli.stdout)
        self.assertIn("head pinned and reached", post_cli.stdout)

        pre_cli_again = _run_standalone_verifier(
            pre_path, self.ca_path, head_arg
        )
        self.assertEqual(
            pre_cli_again.returncode,
            0,
            f"pre-deletion CLI re-verify failed: "
            f"{pre_cli_again.stdout}{pre_cli_again.stderr}",
        )

        # Fail-closed tamper controls on the post-deletion export:
        # (a) 1-byte tamper in event row_hash -> RED [chain]
        tamper_chain_path = os.path.join(workdir, "post_tamper_chain.json")
        tamper_chain = json.loads(post_bytes.decode("utf-8"))
        rh0 = tamper_chain["events"][0]["row_hash"]
        tamper_chain["events"][0]["row_hash"] = (
            ("B" if rh0[0] != "B" else "A") + rh0[1:]
        )
        write_export(tamper_chain_path, tamper_chain)
        r_chain = _run_standalone_verifier(
            tamper_chain_path, self.ca_path, head_arg
        )
        self.assertEqual(r_chain.returncode, 1, r_chain.stdout + r_chain.stderr)
        self.assertIn("RED [chain]", r_chain.stdout)

        # (b) 1-byte tamper in sealed content_commitment -> RED [canonical]
        tamper_com_path = os.path.join(workdir, "post_tamper_commitment.json")
        tamper_com = json.loads(post_bytes.decode("utf-8"))
        ev_a = next(
            e
            for e in tamper_com["events"]
            if e["card_id"] == card_a and e["literal"] == "report.received"
        )
        hx = ev_a["payload"]["content_commitment"]["hex"]
        ev_a["payload"]["content_commitment"]["hex"] = (
            ("0" if hx[0] != "0" else "1") + hx[1:]
        )
        write_export(tamper_com_path, tamper_com)
        r_com = _run_standalone_verifier(
            tamper_com_path, self.ca_path, head_arg
        )
        self.assertEqual(r_com.returncode, 1, r_com.stdout + r_com.stderr)
        self.assertIn("RED [canonical]", r_com.stdout)

        # (c) Pinned head past the chain -> RED [truncation]
        tip_seq_s, tip_hex = head_arg.split(":", 1)
        r_trunc = _run_standalone_verifier(
            post_path, self.ca_path, f"{int(tip_seq_s) + 1}:{tip_hex}"
        )
        self.assertEqual(r_trunc.returncode, 1, r_trunc.stdout + r_trunc.stderr)
        self.assertIn("RED [truncation]", r_trunc.stdout)

        # ── LEG 5: Prove cross-person / sibling isolation ────────────────────
        post_envs_b = self._slice_envelopes(DRILL_TENANT, PERSON_B, card_b)
        self.assertEqual(post_envs_b["report_content"][0], dek_b_report)
        self.assertEqual(post_envs_b["report_content"][1], salt_b_report)
        self.assertIsNone(post_envs_b["report_content"][2])
        self.assertEqual(post_envs_b["report_content"][3], salt_com_b_report)

        self.assertEqual(post_envs_b["ai_prose"][0], dek_b_prose)
        self.assertEqual(post_envs_b["ai_prose"][1], salt_b_prose)
        self.assertIsNone(post_envs_b["ai_prose"][2])
        self.assertEqual(post_envs_b["ai_prose"][3], salt_com_b_prose)

        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                DRILL_TENANT,
                report_b,
            ),
            [(report_text_b,)],
        )
        post_prose_b = self._q(
            "SELECT prose FROM spine.ai_prose "
            "WHERE tenant_id = %s AND run_id = %s::uuid",
            DRILL_TENANT,
            run_b,
        )[0][0]
        self.assertIn(CANARY_B, post_prose_b["rationale"])

        # Sibling B remains 100% readable on operator console surfaces.
        self.assertFalse(post_q_rows[card_b].content_shredded)
        self.assertIn(CANARY_B, post_q_rows[card_b].content_text or "")
        post_ev_b = read_evidence(
            self.conn, tenant_id=DRILL_TENANT, card_id=card_b
        )
        self.assertEqual(len(post_ev_b), 1)
        self.assertFalse(post_ev_b[0].evidence_withheld)
        self.assertIn(CANARY_B, post_ev_b[0].claim["_prose"]["rationale"])

        # Post-shred automated U-step on Card A withholds rather than crashing
        # or resurrecting prose under a shredded slice.
        post_shred_run = self._record_u1_prose(
            tenant_id=DRILL_TENANT,
            card_id=card_a,
            report_id=report_a,
            rationale=f"Post-shred attempt must withhold: {CANARY_A}",
        )
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                DRILL_TENANT,
                post_shred_run,
            )[0][0],
            0,
        )
        post_run_out = self._q(
            "SELECT output FROM spine.ai_runs "
            "WHERE tenant_id = %s AND run_id = %s::uuid",
            DRILL_TENANT,
            post_shred_run,
        )[0][0]
        self.assertNotIn("_prose_commitment", post_run_out)
        self.assertIn("rationale", post_run_out.get("_prose_withheld", []))
        after_post_run = self._count_canary_matches(DRILL_TENANT, CANARY_A)
        self.assertEqual(
            after_post_run,
            {k: 0 for k in after_post_run},
            f"Canary A leaked after post-shred record_step: {after_post_run}",
        )

    def test_same_card_sibling_isolation_and_post_shred_re_shred_idempotency(
        self,
    ):
        """Two distinct people on ONE shared card: shredding Person A's slice
        destroys only Person A's content & DEKs while Person B's content & DEKs
        on the exact same card remain intact and the anchored proof stays GREEN."""
        self._set_tenant(SIBLING_TENANT)
        workdir = tempfile.mkdtemp(prefix="libration-dd-samecard-")
        self.addCleanup(shutil.rmtree, workdir, True)
        sign = local_tsa_signer(self.tsa_dir)

        text_a = f"Shared card report A: {CANARY_A}"
        prose_a = f"Paraphrase A on shared card: {CANARY_A}"
        text_b = f"Shared card report B: {CANARY_B}"
        prose_b = f"Paraphrase B on shared card: {CANARY_B}"

        out_a = intake_report(
            self.conn,
            tenant_id=SIBLING_TENANT,
            source_channel="member_web",
            reporter_ref=PERSON_A,
            verification_tier="authenticated_member",
            content_text=text_a,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=ARRIVED_AT,
        )
        shared_card, rep_a = out_a["card_id"], out_a["report_id"]
        run_a = self._record_u1_prose(
            tenant_id=SIBLING_TENANT,
            card_id=shared_card,
            report_id=rep_a,
            rationale=prose_a,
        )

        # Drive Person B through real `intake_report()` (never raw INSERT INTO
        # spine.reports), then consolidate Person B's report + report_content
        # DEK envelope onto `shared_card` to test two distinct people on ONE
        # shared card.
        out_b = intake_report(
            self.conn,
            tenant_id=SIBLING_TENANT,
            source_channel="member_web",
            reporter_ref=PERSON_B,
            verification_tier="authenticated_member",
            content_text=text_b,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=ARRIVED_AT,
        )
        card_b_orig, rep_b = out_b["card_id"], out_b["report_id"]
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.reports SET card_id = %s::uuid "
                    "WHERE tenant_id = %s AND report_id = %s::uuid",
                    (shared_card, SIBLING_TENANT, rep_b),
                )
                self.assertEqual(cur.rowcount, 1)
                cur.execute(
                    "UPDATE spine.dek_registry SET card_id = %s::uuid "
                    "WHERE tenant_id = %s AND card_id = %s::uuid "
                    "AND person_ref = %s AND data_class = 'report_content' "
                    "RETURNING dek_id, wrapped_dek",
                    (shared_card, SIBLING_TENANT, card_b_orig, PERSON_B),
                )
                dek_row_b = cur.fetchone()
                self.assertIsNotNone(dek_row_b)
                dek_b_rep, salt_b_rep = str(dek_row_b[0]), bytes(dek_row_b[1])
        run_b = self._record_u1_prose(
            tenant_id=SIBLING_TENANT,
            card_id=shared_card,
            report_id=rep_b,
            rationale=prose_b,
        )

        folded = fold_staging(self.conn, tenant_id=SIBLING_TENANT)
        self.assertEqual(folded["quarantined"], 0, folded)
        checkpoint_card(
            self.conn, tenant_id=SIBLING_TENANT, card_id=shared_card, sign=sign
        )
        checkpoint_card(
            self.conn, tenant_id=SIBLING_TENANT, card_id=card_b_orig, sign=sign
        )
        checkpoint_tenant(self.conn, tenant_id=SIBLING_TENANT, sign=sign)
        pre_export = export_card(
            self.conn, tenant_id=SIBLING_TENANT, card_id=shared_card
        )
        pre_path = os.path.join(workdir, "shared_pre.json")
        write_export(pre_path, pre_export)
        head_arg, _ = _head_pin_from_export(pre_export)

        envs_a_pre = self._slice_envelopes(SIBLING_TENANT, PERSON_A, shared_card)
        envs_b_pre = self._slice_envelopes(SIBLING_TENANT, PERSON_B, shared_card)
        dek_a_prose = envs_a_pre["ai_prose"][0]
        salt_b_prose = envs_b_pre["ai_prose"][1]

        # Confirm pre-shred content_text and prose exist for both people.
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                SIBLING_TENANT,
                rep_a,
            ),
            [(text_a,)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose->>'rationale' FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                SIBLING_TENANT,
                run_a,
            ),
            [(prose_a,)],
        )
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                SIBLING_TENANT,
                rep_b,
            ),
            [(text_b,)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose->>'rationale' FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                SIBLING_TENANT,
                run_b,
            ),
            [(prose_b,)],
        )

        # Shred Person A via ai_prose dek_id (reverse direction) and re-shred
        # under `SET LOCAL ROLE spine_app` (NOSUPERUSER NOBYPASSRLS).
        with psycopg.connect(db_util.DSN, autocommit=False) as app_conn:
            with app_conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                self._assert_spine_app_role(cur)
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)",
                    (SIBLING_TENANT,),
                )
            shred_envelope(
                app_conn, tenant_id=SIBLING_TENANT, dek_id=dek_a_prose
            )
            shred_envelope(
                app_conn, tenant_id=SIBLING_TENANT, dek_id=dek_a_prose
            )
            app_conn.commit()

        # Person A is destroyed; Person B on the SAME card is untouched.
        envs_a_post = self._slice_envelopes(SIBLING_TENANT, PERSON_A, shared_card)
        envs_b_post = self._slice_envelopes(SIBLING_TENANT, PERSON_B, shared_card)
        for cls_name in ("report_content", "ai_prose"):
            self.assertEqual(envs_a_post[cls_name][1], b"")
            self.assertIsNotNone(envs_a_post[cls_name][2])
        self.assertEqual(envs_b_post["report_content"][0], dek_b_rep)
        self.assertEqual(envs_b_post["report_content"][1], salt_b_rep)
        self.assertIsNone(envs_b_post["report_content"][2])
        self.assertEqual(envs_b_post["ai_prose"][1], salt_b_prose)
        self.assertIsNone(envs_b_post["ai_prose"][2])

        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                SIBLING_TENANT,
                rep_a,
            ),
            [("",)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                SIBLING_TENANT,
                run_a,
            ),
            [({},)],
        )
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                SIBLING_TENANT,
                rep_b,
            ),
            [(text_b,)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose->>'rationale' FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                SIBLING_TENANT,
                run_b,
            ),
            [(prose_b,)],
        )

        # Console reads on shared_card succeed cleanly after partial-card shred,
        # mark the card shredded, withhold card evidence, and never leak Canary A.
        shared_q = {
            r.card_id: r
            for r in read_queue(self.conn, tenant_id=SIBLING_TENANT).rows
        }
        self.assertIn(shared_card, shared_q)
        self.assertEqual(shared_q[shared_card].report_count, 2)
        self.assertTrue(shared_q[shared_card].content_shredded)
        self.assertNotIn(CANARY_A, shared_q[shared_card].content_text or "")

        shared_ev = read_evidence(
            self.conn, tenant_id=SIBLING_TENANT, card_id=shared_card
        )
        self.assertEqual(len(shared_ev), 2)
        for ev_row in shared_ev:
            self.assertTrue(ev_row.evidence_withheld)
            self.assertIsNone(ev_row.claim)
            self.assertIsNone(ev_row.prompt_hash)

        sibling_counts_a = self._count_canary_matches(SIBLING_TENANT, CANARY_A)
        self.assertEqual(
            sibling_counts_a,
            {k: 0 for k in sibling_counts_a},
            f"Canary A survived in SIBLING_TENANT: {sibling_counts_a}",
        )

        with psycopg.connect(db_util.DSN, autocommit=False) as app_conn:
            with app_conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                self._assert_spine_app_role(cur)
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)",
                    (SIBLING_TENANT,),
                )
            post_export = export_card(
                app_conn, tenant_id=SIBLING_TENANT, card_id=shared_card
            )
            app_conn.rollback()
        post_path = os.path.join(workdir, "shared_post.json")
        write_export(post_path, post_export)
        post_bytes = pathlib.Path(post_path).read_bytes()
        self.assertEqual(post_bytes, pathlib.Path(pre_path).read_bytes())
        self.assertNotIn(CANARY_A.encode("utf-8"), post_bytes)
        cli_res = _run_standalone_verifier(post_path, self.ca_path, head_arg)
        self.assertEqual(
            cli_res.returncode,
            0,
            f"shared-card post-shred CLI verify failed: "
            f"{cli_res.stdout}{cli_res.stderr}",
        )
        self.assertIn("GREEN:", cli_res.stdout)
        self.assertIn("head pinned and reached", cli_res.stdout)

    def test_record_request_retention_scrub_destroys_words_and_salt_while_proof_stays_green(
        self,
    ):
        """Second production cryptographic erasure seam (`record_requests.sweep`
        + migration `0147` trigger): destroys words + words_key + seal_salt and
        severs the HMAC tie once retention expires, while the sealed
        `access.door_answered` proof stays byte-identical and CLI-verifiable."""
        self._set_tenant(REQUEST_TENANT)
        workdir = tempfile.mkdtemp(prefix="libration-dd-ask-")
        self.addCleanup(shutil.rmtree, workdir, True)
        sign = local_tsa_signer(self.tsa_dir)

        # Seed one ordinary card so export_card has a card anchor alongside the
        # tenant checkpoint that covers card-free `access.door_answered` events.
        card_out = intake_report(
            self.conn,
            tenant_id=REQUEST_TENANT,
            source_channel="member_web",
            reporter_ref=PERSON_B,
            verification_tier="authenticated_member",
            content_text="Ordinary campus lighting check in North Hall.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=ARRIVED_AT,
        )
        anchor_card = card_out["card_id"]

        # File and answer a record request carrying a unique canary phrase.
        ask_words = f"Please confirm what records exist for {CANARY_ASK}."
        token, req_id = record_requests.file_request(
            self.conn,
            tenant_id=REQUEST_TENANT,
            words=ask_words,
            tripwire=False,
        )
        record_requests.answer(
            self.conn,
            tenant_id=REQUEST_TENANT,
            request_id=req_id,
            seat=SHIELD_SEAT,
            answer_class="answered_after_proof",
        )

        # Fold and anchor BOTH the card and the tenant chain (format v2).
        folded = fold_staging(self.conn, tenant_id=REQUEST_TENANT)
        self.assertEqual(folded["quarantined"], 0, folded)
        checkpoint_card(
            self.conn, tenant_id=REQUEST_TENANT, card_id=anchor_card, sign=sign
        )
        checkpoint_tenant(self.conn, tenant_id=REQUEST_TENANT, sign=sign)

        # Pre-scrub: words + salt are present in spine.record_requests,
        # HMAC tie matches sealed event, and canary never entered spine.events,
        # spine.event_staging, or the proof export.
        pre_row = self._q(
            "SELECT words, words_key, seal_salt, words_scrubbed_at "
            "FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = %s::uuid",
            REQUEST_TENANT,
            req_id,
        )[0]
        self.assertEqual(pre_row[0], ask_words)
        self.assertIn(CANARY_ASK, pre_row[0])
        self.assertIsNotNone(pre_row[1])
        self.assertEqual(len(bytes(pre_row[2])), 32)
        self.assertIsNone(pre_row[3])

        pre_state = record_requests.her_state(
            self.conn, tenant_id=REQUEST_TENANT, token=token, with_tie=True
        )
        self.assertIsNotNone(pre_state)
        self.assertEqual(pre_state[1], "answered_after_proof")
        self.assertIsNotNone(pre_state[2])

        pre_export = export_card(
            self.conn, tenant_id=REQUEST_TENANT, card_id=anchor_card
        )
        pre_path = os.path.join(workdir, "ask_pre.json")
        write_export(pre_path, pre_export)
        pre_bytes = pathlib.Path(pre_path).read_bytes()
        head_arg, _ = _head_pin_from_export(pre_export)
        self.assertNotIn(CANARY_ASK.encode("utf-8"), pre_bytes)

        pre_ask_counts = self._count_canary_matches(REQUEST_TENANT, CANARY_ASK)
        self.assertEqual(
            pre_ask_counts["spine.record_requests"],
            1,
            f"expected CANARY_ASK in spine.record_requests pre-scrub: "
            f"{pre_ask_counts}",
        )
        other_pre_ask = {
            k: v
            for k, v in pre_ask_counts.items()
            if k != "spine.record_requests"
        }
        self.assertEqual(
            other_pre_ask,
            {k: 0 for k in other_pre_ask},
            f"CANARY_ASK leaked outside spine.record_requests pre-scrub: "
            f"{other_pre_ask}",
        )

        door_event = next(
            e
            for e in pre_export["events"]
            if e["literal"] == "access.door_answered"
        )
        self.assertEqual(door_event["payload"]["request_ref"], pre_state[2])

        pre_cli = _run_standalone_verifier(pre_path, self.ca_path, head_arg)
        self.assertEqual(
            pre_cli.returncode,
            0,
            f"pre-scrub ask CLI verify failed: {pre_cli.stdout}{pre_cli.stderr}",
        )
        self.assertIn("GREEN:", pre_cli.stdout)
        self.assertIn("head pinned and reached", pre_cli.stdout)
        self.assertIn("anchored: tenant chain", pre_cli.stdout)

        # Premature scrub protection: sweep does nothing before 30-day retention,
        # and a direct premature scrub UPDATE is refused by 0147's trigger.
        self.assertEqual(
            record_requests.sweep(self.conn, tenant_id=REQUEST_TENANT), {}
        )
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.record_requests "
                    "SET words = NULL, words_key = NULL, seal_salt = NULL, "
                    "words_scrubbed_at = now() "
                    "WHERE tenant_id = %s AND request_id = %s::uuid",
                    (REQUEST_TENANT, req_id),
                )
        self.assertIn("not before", str(caught.exception).lower())

        # Age past 30-day post-answer retention (trigger admits moving earlier)
        # and execute production sweep.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.record_requests "
                "SET created_at = created_at - interval '31 days', "
                "final_at = final_at - interval '31 days' "
                "WHERE tenant_id = %s AND request_id = %s::uuid",
                (REQUEST_TENANT, req_id),
            )
        moved = record_requests.sweep(self.conn, tenant_id=REQUEST_TENANT)
        self.assertEqual(moved.get("scrubbed"), 1, moved)

        # Post-scrub: words, words_key, and seal_salt are NULL; scrub is dated;
        # HMAC tie is severed (her_state returns seal_ref = None); canary gone.
        row = self._q(
            "SELECT words, words_key, seal_salt, words_scrubbed_at "
            "FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = %s::uuid",
            REQUEST_TENANT,
            req_id,
        )[0]
        self.assertIsNone(row[0])
        self.assertIsNone(row[1])
        self.assertIsNone(row[2])
        self.assertIsNotNone(row[3])

        post_state = record_requests.her_state(
            self.conn, tenant_id=REQUEST_TENANT, token=token, with_tie=True
        )
        self.assertEqual(post_state, (pre_state[0], "answered_after_proof", None))
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.record_requests "
                "WHERE tenant_id = %s AND COALESCE(words, '') LIKE %s",
                REQUEST_TENANT,
                f"%{CANARY_ASK}%",
            )[0][0],
            0,
        )
        post_ask_counts = self._count_canary_matches(REQUEST_TENANT, CANARY_ASK)
        self.assertEqual(
            post_ask_counts,
            {k: 0 for k in post_ask_counts},
            f"CANARY_ASK leaked into spine tables post-scrub: {post_ask_counts}",
        )

        # Post-scrub proof export is byte-identical and verifies exit 0 via CLI.
        post_export = export_card(
            self.conn, tenant_id=REQUEST_TENANT, card_id=anchor_card
        )
        post_path = os.path.join(workdir, "ask_post.json")
        write_export(post_path, post_export)
        post_bytes = pathlib.Path(post_path).read_bytes()
        self.assertEqual(post_bytes, pre_bytes)
        self.assertNotIn(CANARY_ASK.encode("utf-8"), post_bytes)

        post_cli = _run_standalone_verifier(post_path, self.ca_path, head_arg)
        self.assertEqual(
            post_cli.returncode,
            0,
            f"post-scrub ask CLI verify failed: "
            f"{post_cli.stdout}{post_cli.stderr}",
        )
        self.assertIn("GREEN:", post_cli.stdout)
        self.assertIn("head pinned and reached", post_cli.stdout)
        self.assertIn("anchored: tenant chain", post_cli.stdout)

    def test_live_retention_policy_legal_hold_and_sweep_shred_chain_continuation(
        self,
    ):
        """Full live `packages.spine.retention` leg under `spine_app`
        (`NOSUPERUSER NOBYPASSRLS`, FORCE RLS):
        establish_retention_policy -> intake_report (clock auto-attached) ->
        place_legal_hold -> sweep_retention() preserves content while held ->
        lift_legal_hold -> sweep_retention() shreds slice & stages
        `retention.shredded` -> fold_staging() -> checkpoint_card() +
        checkpoint_tenant() -> export_card() + standalone CLI verification
        proving extended chain continuation (`post_bytes != pre_bytes`)."""
        app_conn = self._open_spine_app_session(RETENTION_TENANT)
        workdir = tempfile.mkdtemp(prefix="libration-dd-retention-")
        self.addCleanup(shutil.rmtree, workdir, True)
        sign = local_tsa_signer(self.tsa_dir)

        # 1. Establish institutional retention schedule (7 days) as campus-wide
        #    approver under `spine_app` + FORCE RLS.
        policy = retention.establish_retention_policy(
            app_conn,
            tenant_id=RETENTION_TENANT,
            policy_ref="drill-campus-7d",
            retention_seconds=7 * 86400,
            established_by=APPROVER_REF,
            now=NOW,
        )
        self.assertEqual(policy["policy_ref"], "drill-campus-7d")
        active_pol = retention.active_retention_policy(
            app_conn, tenant_id=RETENTION_TENANT
        )
        self.assertIsNotNone(active_pol)
        self.assertEqual(active_pol["policy_ref"], "drill-campus-7d")

        # 2. Drive ordinary intake + U1 AI prose under `spine_app`; confirm
        #    a `report_content` retention clock was attached automatically.
        ret_text = f"West Annex steam pipe condensation alarm: {CANARY_RET}"
        ret_prose = (
            f"Reporter describes West Annex steam condensation ({CANARY_RET})."
        )
        out_ret = intake_report(
            app_conn,
            tenant_id=RETENTION_TENANT,
            source_channel="member_web",
            reporter_ref=PERSON_A,
            verification_tier="authenticated_member",
            content_text=ret_text,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=ARRIVED_AT,
        )
        ret_card, ret_report = out_ret["card_id"], out_ret["report_id"]
        ret_run = self._record_u1_prose(
            tenant_id=RETENTION_TENANT,
            card_id=ret_card,
            report_id=ret_report,
            rationale=ret_prose,
            conn=app_conn,
        )

        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT policy_ref, state, expires_at "
                "FROM spine.retention_clocks "
                "WHERE subject_ref = %s AND data_class = 'report_content'",
                (retention.report_subject_ref(ret_report),),
            )
            clk_row = cur.fetchone()
        self.assertIsNotNone(clk_row, "intake_report did not attach clock")
        self.assertEqual(clk_row[0], "drill-campus-7d")
        self.assertEqual(clk_row[1], "running")
        self.assertEqual(clk_row[2], ARRIVED_AT + timedelta(days=7))

        # 3. Fold, anchor, export, and verify the pre-hold/pre-shred chain.
        folded_pre = fold_staging(app_conn, tenant_id=RETENTION_TENANT)
        self.assertEqual(folded_pre["quarantined"], 0, folded_pre)
        self.assertGreaterEqual(folded_pre["sealed"], 1, folded_pre)
        checkpoint_card(
            app_conn, tenant_id=RETENTION_TENANT, card_id=ret_card, sign=sign
        )
        checkpoint_tenant(app_conn, tenant_id=RETENTION_TENANT, sign=sign)

        pre_export = export_card(
            app_conn, tenant_id=RETENTION_TENANT, card_id=ret_card
        )
        pre_path = os.path.join(workdir, "retention_pre.json")
        write_export(pre_path, pre_export)
        pre_bytes = pathlib.Path(pre_path).read_bytes()
        pre_head_arg, pre_expected_head = _head_pin_from_export(pre_export)
        pre_tip = max(pre_export["events"], key=lambda e: e["seq"])
        self.assertNotIn(CANARY_RET.encode("utf-8"), pre_bytes)

        pre_cli = _run_standalone_verifier(pre_path, self.ca_path, pre_head_arg)
        self.assertEqual(
            pre_cli.returncode,
            0,
            f"retention pre-shred CLI verify failed: "
            f"{pre_cli.stdout}{pre_cli.stderr}",
        )
        self.assertIn("GREEN:", pre_cli.stdout)
        self.assertIn("head pinned and reached", pre_cli.stdout)

        pre_envs = self._slice_envelopes(RETENTION_TENANT, PERSON_A, ret_card)
        dek_ret_report, salt_ret_report, sh_rep, _ = pre_envs["report_content"]
        _, salt_ret_prose, sh_prose, _ = pre_envs["ai_prose"]
        self.assertEqual(len(salt_ret_report), 32)
        self.assertEqual(len(salt_ret_prose), 32)
        self.assertIsNone(sh_rep)
        self.assertIsNone(sh_prose)

        # 4. Place a card-scoped legal hold and advance past nominal expiry:
        #    `sweep_retention()` MUST hold and preserve ALL content & DEKs!
        hold = retention.place_legal_hold(
            app_conn,
            tenant_id=RETENTION_TENANT,
            scope={"kind": "card", "card_id": ret_card},
            placed_by=SHIELD_SEAT,
            reason="fictional legal hold blocking scheduled erasure",
            now=NOW + timedelta(hours=1),
        )
        due_now = ARRIVED_AT + timedelta(days=8)
        held_pass = retention.sweep_retention(
            app_conn, tenant_id=RETENTION_TENANT, now=due_now
        )
        self.assertEqual(held_pass.get("shredded", 0), 0, held_pass)
        self.assertEqual(held_pass.get("held", 0), 1, held_pass)
        self.assertEqual(held_pass.get("failed_slices", 0), 0, held_pass)
        self.assertIn(
            "legal_hold:card",
            held_pass["held_details"][0]["reasons"],
            held_pass,
        )

        # Verify content, DEKs, and console surfaces are 100% preserved while held.
        held_envs = self._slice_envelopes(RETENTION_TENANT, PERSON_A, ret_card)
        self.assertEqual(held_envs["report_content"][1], salt_ret_report)
        self.assertIsNone(held_envs["report_content"][2])
        self.assertEqual(held_envs["ai_prose"][1], salt_ret_prose)
        self.assertIsNone(held_envs["ai_prose"][2])
        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT content_text FROM spine.reports "
                "WHERE report_id = %s::uuid",
                (ret_report,),
            )
            self.assertEqual(cur.fetchone(), (ret_text,))
            cur.execute(
                "SELECT prose->>'rationale' FROM spine.ai_prose "
                "WHERE run_id = %s::uuid",
                (ret_run,),
            )
            self.assertEqual(cur.fetchone(), (ret_prose,))
        held_q = {
            r.card_id: r
            for r in read_queue(self.conn, tenant_id=RETENTION_TENANT).rows
        }
        self.assertFalse(held_q[ret_card].content_shredded)
        self.assertIn(CANARY_RET, held_q[ret_card].content_text or "")
        held_ev = read_evidence(
            self.conn, tenant_id=RETENTION_TENANT, card_id=ret_card
        )
        self.assertEqual(len(held_ev), 1)
        self.assertFalse(held_ev[0].evidence_withheld)
        self.assertIn(CANARY_RET, held_ev[0].claim["_prose"]["rationale"])

        # 5. Lift the legal hold and sweep again: worker resumes the paused
        #    clock, shreds the slice atomically, and stages `retention.shredded`.
        retention.lift_legal_hold(
            app_conn,
            tenant_id=RETENTION_TENANT,
            hold_id=hold["hold_id"],
            lifted_by=SHIELD_SEAT,
            reason="fictional legal hold lifted after review",
            now=due_now + timedelta(hours=1),
        )
        shred_pass = retention.sweep_retention(
            app_conn,
            tenant_id=RETENTION_TENANT,
            now=due_now + timedelta(hours=2),
        )
        self.assertEqual(shred_pass.get("shredded", 0), 1, shred_pass)
        self.assertEqual(shred_pass.get("resumed", 0), 1, shred_pass)
        self.assertEqual(shred_pass.get("failed_slices", 0), 0, shred_pass)

        post_envs = self._slice_envelopes(RETENTION_TENANT, PERSON_A, ret_card)
        for cls_name in ("report_content", "ai_prose"):
            self.assertEqual(post_envs[cls_name][1], b"")
            self.assertIsNotNone(post_envs[cls_name][2])

        post_q = {
            r.card_id: r
            for r in read_queue(self.conn, tenant_id=RETENTION_TENANT).rows
        }
        self.assertTrue(post_q[ret_card].content_shredded)
        self.assertEqual(post_q[ret_card].content_text, "")
        post_ev = read_evidence(
            self.conn, tenant_id=RETENTION_TENANT, card_id=ret_card
        )
        self.assertEqual(len(post_ev), 1)
        self.assertTrue(post_ev[0].evidence_withheld)
        self.assertIsNone(post_ev[0].claim)

        self._set_tenant(RETENTION_TENANT)
        post_ret_counts = self._count_canary_matches(
            RETENTION_TENANT, CANARY_RET
        )
        self.assertEqual(
            post_ret_counts,
            {k: 0 for k in post_ret_counts},
            f"CANARY_RET survived retention sweep: {post_ret_counts}",
        )

        # 6. Fold the staged retention events (including `retention.shredded`),
        #    re-anchor, export under `SET LOCAL ROLE spine_app`, and prove the
        #    extended chain continues cleanly and verifies via standalone CLI.
        folded_post = fold_staging(app_conn, tenant_id=RETENTION_TENANT)
        self.assertEqual(folded_post["quarantined"], 0, folded_post)
        self.assertGreaterEqual(folded_post["sealed"], 5, folded_post)
        checkpoint_card(
            app_conn, tenant_id=RETENTION_TENANT, card_id=ret_card, sign=sign
        )
        checkpoint_tenant(app_conn, tenant_id=RETENTION_TENANT, sign=sign)

        with psycopg.connect(db_util.DSN, autocommit=False) as local_app:
            with local_app.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                self._assert_spine_app_role(cur)
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)",
                    (RETENTION_TENANT,),
                )
            post_export = export_card(
                local_app, tenant_id=RETENTION_TENANT, card_id=ret_card
            )
            with local_app.cursor() as cur:
                # Cross-tenant FORCE RLS check on retention tables too.
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)",
                    (DRILL_TENANT,),
                )
                for rtbl in (
                    "retention_policies",
                    "retention_clocks",
                    "legal_holds",
                    "events",
                ):
                    cur.execute(
                        sql.SQL(
                            "SELECT count(*) FROM spine.{} "
                            "WHERE tenant_id = %s"
                        ).format(sql.Identifier(rtbl)),
                        (RETENTION_TENANT,),
                    )
                    self.assertEqual(
                        cur.fetchone()[0],
                        0,
                        f"spine_app under DRILL_TENANT leaked spine.{rtbl} "
                        "from RETENTION_TENANT",
                    )
            local_app.rollback()

        post_path = os.path.join(workdir, "retention_post.json")
        write_export(post_path, post_export)
        post_bytes = pathlib.Path(post_path).read_bytes()
        post_head_arg, post_expected_head = _head_pin_from_export(post_export)

        # Chain extended: post_bytes != pre_bytes, prefix byte-identical,
        # next seq links directly to pre_tip's row_hash, and `retention.shredded`
        # is sealed into the chain with zero plaintext canary leakage.
        self.assertNotEqual(
            post_bytes,
            pre_bytes,
            "retention sweep + fold did not extend the exported proof chain",
        )
        self.assertNotIn(CANARY_RET.encode("utf-8"), post_bytes)
        self.assertEqual(
            post_export["events"][: len(pre_export["events"])],
            pre_export["events"],
            "extending chain with retention events mutated pre-shred prefix",
        )
        tail_events = post_export["events"][len(pre_export["events"]) :]
        self.assertEqual(tail_events[0]["seq"], pre_tip["seq"] + 1)
        self.assertEqual(tail_events[0]["prev_hash"], pre_tip["row_hash"])
        tail_literals = [e["literal"] for e in tail_events]
        for expected_lit in (
            "retention.hold_placed",
            "retention.clock_paused",
            "retention.hold_lifted",
            "retention.clock_resumed",
            "retention.shredded",
        ):
            self.assertIn(expected_lit, tail_literals, tail_literals)
        shred_ev = next(
            e for e in tail_events if e["literal"] == "retention.shredded"
        )
        self.assertEqual(shred_ev["payload"]["policy"], "drill-campus-7d")
        self.assertEqual(shred_ev["payload"]["dek_ref"], dek_ret_report)

        post_inproc = verify_export(
            read_export(post_path),
            trusted_ca_pem=self.ca_pem,
            expected_head=post_expected_head,
        )
        self.assertTrue(
            post_inproc.ok,
            f"retention post-shred in-process verify failed: {post_inproc}",
        )
        post_cli = _run_standalone_verifier(
            post_path, self.ca_path, post_head_arg
        )
        self.assertEqual(
            post_cli.returncode,
            0,
            f"retention post-shred CLI verify failed: "
            f"{post_cli.stdout}{post_cli.stderr}",
        )
        self.assertIn("GREEN:", post_cli.stdout)
        self.assertIn("head pinned and reached", post_cli.stdout)
        self.assertIn(f"anchored: card {ret_card}", post_cli.stdout)
        self.assertIn("anchored: tenant chain", post_cli.stdout)

        # Pre-shred bundle ALSO continues to verify cleanly at its own head pin.
        pre_recheck = _run_standalone_verifier(
            pre_path, self.ca_path, pre_head_arg
        )
        self.assertEqual(
            pre_recheck.returncode,
            0,
            f"retention pre-shred CLI re-verify failed: "
            f"{pre_recheck.stdout}{pre_recheck.stderr}",
        )
        self.assertTrue(
            verify_export(
                read_export(pre_path),
                trusted_ca_pem=self.ca_pem,
                expected_head=pre_expected_head,
            ).ok
        )


if __name__ == "__main__":
    unittest.main()
