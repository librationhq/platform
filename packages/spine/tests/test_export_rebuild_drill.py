"""Gate 4 "Built to be left" & §8 pre-live drill: end-to-end backup, rebuild,
and zero-producer verification (`3_Engineering.md` §7 Gate 4 & §8).

This witness executes the full customer-exit and disaster-rebuild drill without
shortcuts:
  1. Seed an isolated fictional campus (graph release, space node, memberships,
     multiple reports/cards, drafted + human-approved notice), fold the staging
     log into the hash chain, anchor every card plus the tenant chain with real
     RFC-3161 timestamps from a local test TSA, and seal a pre-backup export.
     Also seed a second isolated fictional campus with folded events and ZERO
     checkpoints to prove multi-tenant isolation and unanchored export refusal
     on the rebuilt database.
  2. Take a real PostgreSQL logical custom-archive backup (`pg_dump -Fc`) AND
     cluster-globals dump (`pg_dumpall --globals-only --no-role-passwords`) over
     stdout into a host temp directory (zero files written inside the container)
     and restore the database via `pg_restore --exit-on-error` into a brand-new
     database (`spine_rebuild_drill`, created from `TEMPLATE template0`).
  3. Prove row-for-row, byte-for-byte parity across all 18 populated tenant
     tables (including `spine.tenants`, `spine.event_staging`, `spine.ai_runs`,
     and `spine.ai_prose`) between the source and rebuilt databases; prove full
     catalog parity for ALL user triggers (`NOT tg.tgisinternal`, including
     every `ENABLE ALWAYS` trigger across all migrations), ALL `pg_class` RLS /
     FORCE RLS flags, ALL `pg_policies`, ALL `spine_%` role attributes &
     memberships (including transactional replay of `pg_dumpall --globals-only`),
     and ALL per-DB `spine_%` table/view grants; prove append-only immutability
     triggers (`ENABLE ALWAYS`) survive backup/restore even under
     `session_replication_role = replica`; run `spine.harden_graph_ri()` per
     migration 0129's logical-restore law; prove re-exporting from the rebuilt
     database yields byte-identical sealed proof bytes (identical SHA-256,
     chain head, event hashes, Merkle roots, and anchors); prove `export_card`
     refuses an unanchored campus on the rebuilt database; prove `SET LOCAL ROLE
     spine_app` and `SET LOCAL ROLE spine_console_reader` (`console.queue`,
     `console.card_evidence`, `console.intake_backlog`, plus fail-closed
     `spine.reports` refusal) hold on the rebuilt database; and execute a full
     post-restore live continuation leg (`intake_report` -> `fold_staging`
     linked at `source_head_seq + 1` with `prev_hash == source_head_hash` ->
     `checkpoint_card` -> `checkpoint_tenant` -> `export_card`) before drop.
  4. Destroy `spine_rebuild_drill` completely before verification, then verify
     BOTH the byte-identical restored bundle AND the extended post-restore
     continuation bundle with the published standalone zero-producer CLI
     (`verifier/verify_libration_export.py`) in an isolated subprocess
     (`python -I`, `PYTHONPATH` absent, `cwd` outside the repo) with pinned CA
     and independently read `--head SEQ:ROWHASH_HEX`.
  5. Prove fail-closed negative controls: 1-byte payload tamper (`RED
     [canonical]`), Merkle root tamper (`RED [merkle]`), forged anchor token
     (`RED [timestamp]`), untrusted CA (`RED [timestamp]`), mismatched pinned
     head seq and head hash (`RED [truncation]`), unanchored card export
     refusal (`ValueError`), and corrupted/truncated dump restore failures
     (`pg_restore --exit-on-error` non-zero exit).

Named failure modes (kill table, written before code):
  - F1: logical backup omits rows, bytea hashes, sequences, RLS policies,
    role globals, or user/internal triggers (caught by 18-table parity + full
    catalog parity for user triggers, RLS/policies, roles/grants + immutability
    probes before hardening).
  - F2: `ENABLE ALWAYS` immutability or guard triggers silently drop or
    downgrade to origin-only across restore (caught by full `NOT tgisinternal`
    catalog parity AND `session_replication_role = replica` DELETE probe on
    `spine.events`).
  - F3: export bytes drift across restore, or post-restore live writes fail to
    advance `event_staging_staging_seq_seq` or break chain hash continuity
    (caught by exact SHA-256/byte equality AND post-restore live continuation
    leg verified offline after DB drop).
  - F4: verification secretly depends on a live database or producer imports
    (caught by dropping `spine_rebuild_drill` before verification and running
    `verifier/verify_libration_export.py` via `python -I` in a temp cwd with
    `PYTHONPATH` unset).
  - F5: verifier or restore passes vacuously on tampered exports, wrong trust
    anchors, truncated chains, unanchored cards, or damaged backups (caught by
    the negative controls).
  - F6: drill leaks cluster-wide state or leftover databases breaking
    `db_util._CLUSTER` template reuse (caught by pre-registered `addCleanup`
    `DROP DATABASE ... WITH (FORCE)`, transactional globals replay rollback,
    and explicit `_CLUSTER` fingerprint equality check).
  - F7: `spine_console_reader` view grants or `REVOKE ALL` base-table shields
    drift across backup/restore (caught by `SET LOCAL ROLE spine_console_reader`
    reads on `console.queue`, `console.card_evidence`, `console.intake_backlog`
    and `InsufficientPrivilege` probe on `spine.reports`).
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402

from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.proof.export import export_card, write_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card,
    checkpoint_digest,
    checkpoint_tenant,
    local_tsa_signer,
    make_query,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand.runs import record_step, report_ref  # noqa: E402

VERIFIER = REPO / "verifier" / "verify_libration_export.py"

# Isolated fictional campuses (never Meridian Ridge; fictional data only).
TENANT = "00000000-0000-4000-8000-0000000000e4"
UNANCHORED_TENANT = "00000000-0000-4000-8000-0000000000e5"
RELEASE = "export-rebuild-graph/v1"
APPROVER = "dean-rivera"
OWNER = "ops-lead"
# Fixed clock (safely in the past for mirrored-belief freshness guards).
NOW = datetime(2026, 8, 20, 4, 0, tzinfo=timezone.utc)

REBUILD_DB = "spine_rebuild_drill"
CORRUPT_DB = "spine_corrupt_drill"

# Every tenant-scoped table populated by the drill walk, paired with its
# deterministic primary-key ordering for row-for-row, byte-for-byte parity.
_TENANT_PARITY_TABLES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("tenants", ("tenant_id",)),
    ("cards", ("card_id",)),
    ("reports", ("report_id",)),
    ("event_staging", ("staging_id",)),
    ("events", ("seq",)),
    ("chain_state", ("tenant_id",)),
    ("card_merkle", ("card_id", "event_id")),
    ("checkpoints", ("checkpoint_id",)),
    ("ai_runs", ("run_id",)),
    ("ai_prose", ("run_id",)),
    ("impact_snapshots", ("snapshot_id",)),
    ("audiences", ("card_id", "audience_idx")),
    ("notices", ("notice_id",)),
    ("approvals", ("approval_id",)),
    ("memberships", ("membership_id",)),
    ("graph_releases", ("release_id",)),
    ("graph_nodes", ("release_id", "node_id")),
    ("dek_registry", ("dek_id",)),
)

_EXPECTED_SPINE_ROLES: tuple[str, ...] = (
    "spine_app",
    "spine_console_owner",
    "spine_console_reader",
    "spine_graph_owner",
    "spine_routing_reader",
)
# Migration 0017 deliberately grants `spine_console_owner` to NOBODY ("exists
# only to own a view"), while the other four platform roles are assumable by
# `postgres` via `GRANT <role> TO CURRENT_USER`.
_ASSUMABLE_SPINE_ROLES: frozenset[str] = frozenset(
    {
        "spine_app",
        "spine_console_reader",
        "spine_graph_owner",
        "spine_routing_reader",
    }
)
_NON_ASSUMABLE_SPINE_ROLES: frozenset[str] = frozenset(
    {"spine_console_owner"}
)

_RI_CENSUS_COUNT_SQL = """
SELECT count(*),
       count(*) FILTER (WHERE tg.tgenabled <> 'A')
FROM pg_catalog.pg_trigger tg
JOIN pg_catalog.pg_class c ON c.oid = tg.tgrelid
JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname NOT LIKE 'pg\\_%'
  AND n.nspname <> 'information_schema'
  AND tg.tgisinternal
  AND EXISTS (
      SELECT 1 FROM pg_catalog.pg_attribute a
      WHERE a.attrelid = c.oid
        AND a.attname = 'tenant_id'
        AND NOT a.attisdropped
  )
"""

_USER_TRIGGERS_CATALOG_SQL = """
SELECT n.nspname, c.relname, tg.tgname, tg.tgenabled::text
FROM pg_catalog.pg_trigger tg
JOIN pg_catalog.pg_class c ON c.oid = tg.tgrelid
JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname NOT LIKE 'pg\\_%'
  AND n.nspname <> 'information_schema'
  AND NOT tg.tgisinternal
