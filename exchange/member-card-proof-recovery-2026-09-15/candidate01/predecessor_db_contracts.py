"""Prepared actual-PostgreSQL tests; no execution on import.

The reviewed root harness selects all imports and creates worker 4334 only.
Every event is an explicitly staged fictional fixture, folded by the actual
public fold. This does not exercise a report or member-read API producer.
"""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import uuid4

import psycopg
from independent_contract_tests import LocalTSA
from packages.spine.store import anchor, fold
from packages.spine.proof import export as proof_export
from packages.spine.proof import verify as proof_verify


_CONFIG = None
FORMAT = "libration-proof-with-tenant-head-v1"


def configure(*, admin_dsn, app_dsn, openssl_path, scratch_root):
    """Explicit isolated target only; never discover environment or a DB."""
    global _CONFIG
    for dsn, user in [(admin_dsn, "postgres"), (app_dsn, "proof_candidate")]:
        parsed = urlparse(dsn)
        if (parsed.scheme not in {"postgres", "postgresql"}
                or parsed.hostname != "127.0.0.1" or parsed.port != 9835
                or parsed.username != user or parsed.path != "/postgres"
                or parsed.fragment
                or any(key != "connect_timeout" or value != "3"
                       for key, value in parse_qsl(parsed.query, keep_blank_values=True))):
            raise ValueError("Use only root's worker 4334, port 9835, named-role fixture")
    executable, scratch = Path(openssl_path), Path(scratch_root)
    if not executable.is_absolute() or not scratch.is_absolute() or not scratch.is_dir():
        raise ValueError("Root must provide the exact OpenSSL and existing owned scratch")
    _CONFIG = admin_dsn, app_dsn, executable, scratch


def set_tenant(conn, tenant):
    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))


class AppendAfterEventFetch:
    """Instrumentation: real SELECT/fetchall, then a real committed append.

    No query result is invented or altered. Only the pause boundary is imposed:
    second connections commit before the export reads subsequent proof tables.
    """
    def __init__(self, connection, after_fetch):
        self.connection, self.after_fetch = connection, after_fetch
        self.calls = 0

    def cursor(self):
        owner, cursor = self, self.connection.cursor()

        class WrappedCursor:
            pending = False

            def __enter__(self):
                cursor.__enter__()
                return self

            def __exit__(self, *args):
                return cursor.__exit__(*args)

            def execute(self, query, parameters=None):
                cursor.execute(query, parameters)
                normalized = " ".join(query.split())
                self.pending = (normalized.startswith("SELECT event_id, tenant_id, seq,")
                                and "FROM spine.events WHERE tenant_id" in normalized)
                return self

            def fetchone(self):
                return cursor.fetchone()

            def fetchall(self):
                rows = cursor.fetchall()
                if self.pending:
                    self.pending = False
                    owner.calls += 1
                    if owner.calls != 1:
                        raise AssertionError("Expected one complete event-snapshot read")
                    owner.after_fetch()
                return rows

        return WrappedCursor()


class PostgreSQLProofContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError("Use the separately reviewed owned-PG harness")
        cls.admin_dsn, cls.app_dsn, executable, scratch = _CONFIG
        cls.temporary = tempfile.TemporaryDirectory(prefix="independent-proof-db-", dir=scratch)
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.directory = Path(cls.temporary.name)
        cls.tsa = LocalTSA(cls.directory / "tsa", executable)
        # The root harness fixes PATH for these actual producer/verifier calls.
        cls.sign = staticmethod(anchor.local_tsa_signer(str(cls.tsa.directory)))

    def setUp(self):
        self.tenant, self.actor = str(uuid4()), str(uuid4())
        self.admin = self.connect(self.admin_dsn, self.tenant)
        self.addCleanup(self.admin.close)
        self.create_tenant(self.admin, self.tenant)
        self.app = self.connect(self.app_dsn, self.tenant)
        self.addCleanup(self.app.close)
        self.assertEqual(self.app.execute(
            "SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user"
        ).fetchone(), ("proof_candidate", False, False))
        self.serial = 0

    def connect(self, dsn, tenant):
        conn = psycopg.connect(dsn, autocommit=True, connect_timeout=3)
        try:
            conn.execute("SET statement_timeout='8s'")
            conn.execute("SET lock_timeout='3s'")
            set_tenant(conn, tenant)
            return conn
        except BaseException:
            conn.close()
            raise

    def create_tenant(self, conn, tenant):
        set_tenant(conn, tenant)
        conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                     "VALUES(%s,%s,'Fictional independent proof campus',true)",
                     (tenant, "fictional-proof-" + tenant))

    def card(self, conn=None, tenant=None):
        conn, tenant = conn or self.admin, tenant or self.tenant
        return str(conn.execute("INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'triaged') "
                                "RETURNING card_id", (tenant,)).fetchone()[0])

    def stage(self, *, card=None, conn=None, tenant=None):
        conn, tenant = conn or self.admin, tenant or self.tenant
        actor = {"type": "human", "ref": self.actor}
        if card is None:
            literal = "access.member_view"
            payload = {"_actor": actor,
                       "scope": {"kind": "member_record", "member_ref": self.actor},
                       "view_kind": "reports", "object_refs": [],
                       "pagination_cutoff": "2026-09-15T00:00:00+00:00",
                       "read_started_at": "2026-09-15T00:00:01+00:00"}
        else:
            literal = "report.received"
            payload = {"_actor": actor, "source": "fictional-proof-fixture"}
        conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) "
                     "VALUES(%s,%s,%s,%s)", (tenant, card, literal, json.dumps(payload)))

    def seal(self, expected=1, *, conn=None, tenant=None):
        result = fold.fold_staging(conn or self.admin, tenant_id=tenant or self.tenant)
        self.assertEqual(result, {"sealed": expected, "quarantined": 0})

    def head(self, conn=None, tenant=None):
        row = (conn or self.admin).execute(
            "SELECT head_seq,head_hash FROM spine.chain_state WHERE tenant_id=%s",
            (tenant or self.tenant,)).fetchone()
        return {"seq": row[0], "row_hash": bytes(row[1])}

    def checkpoint(self, conn=None, tenant=None):
        return anchor.checkpoint_tenant(conn or self.app, tenant_id=tenant or self.tenant, sign=self.sign, trusted_ca_pem=self.tsa.ca_pem)

    def roundtrip(self, encoded, *, expected_head=None):
        self.serial += 1
        path = self.directory / f"{self._testMethodName}-{self.serial}.json"
        proof_export.write_export(path, encoded)
        loaded = proof_export.read_export(path)
        verdict = proof_verify.verify_export(loaded, trusted_ca_pem=self.tsa.ca_pem,
                                              expected_head=expected_head)
        return loaded, verdict

    def assert_sql_refused(self, conn, statement, parameters=(), *, sqlstate):
        # An unexpected success is rolled back with the outer transaction,
        # including TRUNCATE; a failed probe cannot poison later evidence.
        with conn.transaction():
            caught = None
            try:
                with conn.transaction():
                    conn.execute(statement, parameters)
            except psycopg.Error as exc:
                caught = exc
            self.assertIsNotNone(caught, "The prohibited SQL operation succeeded")
            self.assertEqual(caught.sqlstate, sqlstate)

    def checkpoint_row(self, conn=None, tenant=None, checkpoint_id=None):
        statement = ("SELECT checkpoint_id,version,tenant_id,head_seq,head_hash,tsa1_ref "
                     "FROM spine.tenant_checkpoints WHERE tenant_id=%s")
        parameters = [tenant or self.tenant]
        if checkpoint_id is not None:
            statement += " AND checkpoint_id=%s"
            parameters.append(checkpoint_id)
        row = (conn or self.admin).execute(
            statement + " ORDER BY issued_at,checkpoint_id", parameters).fetchone()
        return row

    def test_system_only_fold_checkpoint_export_roundtrip_verifies(self):
        self.stage()
        self.seal()
        observed = self.admin.execute("SELECT card_id,literal,actor_type,actor_ref,payload "
                                      "FROM spine.events WHERE tenant_id=%s", (self.tenant,)).fetchone()
        self.assertEqual(observed[:4], (None, "access.member_view", "human", self.actor))
        self.assertEqual(observed[4]["scope"], {"kind": "member_record", "member_ref": self.actor})
        self.assertNotIn("_actor", observed[4])
        self.checkpoint()
        encoded = proof_export.export_tenant(self.app, tenant_id=self.tenant)
        self.assertEqual(encoded["format"], FORMAT)
        self.assertEqual(encoded["checkpoints"], [])
        loaded, verdict = self.roundtrip(encoded, expected_head=self.head())
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertEqual(len(loaded["events"]), 1)
        self.assertIsInstance(loaded["tenant_checkpoints"][0]["head_hash"], bytes)

    def test_mixed_chain_needs_card_anchor_as_well_as_tenant_anchor(self):
        card = self.card()
        self.stage(card=card)
        self.stage()
        self.seal(2)
        self.checkpoint()
        encoded = proof_export.export_card(self.app, tenant_id=self.tenant, card_id=card)
        self.assertEqual(encoded["format"], FORMAT)
        _, missing = self.roundtrip(encoded, expected_head=self.head())
        self.assertFalse(missing.ok)
        self.assertEqual(missing.failed_layer, "merkle")
        anchor.checkpoint_card(self.admin, tenant_id=self.tenant, card_id=card, sign=self.sign)
        loaded, verdict = self.roundtrip(proof_export.export_card(
            self.app, tenant_id=self.tenant, card_id=card), expected_head=self.head())
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertEqual([event["card_id"] for event in loaded["events"]], [card, None])

    def test_card_only_legacy_and_explicit_tenant_exports_remain_distinct(self):
        card = self.card()
        self.stage(card=card)
        self.seal()
        anchor.checkpoint_card(self.admin, tenant_id=self.tenant, card_id=card, sign=self.sign)
        encoded = proof_export.export_card(self.app, tenant_id=self.tenant, card_id=card)
        self.assertNotIn("format", encoded)
        self.assertNotIn("tenant_checkpoints", encoded)
        self.assertTrue(self.roundtrip(encoded, expected_head=self.head())[1].ok)
        with self.assertRaisesRegex(ValueError, "no matching timestamp"):
            proof_export.export_tenant(self.app, tenant_id=self.tenant)
        self.checkpoint()
        encoded = proof_export.export_tenant(self.app, tenant_id=self.tenant)
        self.assertEqual(encoded["format"], FORMAT)
        self.assertTrue(self.roundtrip(encoded, expected_head=self.head())[1].ok)

    def test_new_append_refuses_export_until_its_exact_head_is_checkpointed(self):
        self.stage()
        self.seal()
        old_id = self.checkpoint()
        old_row = self.checkpoint_row(checkpoint_id=old_id)
        self.stage()
        self.seal()
        with self.assertRaisesRegex(ValueError, "no matching timestamp"):
            proof_export.export_tenant(self.app, tenant_id=self.tenant)
        new_id = self.checkpoint()
        self.assertNotEqual(old_id, new_id)
        self.assertEqual(self.checkpoint_row(checkpoint_id=old_id), old_row)
        self.assertEqual(self.app.execute("SELECT count(*) FROM spine.tenant_checkpoints "
                                         "WHERE tenant_id=%s", (self.tenant,)).fetchone()[0], 2)
        loaded, verdict = self.roundtrip(proof_export.export_tenant(
            self.app, tenant_id=self.tenant), expected_head=self.head())
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertEqual(len(loaded["events"]), 2)

    def test_export_keeps_captured_prefix_when_second_connections_append_and_anchor(self):
        card = self.card()
        self.stage(card=card)
        self.stage()
        self.seal(2)
        anchor.checkpoint_card(self.admin, tenant_id=self.tenant, card_id=card, sign=self.sign)
        self.checkpoint()
        old_head = self.head()

        def append_and_anchor():
            with self.connect(self.admin_dsn, self.tenant) as writer:
                self.stage(card=card, conn=writer)
                self.stage(conn=writer)
                self.seal(2, conn=writer)
                anchor.checkpoint_card(writer, tenant_id=self.tenant, card_id=card, sign=self.sign)
            with self.connect(self.app_dsn, self.tenant) as checkpointer:
                self.checkpoint(conn=checkpointer)

        observed = AppendAfterEventFetch(self.app, append_and_anchor)
        encoded = proof_export.export_tenant(observed, tenant_id=self.tenant)
        self.assertEqual(observed.calls, 1)
        new_head = self.head()
        self.assertEqual((old_head["seq"], new_head["seq"]), (2, 4))
        loaded, verdict = self.roundtrip(encoded, expected_head=old_head)
        self.assertTrue(verdict.ok, verdict.detail)
        self.assertEqual([event["seq"] for event in loaded["events"]], [1, 2])
        self.assertEqual(len(loaded["card_merkle"]), 1)
        self.assertTrue(all(cp["seq_to"] <= 2 for cp in loaded["checkpoints"]))
        self.assertTrue(all(cp["head_seq"] == 2 for cp in loaded["tenant_checkpoints"]))
        self.assertFalse(proof_verify.verify_export(
            loaded, trusted_ca_pem=self.tsa.ca_pem, expected_head=new_head).ok)

    def test_missing_or_wrong_context_refuses_even_for_admin(self):
        self.stage()
        self.seal()
        self.checkpoint()
        for conn in [self.admin, self.app]:
            for context in ["", str(uuid4())]:
                with self.subTest(role="admin" if conn is self.admin else "app", context_unset=not context):
                    set_tenant(conn, context)
                    with self.assertRaises(ValueError):
                        anchor.checkpoint_tenant(conn, tenant_id=self.tenant, sign=self.sign, trusted_ca_pem=self.tsa.ca_pem)
                    with self.assertRaises(ValueError):
                        proof_export.export_tenant(conn, tenant_id=self.tenant)
                    set_tenant(conn, self.tenant)
        self.assertEqual(self.admin.execute("SELECT count(*) FROM spine.tenant_checkpoints "
                                           "WHERE tenant_id=%s", (self.tenant,)).fetchone()[0], 1)

    def test_nonsuperuser_rls_hides_other_tenant_and_refuses_cross_tenant_insert(self):
        self.stage()
        self.seal()
        self.checkpoint()
        other = str(uuid4())
        with self.connect(self.admin_dsn, other) as writer:
            self.create_tenant(writer, other)
            self.stage(conn=writer, tenant=other)
            self.seal(conn=writer, tenant=other)
        with self.connect(self.app_dsn, other) as checkpointer:
            self.checkpoint(conn=checkpointer, tenant=other)
        foreign = self.checkpoint_row(tenant=other)
        self.assertEqual({str(r[0]) for r in self.app.execute(
            "SELECT tenant_id FROM spine.tenant_checkpoints").fetchall()}, {self.tenant})
        self.assert_sql_refused(self.app,
            "INSERT INTO spine.tenant_checkpoints(tenant_id,head_seq,head_hash,tsa1_ref) VALUES(%s,%s,%s,%s)",
            (other, foreign[3], bytes(foreign[4]), foreign[5]), sqlstate="42501")
        set_tenant(self.app, "")
        self.assertEqual(self.app.execute("SELECT count(*) FROM spine.tenant_checkpoints").fetchone()[0], 0)
        set_tenant(self.app, self.tenant)

    def test_application_mutation_privileges_do_not_bypass_insert_only_trigger(self):
        self.stage()
        self.seal()
        self.checkpoint()
        before = self.checkpoint_row()
        for privilege in ["SELECT", "INSERT", "UPDATE", "DELETE", "TRUNCATE"]:
            self.assertTrue(self.app.execute(
                "SELECT has_table_privilege(current_user,'spine.tenant_checkpoints',%s)",
                (privilege,)).fetchone()[0], privilege)
        for statement, params in [
            ("UPDATE spine.tenant_checkpoints SET version=version WHERE tenant_id=%s", (self.tenant,)),
            ("DELETE FROM spine.tenant_checkpoints WHERE tenant_id=%s", (self.tenant,)),
            ("TRUNCATE spine.tenant_checkpoints", ()),
        ]:
            with self.subTest(statement=statement):
                self.assert_sql_refused(self.app, statement, params, sqlstate="P0001")
                self.assertEqual(self.checkpoint_row(), before)

    def test_admin_replica_mode_still_cannot_mutate_checkpoint_table(self):
        self.stage()
        self.seal()
        self.checkpoint()
        before = self.checkpoint_row()
        with self.admin.transaction():
            self.admin.execute("SET LOCAL session_replication_role='replica'")
            self.assertEqual(self.admin.execute("SHOW session_replication_role").fetchone()[0], "replica")
            for statement, params in [
                ("UPDATE spine.tenant_checkpoints SET version=version WHERE tenant_id=%s", (self.tenant,)),
                ("DELETE FROM spine.tenant_checkpoints WHERE tenant_id=%s", (self.tenant,)),
                ("TRUNCATE spine.tenant_checkpoints", ()),
            ]:
                with self.subTest(statement=statement):
                    self.assert_sql_refused(self.admin, statement, params, sqlstate="P0001")
            self.assertEqual(self.checkpoint_row(), before)

    def test_schema_rejects_nulls_invalid_shape_and_foreign_tenant_sequence(self):
        self.stage()
        self.seal()
        self.checkpoint()
        row = self.checkpoint_row()
        valid = [self.tenant, 1, 1, bytes(row[4]), row[5]]
        statement = ("INSERT INTO spine.tenant_checkpoints(tenant_id,version,head_seq,head_hash,tsa1_ref) "
                     "VALUES(%s,%s,%s,%s,%s)")
        cases = [(index, None, "23502") for index in range(5)] + [
            (1, 2, "23514"), (2, 0, "23514"), (3, bytes(31), "23514"), (4, "", "23514")]
        for index, value, code in cases:
            with self.subTest(column=index, sqlstate=code):
                values = list(valid)
                values[index] = value
                self.assert_sql_refused(self.admin, statement, values, sqlstate=code)
        other = str(uuid4())
        with self.connect(self.admin_dsn, other) as writer:
            self.create_tenant(writer, other)
            self.stage(conn=writer, tenant=other)
            self.stage(conn=writer, tenant=other)
            self.seal(2, conn=writer, tenant=other)
        self.assertEqual(self.head(tenant=other)["seq"], 2)
        values = list(valid)
        values[2] = 2  # Exists in another tenant only; composite FK must refuse.
        self.assert_sql_refused(self.admin, statement, values, sqlstate="23503")
        self.assertEqual(self.checkpoint_row(), row)


if __name__ == "__main__":
    raise SystemExit("Prepared only: run through the root-reviewed owned PostgreSQL harness")