ORDER BY 1, 2, 3
"""

_RLS_CATALOG_SQL = """
SELECT n.nspname, c.relname, c.relrowsecurity, c.relforcerowsecurity
FROM pg_catalog.pg_class c
JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname NOT LIKE 'pg\\_%'
  AND n.nspname <> 'information_schema'
  AND c.relkind IN ('r', 'p')
ORDER BY 1, 2
"""

_POLICIES_CATALOG_SQL = """
SELECT schemaname, tablename, policyname, permissive,
       roles::text[], cmd, qual, with_check
FROM pg_catalog.pg_policies
WHERE schemaname NOT LIKE 'pg\\_%'
  AND schemaname <> 'information_schema'
ORDER BY 1, 2, 3
"""

_SPINE_ROLES_SQL = """
SELECT rolname, rolsuper, rolinherit, rolcreaterole, rolcreatedb,
       rolcanlogin, rolreplication, rolbypassrls
FROM pg_catalog.pg_roles
WHERE rolname LIKE 'spine\\_%'
ORDER BY rolname
"""

_SPINE_ROLE_MEMBERS_SQL = """
SELECT r.rolname, m.rolname, a.admin_option, a.inherit_option, a.set_option
FROM pg_catalog.pg_auth_members a
JOIN pg_catalog.pg_roles r ON r.oid = a.roleid
JOIN pg_catalog.pg_roles m ON m.oid = a.member
WHERE r.rolname LIKE 'spine\\_%'
ORDER BY 1, 2
"""

_SPINE_TABLE_GRANTS_SQL = """
SELECT grantee, table_schema, table_name, privilege_type, is_grantable
FROM information_schema.role_table_grants
WHERE grantee LIKE 'spine\\_%'
ORDER BY 1, 2, 3, 4
"""

_SEQUENCES_SQL = """
SELECT schemaname, sequencename, last_value
FROM pg_catalog.pg_sequences
WHERE schemaname IN ('spine', 'intake_meta')
ORDER BY 1, 2
"""


def _normalize_value(value):
    if isinstance(value, memoryview):
        return bytes(value)
    return value


def _normalize_rows(rows: list[tuple]) -> list[tuple]:
    return [tuple(_normalize_value(cell) for cell in row) for row in rows]


def _flip_first_b64_byte(encoded: str) -> str:
    raw = bytearray(base64.b64decode(encoded, validate=True))
    raw[0] ^= 0x01
    return base64.b64encode(bytes(raw)).decode("ascii")


def _flip_first_hex_byte(hex_digest: str) -> str:
    raw = bytearray(bytes.fromhex(hex_digest))
    raw[0] ^= 0x01
    return bytes(raw).hex()


def _tamper_one_payload_byte(bundle: dict) -> None:
    """Mutate a single ASCII byte inside the first event's payload."""
    payload = bundle["events"][0]["payload"]
    if isinstance(payload, dict) and isinstance(payload.get("channel"), str):
        ch = payload["channel"]
        last = "x" if ch[-1] != "x" else "y"
        payload["channel"] = ch[:-1] + last
        return
    if isinstance(payload, dict):
        for key in sorted(payload):
            if isinstance(payload[key], str) and payload[key]:
                val = payload[key]
                last = "x" if val[-1] != "x" else "y"
                payload[key] = val[:-1] + last
                return
    raise AssertionError("bundle first event has no string payload field to tamper")


def _run_published_verifier(
    bundle_path: Path,
    *,
    ca_path: Path,
    head_arg: str | None = None,
    cwd: Path,
) -> subprocess.CompletedProcess[str]:
    """Run `verifier/verify_libration_export.py` as a clean isolated subprocess.

    Uses `-I` (isolated mode: ignores PYTHONPATH, user site, and cwd) and a
    minimal environment containing no `PYTHONPATH` and no producer config,
    with `cwd` outside the repository.
    """
    argv = [
        sys.executable,
        "-I",
        str(VERIFIER),
        str(bundle_path),
        "--ca",
        str(ca_path),
    ]
    if head_arg is not None:
        argv.extend(["--head", head_arg])
    env = {
        "PATH": os.environ.get("PATH", ""),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONUNBUFFERED": "1",
    }
    return subprocess.run(
        argv,
        cwd=str(cwd),
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=120,
    )


def _snapshot_tenant_tables(conn, tenant_id: str) -> dict[str, list[tuple]]:
    snapshot: dict[str, list[tuple]] = {}
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        for table, order_cols in _TENANT_PARITY_TABLES:
            order_sql = sql.SQL(", ").join(sql.Identifier(col) for col in order_cols)
            query = sql.SQL(
                "SELECT * FROM spine.{} WHERE tenant_id = %s ORDER BY {}"
            ).format(sql.Identifier(table), order_sql)
            cur.execute(query, (tenant_id,))
            snapshot[table] = _normalize_rows(cur.fetchall())
    return snapshot


class StandaloneVerifierSubprocessControls(unittest.TestCase):
    """Zero-DB verification of the published CLI subprocess contract and all
    tamper/pin negative controls against real RFC-3161 tokens."""

    def _build_signed_v2_bundle(self, tsa_dir: str, workdir: Path):
        tenant_id = TENANT
        card_id = "00000000-0000-4000-8000-0000000001e4"
        event_id = "00000000-0000-4000-8000-0000000002e4"
        cp_id = "00000000-0000-4000-8000-0000000003e4"
        payload = {"channel": "member_web", "note": "fictional standalone probe"}
        envelope = {
            "tenant_id": tenant_id,
            "seq": 1,
            "card_id": card_id,
            "literal": "report.received",
            "actor": {"type": "human", "ref": "standalone-probe@example.edu"},
            "payload": payload,
        }
        canonical_bytes = json.dumps(
            envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        ).encode("utf-8")
        row_hash = hashlib.sha256(canonical_bytes).digest()
        leaf_hash = hashlib.sha256(b"\x00" + row_hash).digest()
        # Single-leaf card Merkle root equals its leaf hash.
        root_hash = leaf_hash
        digest = checkpoint_digest(root_hash, 1, 1)
        signer = local_tsa_signer(tsa_dir)
        token_der = signer(make_query(digest))

        bundle = {
            "format_version": 2,
            "events": [
                {
                    "event_id": event_id,
                    "tenant_id": tenant_id,
                    "seq": 1,
                    "card_id": card_id,
                    "literal": "report.received",
                    "actor_type": "human",
                    "actor_ref": "standalone-probe@example.edu",
                    "payload": payload,
                    "canonical_bytes": base64.b64encode(canonical_bytes).decode("ascii"),
                    "prev_hash": None,
                    "row_hash": base64.b64encode(row_hash).decode("ascii"),
                }
            ],
            "card_merkle": [
                {
                    "card_id": card_id,
                    "event_id": event_id,
                    "leaf_hash": base64.b64encode(leaf_hash).decode("ascii"),
                }
            ],
            "checkpoints": [
                {
                    "checkpoint_id": cp_id,
                    "root_hash": base64.b64encode(root_hash).decode("ascii"),
                    "tsa1_ref": base64.b64encode(token_der).decode("ascii"),
                    "seq_from": 1,
                    "seq_to": 1,
                }
            ],
        }
        bundle_path = workdir / "standalone_proof.json"
        bundle_path.write_text(
            json.dumps(bundle, sort_keys=True, indent=2, ensure_ascii=True) + "\n",
            encoding="utf-8",
        )
        head_arg = f"1:{row_hash.hex()}"
        return bundle_path, head_arg, cp_id, card_id

    def test_published_cli_isolated_subprocess_passes_honest_and_refuses_tampers(self):
        workdir = Path(tempfile.mkdtemp(prefix="libration-erd-cli-"))
        self.addCleanup(shutil.rmtree, workdir, True)
        tsa_dir = workdir / "trusted-tsa"
        untrusted_dir = workdir / "untrusted-tsa"
        tsa_dir.mkdir()
        untrusted_dir.mkdir()
        _generate_local_tsa(str(tsa_dir), name="Standalone Drill Trusted TSA")
        _generate_local_tsa(str(untrusted_dir), name="Standalone Drill Untrusted TSA")
        ca_path = tsa_dir / "ca.crt"
        untrusted_ca = untrusted_dir / "ca.crt"

        bundle_path, head_arg, cp_id, card_id = self._build_signed_v2_bundle(
            str(tsa_dir), workdir
        )

        # Honest bundle verifies GREEN in isolated subprocess with pinned CA & head.
        honest = _run_published_verifier(
            bundle_path, ca_path=ca_path, head_arg=head_arg, cwd=workdir
        )
        self.assertEqual(honest.returncode, 0, honest.stdout + honest.stderr)
        self.assertTrue(honest.stdout.startswith("GREEN:"), honest.stdout)
        self.assertIn("head pinned and reached", honest.stdout)
        self.assertIn(f"anchored: card {card_id}", honest.stdout)

        # Control 1: 1-byte payload tamper -> RED [canonical].
        obj = json.loads(bundle_path.read_text(encoding="utf-8"))
        _tamper_one_payload_byte(obj)
        p_payload = workdir / "tampered_payload.json"
        p_payload.write_text(json.dumps(obj), encoding="utf-8")
        r_payload = _run_published_verifier(
            p_payload, ca_path=ca_path, head_arg=head_arg, cwd=workdir
        )
        self.assertEqual(r_payload.returncode, 1, r_payload.stdout + r_payload.stderr)
        self.assertIn("RED [canonical]", r_payload.stdout)

        # Control 2: Merkle root tamper -> RED [merkle].
        obj = json.loads(bundle_path.read_text(encoding="utf-8"))
        [cp] = [c for c in obj["checkpoints"] if c["checkpoint_id"] == cp_id]
        cp["root_hash"] = _flip_first_b64_byte(cp["root_hash"])
        p_root = workdir / "tampered_root.json"
        p_root.write_text(json.dumps(obj), encoding="utf-8")
        r_root = _run_published_verifier(
            p_root, ca_path=ca_path, head_arg=head_arg, cwd=workdir
        )
        self.assertEqual(r_root.returncode, 1, r_root.stdout + r_root.stderr)
        self.assertIn("RED [merkle]", r_root.stdout)

        # Control 3: forged RFC-3161 token over wrong digest -> RED [timestamp].
        obj = json.loads(bundle_path.read_text(encoding="utf-8"))
        [cp] = [c for c in obj["checkpoints"] if c["checkpoint_id"] == cp_id]
        forged_token = local_tsa_signer(str(tsa_dir))(
            make_query(hashlib.sha256(b"forged-standalone-digest").digest())
        )
        cp["tsa1_ref"] = base64.b64encode(forged_token).decode("ascii")
        p_sig = workdir / "tampered_sig.json"
        p_sig.write_text(json.dumps(obj), encoding="utf-8")
        r_sig = _run_published_verifier(
            p_sig, ca_path=ca_path, head_arg=head_arg, cwd=workdir
        )
        self.assertEqual(r_sig.returncode, 1, r_sig.stdout + r_sig.stderr)
        self.assertIn("RED [timestamp]", r_sig.stdout)

        # Control 4: untrusted CA -> RED [timestamp].
        r_ca = _run_published_verifier(
            bundle_path, ca_path=untrusted_ca, head_arg=head_arg, cwd=workdir
        )
        self.assertEqual(r_ca.returncode, 1, r_ca.stdout + r_ca.stderr)
        self.assertIn("RED [timestamp]", r_ca.stdout)

        # Control 5: mismatched pinned head (seq & hash) -> RED [truncation].
        seq_s, rh_hex = head_arg.split(":", 1)
        r_seq = _run_published_verifier(
            bundle_path,
            ca_path=ca_path,
            head_arg=f"{int(seq_s) + 1}:{rh_hex}",
            cwd=workdir,
        )
        self.assertEqual(r_seq.returncode, 1, r_seq.stdout + r_seq.stderr)
        self.assertIn("RED [truncation]", r_seq.stdout)

        r_hash = _run_published_verifier(
            bundle_path,
            ca_path=ca_path,
            head_arg=f"{seq_s}:{_flip_first_hex_byte(rh_hex)}",
            cwd=workdir,
        )
        self.assertEqual(r_hash.returncode, 1, r_hash.stdout + r_hash.stderr)
        self.assertIn("RED [truncation]", r_hash.stdout)


class ExportRebuildDrill(unittest.TestCase):
    """Live PostgreSQL 18 end-to-end backup, clean rebuild, parity,
    immutability, DB destruction, and zero-producer CLI verification drill."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-erd-tsa-")
        _generate_local_tsa(cls.tsa_dir, name="Export Rebuild Drill TSA")
        cls.untrusted_tsa_dir = tempfile.mkdtemp(prefix="libration-erd-untrusted-")
        _generate_local_tsa(
            cls.untrusted_tsa_dir, name="Untrusted Foreign Drill TSA"
        )

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        shutil.rmtree(cls.untrusted_tsa_dir, ignore_errors=True)

    def _drop_database(self, dbname: str) -> None:
        with psycopg.connect(db_util._ADMIN_DSN, autocommit=True) as admin:
            admin.execute(
                sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(
                    sql.Identifier(dbname)
                )
            )

    def _create_clean_database(self, dbname: str) -> None:
        # Register teardown BEFORE CREATE DATABASE so a failed or interrupted
        # restore can never leak a database into `db_util._CLUSTER`.
        self.addCleanup(self._drop_database, dbname)
        with psycopg.connect(db_util._ADMIN_DSN, autocommit=True) as admin:
            admin.execute("SET statement_timeout = '120s'")
            admin.execute(
                sql.SQL("CREATE DATABASE {} TEMPLATE template0").format(
                    sql.Identifier(dbname)
                )
            )

    def _cluster_fingerprint(self) -> str:
        with psycopg.connect(db_util._ADMIN_DSN, autocommit=True) as admin:
            return admin.execute(db_util._CLUSTER).fetchone()[0]

    def _seed_source_campuses(self) -> dict[str, str]:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'export-rebuild-college', 'Export Rebuild College', true) "
                "ON CONFLICT DO NOTHING",
                (TENANT,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))
            seed_approver_cur(cur, TENANT, APPROVER)
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (Gate 4 drill)', "
                "'2026-08-20', 'export-rebuild drill campus') ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s) "
                "ON CONFLICT DO NOTHING",
                (
                    TENANT,
                    RELEASE,
                    ontology,
                    '{"source":"synthetic fixture","ingestion_run":"erd"}',
                ),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s, %s, %s, 'space-erd-1', 'space', "
                "'Rebuild Hall', 'asserted_fact', "
                "'{\"source_document\":\"campus-plan.pdf\"}') ON CONFLICT DO NOTHING",
                (TENANT, RELEASE, ontology),
            )
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'space-erd-1', 'residence', %s, "
                    "'sis.housing', %s, %s)",
                    (
                        TENANT,
                        f"erd-member-{i}",
                        NOW - timedelta(days=30),
                        NOW - timedelta(hours=1),
                        NOW,
                    ),
                )

        # Card 1: full report -> impact assessment -> notice draft -> human approval.
        r1 = intake_report(
            self.conn,
            tenant_id=TENANT,
            source_channel="member_web",
            reporter_ref="erd-reporter-1@example.edu",
            verification_tier="authenticated_member",
            content_text="Hallway lighting in Rebuild Hall is out on the second floor.",
            provenance={
                "source": "member_web",
                "chain": ["member_web"],
                "time": NOW.isoformat(),
            },
            intake_priority="normal",
            arrived_at=NOW,
        )
        card_1 = r1["card_id"]
        record_step(
            self.conn,
            tenant_id=TENANT,
            card_id=card_1,
            step="u1",
            model_id="claude-haiku-4-5",
            model_version="20251001",
            prompt="fictional export rebuild drill u1 prompt",
            input_refs=[report_ref(r1["report_id"])],
            source_refs=[report_ref(r1["report_id"])],
            response=C.U1Relevance(
                rationale="Rebuild Hall second-floor hallway lighting outage.",
                confidence=0.91,
                campus_relevant=True,
                emergency_like=False,
                category_hint="facilities.lighting",
                person_implicating=False,
            ),
        )
        drafted = assess_and_draft(
            self.conn,
            tenant_id=TENANT,
            card_id=card_1,
            entities=["space-erd-1"],
            owner_ref=OWNER,
            now=NOW,
        )
        self.assertIsNotNone(drafted["notice_id"])
        self.assertEqual(drafted["recipient_count"], 3)
        record_approval(
            self.conn,
            tenant_id=TENANT,
            notice_id=drafted["notice_id"],
            approver_ref=APPROVER,
            reason="the hallway outage affects Rebuild Hall residents",
        )

        # Card 2: second report/card in the same campus chain.
        r2 = intake_report(
            self.conn,
            tenant_id=TENANT,
            source_channel="member_web",
            reporter_ref="erd-reporter-2@example.edu",
            verification_tier="authenticated_member",
            content_text="Heating radiator in Rebuild Hall wing B is cold.",
            provenance={
                "source": "member_web",
                "chain": ["member_web"],
                "time": (NOW + timedelta(minutes=5)).isoformat(),
            },
            intake_priority="normal",
            arrived_at=NOW + timedelta(minutes=5),
        )
        card_2 = r2["card_id"]

        fold_staging(self.conn, tenant_id=TENANT)

        # Pre-anchor negative control on source DB: unanchored campus refuses.
        with self.assertRaises(ValueError):
            export_card(self.conn, tenant_id=TENANT, card_id=card_1)

        signer = local_tsa_signer(self.tsa_dir)
        cp_card_1 = checkpoint_card(
            self.conn, tenant_id=TENANT, card_id=card_1, sign=signer
        )
        cp_card_2 = checkpoint_card(
            self.conn, tenant_id=TENANT, card_id=card_2, sign=signer
        )
        cp_tenant = checkpoint_tenant(self.conn, tenant_id=TENANT, sign=signer)
        self.assertIsNotNone(cp_tenant)

        # Second isolated fictional campus: folded card, ZERO checkpoints.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'export-unanchored-college', "
                "'Export Unanchored College', true) ON CONFLICT DO NOTHING",
                (UNANCHORED_TENANT,),
            )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (UNANCHORED_TENANT,)
            )
        r_un = intake_report(
            self.conn,
            tenant_id=UNANCHORED_TENANT,
            source_channel="member_web",
            reporter_ref="erd-unanchored@example.edu",
            verification_tier="authenticated_member",
            content_text="Exterior door closer on West Annex sticks in cold weather.",
            provenance={
                "source": "member_web",
                "chain": ["member_web"],
                "time": (NOW + timedelta(minutes=10)).isoformat(),
            },
            intake_priority="normal",
            arrived_at=NOW + timedelta(minutes=10),
        )
        unanchored_card = r_un["card_id"]
        fold_staging(self.conn, tenant_id=UNANCHORED_TENANT)

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))

        return {
            "card_1": card_1,
            "card_2": card_2,
            "cp_card_1": cp_card_1,
            "cp_card_2": cp_card_2,
            "cp_tenant": cp_tenant,
            "unanchored_card": unanchored_card,
        }

    def _assert_immutability_live_after_restore(self, rebuilt_dsn: str) -> None:
        probes = (
            (
                "DELETE FROM spine.events WHERE tenant_id = %s",
                (TENANT,),
                "forbid_event_mutation",
                False,
                "DELETE on spine.events",
            ),
            (
                "UPDATE spine.events SET literal = literal WHERE tenant_id = %s",
                (TENANT,),
                "forbid_event_mutation",
                False,
                "UPDATE on spine.events",
            ),
            (
                "TRUNCATE spine.events CASCADE",
                (),
                "forbid_event_mutation",
                False,
                "TRUNCATE CASCADE on spine.events",
            ),
            (
                "DELETE FROM spine.events WHERE tenant_id = %s",
                (TENANT,),
                "forbid_event_mutation",
                True,
                "DELETE on spine.events under session_replication_role=replica",
            ),
            (
                "DELETE FROM spine.checkpoints WHERE tenant_id = %s",
                (TENANT,),
                "forbid_release_mutation",
                False,
                "DELETE on spine.checkpoints",
            ),
            (
                "UPDATE spine.checkpoints SET seq_to = seq_to WHERE tenant_id = %s",
                (TENANT,),
                "forbid_release_mutation",
                False,
                "UPDATE on spine.checkpoints",
            ),
            (
                "DELETE FROM spine.card_merkle WHERE tenant_id = %s",
                (TENANT,),
                "forbid_release_mutation",
                False,
                "DELETE on spine.card_merkle",
            ),
            (
                "DELETE FROM spine.approvals WHERE tenant_id = %s",
                (TENANT,),
                "forbid_release_mutation",
                False,
                "DELETE on spine.approvals",
            ),
        )
        for stmt, params, fn_name, replica_mode, label in probes:
            with psycopg.connect(rebuilt_dsn) as probe_conn:
                with probe_conn.cursor() as cur:
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, false)", (TENANT,)
                    )
                    if replica_mode:
                        cur.execute("SET LOCAL session_replication_role = replica")
                    with self.assertRaises(
                        psycopg.Error,
                        msg=f"{label} was NOT refused after restore",
                    ) as caught:
                        cur.execute(stmt, params)
                    self.assertIn(
                        fn_name,
                        str(caught.exception),
                        f"{label} refused by unexpected error instead of {fn_name}",
                    )
                probe_conn.rollback()

    def _assert_spine_app_rls_and_export(
        self,
        rebuilt_dsn: str,
        *,
        workdir: Path,
        card_1: str,
        unanchored_card: str,
        expected_tenant_events: int,
        expected_export_bytes: bytes,
        expected_export_sha256: str,
    ) -> None:
        """Prove FORCE RLS isolation and sealed export under the real
        non-superuser `spine_app` role (`NOSUPERUSER NOBYPASSRLS`) on the
        rebuilt database."""
        unscoped_events_count = sql.SQL("SELECT count(*) FROM spine.{}").format(
            sql.Identifier("events")
        )
        unscoped_cards_count = sql.SQL("SELECT count(*) FROM spine.{}").format(
            sql.Identifier("cards")
        )
        unscoped_card_by_id = sql.SQL(
            "SELECT count(*) FROM spine.{} WHERE card_id = %s"
        ).format(sql.Identifier("cards"))

        with psycopg.connect(rebuilt_dsn, autocommit=False) as app_conn:
            with app_conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute(
                    "SELECT current_user, rolsuper, rolbypassrls "
                    "FROM pg_catalog.pg_roles WHERE rolname = current_user"
                )
                role_name, is_super, bypass_rls = cur.fetchone()
                self.assertEqual(role_name, "spine_app")
                self.assertFalse(is_super, "spine_app must be NOSUPERUSER")
                self.assertFalse(bypass_rls, "spine_app must be NOBYPASSRLS")

                # (a) TENANT context: sees only TENANT's events and exports
                # byte-identically under spine_app grants + FORCE RLS.
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)", (TENANT,)
                )
                cur.execute(unscoped_events_count)
                self.assertEqual(
                    cur.fetchone()[0],
                    expected_tenant_events,
                    "spine_app under TENANT leaked another campus's events or "
                    "dropped TENANT's own events",
                )

            app_export = export_card(app_conn, tenant_id=TENANT, card_id=card_1)
            app_export_path = workdir / "rebuilt_spine_app_proof.json"
            write_export(app_export_path, app_export)
            app_export_bytes = app_export_path.read_bytes()
            self.assertEqual(
                hashlib.sha256(app_export_bytes).hexdigest(),
                expected_export_sha256,
                "export_card under spine_app diverged from source_export_sha256",
            )
            self.assertEqual(app_export_bytes, expected_export_bytes)

            with app_conn.cursor() as cur:
                # (b) UNANCHORED_TENANT context: sees only its 1 event, cannot
                # see TENANT's card_1, cannot export TENANT's card_1, and
                # refuses its own unanchored card.
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)",
                    (UNANCHORED_TENANT,),
                )
                cur.execute(unscoped_events_count)
                self.assertEqual(
                    cur.fetchone()[0],
                    1,
                    "spine_app under UNANCHORED_TENANT saw TENANT's events",
                )
                cur.execute(unscoped_card_by_id, (card_1,))
                self.assertEqual(
                    cur.fetchone()[0],
                    0,
                    "spine_app under UNANCHORED_TENANT saw TENANT's card_1",
                )

            with self.assertRaises(ValueError):
                export_card(app_conn, tenant_id=TENANT, card_id=card_1)
            with self.assertRaises(ValueError) as app_unanchored_exc:
                export_card(
                    app_conn,
                    tenant_id=UNANCHORED_TENANT,
                    card_id=unanchored_card,
                )
            self.assertIn("no checkpoint", str(app_unanchored_exc.exception))

            with app_conn.cursor() as cur:
                # (c) Empty app.tenant_id: fail-closed RLS returns zero rows.
                cur.execute("SELECT set_config('app.tenant_id', '', true)")
                cur.execute(unscoped_events_count)
                self.assertEqual(
                    cur.fetchone()[0],
                    0,
                    "spine_app with empty app.tenant_id did not fail closed on events",
                )
                cur.execute(unscoped_cards_count)
                self.assertEqual(
                    cur.fetchone()[0],
                    0,
                    "spine_app with empty app.tenant_id did not fail closed on cards",
                )
            app_conn.rollback()

    def _assert_console_reader_views_after_restore(
        self,
        rebuilt_dsn: str,
        *,
        card_1: str,
        card_2: str,
        unanchored_card: str,
    ) -> None:
        """Prove `SET LOCAL ROLE spine_console_reader` view grants, tenant
        isolation, and base-table `REVOKE ALL` shield survive backup/restore
        across `console.queue`, `console.card_evidence`, and
        `console.intake_backlog`."""
        with psycopg.connect(rebuilt_dsn, autocommit=False) as reader_conn:
            with reader_conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_console_reader")
                cur.execute(
                    "SELECT current_user, rolsuper, rolbypassrls "
                    "FROM pg_catalog.pg_roles WHERE rolname = current_user"
                )
                role_name, is_super, bypass_rls = cur.fetchone()
                self.assertEqual(role_name, "spine_console_reader")
                self.assertFalse(is_super, "spine_console_reader must be NOSUPERUSER")
                self.assertFalse(
                    bypass_rls, "spine_console_reader must be NOBYPASSRLS"
                )

                # (a) TENANT context: sees both TENANT cards, card_1's AI
                #     evidence row, and zero backlog; cannot read spine.reports.
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)", (TENANT,)
                )
                cur.execute(
                    "SELECT card_id::text, content_shredded, report_count "
                    "FROM console.queue ORDER BY card_id"
                )
                q_rows = cur.fetchall()
                self.assertEqual(
                    {r[0] for r in q_rows},
                    {card_1, card_2},
                    f"console.queue under TENANT diverged after restore: {q_rows}",
                )
                for _cid, shredded, rep_count in q_rows:
                    self.assertFalse(shredded)
                    self.assertEqual(rep_count, 1)

                cur.execute(
                    "SELECT card_id::text, step, evidence_withheld, claim "
                    "FROM console.card_evidence ORDER BY card_id, step"
                )
                ev_rows = cur.fetchall()
                self.assertEqual(
                    len(ev_rows),
                    1,
                    f"console.card_evidence under TENANT diverged: {ev_rows}",
                )
                self.assertEqual(ev_rows[0][0], card_1)
                self.assertEqual(ev_rows[0][1], "u1")
                self.assertFalse(ev_rows[0][2])
                self.assertEqual(
                    ev_rows[0][3]["_prose"]["rationale"],
                    "Rebuild Hall second-floor hallway lighting outage.",
                )

                cur.execute(
                    "SELECT waiting, waiting_tripwire, oldest_enqueued_at, "
                    "waiting_deferred FROM console.intake_backlog"
                )
                self.assertEqual(cur.fetchall(), [(0, 0, None, 0)])

                # Fail-closed base-table shield (migration 0017 REVOKE ALL).
                with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    with reader_conn.transaction():
                        cur.execute("SELECT count(*) FROM spine.reports")

                # (b) UNANCHORED_TENANT context: isolated from TENANT cards &
                #     AI evidence.
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)",
                    (UNANCHORED_TENANT,),
                )
                cur.execute("SELECT card_id::text FROM console.queue")
                self.assertEqual(
                    {r[0] for r in cur.fetchall()},
                    {unanchored_card},
                    "console.queue under UNANCHORED_TENANT leaked TENANT cards",
                )
                cur.execute("SELECT count(*) FROM console.card_evidence")
                self.assertEqual(
                    cur.fetchone()[0],
                    0,
                    "console.card_evidence under UNANCHORED_TENANT leaked TENANT rows",
                )
                cur.execute(
                    "SELECT waiting, waiting_tripwire, oldest_enqueued_at, "
                    "waiting_deferred FROM console.intake_backlog"
                )
                self.assertEqual(cur.fetchall(), [(0, 0, None, 0)])

                # (c) Empty app.tenant_id: fail-closed on all console views.
                cur.execute("SELECT set_config('app.tenant_id', '', true)")
                cur.execute("SELECT count(*) FROM console.queue")
                self.assertEqual(cur.fetchone()[0], 0)
                cur.execute("SELECT count(*) FROM console.card_evidence")
                self.assertEqual(cur.fetchone()[0], 0)
                cur.execute(
                    "SELECT waiting, waiting_tripwire, oldest_enqueued_at, "
                    "waiting_deferred FROM console.intake_backlog"
                )
                self.assertEqual(cur.fetchall(), [(0, 0, None, 0)])
            reader_conn.rollback()

    def _assert_globals_dump_and_role_parity(
        self,
        rebuilt_dsn: str,
        *,
        workdir: Path,
        source_roles: list[tuple],
        source_members: list[tuple],
        source_grants: list[tuple],
    ) -> None:
        """Capture `pg_dumpall --globals-only --no-role-passwords`, verify
        every platform role's DDL/attributes/memberships are captured, prove
        exact `pg_roles`/`pg_auth_members` parity via transactional replay of
        the globals dump (rolled back cleanly with zero cluster residue), and
        verify per-database `spine_%` table/view grant parity on REBUILD_DB."""
        globals_res = db_util._run(
            "docker",
            "exec",
            db_util.CONTAINER,
            "pg_dumpall",
            "-U",
            "postgres",
            "--globals-only",
            "--no-role-passwords",
        )
        self.assertEqual(
            globals_res.returncode,
            0,
            f"pg_dumpall --globals-only failed: "
            f"{globals_res.stderr.decode(errors='replace')}",
        )
        globals_sql = globals_res.stdout.decode("utf-8")
        globals_path = workdir / "cluster_globals.sql"
        globals_path.write_text(globals_sql, encoding="utf-8")

        non_comment_lines: list[str] = []
        for line in globals_sql.splitlines():
            stripped_line = line.strip()
            if len(stripped_line) > 0 and not stripped_line.startswith("--"):
                non_comment_lines.append(stripped_line)
        statements: list[str] = []
        for raw_stmt in "\n".join(non_comment_lines).split(";"):
            stripped_stmt = raw_stmt.strip()
            if len(stripped_stmt) > 0:
                statements.append(stripped_stmt)

        replay_creates: list[str] = []
        replay_alters: list[str] = []
        replay_grants: list[str] = []
        for role in _EXPECTED_SPINE_ROLES:
            create_matches = [
                s for s in statements if s == f"CREATE ROLE {role}"
            ]
            alter_matches = [
                s for s in statements if s.startswith(f"ALTER ROLE {role} WITH ")
            ]
            grant_matches = [
                s for s in statements if s.startswith(f"GRANT {role} TO ")
            ]
            self.assertEqual(
                len(create_matches),
                1,
                f"globals dump missing CREATE ROLE {role}: {create_matches}",
            )
            self.assertEqual(
                len(alter_matches),
                1,
                f"globals dump missing ALTER ROLE {role} WITH ...: {alter_matches}",
            )
            alter_tokens = set(alter_matches[0].split())
            for attr in (
                "NOSUPERUSER",
                "NOCREATEROLE",
                "NOCREATEDB",
                "NOLOGIN",
                "NOREPLICATION",
                "NOBYPASSRLS",
            ):
                self.assertIn(
                    attr,
                    alter_tokens,
                    f"globals dump ALTER ROLE {role} missing {attr}: "
                    f"{alter_matches[0]}",
                )
            if role in _NON_ASSUMABLE_SPINE_ROLES:
                self.assertEqual(
                    len(grant_matches),
                    0,
                    f"non-assumable definer-view owner {role} must have zero "
                    f"role-membership GRANTs in globals dump: {grant_matches}",
                )
            else:
                self.assertIn(role, _ASSUMABLE_SPINE_ROLES)
                postgres_grants = [
                    s
                    for s in grant_matches
                    if s.startswith(f"GRANT {role} TO postgres")
                ]
                self.assertGreaterEqual(
                    len(postgres_grants),
                    1,
                    f"globals dump missing GRANT {role} TO postgres",
                )
            replay_creates.extend(create_matches)
            replay_alters.extend(alter_matches)
            replay_grants.extend(grant_matches)
        replay_stmts = replay_creates + replay_alters + replay_grants

        # Transactional replay of the dumped globals DDL under ephemeral role
        # names proves exact `pg_roles` + `pg_auth_members` restoration parity
        # without colliding with cluster roles or mutating `db_util._CLUSTER`.
        with psycopg.connect(rebuilt_dsn, autocommit=False) as probe_conn:
            with probe_conn.cursor() as cur:
                cur.execute(_SPINE_ROLES_SQL)
                self.assertEqual(cur.fetchall(), source_roles)
                cur.execute(_SPINE_ROLE_MEMBERS_SQL)
                self.assertEqual(cur.fetchall(), source_members)
                cur.execute(_SPINE_TABLE_GRANTS_SQL)
                self.assertEqual(
                    cur.fetchall(),
                    source_grants,
                    "per-database spine_% table/view grants diverged after restore",
                )

                for stmt in replay_stmts:
                    rewritten = re.sub(r"\bspine_", "spine_drill_probe_", stmt)
                    cur.execute(rewritten)

                cur.execute(
                    "SELECT replace(rolname, 'spine_drill_probe_', 'spine_'), "
                    "       rolsuper, rolinherit, rolcreaterole, rolcreatedb, "
                    "       rolcanlogin, rolreplication, rolbypassrls "
                    "FROM pg_catalog.pg_roles "
                    "WHERE rolname LIKE 'spine\\_drill\\_probe\\_%' "
                    "ORDER BY 1"
                )
                replayed_roles = cur.fetchall()
                self.assertEqual(
                    replayed_roles,
                    source_roles,
                    "globals dump replay diverged from source pg_roles attributes",
                )

                cur.execute(
                    "SELECT replace(r.rolname, 'spine_drill_probe_', 'spine_'), "
                    "       replace(m.rolname, 'spine_drill_probe_', 'spine_'), "
                    "       a.admin_option, a.inherit_option, "
                    "       a.set_option "
                    "FROM pg_catalog.pg_auth_members a "
                    "JOIN pg_catalog.pg_roles r ON r.oid = a.roleid "
                    "JOIN pg_catalog.pg_roles m ON m.oid = a.member "
                    "WHERE r.rolname LIKE 'spine\\_drill\\_probe\\_%' "
                    "ORDER BY 1, 2"
                )
                replayed_members = cur.fetchall()
                self.assertEqual(
                    replayed_members,
                    source_members,
                    "globals dump replay diverged from source pg_auth_members",
                )
            probe_conn.rollback()

    def _run_post_restore_continuation_leg(
        self,
        rebuilt_dsn: str,
        *,
        workdir: Path,
        source_head_seq: int,
        source_head_raw: bytes,
        source_export: dict,
        pre_staging_seq: int,
    ) -> tuple[Path, str, str]:
        """Execute a full post-restore live write/fold/anchor/export cycle on
        `REBUILD_DB` under `SET ROLE spine_app` (`NOSUPERUSER NOBYPASSRLS`):
        `intake_report()` -> `fold_staging()` (proving `seq == source_head_seq
        + 1` linked to `prev_hash == source_head_hash` using the restored
        `event_staging_staging_seq_seq`) -> `checkpoint_card()` ->
        `checkpoint_tenant()` -> `export_card()`."""
        signer = local_tsa_signer(self.tsa_dir)
        with psycopg.connect(rebuilt_dsn, autocommit=True) as app_conn:
            with app_conn.cursor() as cur:
                cur.execute("SET ROLE spine_app")
                cur.execute(
                    "SELECT current_user, rolsuper, rolbypassrls "
                    "FROM pg_catalog.pg_roles WHERE rolname = current_user"
                )
                self.assertEqual(cur.fetchone(), ("spine_app", False, False))
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (TENANT,)
                )

            r_post = intake_report(
                app_conn,
                tenant_id=TENANT,
                source_channel="member_web",
                reporter_ref="erd-post-restore@example.edu",
                verification_tier="authenticated_member",
                content_text=(
                    "Post-restore thermostat check in Rebuild Hall corridor C."
                ),
                provenance={
                    "source": "member_web",
                    "chain": ["member_web"],
                    "time": (NOW + timedelta(minutes=20)).isoformat(),
                },
                intake_priority="normal",
                arrived_at=NOW + timedelta(minutes=20),
            )
            card_post = r_post["card_id"]

            with app_conn.cursor() as cur:
                cur.execute(
                    "SELECT last_value FROM pg_catalog.pg_sequences "
                    "WHERE schemaname = 'spine' "
                    "  AND sequencename = 'event_staging_staging_seq_seq'"
                )
                post_staging_seq = cur.fetchone()[0]
            self.assertGreater(
                post_staging_seq,
                pre_staging_seq,
                "restored event_staging_staging_seq_seq did not advance on "
                "post-restore intake_report",
            )

            folded = fold_staging(app_conn, tenant_id=TENANT)
            self.assertEqual(folded["quarantined"], 0, folded)
            self.assertEqual(folded["sealed"], 1, folded)

            with app_conn.cursor() as cur:
                cur.execute(
                    "SELECT head_seq, head_hash FROM spine.chain_state "
                    "WHERE tenant_id = %s",
                    (TENANT,),
                )
                cont_head_seq, cont_head_raw = cur.fetchone()
                self.assertEqual(
                    cont_head_seq,
                    source_head_seq + 1,
                    "post-restore fold did not land at source_head_seq + 1",
                )
                cur.execute(
                    "SELECT seq, card_id::text, literal, prev_hash, row_hash "
                    "FROM spine.events WHERE tenant_id = %s AND seq = %s",
                    (TENANT, source_head_seq + 1),
                )
                ev_row = cur.fetchone()
                self.assertIsNotNone(ev_row)
                self.assertEqual(ev_row[0], source_head_seq + 1)
                self.assertEqual(ev_row[1], card_post)
                self.assertEqual(ev_row[2], "report.received")
                self.assertEqual(
                    bytes(ev_row[3]),
                    bytes(source_head_raw),
                    "post-restore event prev_hash did not link to source_head_hash",
                )
                self.assertEqual(bytes(ev_row[4]), bytes(cont_head_raw))

            cp_post = checkpoint_card(
                app_conn, tenant_id=TENANT, card_id=card_post, sign=signer
            )
            cp_tenant_post = checkpoint_tenant(
                app_conn, tenant_id=TENANT, sign=signer
            )
            self.assertTrue(cp_post and cp_tenant_post)

            cont_export = export_card(
                app_conn, tenant_id=TENANT, card_id=card_post
            )

        cont_export_path = workdir / "rebuilt_continued_proof.json"
        write_export(cont_export_path, cont_export)
        self.assertEqual(
            len(cont_export["events"]),
            len(source_export["events"]) + 1,
        )
        self.assertEqual(
            cont_export["events"][: len(source_export["events"])],
            source_export["events"],
            "post-restore continuation mutated pre-backup chain prefix",
        )
        cont_tip = cont_export["events"][-1]
        self.assertEqual(cont_tip["seq"], source_head_seq + 1)
        self.assertEqual(
            base64.b64decode(cont_tip["prev_hash"]),
            bytes(source_head_raw),
        )
        cont_head_arg = f"{cont_head_seq}:{bytes(cont_head_raw).hex()}"
        return cont_export_path, cont_head_arg, card_post

    def test_end_to_end_backup_rebuild_destroy_and_zero_producer_cli_verify(self):
        workdir = Path(tempfile.mkdtemp(prefix="libration-erd-drill-"))
        self.addCleanup(shutil.rmtree, workdir, True)
        ca_path = Path(self.tsa_dir) / "ca.crt"
        untrusted_ca = Path(self.untrusted_tsa_dir) / "ca.crt"

        # Capture pre-drill cluster fingerprint so we prove zero cluster residue.
        cluster_before = self._cluster_fingerprint()

        # ── LEG 1: Real tenant walk & pre-backup sealed export ──────────────
        ids = self._seed_source_campuses()
        card_1 = ids["card_1"]
        card_2 = ids["card_2"]
        cp_card_1 = ids["cp_card_1"]
        unanchored_card = ids["unanchored_card"]

        source_export = export_card(self.conn, tenant_id=TENANT, card_id=card_1)
        source_export_path = workdir / "source_proof.json"
        write_export(source_export_path, source_export)
        source_export_bytes = source_export_path.read_bytes()
        source_export_sha256 = hashlib.sha256(source_export_bytes).hexdigest()

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state "
                "WHERE tenant_id = %s",
                (TENANT,),
            )
            source_head_seq, source_head_raw = cur.fetchone()
        source_head_hex = bytes(source_head_raw).hex()
        source_head_arg = f"{source_head_seq}:{source_head_hex}"

        self.assertGreaterEqual(len(source_export["events"]), 5)
        self.assertGreaterEqual(len(source_export["checkpoints"]), 3)

        source_snapshot = _snapshot_tenant_tables(self.conn, TENANT)
        for table, rows in source_snapshot.items():
            self.assertGreater(
                len(rows), 0, f"source table spine.{table} is empty — vacuous parity"
            )
        source_unanchored_snapshot = _snapshot_tenant_tables(
            self.conn, UNANCHORED_TENANT
        )
        self.assertEqual(len(source_unanchored_snapshot["events"]), 1)
        self.assertEqual(len(source_unanchored_snapshot["tenants"]), 1)
        self.assertEqual(len(source_unanchored_snapshot["event_staging"]), 1)

        with self.conn.cursor() as cur:
            cur.execute(_RI_CENSUS_COUNT_SQL)
            source_ri_total, source_ri_non_always = cur.fetchone()
            self.assertGreater(
                source_ri_total,
                0,
                "source DB reported zero internal tenant-scoped RI triggers",
            )
            self.assertEqual(
                source_ri_non_always,
                0,
                "source DB has non-ENABLE-ALWAYS internal tenant-scoped RI triggers",
            )
            cur.execute(_USER_TRIGGERS_CATALOG_SQL)
            source_user_triggers = cur.fetchall()
            source_always_user_triggers = [
                t for t in source_user_triggers if t[3] == "A"
            ]
            self.assertGreaterEqual(
                len(source_always_user_triggers),
                50,
                f"expected >= 50 user ENABLE ALWAYS triggers across migrations, "
                f"got {len(source_always_user_triggers)}",
            )
            cur.execute(_RLS_CATALOG_SQL)
            source_rls_catalog = cur.fetchall()
            source_force_rls = {
                (sch, tbl): (rls, force)
                for sch, tbl, rls, force in source_rls_catalog
            }
            for tbl, _pk in _TENANT_PARITY_TABLES:
                self.assertEqual(
                    source_force_rls.get(("spine", tbl)),
                    (True, True),
                    f"source spine.{tbl} lacks ENABLE + FORCE RLS",
                )
            cur.execute(_POLICIES_CATALOG_SQL)
            source_policies = cur.fetchall()
            self.assertGreaterEqual(
                len(source_policies),
                50,
                f"expected >= 50 RLS policies in pg_policies, got "
                f"{len(source_policies)}",
            )
            cur.execute(_SPINE_ROLES_SQL)
            source_roles = cur.fetchall()
            self.assertEqual(
                tuple(r[0] for r in source_roles),
                _EXPECTED_SPINE_ROLES,
                f"unexpected spine_% roles on source cluster: {source_roles}",
            )
            cur.execute(_SPINE_ROLE_MEMBERS_SQL)
            source_members = cur.fetchall()
            cur.execute(_SPINE_TABLE_GRANTS_SQL)
            source_grants = cur.fetchall()
            self.assertGreater(len(source_grants), 0)
            cur.execute(_SEQUENCES_SQL)
            source_sequences = cur.fetchall()
        source_seq_map = {
            (sch, name): last_val for sch, name, last_val in source_sequences
        }
        self.assertIn(("spine", "event_staging_staging_seq_seq"), source_seq_map)
        self.assertGreaterEqual(
            source_seq_map[("spine", "event_staging_staging_seq_seq")], 6
        )

        # ── LEG 2: Real pg_dump (-Fc) -> host file -> pg_restore into clean DB
        dump_res = db_util._run(
            "docker",
            "exec",
            db_util.CONTAINER,
            "pg_dump",
            "-U",
            "postgres",
            "-Fc",
            "postgres",
        )
        self.assertEqual(
            dump_res.returncode,
            0,
            f"pg_dump failed: {dump_res.stderr.decode(errors='replace')}",
        )
        dump_bytes = dump_res.stdout
        self.assertTrue(
            dump_bytes.startswith(b"PGDMP"),
            "pg_dump -Fc output did not begin with PostgreSQL PGDMP archive header",
        )
        dump_path = workdir / "spine_backup.dump"
        dump_path.write_bytes(dump_bytes)

        self._create_clean_database(REBUILD_DB)
        restore_res = db_util._run(
            "docker",
            "exec",
            "-i",
            db_util.CONTAINER,
            "pg_restore",
            "-U",
            "postgres",
            "-d",
            REBUILD_DB,
            "--exit-on-error",
            stdin=dump_path.read_bytes(),
        )
        self.assertEqual(
            restore_res.returncode,
            0,
            f"pg_restore into {REBUILD_DB} failed: "
            f"{restore_res.stderr.decode(errors='replace')}",
        )

        # ── LEG 3: Rebuilt DB parity, immutability, re-export & refusals ────
        rebuilt_dsn = psycopg.conninfo.make_conninfo(db_util.DSN, dbname=REBUILD_DB)
        rebuilt_export_path = workdir / "rebuilt_proof.json"

        # Probe immutability BEFORE running harden_graph_ri() to prove named
        # ENABLE ALWAYS triggers survive pg_dump/pg_restore natively.
        self._assert_immutability_live_after_restore(rebuilt_dsn)

        with psycopg.connect(rebuilt_dsn, autocommit=True) as rebuilt_conn:
            with rebuilt_conn.cursor() as cur:
                cur.execute("SELECT current_database()")
                self.assertEqual(cur.fetchone()[0], REBUILD_DB)
                # Full user trigger catalog parity (NOT tgisinternal, including
                # EVERY tgenabled = 'A' ENABLE ALWAYS trigger across all 156
                # migrations) checked BEFORE harden_graph_ri() to prove native
                # pg_dump/pg_restore survival.
                cur.execute(_USER_TRIGGERS_CATALOG_SQL)
                rebuilt_user_triggers_pre = cur.fetchall()
                self.assertEqual(
                    rebuilt_user_triggers_pre,
                    source_user_triggers,
                    "user triggers (including ENABLE ALWAYS) diverged across restore",
                )
                # Full RLS & policy catalog parity across all spine/intake_meta tables.
                cur.execute(_RLS_CATALOG_SQL)
                self.assertEqual(
                    cur.fetchall(),
                    source_rls_catalog,
                    "pg_class relrowsecurity/relforcerowsecurity diverged after restore",
                )
                cur.execute(_POLICIES_CATALOG_SQL)
                self.assertEqual(
                    cur.fetchall(),
                    source_policies,
                    "pg_catalog.pg_policies diverged after restore",
                )
                # Explicit post-restore RI hardening per migration 0129, with
                # non-vacuous total-trigger parity against the source DB.
                cur.execute("SELECT spine.harden_graph_ri()")
                cur.execute(_RI_CENSUS_COUNT_SQL)
                rebuilt_ri_total, rebuilt_ri_non_always = cur.fetchone()
                self.assertEqual(
                    (rebuilt_ri_total, rebuilt_ri_non_always),
                    (source_ri_total, 0),
                    "post-restore internal tenant-scoped RI triggers diverged "
                    "from source total or left non-ENABLE-ALWAYS triggers",
                )
                cur.execute(_USER_TRIGGERS_CATALOG_SQL)
                self.assertEqual(
                    cur.fetchall(),
                    source_user_triggers,
                    "user triggers changed unexpectedly after harden_graph_ri()",
                )
                cur.execute(_SEQUENCES_SQL)
                rebuilt_sequences = cur.fetchall()
                self.assertEqual(
                    rebuilt_sequences,
                    source_sequences,
                    "pg_catalog.pg_sequences last_value diverged across restore",
                )
                rebuilt_seq_map = {
                    (sch, name): last_val for sch, name, last_val in rebuilt_sequences
                }
                self.assertGreaterEqual(
                    rebuilt_seq_map[("spine", "event_staging_staging_seq_seq")],
                    6,
                    "event_staging_staging_seq_seq last_value regressed on restore",
                )

            rebuilt_snapshot = _snapshot_tenant_tables(rebuilt_conn, TENANT)
            self.assertEqual(
                rebuilt_snapshot,
                source_snapshot,
                "rebuilt database diverged from source database across tenant tables",
            )
            rebuilt_unanchored_snapshot = _snapshot_tenant_tables(
                rebuilt_conn, UNANCHORED_TENANT
            )
            self.assertEqual(
                rebuilt_unanchored_snapshot, source_unanchored_snapshot
            )

            with rebuilt_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))
                cur.execute(
                    "SELECT head_seq, head_hash FROM spine.chain_state "
                    "WHERE tenant_id = %s",
                    (TENANT,),
                )
                rebuilt_head_seq, rebuilt_head_raw = cur.fetchone()
            rebuilt_head_arg = f"{rebuilt_head_seq}:{bytes(rebuilt_head_raw).hex()}"
            self.assertEqual(rebuilt_head_arg, source_head_arg)

            rebuilt_export = export_card(
                rebuilt_conn, tenant_id=TENANT, card_id=card_1
            )
            write_export(rebuilt_export_path, rebuilt_export)
            rebuilt_export_bytes = rebuilt_export_path.read_bytes()
            rebuilt_export_sha256 = hashlib.sha256(rebuilt_export_bytes).hexdigest()

            self.assertEqual(
                rebuilt_export_sha256,
                source_export_sha256,
                "re-exported proof SHA-256 changed across backup/restore",
            )
            self.assertEqual(
                rebuilt_export_bytes,
                source_export_bytes,
                "re-exported proof bytes differ from pre-backup export",
            )
            self.assertEqual(
                [e["row_hash"] for e in rebuilt_export["events"]],
                [e["row_hash"] for e in source_export["events"]],
            )
            self.assertEqual(
                [c["root_hash"] for c in rebuilt_export["checkpoints"]],
                [c["root_hash"] for c in source_export["checkpoints"]],
            )

            # Negative control 5 (on rebuilt DB): unanchored campus MUST refuse.
            with rebuilt_conn.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (UNANCHORED_TENANT,),
                )
            with self.assertRaises(ValueError) as unanchored_exc:
                export_card(
                    rebuilt_conn,
                    tenant_id=UNANCHORED_TENANT,
                    card_id=unanchored_card,
                )
            self.assertIn("no checkpoint", str(unanchored_exc.exception))

            # Also refuse an eventless card id in the anchored campus.
            with rebuilt_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))
            with self.assertRaises(ValueError) as missing_exc:
                export_card(
                    rebuilt_conn,
                    tenant_id=TENANT,
                    card_id="00000000-0000-4000-8000-0000000099e4",
                )
            self.assertIn("no events", str(missing_exc.exception))

        # Prove multi-tenant FORCE RLS isolation & sealed export under the real
        # NOSUPERUSER NOBYPASSRLS `spine_app` role on the rebuilt database.
        self._assert_spine_app_rls_and_export(
            rebuilt_dsn,
            workdir=workdir,
            card_1=card_1,
            unanchored_card=unanchored_card,
            expected_tenant_events=len(source_snapshot["events"]),
            expected_export_bytes=source_export_bytes,
            expected_export_sha256=source_export_sha256,
        )

        # Prove `spine_console_reader` views (`console.queue`,
        # `console.card_evidence`, `console.intake_backlog`) and base-table
        # `REVOKE ALL` shield survive backup/restore.
        self._assert_console_reader_views_after_restore(
            rebuilt_dsn,
            card_1=card_1,
            card_2=card_2,
            unanchored_card=unanchored_card,
        )

        # Prove `pg_dumpall --globals-only` captures all platform roles/grants
        # and replays cleanly to exact `pg_roles` + `pg_auth_members` parity.
        self._assert_globals_dump_and_role_parity(
            rebuilt_dsn,
            workdir=workdir,
            source_roles=source_roles,
            source_members=source_members,
            source_grants=source_grants,
        )

        # Post-restore live continuation leg (before dropping REBUILD_DB):
        # intake_report -> fold_staging (seq == source_head_seq + 1,
        # prev_hash == source_head_hash) -> checkpoint_card ->
        # checkpoint_tenant -> export_card.
        cont_export_path, cont_head_arg, card_post = (
            self._run_post_restore_continuation_leg(
                rebuilt_dsn,
                workdir=workdir,
                source_head_seq=source_head_seq,
                source_head_raw=bytes(source_head_raw),
                source_export=source_export,
                pre_staging_seq=rebuilt_seq_map[
                    ("spine", "event_staging_staging_seq_seq")
                ],
            )
        )

        # ── LEG 4: Destroy rebuilt DB, verify with zero-producer CLI ────────
        self._drop_database(REBUILD_DB)
        with psycopg.connect(db_util._ADMIN_DSN, autocommit=True) as admin:
            remaining = admin.execute(
                "SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s",
                (REBUILD_DB,),
            ).fetchall()
        self.assertEqual(remaining, [], f"{REBUILD_DB} survived drop before CLI verify")
        with self.assertRaises(psycopg.OperationalError):
            with psycopg.connect(rebuilt_dsn, connect_timeout=5):
                pass

        # Verify rebuilt export via standalone CLI with ZERO DB and ZERO producer
        # imports (`python -I`, `PYTHONPATH` unset, `cwd` in temp workdir).
        verdict = _run_published_verifier(
            rebuilt_export_path,
            ca_path=ca_path,
            head_arg=rebuilt_head_arg,
            cwd=workdir,
        )
        self.assertEqual(
            verdict.returncode,
            0,
            f"published CLI rejected rebuilt export: {verdict.stdout}{verdict.stderr}",
        )
        self.assertTrue(verdict.stdout.startswith("GREEN:"), verdict.stdout)
        self.assertIn("head pinned and reached", verdict.stdout)
        self.assertIn(f"anchored: card {card_1}", verdict.stdout)
        self.assertIn(f"anchored: card {card_2}", verdict.stdout)
        self.assertIn("anchored: tenant chain", verdict.stdout)

        # Also verify the extended post-restore continuation export via the
        # standalone CLI with REBUILD_DB completely destroyed.
        cont_verdict = _run_published_verifier(
            cont_export_path,
            ca_path=ca_path,
            head_arg=cont_head_arg,
            cwd=workdir,
        )
        self.assertEqual(
            cont_verdict.returncode,
            0,
            f"published CLI rejected post-restore continuation export: "
            f"{cont_verdict.stdout}{cont_verdict.stderr}",
        )
        self.assertTrue(
            cont_verdict.stdout.startswith("GREEN:"), cont_verdict.stdout
        )
        self.assertIn("head pinned and reached", cont_verdict.stdout)
        self.assertIn(f"anchored: card {card_1}", cont_verdict.stdout)
        self.assertIn(f"anchored: card {card_2}", cont_verdict.stdout)
        self.assertIn(f"anchored: card {card_post}", cont_verdict.stdout)
        self.assertIn("anchored: tenant chain", cont_verdict.stdout)

        # ── LEG 5: Fail-closed negative controls ────────────────────────────
        # 5.1: 1-byte tamper in exported event payload -> RED [canonical].
        tampered_payload = json.loads(rebuilt_export_path.read_text(encoding="utf-8"))
        _tamper_one_payload_byte(tampered_payload)
        p_payload = workdir / "tampered_payload.json"
        p_payload.write_text(json.dumps(tampered_payload), encoding="utf-8")
        r_payload = _run_published_verifier(
            p_payload, ca_path=ca_path, head_arg=rebuilt_head_arg, cwd=workdir
        )
        self.assertEqual(r_payload.returncode, 1, r_payload.stdout + r_payload.stderr)
        self.assertIn("RED [canonical]", r_payload.stdout)

        # 5.2a: Tampered Merkle root on card_1's checkpoint -> RED [merkle].
        tampered_root = json.loads(rebuilt_export_path.read_text(encoding="utf-8"))
        [cp1_root] = [
            c for c in tampered_root["checkpoints"] if c["checkpoint_id"] == cp_card_1
        ]
        cp1_root["root_hash"] = _flip_first_b64_byte(cp1_root["root_hash"])
        p_root = workdir / "tampered_merkle_root.json"
        p_root.write_text(json.dumps(tampered_root), encoding="utf-8")
        r_root = _run_published_verifier(
            p_root, ca_path=ca_path, head_arg=rebuilt_head_arg, cwd=workdir
        )
        self.assertEqual(r_root.returncode, 1, r_root.stdout + r_root.stderr)
        self.assertIn("RED [merkle]", r_root.stdout)

        # 5.2b: Tampered RFC-3161 anchor token (valid token over forged digest)
        # on card_1's checkpoint -> RED [timestamp].
        tampered_sig = json.loads(rebuilt_export_path.read_text(encoding="utf-8"))
        [cp1_sig] = [
            c for c in tampered_sig["checkpoints"] if c["checkpoint_id"] == cp_card_1
        ]
        forged_token = local_tsa_signer(self.tsa_dir)(
            make_query(hashlib.sha256(b"forged-rebuild-drill-history").digest())
        )
        cp1_sig["tsa1_ref"] = base64.b64encode(forged_token).decode("ascii")
        p_sig = workdir / "tampered_anchor_sig.json"
        p_sig.write_text(json.dumps(tampered_sig), encoding="utf-8")
        r_sig = _run_published_verifier(
            p_sig, ca_path=ca_path, head_arg=rebuilt_head_arg, cwd=workdir
        )
        self.assertEqual(r_sig.returncode, 1, r_sig.stdout + r_sig.stderr)
        self.assertIn("RED [timestamp]", r_sig.stdout)

        # 5.3: Untrusted CA certificate -> RED [timestamp].
        r_ca = _run_published_verifier(
            rebuilt_export_path,
            ca_path=untrusted_ca,
            head_arg=rebuilt_head_arg,
            cwd=workdir,
        )
        self.assertEqual(r_ca.returncode, 1, r_ca.stdout + r_ca.stderr)
        self.assertIn("RED [timestamp]", r_ca.stdout)

        # 5.4: Mismatched pinned chain head (seq ahead + flipped head hash) ->
        # RED [truncation].
        r_head_seq = _run_published_verifier(
            rebuilt_export_path,
            ca_path=ca_path,
            head_arg=f"{source_head_seq + 1}:{source_head_hex}",
            cwd=workdir,
        )
        self.assertEqual(
            r_head_seq.returncode, 1, r_head_seq.stdout + r_head_seq.stderr
        )
        self.assertIn("RED [truncation]", r_head_seq.stdout)

        r_head_hash = _run_published_verifier(
            rebuilt_export_path,
            ca_path=ca_path,
            head_arg=f"{source_head_seq}:{_flip_first_hex_byte(source_head_hex)}",
            cwd=workdir,
        )
        self.assertEqual(
            r_head_hash.returncode, 1, r_head_hash.stdout + r_head_hash.stderr
        )
        self.assertIn("RED [truncation]", r_head_hash.stdout)

        # 5.6: Corrupted and truncated backups MUST fail pg_restore loudly.
        self._create_clean_database(CORRUPT_DB)
        corrupt_res = db_util._run(
            "docker",
            "exec",
            "-i",
            db_util.CONTAINER,
            "pg_restore",
            "-U",
            "postgres",
            "-d",
            CORRUPT_DB,
            "--exit-on-error",
            stdin=b"NOT-A-PG-CUSTOM-ARCHIVE" + dump_bytes[23:512],
        )
        corrupt_stderr = corrupt_res.stderr.decode(errors="replace")
        self.assertNotEqual(
            corrupt_res.returncode,
            0,
            "corrupted backup unexpectedly succeeded in pg_restore",
        )
        self.assertIn(
            "pg_restore: error:",
            corrupt_stderr,
            f"corrupted backup failed without pg_restore diagnostic: {corrupt_stderr}",
        )

        truncated_res = db_util._run(
            "docker",
            "exec",
            "-i",
            db_util.CONTAINER,
            "pg_restore",
            "-U",
            "postgres",
            "-d",
            CORRUPT_DB,
            "--exit-on-error",
            stdin=dump_bytes[: len(dump_bytes) // 2],
        )
        truncated_stderr = truncated_res.stderr.decode(errors="replace")
        self.assertNotEqual(
            truncated_res.returncode,
            0,
            "truncated backup unexpectedly succeeded in pg_restore",
        )
        self.assertIn(
            "pg_restore: error:",
            truncated_stderr,
            f"truncated backup failed without pg_restore diagnostic: {truncated_stderr}",
        )

        # Clean up temporary corrupt-probe database and verify zero cluster drift.
        self._drop_database(CORRUPT_DB)
        self.assertEqual(
            self._cluster_fingerprint(),
            cluster_before,
            "drill mutated cluster-level state tracked by db_util._CLUSTER",
        )


if __name__ == "__main__":
    unittest.main()
