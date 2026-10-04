"""ACT1 T2 static report-only witness; off runtime/activation/person-effect cliffs.
Every native assertion is UNRUN.

A separately reviewed runtime owner supplies one fresh fictional fixture per test
in NotificationActivationStore.fixtures. No discovery, connect, provisioning,
resource deletion or close occurs here. Missing apparatus/API/schema is an ERROR,
never an incumbent behavioral red or a skip. This module judges no send consumer.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
import struct
import time
import unittest
from uuid import UUID, uuid4

CONTRACT_SHA256 = "84573b35949845284d94262165865ad79e0c47cff106d4c91413463391cdb391"
REFUSALS = frozenset(("MISSING_BINDING", "UNAUTHORIZED", "STALE_SOURCE",
    "SCOPE_MISMATCH", "REVOKED", "FROZEN", "CONTEXT_INVALID", "MALFORMED_SOURCE",
    "REPLAY_MISMATCH", "STALE_REVISION", "EXPIRY_REQUIRED", "EXPIRED"))
# Fictional attribution only; no human credential or real authority is represented.
FREEZE_ACTOR = "ACT1-Fixture-Operator"
FREEZE_REASON = "Fictional ACT1 freeze witness; no real activation."
FREEZE_NONACT_UPDATE = (
    "this switch is already where you are putting it: a freeze that moves nothing is not an act, "
    "and this write would have recorded no episode and discarded the reason you gave — "
    "read the state first and write only what moves it")
FREEZE_NONACT_INSERT = (
    "this switch is already where you are putting it: a freeze that moves nothing is not an act, "
    "and this write would have recorded no episode and discarded the reason you gave — "
    "a store with no row is not a store with no state, and the fence already reads a missing "
    "campus row as NOT FROZEN, so a first row seated OPEN moves nothing at all")
FREEZE_DELETE_REFUSAL = (
    "an unfreeze is an UPDATE to false, never a DELETE and never a re-key: the fence reads a "
    "missing campus row as NOT FROZEN and a missing platform row as FROZEN, so dropping either "
    "switch — or moving it to another campus or another policy key, which is the same deletion "
    "wearing an UPDATE — moves the gravest switch in the system with no episode, erases the "
    "human who threw it, and leaves an absence the next arriving row is recorded against")
TABLES = ("global_source_epoch", "campus_control", "notice_bundles", "notice_acts")
DIGESTS = ("tenant_digest", "actor_digest", "notice_digest", "approval_digest",
           "policy_digest", "case_tokens_digest")
HELPERS = ("activation.source_commitments_v1(uuid,uuid,uuid,uuid)",
    "activation.read_notice_authority_v1(uuid,uuid,uuid)",
    "activation.bundle_bytes_v1(activation.notice_bundles)",
    "activation.request_bytes_v1(activation.notice_acts)",
    "activation.act_bytes_v1(activation.notice_acts)")


class UnqualifiedSetup(RuntimeError):
    """Missing owned apparatus or native interface; not a semantic result."""


@dataclass(frozen=True, kw_only=True)
class NativeFixture:
    app: object
    registrar: object
    writer: object
    observer: object
    authority: object                 # actual imported production module
    compose: object                   # actual imported production compose module
    tenant_id: UUID
    notice_id: UUID
    approval_id: UUID
    actor_operator_id: UUID
    card_id: UUID
    case_token_id: UUID
    foreign_tenant_id: UUID
    foreign_notice_id: UUID
    foreign_approval_id: UUID
    foreign_operator_id: UUID
    creator: str                      # frozen actual migration creator
    # Independently owned later-created probes; no creation in this module.
    source_variants: object = None     # exact SourceVariants below for hook matrix
    future_table: str = "activation.act1_future_table_probe"
    future_function: str = "activation.act1_future_function_probe()"
    allowed_function: str = "activation.act1_allowed_reader_probe()"


@dataclass(frozen=True, kw_only=True)
class SourceVariants:
    card_id: UUID
    approval_id: UUID
    template_release: str             # legal alternative with current template ID
    template_id: str                  # legal alternative in current release
    template_slots: dict              # legal different slots, source-owned
    addition_token_id: UUID           # actual issue_token addition_policy row
    other_operator_id: UUID           # different active same-tenant fixture seat
    global_policy_rows: dict          # exact independently captured original rows


def lp(parts):
    return b"".join(struct.pack(">I", len(p)) + p for p in parts)


def u64(value):
    if type(value) is not int or not 0 <= value < 2**64:
        raise ValueError("unsigned integer required")
    return struct.pack(">Q", value)


def optional_uuid(value):
    return b"\x00" if value is None else b"\x01" + value.bytes


def microseconds(value):
    delta = value.astimezone(timezone.utc) - datetime(1970, 1, 1, tzinfo=timezone.utc)
    return (delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds


class NotificationActivationStore(unittest.TestCase):
    fixtures = {}                     # later owned apparatus injects exact instances

    def setUp(self):
        try:
            self.f = self.fixtures[self._testMethodName]
        except KeyError as exc:
            raise UnqualifiedSetup("UNRUN: fresh owned native fixture not supplied") from exc
        if not isinstance(self.f, NativeFixture):
            raise UnqualifiedSetup("wrong native fixture interface")
        f = self.f
        self.connections = (f.app, f.registrar, f.writer, f.observer)
        if len({id(c) for c in self.connections}) != 4:
            raise UnqualifiedSetup("four independent already-open connections required")
        for conn, role in ((f.app, "spine_app"), (f.writer, "spine_app"),
                           (f.registrar, "spine_activation_registrar")):
            if conn.autocommit is not True:
                raise UnqualifiedSetup("IDLE autocommit apparatus required")
            actual = self.one(conn, "SELECT current_user, spine.current_tenant()")
            if actual != (role, f.tenant_id):
                raise UnqualifiedSetup("actual role/trusted tenant differs from fixture")
            self.assertEqual(self.one(conn, "SELECT rolsuper,rolbypassrls,rolcreatedb,"
                "rolcreaterole,rolreplication FROM pg_catalog.pg_roles "
                "WHERE rolname=current_user"), (False,) * 5)
        for value in (f.tenant_id, f.notice_id, f.approval_id, f.actor_operator_id,
                      f.card_id, f.case_token_id, f.foreign_tenant_id,
                      f.foreign_notice_id, f.foreign_approval_id, f.foreign_operator_id):
            if type(value) is not UUID:
                raise UnqualifiedSetup("apparatus IDs must be UUID objects")
        if f.authority.__name__ != "packages.spine.activation.authority":
            raise UnqualifiedSetup("actual authority module must be supplied")
        if f.compose.__name__ != "packages.spine.notify.compose":
            raise UnqualifiedSetup("actual compose module must be supplied")
        for name in ("BundleRequestV1", "ActRequestV1", "CallerContextV1",
                     "WitnessedTenantV1", "ActivationRefusal", "FixtureDecisionV1",
                     "record_fixture_bundle", "apply_fixture_act", "require_notice_authority"):
            if not hasattr(f.authority, name):
                raise UnqualifiedSetup("missing declared product symbol: " + name)
        self.context = f.authority.CallerContextV1(tenant_id=f.tenant_id,
                                                  operator_id=f.actor_operator_id)
        self.assert_fixture_sources()

    def tearDown(self):
        # Test-owned transactions end; external owner retains connection/resource custody.
        for conn in getattr(self, "connections", ()):
            conn.rollback()

    def rows(self, conn, sql, params=()):
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description is not None else []

    def one(self, conn, sql, params=()):
        rows = self.rows(conn, sql, params)
        if len(rows) != 1:
            raise UnqualifiedSetup("expected exactly one native result row")
        return rows[0]

    def sql_error(self, conn, sql, params, state, reason=None):
        self.rows(conn, "BEGIN")
        try:
            self.rows(conn, sql, params)
        except Exception as exc:
            actual = getattr(exc, "sqlstate", None)
            # Only the named native state earns the negative. Missing tables/functions,
            # driver errors, wrong grants and unrelated constraints never satisfy it.
            if actual != state:
                raise
            if state == "P0001":
                self.assertEqual(exc.diag.message_primary, "ACT1 refusal")
                self.assertIn(exc.diag.message_detail, REFUSALS)
            if reason is not None:
                self.assertEqual(exc.diag.message_primary, "ACT1 refusal")
                self.assertEqual(exc.diag.message_detail, reason)
        else:
            self.fail("forbidden statement succeeded")
        finally:
            conn.rollback()

    def assert_fixture_sources(self):
        f = self.f
        self.assertEqual(self.one(f.app, "SELECT synthetic,timezone IS NOT NULL "
            "FROM spine.tenants WHERE tenant_id=%s", (f.tenant_id,)), (True, True))
        self.assertEqual(self.one(f.app, "SELECT timezone FROM spine.tenants WHERE tenant_id=%s",
            (f.tenant_id,)), ("UTC",))
        self.assertEqual(self.one(f.app, "SELECT active,display_name FROM spine.operators "
            "WHERE tenant_id=%s AND operator_id=%s", (f.tenant_id, f.actor_operator_id)),
            (True, "ACT1 Fixture Operator"))
        self.assertEqual(self.one(f.app, "SELECT card_id,approval_id,state,"
            "expiry IS NOT NULL AND expiry>clock_timestamp() FROM spine.notices "
            "WHERE tenant_id=%s AND notice_id=%s", (f.tenant_id, f.notice_id)),
            (f.card_id, f.approval_id, "approved", True))
        rendering, artifact, snapshot = self.one(f.app, "SELECT rendering_hash,artifact,"
            "snapshot_digest FROM spine.approvals WHERE tenant_id=%s AND approval_id=%s",
            (f.tenant_id, f.approval_id))
        # Existing signature semantics, not the new authority canonical encoder.
        self.assertEqual(bytes(rendering), f.compose.artifact_hash(artifact))
        self.assertEqual(self.one(f.app, "SELECT kind,digest,revoked_at FROM "
            "spine.approval_tokens WHERE tenant_id=%s AND token_id=%s",
            (f.tenant_id, f.case_token_id)), ("case", snapshot, None))
        control_rows=self.rows(f.app,"SELECT authority_revision,last_act_id,last_act_digest "
                               "FROM activation.campus_control WHERE tenant_id=%s",(f.tenant_id,))
        if self._testMethodName=="test_missing_owner_provisioned_control_refuses":
            self.assertEqual(control_rows,[])
        else:
            self.assertEqual(control_rows,[(0,None,None)])

    def bundle(self, *, predecessor=None):
        f, a = self.f, self.f.authority
        req = a.build_bundle_request(context=self.context, bundle_id=uuid4(),
            notice_id=f.notice_id, approval_id=f.approval_id,
            supersedes_bundle_id=predecessor)
        return req, a.record_fixture_bundle(f.registrar, self.context, req)

    def act(self, bundle_id, kind, revision, prior=None, request_id=None):
        a, f = self.f.authority, self.f
        req = a.ActRequestV1(tenant_id=f.tenant_id, request_id=request_id or uuid4(),
            act_id=uuid4(), bundle_id=bundle_id, act_kind=kind,
            actor_operator_id=f.actor_operator_id, expected_revision=revision,
            prior_act_id=prior)
        return req, a.apply_fixture_act(f.registrar, self.context, req)

    def live(self):
        req, b = self.bundle()
        _, r = self.act(b.bundle_id, "ratify", 0)
        _, auth = self.act(b.bundle_id, "authorize", 1, r.act_id)
        return req, b, r, auth

    def read(self, expected=None):
        f = self.f
        row = self.one(f.app, "SELECT * FROM activation.read_notice_authority_v1(%s,%s,%s)",
                       (f.tenant_id, f.notice_id, f.approval_id))
        self.assertEqual(len(row), 13)
        if expected is None:
            self.assertIs(row[0], True)
            self.assertIsNone(row[1])
            self.assertEqual(row[2:5], (f.tenant_id, f.notice_id, f.approval_id))
            self.assertEqual(row[11], "fixture_declared")
            self.assertIsNotNone(row[12].tzinfo)
        else:
            expected = {expected} if isinstance(expected, str) else set(expected)
            self.assertLessEqual(expected, REFUSALS)
            self.assertIs(row[0], False)
            self.assertIn(row[1], expected)
            self.assertEqual(row[2:12], (None,) * 10)
            self.assertIsNotNone(row[12].tzinfo)
        return row

    def service_refusal(self, code, fn, *args):
        with self.assertRaises(self.f.authority.ActivationRefusal) as caught:
            fn(*args)
        self.assertEqual(caught.exception.code, code)

    def test_missing_authorize_in_otherwise_eligible_fixture(self):
        self.read("UNAUTHORIZED")
        _, b = self.bundle()
        self.act(b.bundle_id, "ratify", 0)
        self.read("UNAUTHORIZED")

    def test_positive_chain_and_actual_reader_role(self):
        _, b, r, auth = self.live()
        decision = self.read()
        self.assertEqual(decision[5:8], (b.bundle_id, auth.act_id, 2))
        self.assertEqual(self.one(self.f.app, "SELECT authority_revision,last_act_id,"
            "last_act_digest FROM activation.campus_control WHERE tenant_id=%s",
            (self.f.tenant_id,)), (2, auth.act_id, auth.act_digest))
        self.assertEqual(self.rows(self.f.app, "SELECT revision,previous_digest,act_digest "
            "FROM activation.notice_acts WHERE tenant_id=%s ORDER BY revision",
            (self.f.tenant_id,)), [(1, bytes(32), r.act_digest),
                                  (2, r.act_digest, auth.act_digest)])
        with self.f.app.cursor() as cur:
            typed = self.f.authority.require_notice_authority(cur,
                self.f.authority.WitnessedTenantV1(tenant_id=self.f.tenant_id),
                self.f.notice_id, self.f.approval_id)
        self.assertIsInstance(typed, self.f.authority.FixtureDecisionV1)
        self.assertEqual((typed.bundle_id, typed.authorize_act_id), (b.bundle_id, auth.act_id))

    def test_lock_success_is_separate_from_guard_writes(self):
        for conn, mode in ((self.f.app, "SHARE"), (self.f.registrar, "UPDATE")):
            self.rows(conn, "BEGIN")
            self.one(conn, "SELECT epoch FROM activation.global_source_epoch "
                "WHERE singleton=1 FOR SHARE")
            self.one(conn, "SELECT tenant_id FROM spine.tenants WHERE tenant_id=%s FOR "
                + mode, (self.f.tenant_id,))
            self.one(conn, "SELECT tenant_id FROM activation.campus_control "
                "WHERE tenant_id=%s FOR " + mode, (self.f.tenant_id,))
            conn.rollback()

    def test_guard_update_zero_rows_and_self_assignment_refuse(self):
        f = self.f
        self.assertEqual(self.one(f.observer, "SELECT has_column_privilege("
            "'spine_activation_registrar','spine.tenants','activation_lock_guard','SELECT'),"
            "has_column_privilege('spine_activation_registrar','spine.tenants',"
            "'activation_lock_guard','UPDATE')"), (False, True))
        for conn, role in ((f.app, "spine_app"),
                           (f.registrar, "spine_activation_registrar")):
            for table in ("activation.global_source_epoch", "activation.campus_control",
                          "spine.tenants"):
                for predicate in ("true", "false"):
                    for assignment in ("true", "activation_lock_guard"):
                        with self.subTest(role=role, table=table, predicate=predicate,
                                          assignment=assignment):
                            sql = ("UPDATE " + table + " SET activation_lock_guard="
                                   + assignment + " WHERE " + predicate)
                            if (role == "spine_activation_registrar"
                                    and table == "spine.tenants"
                                    and assignment == "activation_lock_guard"):
                                # ACL checking precedes the statement trigger:
                                # this expression reads an ungranted guard column.
                                self.sql_error(conn, sql, (), "42501")
                            else:
                                self.sql_error(conn, sql, (), "P0001", "UNAUTHORIZED")

    def test_application_dml_and_definer_call_denied(self):
        f = self.f
        statements = (("INSERT INTO activation.notice_bundles "
            "(tenant_id,bundle_id,notice_id,approval_id,actor_operator_id) "
            "VALUES (%s,%s,%s,%s,%s)", (f.tenant_id, uuid4(), f.notice_id,
                                       f.approval_id, f.actor_operator_id)),
            ("INSERT INTO activation.notice_acts (tenant_id,request_id,act_id,bundle_id,"
             "act_kind,actor_operator_id,expected_revision) VALUES (%s,%s,%s,%s,%s,%s,%s)",
             (f.tenant_id, uuid4(), uuid4(), uuid4(), "ratify", f.actor_operator_id, 0)),
            ("UPDATE activation.campus_control SET authority_revision=1 WHERE tenant_id=%s",
             (f.tenant_id,)),
            ("SELECT activation.invalidate_owned_source()", ()))
        for sql, params in statements:
            with self.subTest(sql=sql):
                self.sql_error(f.app, sql, params, "42501")

    def test_registrar_direct_chain_and_generated_input_acl(self):
        f, bundle_id, ratify, authorize = self.f, uuid4(), uuid4(), uuid4()
        self.rows(f.registrar, "BEGIN")
        self.rows(f.registrar, "INSERT INTO activation.notice_bundles "
            "(tenant_id,bundle_id,notice_id,approval_id,actor_operator_id) "
            "VALUES (%s,%s,%s,%s,%s)", (f.tenant_id,bundle_id,f.notice_id,
                                      f.approval_id,f.actor_operator_id))
        for kind, act_id, prior, revision in (("ratify",ratify,None,0),
                                             ("authorize",authorize,ratify,1)):
            self.rows(f.registrar, "INSERT INTO activation.notice_acts "
                "(tenant_id,request_id,act_id,bundle_id,act_kind,actor_operator_id,"
                "expected_revision,prior_act_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                (f.tenant_id,uuid4(),act_id,bundle_id,kind,f.actor_operator_id,revision,prior))
        f.registrar.commit()
        self.assertEqual(self.read()[5:8], (bundle_id,authorize,2))
        for col, value in (("required_members",62), ("provenance_class","real"),
                           ("recorded_at",datetime.now(timezone.utc)),
                           ("tenant_digest",bytes(32)), ("source_epoch",0)):
            self.sql_error(f.registrar, "INSERT INTO activation.notice_bundles "
                "(tenant_id,bundle_id,notice_id,approval_id,actor_operator_id," + col + ") "
                "VALUES (%s,%s,%s,%s,%s,%s)", (f.tenant_id,uuid4(),f.notice_id,
                    f.approval_id,f.actor_operator_id,value), "42501")

    def test_registrar_authorize_without_ratify_and_pointer_bypass(self):
        _, b = self.bundle()
        f = self.f
        self.sql_error(f.registrar, "INSERT INTO activation.notice_acts "
            "(tenant_id,request_id,act_id,bundle_id,act_kind,actor_operator_id,"
            "expected_revision,prior_act_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
            (f.tenant_id,uuid4(),uuid4(),b.bundle_id,"authorize",f.actor_operator_id,0,
             uuid4()), "P0001")
        self.sql_error(f.registrar, "UPDATE activation.campus_control SET "
            "authority_revision=1,last_act_id=%s,last_act_digest=%s WHERE tenant_id=%s",
            (uuid4(),bytes(32),f.tenant_id), "P0001")
        self.assertEqual(self.one(f.app, "SELECT authority_revision FROM "
            "activation.campus_control WHERE tenant_id=%s", (f.tenant_id,)), (0,))

    def test_cross_tenant_tables_and_function_refuse(self):
        f = self.f
        self.live()
        # Dedicated B observer is a real app principal under independently seated
        # trusted B context; foreign UUID labels alone establish no stored row.
        if self.one(f.observer,"SELECT current_user,spine.current_tenant()") != (
                "spine_app",f.foreign_tenant_id):
            raise UnqualifiedSetup("dedicated trusted foreign app observer required")
        self.assertEqual(self.one(f.observer,"SELECT rolsuper,rolbypassrls FROM "
            "pg_catalog.pg_roles WHERE rolname=current_user"),(False,False))
        foreign = self.one(f.observer,"SELECT b.bundle_id,r.act_id,a.act_id,c.authority_revision "
            "FROM activation.notice_bundles b JOIN activation.notice_acts r "
            "ON r.tenant_id=b.tenant_id AND r.bundle_id=b.bundle_id AND r.act_kind='ratify' "
            "JOIN activation.notice_acts a ON a.tenant_id=r.tenant_id AND a.prior_act_id=r.act_id "
            "AND a.bundle_id=b.bundle_id AND a.act_kind='authorize' "
            "JOIN activation.campus_control c ON c.tenant_id=b.tenant_id "
            "AND c.last_act_id=a.act_id AND c.authority_revision=a.revision "
            "WHERE b.tenant_id=%s AND b.notice_id=%s AND b.approval_id=%s "
            "AND b.actor_operator_id=%s",(f.foreign_tenant_id,f.foreign_notice_id,
                f.foreign_approval_id,f.foreign_operator_id))
        self.assertGreaterEqual(foreign[3],2)
        for table in TABLES[1:]:
            existing=self.rows(f.observer,"SELECT tenant_id FROM activation."+table+
                " WHERE tenant_id=%s",(f.foreign_tenant_id,))
            self.assertTrue(existing,"foreign table positive must be nonempty")
            self.assertTrue(all(row==(f.foreign_tenant_id,) for row in existing))
            self.assertEqual(self.rows(f.app,"SELECT tenant_id FROM activation."+table+
                " WHERE tenant_id=%s",(f.foreign_tenant_id,)),[])
        bdecision=self.one(f.observer,"SELECT * FROM activation.read_notice_authority_v1(%s,%s,%s)",
            (f.foreign_tenant_id,f.foreign_notice_id,f.foreign_approval_id))
        self.assertEqual(bdecision[:2],(True,None))
        self.assertEqual(bdecision[5:8],(foreign[0],foreign[2],foreign[3]))
        row = self.one(f.app, "SELECT * FROM activation.read_notice_authority_v1(%s,%s,%s)",
            (f.foreign_tenant_id,f.foreign_notice_id,f.foreign_approval_id))
        self.assertEqual(row[:2], (False,"CONTEXT_INVALID"))
        self.assertEqual(row[2:12], (None,)*10)
        self.sql_error(f.registrar, "INSERT INTO activation.notice_bundles "
            "(tenant_id,bundle_id,notice_id,approval_id,actor_operator_id) "
            "VALUES (%s,%s,%s,%s,%s)", (f.tenant_id,uuid4(),f.foreign_notice_id,
                f.foreign_approval_id,f.foreign_operator_id), "P0001")

    def test_exact_replay_and_changed_request_bytes(self):
        _, b = self.bundle()
        req, result = self.act(b.bundle_id,"ratify",0)
        a, f = self.f.authority, self.f
        self.assertEqual(a.apply_fixture_act(f.registrar,self.context,req),result)
        self.assertEqual(self.one(f.app,"SELECT count(*) FROM activation.notice_acts "
            "WHERE tenant_id=%s",(f.tenant_id,)),(1,))
        changed = a.ActRequestV1(tenant_id=f.tenant_id,request_id=req.request_id,
            act_id=uuid4(),bundle_id=b.bundle_id,act_kind="ratify",
            actor_operator_id=f.actor_operator_id,expected_revision=0)
        self.service_refusal("REPLAY_MISMATCH",a.apply_fixture_act,
                             f.registrar,self.context,changed)
        self.sql_error(f.registrar,"INSERT INTO activation.notice_acts "
            "(tenant_id,request_id,act_id,bundle_id,act_kind,actor_operator_id,"
            "expected_revision) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (f.tenant_id,req.request_id,req.act_id,b.bundle_id,"ratify",
             f.actor_operator_id,0),"23505")
        self.assertEqual(self.one(f.app,"SELECT authority_revision FROM "
            "activation.campus_control WHERE tenant_id=%s",(f.tenant_id,)),(1,))

    def test_revoke_disabled_actor_and_nonrevival(self):
        _, b, _, auth = self.live()
        f = self.f
        self.rows(f.writer,"UPDATE spine.operators SET active=false "
            "WHERE tenant_id=%s AND operator_id=%s",(f.tenant_id,f.actor_operator_id))
        self.read({"STALE_SOURCE","UNAUTHORIZED","MALFORMED_SOURCE"})
        _, revoked = self.act(b.bundle_id,"revoke",2,auth.act_id)
        self.rows(f.writer,"UPDATE spine.operators SET active=true "
            "WHERE tenant_id=%s AND operator_id=%s",(f.tenant_id,f.actor_operator_id))
        self.read({"REVOKED","STALE_SOURCE"})
        self.assertEqual(self.one(f.app,"SELECT prior_act_id,revision FROM "
            "activation.notice_acts WHERE tenant_id=%s AND act_id=%s",
            (f.tenant_id,revoked.act_id)),(auth.act_id,3))
        _, replacement = self.bundle(predecessor=b.bundle_id)
        _, ratify = self.act(replacement.bundle_id,"ratify",3)
        _, fresh = self.act(replacement.bundle_id,"authorize",4,ratify.act_id)
        self.assertEqual(self.read()[6],fresh.act_id)

    def test_revoke_after_synthetic_flip(self):
        _, b, _, auth = self.live()
        f = self.f
        self.rows(f.writer,"UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s",
                  (f.tenant_id,))
        self.read({"MISSING_BINDING","STALE_SOURCE"})
        self.act(b.bundle_id,"revoke",2,auth.act_id)
        self.rows(f.writer,"UPDATE spine.tenants SET synthetic=true WHERE tenant_id=%s",
                  (f.tenant_id,))
        self.read({"REVOKED","STALE_SOURCE"})

    def test_expiry_change_stales_and_expired_revoke_commits(self):
        _, b, _, auth = self.live()
        f = self.f
        before = self.one(f.app,"SELECT source_epoch FROM activation.campus_control "
            "WHERE tenant_id=%s",(f.tenant_id,))[0]
        self.rows(f.writer,"UPDATE spine.notices SET expiry=clock_timestamp()-interval '1 second' "
            "WHERE tenant_id=%s AND notice_id=%s",(f.tenant_id,f.notice_id))
        self.assertEqual(self.one(f.app,"SELECT source_epoch FROM activation.campus_control "
            "WHERE tenant_id=%s",(f.tenant_id,)),(before+1,))
        self.read({"STALE_SOURCE","EXPIRED"})
        self.act(b.bundle_id,"revoke",2,auth.act_id)

    def test_null_expiry_cannot_persist_positive(self):
        f, a = self.f, self.f.authority
        self.rows(f.writer,"UPDATE spine.notices SET expiry=NULL WHERE tenant_id=%s "
            "AND notice_id=%s",(f.tenant_id,f.notice_id))
        req = a.build_bundle_request(context=self.context,bundle_id=uuid4(),
                                    notice_id=f.notice_id,approval_id=f.approval_id)
        self.service_refusal("EXPIRY_REQUIRED",a.record_fixture_bundle,
                             f.registrar,self.context,req)
        self.assertEqual(self.one(f.app,"SELECT count(*) FROM activation.notice_bundles "
            "WHERE tenant_id=%s",(f.tenant_id,)),(0,))

    def test_per_call_time_advances_inside_one_transaction(self):
        f = self.f
        # A bounded exact fixture expiry, not a new authority lifetime/default.
        self.rows(f.writer,"UPDATE spine.notices SET expiry=clock_timestamp()+interval '2 seconds' "
            "WHERE tenant_id=%s AND notice_id=%s",(f.tenant_id,f.notice_id))
        self.live()
        epoch = self.one(f.app,"SELECT source_epoch FROM activation.campus_control "
            "WHERE tenant_id=%s",(f.tenant_id,))
        self.rows(f.app,"BEGIN")
        before = self.read()
        expiry = self.one(f.app,"SELECT expiry FROM spine.notices WHERE tenant_id=%s "
            "AND notice_id=%s",(f.tenant_id,f.notice_id))[0]
        remaining = (expiry-self.one(f.app,"SELECT clock_timestamp()")[0]).total_seconds()
        if not 0 < remaining <= 2:
            raise UnqualifiedSetup("short-expiry positive timing not reached")
        time.sleep(remaining+0.05)
        after = self.read("EXPIRED")
        self.assertGreater(after[12],before[12])
        self.assertEqual(self.one(f.app,"SELECT source_epoch FROM activation.campus_control "
            "WHERE tenant_id=%s",(f.tenant_id,)),epoch)

    def test_state_only_bookkeeping_preserves_bundle(self):
        self.live()
        f = self.f
        before = self.read()
        for state in ("dispatching","notice_active"):
            self.rows(f.writer,"UPDATE spine.notices SET state=%s WHERE tenant_id=%s "
                "AND notice_id=%s",(state,f.tenant_id,f.notice_id))
            self.assertEqual(self.read()[5:12],before[5:12])

    def test_source_change_rollback_is_coherent(self):
        self.live()
        f = self.f
        before = self.read()
        epoch = self.one(f.app,"SELECT source_epoch FROM activation.campus_control "
            "WHERE tenant_id=%s",(f.tenant_id,))[0]
        self.rows(f.writer,"BEGIN")
        self.rows(f.writer,"UPDATE spine.tenants SET timezone='Etc/UTC' WHERE tenant_id=%s",
                  (f.tenant_id,))
        # Apparatus starts with UTC, making this a real committed-field change.
        self.assertEqual(self.one(f.writer,"SELECT source_epoch FROM activation.campus_control "
            "WHERE tenant_id=%s",(f.tenant_id,)),(epoch+1,))
        f.writer.rollback()
        self.assertEqual(self.read()[5:12],before[5:12])

    def freeze_attribution(self, conn):
        self.rows(conn,"SELECT set_config('app.freeze_actor',%s,true),"
            "set_config('app.freeze_reason',%s,true)",(FREEZE_ACTOR,FREEZE_REASON))

    def freeze_gucs(self, conn):
        return self.one(conn,"SELECT nullif(current_setting('app.freeze_actor',true),''),"
            "nullif(current_setting('app.freeze_reason',true),'')")

    def freeze_episodes(self, conn, scope):
        tenant = self.f.tenant_id if scope=="tenant" else None
        return self.rows(conn,"SELECT episode_id,action,actor_ref,reason FROM "
            "spine.send_freeze_episodes WHERE scope=%s AND tenant_id IS NOT DISTINCT "
            "FROM %s ORDER BY episode_id",(scope,tenant))

    def assert_freeze_episode(self, conn, scope, before, action):
        after=self.freeze_episodes(conn,scope)
        self.assertEqual(len(after),len(before)+1)
        self.assertTrue(all(row in after for row in before),"episode history must remain intact")
        added=[row for row in after if row not in before]
        self.assertEqual(len(added),1)
        self.assertEqual(added[0][1:],(action,FREEZE_ACTOR,FREEZE_REASON))

    def freeze_source_state(self, conn):
        # Full row/version/attribution/episode state plus both activation epochs.
        # No new episode is authored here; these are reads of schema-owned history.
        f=self.f
        return (self.rows(conn,"SELECT to_jsonb(p) FROM spine.send_policy p WHERE "
                    "policy_key IN ('global_send_freeze','blast_radius_cap') ORDER BY policy_key"),
                self.rows(conn,"SELECT to_jsonb(tf) FROM spine.tenant_send_freeze tf "
                    "WHERE tenant_id=%s",(f.tenant_id,)),
                self.one(conn,"SELECT epoch FROM activation.global_source_epoch WHERE singleton=1"),
                self.one(conn,"SELECT source_epoch FROM activation.campus_control WHERE tenant_id=%s",
                    (f.tenant_id,)),
                self.rows(conn,"SELECT episode_id,scope,tenant_id,action,actor_ref,reason,at "
                    "FROM spine.send_freeze_episodes WHERE tenant_id=%s OR tenant_id IS NULL "
                    "ORDER BY episode_id",(f.tenant_id,)))

    def committed_global_freeze(self):
        # These separate-connection reader/act cases require a committed transition.
        # The external owner retires their fresh per-case cluster; no witness cleanup
        # or invented human grant is supplied by this fictional attribution.
        f=self.f
        gucs=self.freeze_gucs(f.writer)
        self.rows(f.writer,"BEGIN")
        try:
            frozen,version=self.one(f.writer,"SELECT (value->>'frozen')::boolean,version "
                "FROM spine.send_policy WHERE policy_key='global_send_freeze'")
            if frozen is not False:
                raise UnqualifiedSetup("committed freeze needs an actually open global switch")
            epoch=self.one(f.writer,"SELECT epoch FROM activation.global_source_epoch WHERE singleton=1")[0]
            episodes=self.freeze_episodes(f.writer,"global")
            self.freeze_attribution(f.writer)
            changed=self.rows(f.writer,"UPDATE spine.send_policy SET "
                "value=jsonb_set(value,'{frozen}','true'::jsonb) WHERE policy_key='global_send_freeze' "
                "RETURNING (value->>'frozen')::boolean,version")
            self.assertEqual(changed,[(True,version+1)])
            self.assertEqual(self.one(f.writer,"SELECT epoch FROM activation.global_source_epoch "
                "WHERE singleton=1"),(epoch+1,))
            self.assert_freeze_episode(f.writer,"global",episodes,"frozen")
            f.writer.commit()
        finally:
            f.writer.rollback()
        self.assertEqual(self.freeze_gucs(f.writer),gucs,"transaction-local attribution must end")

    def test_global_change_and_frozen_stop(self):
        _, b, _, auth = self.live()
        f = self.f
        epoch = self.one(f.app,"SELECT epoch FROM activation.global_source_epoch "
            "WHERE singleton=1")[0]
        self.committed_global_freeze()
        self.assertEqual(self.one(f.app,"SELECT epoch FROM activation.global_source_epoch "
            "WHERE singleton=1"),(epoch+1,))
        self.read({"STALE_SOURCE","FROZEN"})
        self.act(b.bundle_id,"revoke",2,auth.act_id)

    def test_helper_acl_closure_and_actual_creator_future_objects(self):
        f = self.f
        for principal in ("spine_app","spine_activation_registrar","spine_activation_invalidator"):
            for schema in ("activation","spine"):
                self.assertEqual(self.one(f.observer,"SELECT has_schema_privilege(%s,%s,'USAGE')",
                                         (principal,schema)),(True,))
            self.assertEqual(self.one(f.observer,"SELECT has_function_privilege(%s,"
                "'spine.current_tenant()','EXECUTE')",(principal,)),(True,))
            for i, signature in enumerate(HELPERS):
                expected = principal == "spine_activation_registrar" or (
                    principal == "spine_app" and i < 2)
                self.assertEqual(self.one(f.observer,"SELECT has_function_privilege(%s,%s,'EXECUTE')",
                    (principal,signature)),(expected,))
            self.assertEqual(self.one(f.observer,"SELECT has_function_privilege(%s,%s,'EXECUTE')",
                (principal,f.future_function)),(False,))
            self.assertEqual(self.one(f.observer,"SELECT has_table_privilege(%s,%s,'SELECT')",
                (principal,f.future_table)),(False,))
        self.assertEqual(self.one(f.observer,"SELECT p.proowner::regrole::text,p.prosecdef "
            "FROM pg_catalog.pg_proc p WHERE p.oid=%s::regprocedure",
            (f.future_function,)),(f.creator,False))
        self.assertEqual(self.one(f.observer,"SELECT count(*) FROM pg_catalog.pg_default_acl d," 
            "LATERAL aclexplode(d.defaclacl) a WHERE d.defaclrole=%s::regrole "
            "AND d.defaclnamespace=0 AND d.defaclobjtype='f' AND a.grantee=0 "
            "AND a.privilege_type='EXECUTE'",(f.creator,)),(0,))
        self.sql_error(f.app,"SELECT activation.act1_future_function_probe()",(),"42501")
        self.assertEqual(self.one(f.app,"SELECT activation.act1_allowed_reader_probe()"),(1,))

    def test_independent_request_and_act_canonical_vectors(self):
        req, b, ratify, _ = self.live()
        f = self.f
        acts = self.rows(f.registrar,"SELECT tenant_id,request_id,act_id,bundle_id,act_kind,"
            "actor_operator_id,prior_act_id,expected_revision,request_digest,revision,"
            "previous_digest,recorded_at,act_digest FROM activation.notice_acts "
            "WHERE tenant_id=%s ORDER BY revision",(f.tenant_id,))
        for row in acts:
            request_bytes = b"ACT1/request/v1\n"+lp((row[0].bytes,row[1].bytes,row[2].bytes,
                row[3].bytes,row[4].encode(),row[5].bytes,optional_uuid(row[6]),u64(row[7])))
            self.assertEqual(bytes(row[8]),sha256(request_bytes).digest())
            act_bytes = b"ACT1/act/v1\n"+lp((bytes(row[8]),u64(row[9]),bytes(row[10]),
                                          struct.pack(">q",microseconds(row[11]))))
            self.assertEqual(bytes(row[12]),sha256(act_bytes).digest())
            self.assertEqual(self.one(f.registrar,"SELECT activation.request_bytes_v1(a),"
                "activation.act_bytes_v1(a) FROM activation.notice_acts a "
                "WHERE tenant_id=%s AND act_id=%s",(f.tenant_id,row[2])),
                (request_bytes,act_bytes))
        row = self.one(f.registrar,"SELECT tenant_id,bundle_id,encoding_version,capability,"
            "purpose,scope_kind,provenance_class,required_members,notice_id,approval_id,"
            "actor_operator_id,source_epoch,global_source_epoch,"+",".join(DIGESTS)+
            ",supersedes_bundle_id,bundle_digest FROM activation.notice_bundles "
            "WHERE tenant_id=%s AND bundle_id=%s",(f.tenant_id,b.bundle_id))
        parts = (row[0].bytes,row[1].bytes,u64(row[2]),*(v.encode() for v in row[3:7]),
            u64(row[7]),*(v.bytes for v in row[8:11]),u64(row[11]),u64(row[12]),
            *(bytes(v) for v in row[13:19]),optional_uuid(row[19]))
        expected = b"ACT1/bundle/v1\n"+lp(parts)
        self.assertEqual(bytes(row[20]),sha256(expected).digest())
        self.assertEqual(self.one(f.registrar,"SELECT activation.bundle_bytes_v1(b) "
            "FROM activation.notice_bundles b WHERE tenant_id=%s AND bundle_id=%s",
            (f.tenant_id,b.bundle_id)),(expected,))
        # Independent boundary vectors: NULL differs from present/empty; integer
        # bytes never collapse to text; UUID is binary, not a display serializer.
        self.assertNotEqual(lp((b"",b"x")),lp((b"x",b"")))
        self.assertEqual(optional_uuid(None),b"\x00")
        self.assertEqual(optional_uuid(UUID(int=0)),b"\x01"+bytes(16))
        self.assertEqual(u64(0),bytes(8))
        self.assertEqual(u64(2**64-1),b"\xff"*8)

    def test_independent_six_source_arrays(self):
        _, b = self.bundle()
        f = self.f
        # Fixed independently written positional SQL arrays use PostgreSQL JSONB
        # text as specified; they never call source_commitments_v1 under test.
        sql = """SELECT
          jsonb_build_array(t.tenant_id,t.synthetic,t.timezone),
          jsonb_build_array(o.tenant_id,o.operator_id,o.active,o.display_name),
          jsonb_build_array(n.tenant_id,n.notice_id,n.card_id,n.approval_id,
            n.template_release,n.template_id,n.template_slots,n.instruction,
            n.urgency,n.safety_adjacent,n.harm_correction,
            (extract(epoch from n.expiry)*1000000)::bigint::text),
          jsonb_build_array(a.tenant_id,a.approval_id,a.card_id,encode(a.rendering_hash,'hex'),a.artifact),
          jsonb_build_array(jsonb_build_array(g.policy_key,g.value,g.version),
            jsonb_build_array(c.policy_key,c.value,c.version),
            COALESCE((SELECT jsonb_build_array(tf.tenant_id,tf.frozen,tf.version)
              FROM spine.tenant_send_freeze tf WHERE tf.tenant_id=t.tenant_id),
              '["absent"]'::jsonb)),
          COALESCE((SELECT jsonb_agg(jsonb_build_array(k.token_id,encode(k.digest,'hex'),
              k.revoked_at IS NOT NULL) ORDER BY k.token_id)
              FROM spine.approval_tokens k WHERE k.tenant_id=t.tenant_id
                AND k.approval_id=a.approval_id AND k.kind='case'),'[]'::jsonb)
          FROM spine.tenants t JOIN spine.operators o ON o.tenant_id=t.tenant_id
          JOIN spine.notices n ON n.tenant_id=t.tenant_id
          JOIN spine.approvals a ON a.tenant_id=n.tenant_id AND a.approval_id=n.approval_id
          JOIN spine.send_policy g ON g.policy_key='global_send_freeze'
          JOIN spine.send_policy c ON c.policy_key='blast_radius_cap'
          WHERE t.tenant_id=%s AND o.operator_id=%s AND n.notice_id=%s"""
        # Return exact PostgreSQL text of the independent arrays. No JSON driver
        # decoding or Python JSON re-encoding lies on the expected-byte path.
        sql="WITH independent("+",".join(DIGESTS)+") AS ("+sql+") SELECT "+ ",".join(
            name+"::text" for name in DIGESTS)+" FROM independent"
        texts=self.one(f.registrar,sql,(f.tenant_id,f.actor_operator_id,f.notice_id))
        self.assertTrue(all(type(value) is str for value in texts))
        members=("tenant_clock","actor_seat","notice_words","signed_approval",
                 "send_policy","case_token_set")
        expected=tuple(sha256(("ACT1/source/v1/"+member+"\n").encode("utf8")+
            value.encode("utf8")).digest() for member,value in zip(members,texts))
        self.assertEqual(self.one(f.registrar,"SELECT "+",".join(DIGESTS)+
            " FROM activation.notice_bundles WHERE tenant_id=%s AND bundle_id=%s",
            (f.tenant_id,b.bundle_id)),expected)

    def test_stale_revision_and_competing_live_scope_refuse(self):
        _, b, _, auth = self.live()
        f, a = self.f, self.f.authority
        req = a.ActRequestV1(tenant_id=f.tenant_id,request_id=uuid4(),act_id=uuid4(),
            bundle_id=b.bundle_id,act_kind="revoke",actor_operator_id=f.actor_operator_id,
            expected_revision=1,prior_act_id=auth.act_id)
        self.service_refusal("STALE_REVISION",a.apply_fixture_act,f.registrar,self.context,req)
        self.rows(f.writer,"UPDATE spine.tenants SET timezone='Etc/UTC' WHERE tenant_id=%s",
                  (f.tenant_id,))
        _, newer = self.bundle(predecessor=b.bundle_id)
        _, r = self.act(newer.bundle_id,"ratify",2)
        # Code precedence for this isolated scope conflict is not specified;
        # a real closed P0001 domain refusal is required, never a schema error.
        self.sql_error(f.registrar,"INSERT INTO activation.notice_acts "
            "(tenant_id,request_id,act_id,bundle_id,act_kind,actor_operator_id,"
            "expected_revision,prior_act_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
            (f.tenant_id,uuid4(),uuid4(),newer.bundle_id,"authorize",
             f.actor_operator_id,3,r.act_id),"P0001")
        self.assertEqual(self.one(f.app,"SELECT count(*) FROM activation.notice_acts "
            "WHERE tenant_id=%s AND act_kind='authorize'",(f.tenant_id,)),(1,))

    def test_constructor_and_trusted_context_errors(self):
        f, a = self.f, self.f.authority
        fields = dict(tenant_id=f.tenant_id,bundle_id=uuid4(),notice_id=f.notice_id,
                      approval_id=f.approval_id,actor_operator_id=f.actor_operator_id)
        with self.assertRaises(TypeError):
            a.BundleRequestV1(**fields,provenance_class="fixture_declared")
        with self.assertRaises(ValueError):
            a.BundleRequestV1(**(fields | {"tenant_id":str(f.tenant_id)}))
        with self.assertRaises(ValueError):
            a.ActRequestV1(tenant_id=f.tenant_id,request_id=uuid4(),act_id=uuid4(),
                bundle_id=uuid4(),act_kind="ratify",actor_operator_id=f.actor_operator_id,
                expected_revision=True)
        req = a.BundleRequestV1(**(fields | {"actor_operator_id":f.foreign_operator_id}))
        self.service_refusal("CONTEXT_INVALID",a.record_fixture_bundle,
                             f.registrar,self.context,req)

    def test_immutable_history_and_registrar_source_ddl_denial(self):
        self.live()
        for table in ("activation.notice_bundles","activation.notice_acts"):
            for sql in ("UPDATE "+table+" SET tenant_id=tenant_id WHERE false",
                        "DELETE FROM "+table+" WHERE false", "TRUNCATE "+table):
                self.sql_error(self.f.registrar,sql,(),"42501")
        for sql in ("UPDATE spine.tenants SET synthetic=true WHERE false",
                    "ALTER TABLE activation.notice_acts DISABLE TRIGGER ALL",
                    "CREATE TABLE activation.act1_forbidden_probe (n int)"):
            self.sql_error(self.f.registrar,sql,(),"42501")
        self.assertEqual(self.read()[7],2)

    def test_grant_chain_error_rolls_back_and_explicit_same_request_retry(self):
        f, a = self.f, self.f.authority
        bid, aid, rid = uuid4(), uuid4(), uuid4()
        req = a.ActRequestV1(tenant_id=f.tenant_id,request_id=rid,act_id=aid,
            bundle_id=bid,act_kind="ratify",actor_operator_id=f.actor_operator_id,
            expected_revision=0)
        self.rows(f.registrar,"BEGIN")
        self.rows(f.registrar,"INSERT INTO activation.notice_bundles "
            "(tenant_id,bundle_id,notice_id,approval_id,actor_operator_id) VALUES (%s,%s,%s,%s,%s)",
            (f.tenant_id,bid,f.notice_id,f.approval_id,f.actor_operator_id))
        self.rows(f.registrar,"INSERT INTO activation.notice_acts "
            "(tenant_id,request_id,act_id,bundle_id,act_kind,actor_operator_id,expected_revision) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s)",(f.tenant_id,rid,aid,bid,"ratify",
                                                          f.actor_operator_id,0))
        try:
            self.rows(f.registrar,"SELECT 1/0")
        except Exception as exc:
            if getattr(exc,"sqlstate",None) != "22012":
                raise
        else:
            self.fail("real transaction error was not raised")
        f.registrar.rollback()
        self.assertEqual(self.one(f.app,"SELECT authority_revision,last_act_id,last_act_digest "
            "FROM activation.campus_control WHERE tenant_id=%s",(f.tenant_id,)),(0,None,None))
        for table in ("notice_acts","notice_bundles"):
            self.assertEqual(self.one(f.app,"SELECT count(*) FROM activation."+table+
                " WHERE tenant_id=%s",(f.tenant_id,)),(0,))
        br = a.build_bundle_request(context=self.context,bundle_id=bid,
                                   notice_id=f.notice_id,approval_id=f.approval_id)
        a.record_fixture_bundle(f.registrar,self.context,br)
        retried = a.apply_fixture_act(f.registrar,self.context,req)
        self.assertEqual((retried.request_id,retried.act_id,retried.revision),(rid,aid,1))

    def wait_blocked(self, waiting, blocking):
        deadline = time.monotonic()+5
        while time.monotonic()<deadline:
            if self.one(self.f.observer,"SELECT %s = ANY(pg_blocking_pids(%s))",
                        (blocking.info.backend_pid,waiting.info.backend_pid))[0]:
                return
            time.sleep(0.01)
        raise UnqualifiedSetup("bounded actual lock barrier not reached; no race result")

    def mixed_writer_case(self, mode):
        # Explicitly STAGED cycle: the witness supplies the app global prelock.
        # This tests abort/survivor behavior; the separate production guard-order
        # case proves that the actual reader acquires its own guards.
        # Exactly two finite worker threads, four supplied connections. The owner
        # supplies a database whose deadlock detector fires within the 10s bound.
        # No timeout is accepted as 40P01; no automatic replay/retry is performed.
        # 0083 refuses a freeze no-op. The ordinary cap row admits this
        # actual version mutation; 0068 owns its +1 bump and the same global
        # invalidation hook supplies the cycle's global-epoch lock.
        from threading import Event, Thread
        self.live()
        f = self.f
        before = self.read()
        original = self.one(f.app,"SELECT t.timezone,c.source_epoch,g.epoch,p.version "
            "FROM spine.tenants t JOIN activation.campus_control c USING(tenant_id) "
            "CROSS JOIN activation.global_source_epoch g CROSS JOIN spine.send_policy p "
            "WHERE t.tenant_id=%s AND p.policy_key='blast_radius_cap'",(f.tenant_id,))
        written, guarded, release_writer, release_reader = (Event() for _ in range(4))
        outcomes, failures = {}, []

        def writer():
            try:
                self.rows(f.writer,"BEGIN")
                self.rows(f.writer,"UPDATE spine.tenants SET timezone='Etc/UTC' WHERE tenant_id=%s",
                          (f.tenant_id,))
                written.set()
                if not release_writer.wait(5):
                    raise UnqualifiedSetup("writer barrier timeout")
                if mode == "writer_rollback":
                    f.writer.rollback()
                    outcomes["writer"] = "explicit_rollback"
                else:
                    self.rows(f.writer,"UPDATE spine.send_policy SET version=version+1 "
                        "WHERE policy_key='blast_radius_cap'")
                    f.writer.commit()
                    outcomes["writer"] = "committed"
            except Exception as exc:
                f.writer.rollback()
                if getattr(exc,"sqlstate",None)=="40P01" and mode=="actual_cycle":
                    outcomes["writer"] = "40P01"
                else:
                    failures.append(exc)
                written.set()

        def reader():
            try:
                self.rows(f.app,"BEGIN")
                self.one(f.app,"SELECT epoch FROM activation.global_source_epoch "
                    "WHERE singleton=1 FOR SHARE")
                guarded.set()
                if mode == "reader_rollback":
                    if not release_reader.wait(5):
                        raise UnqualifiedSetup("reader barrier timeout")
                    f.app.rollback()
                    outcomes["reader"] = "explicit_rollback"
                    return
                # The real reader owns the tenant/control guard acquisitions.
                with f.app.cursor() as cur:
                    outcomes["decision"] = f.authority.require_notice_authority(cur,
                        f.authority.WitnessedTenantV1(tenant_id=f.tenant_id),
                        f.notice_id,f.approval_id)
                f.app.commit()
                outcomes["reader"] = "decision"
            except Exception as exc:
                f.app.rollback()
                if getattr(exc,"sqlstate",None)=="40P01" and mode=="actual_cycle":
                    outcomes["reader"] = "40P01"
                else:
                    failures.append(exc)
                guarded.set()

        w, r = Thread(target=writer), Thread(target=reader)
        try:
            w.start()
            if not written.wait(5):
                raise UnqualifiedSetup("writer did not reach earlier source/control writes")
            r.start()
            if not guarded.wait(5):
                raise UnqualifiedSetup("reader did not reach global guard")
            if mode == "reader_rollback":
                release_writer.set()
                self.wait_blocked(f.writer,f.app)
                release_reader.set()
            else:
                self.wait_blocked(f.app,f.writer)
                release_writer.set()
            w.join(10)
            r.join(10)
            if w.is_alive() or r.is_alive():
                raise UnqualifiedSetup("native lifecycle bound exceeded; no deadlock verdict")
        finally:
            release_writer.set()
            release_reader.set()
            # Cancel only this test's explicitly supplied operations. Never close,
            # delete, discover or replace the externally owned resources.
            if w.is_alive():
                f.writer.cancel()
            if r.is_alive():
                f.app.cancel()
            if w.ident is not None:
                w.join(5)
            if r.ident is not None:
                r.join(5)
            if w.is_alive() or r.is_alive():
                raise UnqualifiedSetup("workers not quiescent; owner must recover apparatus")
        if failures:
            raise failures[0]
        state = self.one(f.app,"SELECT t.timezone,c.source_epoch,g.epoch,p.version "
            "FROM spine.tenants t JOIN activation.campus_control c USING(tenant_id) "
            "CROSS JOIN activation.global_source_epoch g CROSS JOIN spine.send_policy p "
            "WHERE t.tenant_id=%s AND p.policy_key='blast_radius_cap'",(f.tenant_id,))
        if mode=="actual_cycle":
            self.assertEqual(sum(v=="40P01" for v in (outcomes.get("writer"),
                                                      outcomes.get("reader"))),1)
            # Later owned capture records THIS actual victim, never the other one.
            self.actual_deadlock_victim = "writer" if outcomes["writer"]=="40P01" else "reader"
            print("ACT1 actual 40P01 victim:",self.actual_deadlock_victim)
        if outcomes["writer"] in ("40P01","explicit_rollback"):
            self.assertEqual(state,original)
            decision=outcomes["decision"]
            self.assertIsInstance(decision,f.authority.FixtureDecisionV1)
            self.assertEqual((decision.bundle_id,decision.authorize_act_id,
                              decision.authority_revision),(before[5],before[6],before[7]))
            self.assertEqual(self.read()[5:12],before[5:12])
        else:
            self.assertEqual(state,("Etc/UTC",original[1]+1,original[2]+1,original[3]+1))
            self.assertNotIn("decision",outcomes)
            self.read("STALE_SOURCE")

    def test_actual_mixed_write_40P01_victim(self):
        self.mixed_writer_case("actual_cycle")

    def test_deterministic_writer_rollback_survivor(self):
        self.mixed_writer_case("writer_rollback")

    def test_deterministic_reader_rollback_survivor(self):
        self.mixed_writer_case("reader_rollback")

    def source_change(self, sql, params, *, global_change=False, reasons="STALE_SOURCE"):
        _, bundle, _, auth = self.live()
        f = self.f
        query = ("SELECT epoch FROM activation.global_source_epoch WHERE singleton=1"
                 if global_change else "SELECT source_epoch FROM activation.campus_control "
                                       "WHERE tenant_id=%s")
        args = () if global_change else (f.tenant_id,)
        before = self.one(f.app,query,args)[0]
        self.rows(f.writer,sql,params)
        self.assertEqual(self.one(f.app,query,args),(before+1,))
        self.read(reasons)
        # Ordinary source edits cannot refresh a bundle or replace an authorization.
        self.assertEqual(self.one(f.app,"SELECT bundle_digest,source_epoch,global_source_epoch "
            "FROM activation.notice_bundles WHERE tenant_id=%s AND bundle_id=%s",
            (f.tenant_id,bundle.bundle_id)),
            (bundle.bundle_digest,bundle.source_epoch,bundle.global_source_epoch))
        self.assertEqual(self.one(f.app,"SELECT authority_revision,last_act_id FROM "
            "activation.campus_control WHERE tenant_id=%s",(f.tenant_id,)),(2,auth.act_id))

    def test_operator_name_source_hook(self):
        f=self.f
        self.source_change("UPDATE spine.operators SET display_name='ACT1 Changed Fixture Operator' "
            "WHERE tenant_id=%s AND operator_id=%s",(f.tenant_id,f.actor_operator_id))

    def test_notice_urgency_source_hook(self):
        f=self.f
        self.source_change("UPDATE spine.notices SET urgency=CASE WHEN urgency='routine' "
            "THEN 'elevated' ELSE 'routine' END WHERE tenant_id=%s AND notice_id=%s",
            (f.tenant_id,f.notice_id))

    def test_notice_safety_source_hook(self):
        f=self.f
        self.source_change("UPDATE spine.notices SET safety_adjacent=NOT safety_adjacent "
            "WHERE tenant_id=%s AND notice_id=%s",(f.tenant_id,f.notice_id))

    def test_case_token_revocation_source_hook(self):
        f=self.f
        self.source_change("UPDATE spine.approval_tokens SET revoked_at=clock_timestamp() "
            "WHERE tenant_id=%s AND token_id=%s",(f.tenant_id,f.case_token_id),
            reasons={"STALE_SOURCE","REVOKED"})

    def test_global_cap_version_source_hook(self):
        self.source_change("UPDATE spine.send_policy SET version=version+1 "
            "WHERE policy_key='blast_radius_cap'",(),global_change=True)

    def test_source_helper_return_shape_and_application_encoder_denial(self):
        _, b=self.bundle()
        f=self.f
        result=self.one(f.app,"SELECT * FROM activation.source_commitments_v1(%s,%s,%s,%s)",
            (f.tenant_id,f.notice_id,f.approval_id,f.actor_operator_id))
        stored=self.one(f.app,"SELECT "+",".join(DIGESTS)+",source_epoch,global_source_epoch "
            "FROM activation.notice_bundles WHERE tenant_id=%s AND bundle_id=%s",
            (f.tenant_id,b.bundle_id))
        self.assertEqual(result,stored)
        self.assertEqual(len(result),8)
        for name, composite in (("bundle_bytes_v1","notice_bundles"),
                                ("request_bytes_v1","notice_acts"),
                                ("act_bytes_v1","notice_acts")):
            self.sql_error(f.app,"SELECT activation."+name+"(NULL::activation."+composite+")",
                           (),"42501")

    def test_non_synthetic_gate_evidence_is_missing_binding(self):
        f,a=self.f,self.f.authority
        self.rows(f.writer,"UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s",
                  (f.tenant_id,))
        req=a.build_bundle_request(context=self.context,bundle_id=uuid4(),
                                  notice_id=f.notice_id,approval_id=f.approval_id)
        self.service_refusal("MISSING_BINDING",a.record_fixture_bundle,
                             f.registrar,self.context,req)
        self.read("MISSING_BINDING")

    def epoch_mutation(self, conn, sql, params=(), *, prepare=(), global_change=False,
                       increments=1, freeze_scope=None, freeze_action=None):
        f=self.f
        query=("SELECT epoch FROM activation.global_source_epoch WHERE singleton=1"
               if global_change else "SELECT source_epoch FROM activation.campus_control "
                                     "WHERE tenant_id=%s")
        args=() if global_change else (f.tenant_id,)
        if freeze_scope is not None:
            original=self.freeze_source_state(conn)
            decision=self.read()[:12]
            gucs=self.freeze_gucs(conn)
        self.rows(conn,"BEGIN")
        try:
            if freeze_scope is not None:
                self.freeze_attribution(conn)
            for statement, values in prepare:
                self.rows(conn,statement,values)
            before=self.one(conn,query,args)[0]
            if freeze_scope is not None:
                episodes=self.freeze_episodes(conn,freeze_scope)
                versions=(self.rows(conn,"SELECT version FROM spine.tenant_send_freeze WHERE tenant_id=%s",
                              (f.tenant_id,)) if freeze_scope=="tenant" else
                          self.rows(conn,"SELECT version FROM spine.send_policy WHERE policy_key='global_send_freeze'"))
                self.assertLessEqual(len(versions),1)
                version=versions[0][0]+1 if versions else 1
            affected=self.rows(conn,sql,params)
            self.assertEqual(len(affected),1,"one real source row must change")
            self.assertEqual(self.one(conn,query,args),(before+increments,))
            if freeze_scope is not None:
                frozen=freeze_action=="frozen"
                if freeze_scope=="tenant":
                    self.assertEqual(self.one(conn,"SELECT frozen,version,thrown_by,reason FROM "
                        "spine.tenant_send_freeze WHERE tenant_id=%s",(f.tenant_id,)),
                        (frozen,version,FREEZE_ACTOR,FREEZE_REASON))
                else:
                    self.assertEqual(self.one(conn,"SELECT (value->>'frozen')::boolean,version "
                        "FROM spine.send_policy WHERE policy_key='global_send_freeze'"),(frozen,version))
                self.assert_freeze_episode(conn,freeze_scope,episodes,freeze_action)
            # Successful source-hook execution is distinct from incumbent refusals.
        finally:
            conn.rollback()
        if freeze_scope is not None:
            self.assertEqual(self.freeze_source_state(conn),original)
            self.assertEqual(self.read()[:12],decision)
            self.assertEqual(self.freeze_gucs(conn),gucs,"transaction-local attribution must end")

    def incumbent_freeze_refusal(self, conn, sql, params=(), *, prepare=(),
                                 state="P0001", message, constraint=None):
        # 0083's unreachable source states are refused by the incumbent schema,
        # not scored as successful activation-hook coverage or ACT1 domain errors.
        original=self.freeze_source_state(conn)
        decision=self.read()[:12]
        gucs=self.freeze_gucs(conn)
        self.rows(conn,"BEGIN")
        try:
            self.freeze_attribution(conn)
            for statement,values in prepare:
                self.rows(conn,statement,values)
            before=self.freeze_source_state(conn)
            self.rows(conn,"SAVEPOINT act1_incumbent_freeze_refusal")
            try:
                self.rows(conn,sql,params)
            except Exception as exc:
                if getattr(exc,"sqlstate",None)!=state:
                    raise
                self.assertEqual(exc.diag.message_primary,message)
                if constraint is not None:
                    self.assertEqual(exc.diag.constraint_name,constraint)
            else:
                self.fail("incumbent-prohibited freeze construction succeeded")
            self.rows(conn,"ROLLBACK TO SAVEPOINT act1_incumbent_freeze_refusal")
            self.assertEqual(self.freeze_source_state(conn),before)
            self.rows(conn,"RELEASE SAVEPOINT act1_incumbent_freeze_refusal")
        finally:
            conn.rollback()
        self.assertEqual(self.freeze_source_state(conn),original)
        self.assertEqual(self.read()[:12],decision)
        self.assertEqual(self.freeze_gucs(conn),gucs,"transaction-local attribution must end")

    def test_complete_admitted_source_hook_matrix(self):
        f=self.f
        variants=getattr(f,"source_variants",None)
        if not isinstance(variants,SourceVariants):
            raise UnqualifiedSetup("owned same-tenant source variants not supplied")
        if self.one(f.observer,"SELECT current_user,spine.current_tenant()")!=(f.creator,f.tenant_id):
            raise UnqualifiedSetup("source maintenance principal/context not frozen creator")
        self.live()
        tid,nid,oid,aid=f.tenant_id,f.notice_id,f.actor_operator_id,f.approval_id
        actor,token=uuid4(),uuid4()
        actor_insert=("INSERT INTO spine.operators (tenant_id,operator_id,handle,display_name,"
            "password_hash,active) VALUES (%s,%s,'act1-extra-fixture','ACT1 Extra Fixture Operator',"
            "crypt('act1-fixture-nonproduction',gen_salt('bf')),true) RETURNING operator_id",(tid,actor))
        token_insert=("INSERT INTO spine.approval_tokens (tenant_id,token_id,approval_id,kind,digest,"
            "revoked_at) SELECT %s,%s,approval_id,'case',snapshot_digest,clock_timestamp() "
            "FROM spine.approvals WHERE tenant_id=%s AND approval_id=%s RETURNING token_id",
            (tid,token,tid,aid))
        pending=("UPDATE spine.notices SET state='pending_approval',approval_id=NULL "
                 "WHERE tenant_id=%s AND notice_id=%s",(tid,nid))
        # Every tuple is a fixed declared field/operation, not supplied SQL or a fake
        # algorithm. Alternative coherent source rows are prepared by the owner.
        cases=[
            ("tenant.synthetic",f.writer,"UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s RETURNING tenant_id",(tid,),()),
            ("tenant.timezone",f.writer,"UPDATE spine.tenants SET timezone='Etc/UTC' WHERE tenant_id=%s RETURNING tenant_id",(tid,),()),
            ("operator.insert",f.observer,*actor_insert,()),
            ("operator.delete",f.observer,"DELETE FROM spine.operators WHERE tenant_id=%s AND operator_id=%s RETURNING operator_id",(tid,actor),(actor_insert,)),
            ("operator.identity",f.observer,"UPDATE spine.operators SET operator_id=%s WHERE tenant_id=%s AND operator_id=%s RETURNING operator_id",(uuid4(),tid,actor),(actor_insert,)),
            ("operator.active",f.writer,"UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s RETURNING operator_id",(tid,oid),()),
            ("operator.name",f.writer,"UPDATE spine.operators SET display_name='ACT1 Changed Fixture Operator' WHERE tenant_id=%s AND operator_id=%s RETURNING operator_id",(tid,oid),()),
            ("notice.approval",f.writer,"UPDATE spine.notices SET approval_id=%s WHERE tenant_id=%s AND notice_id=%s RETURNING notice_id",(variants.approval_id,tid,nid),(pending,)),
            ("notice.card",f.writer,"UPDATE spine.notices SET card_id=%s WHERE tenant_id=%s AND notice_id=%s RETURNING notice_id",(variants.card_id,tid,nid),(pending,)),
            ("notice.release",f.writer,"UPDATE spine.notices SET template_release=%s WHERE tenant_id=%s AND notice_id=%s RETURNING notice_id",(variants.template_release,tid,nid),(pending,)),
            ("notice.template",f.writer,"UPDATE spine.notices SET template_id=%s WHERE tenant_id=%s AND notice_id=%s RETURNING notice_id",(variants.template_id,tid,nid),(pending,)),
            ("notice.slots",f.writer,"UPDATE spine.notices SET template_slots=%s::jsonb WHERE tenant_id=%s AND notice_id=%s RETURNING notice_id",(json.dumps(variants.template_slots),tid,nid),(pending,)),
            ("notice.instruction",f.writer,"UPDATE spine.notices SET instruction='Use the fictional east entrance.' WHERE tenant_id=%s AND notice_id=%s RETURNING notice_id",(tid,nid),(pending,)),
            ("notice.urgency",f.writer,"UPDATE spine.notices SET urgency=CASE WHEN urgency='routine' THEN 'elevated' ELSE 'routine' END WHERE tenant_id=%s AND notice_id=%s RETURNING notice_id",(tid,nid),()),
            ("notice.safety",f.writer,"UPDATE spine.notices SET safety_adjacent=NOT safety_adjacent WHERE tenant_id=%s AND notice_id=%s RETURNING notice_id",(tid,nid),()),
            ("notice.harm",f.writer,"UPDATE spine.notices SET harm_correction=NOT harm_correction WHERE tenant_id=%s AND notice_id=%s RETURNING notice_id",(tid,nid),(pending,)),
            ("notice.expiry",f.writer,"UPDATE spine.notices SET expiry=expiry+interval '1 second' WHERE tenant_id=%s AND notice_id=%s RETURNING notice_id",(tid,nid),()),
            ("notice.exit",f.writer,*pending),
            ("token.insert",f.writer,*token_insert,()),
            ("token.delete",f.observer,"DELETE FROM spine.approval_tokens WHERE tenant_id=%s AND token_id=%s RETURNING token_id",(tid,token),(token_insert,)),
            ("token.identity",f.writer,"UPDATE spine.approval_tokens SET token_id=%s WHERE tenant_id=%s AND token_id=%s RETURNING token_id",(uuid4(),tid,token),(token_insert,)),
            ("token.approval",f.writer,"UPDATE spine.approval_tokens SET approval_id=%s WHERE tenant_id=%s AND token_id=%s RETURNING token_id",(variants.approval_id,tid,token),(token_insert,)),
            ("token.digest",f.writer,"UPDATE spine.approval_tokens SET digest=decode(repeat('ab',32),'hex') WHERE tenant_id=%s AND token_id=%s RETURNING token_id",(tid,token),(token_insert,)),
            ("token.revoked",f.writer,"UPDATE spine.approval_tokens SET revoked_at=clock_timestamp() WHERE tenant_id=%s AND token_id=%s RETURNING token_id",(tid,f.case_token_id),()),
            ("token.kind",f.writer,"UPDATE spine.approval_tokens k SET kind='addition_policy',policy=(SELECT p.policy FROM spine.approval_tokens p WHERE p.tenant_id=%s AND p.token_id=%s) WHERE k.tenant_id=%s AND k.token_id=%s RETURNING k.token_id",(tid,variants.addition_token_id,tid,token),(token_insert,)),
        ]
        # Native SQL errors here remain errors, including a missing/illegal variant.
        for case in cases:
            if case[0]=="notice.exit":
                label,conn,sql,params=case
                sql+=" RETURNING notice_id"
                prep=()
            else:
                label,conn,sql,params,prep=case
            with self.subTest(source=label):
                self.epoch_mutation(conn,sql,params,prepare=prep)
        freeze_insert=("INSERT INTO spine.tenant_send_freeze(tenant_id,frozen) "
                       "VALUES (%s,true) RETURNING tenant_id",(tid,))
        if self.rows(f.app,"SELECT tenant_id FROM spine.tenant_send_freeze WHERE tenant_id=%s",(tid,)):
            raise UnqualifiedSetup("matrix fixture must start with absent tenant freeze")
        # Real first throw and thaw each write one episode and their own epoch.
        for label,sql,params,prep,action in (
            ("freeze.insert",*freeze_insert,(),"frozen"),
            ("freeze.value","UPDATE spine.tenant_send_freeze SET frozen=false WHERE tenant_id=%s "
                "RETURNING tenant_id",(tid,),(freeze_insert,),"unfrozen")):
            with self.subTest(source=label):
                self.epoch_mutation(f.observer,sql,params,prepare=prep,
                                    freeze_scope="tenant",freeze_action=action)
        for label,sql,prep,message in (
            ("freeze.absent_open","INSERT INTO spine.tenant_send_freeze(tenant_id,frozen) "
                "VALUES (%s,false) RETURNING tenant_id",(),FREEZE_NONACT_INSERT),
            ("freeze.delete","DELETE FROM spine.tenant_send_freeze WHERE tenant_id=%s "
                "RETURNING tenant_id",(freeze_insert,),FREEZE_DELETE_REFUSAL),
            ("freeze.version","UPDATE spine.tenant_send_freeze SET version=version+1 "
                "WHERE tenant_id=%s RETURNING tenant_id",(freeze_insert,),FREEZE_NONACT_UPDATE),
            ("freeze.noop","UPDATE spine.tenant_send_freeze SET frozen=frozen WHERE tenant_id=%s "
                "RETURNING tenant_id",(freeze_insert,),FREEZE_NONACT_UPDATE)):
            with self.subTest(incumbent_refusal=label):
                self.incumbent_freeze_refusal(f.observer,sql,(tid,),prepare=prep,message=message)
        for key in ("global_send_freeze","blast_radius_cap"):
            self.assertEqual(self.one(f.observer,"SELECT to_jsonb(p) FROM spine.send_policy p "
                "WHERE policy_key=%s",(key,))[0],variants.global_policy_rows[key])
        # Only the cap admits temporary absence; restore the exact captured row.
        key="blast_radius_cap"
        delete=("DELETE FROM spine.send_policy WHERE policy_key=%s RETURNING policy_key",(key,))
        for label,sql,params,prep in (
            ("version","UPDATE spine.send_policy SET version=version+1 WHERE policy_key=%s "
                "RETURNING policy_key",(key,),()),
            ("delete",*delete,()),
            ("insert","INSERT INTO spine.send_policy SELECT "
                "(jsonb_populate_record(NULL::spine.send_policy,%s::jsonb)).* RETURNING policy_key",
             (json.dumps(variants.global_policy_rows[key]),),(delete,))):
            with self.subTest(source=key,operation=label):
                self.epoch_mutation(f.observer,sql,params,prepare=prep,global_change=True)
        for label,sql,message in (
            ("delete","DELETE FROM spine.send_policy WHERE policy_key='global_send_freeze' "
                "RETURNING policy_key",FREEZE_DELETE_REFUSAL),
            ("version","UPDATE spine.send_policy SET version=version+1 "
                "WHERE policy_key='global_send_freeze' RETURNING policy_key",FREEZE_NONACT_UPDATE),
            ("noop","UPDATE spine.send_policy SET value=value "
                "WHERE policy_key='global_send_freeze' RETURNING policy_key",FREEZE_NONACT_UPDATE)):
            with self.subTest(incumbent_refusal="global_send_freeze",operation=label):
                self.incumbent_freeze_refusal(f.observer,sql,message=message)
        with self.subTest(incumbent_refusal="global_send_freeze",operation="insert_existing"):
            self.incumbent_freeze_refusal(f.observer,"INSERT INTO spine.send_policy SELECT "
                "(jsonb_populate_record(NULL::spine.send_policy,%s::jsonb)).* RETURNING policy_key",
                (json.dumps(variants.global_policy_rows["global_send_freeze"]),),state="23505",
                message='duplicate key value violates unique constraint "send_policy_pkey"',
                constraint="send_policy_pkey")
        throw=("UPDATE spine.send_policy SET value=jsonb_set(value,'{frozen}','true'::jsonb) "
               "WHERE policy_key='global_send_freeze' RETURNING policy_key",())
        if self.one(f.app,"SELECT (value->>'frozen')::boolean FROM spine.send_policy "
                    "WHERE policy_key='global_send_freeze'")!=(False,):
            raise UnqualifiedSetup("global freeze matrix needs an actually open switch")
        for label,sql,params,prep,action in (
            ("throw",*throw,(),"frozen"),
            ("lift","UPDATE spine.send_policy SET value=jsonb_set(value,'{frozen}','false'::jsonb) "
                "WHERE policy_key='global_send_freeze' RETURNING policy_key",(),(throw,),"unfrozen")):
            with self.subTest(source="global_send_freeze",operation=label):
                self.epoch_mutation(f.writer,sql,params,prepare=prep,global_change=True,
                                    freeze_scope="global",freeze_action=action)
        # Preserve the existing cap; no authority number or duration is invented.
        self.epoch_mutation(f.writer,"UPDATE spine.send_policy SET value=value || %s::jsonb "
            "WHERE policy_key='blast_radius_cap' RETURNING policy_key",
            (json.dumps({"act1_fixture_probe":True}),),global_change=True)
        self.epoch_mutation(f.writer,"UPDATE spine.approval_tokens SET revoked_at=clock_timestamp() "
            "WHERE tenant_id=%s AND token_id=%s RETURNING token_id",
            (tid,variants.addition_token_id),increments=0)
        self.assertEqual(self.read()[7],2)

    def test_denied_signed_content_preserves_epoch_and_decision(self):
        self.live()
        f=self.f
        before=self.read()
        epoch=self.one(f.app,"SELECT source_epoch FROM activation.campus_control WHERE tenant_id=%s",
                       (f.tenant_id,))
        self.rows(f.writer,"BEGIN")
        try:
            self.rows(f.writer,"UPDATE spine.notices SET instruction='Use the fictional west entrance.' "
                      "WHERE tenant_id=%s AND notice_id=%s",(f.tenant_id,f.notice_id))
        except Exception as exc:
            if getattr(exc,"sqlstate",None)!="P0001":
                raise
            self.assertTrue(exc.diag.message_primary.startswith(
                "any change to CONTENT after approval invalidates it"))
            # This is the incumbent content guard, never a claimed ACT1 refusal.
        else:
            self.fail("signed content unexpectedly changed")
        finally:
            f.writer.rollback()
        self.assertEqual(self.one(f.app,"SELECT source_epoch FROM activation.campus_control "
                                 "WHERE tenant_id=%s",(f.tenant_id,)),epoch)
        self.assertEqual(self.read()[5:12],before[5:12])

    def test_role_membership_table_ownership_and_force_rls(self):
        f=self.f
        for role in ("spine_activation_registrar","spine_activation_invalidator"):
            self.assertEqual(self.one(f.observer,"SELECT pg_has_role('spine_app',%s,'MEMBER')",
                                     (role,)),(False,))
        for table in TABLES:
            self.assertEqual(self.one(f.observer,"SELECT relowner::regrole::text,relrowsecurity,"
                "relforcerowsecurity FROM pg_catalog.pg_class WHERE oid=%s::regclass",
                ("activation."+table,)),(f.creator,table!="global_source_epoch",
                                         table!="global_source_epoch"))
        self.assertEqual(self.rows(f.observer,"SELECT c.relname FROM pg_catalog.pg_class c "
            "JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace "
            "WHERE n.nspname='activation' AND c.relkind='S'"),[])
        for role in ("spine_app","spine_activation_registrar"):
            self.assertEqual(self.one(f.observer,"SELECT has_schema_privilege(%s,"
                "'activation','CREATE')",(role,)),(False,))

    def test_published_fixed_bundle_vector_and_null_predecessor(self):
        f=self.f
        zero=UUID(int=0)
        value={"tenant_id":str(zero),"bundle_id":str(UUID(int=1)),"encoding_version":1,
            "capability":"notification.delivery","purpose":"wire_entry","scope_kind":"notice",
            "provenance_class":"fixture_declared","required_members":63,
            "notice_id":str(UUID(int=2)),"approval_id":str(UUID(int=3)),
            "actor_operator_id":str(UUID(int=4)),"source_epoch":0,"global_source_epoch":0,
            "supersedes_bundle_id":None}
        for i,key in enumerate(DIGESTS):
            value[key]="\\x"+(bytes([i])*32).hex()
        parts=(zero.bytes,UUID(int=1).bytes,u64(1),b"notification.delivery",b"wire_entry",
            b"notice",b"fixture_declared",u64(63),UUID(int=2).bytes,UUID(int=3).bytes,
            UUID(int=4).bytes,u64(0),u64(0),*(bytes([i])*32 for i in range(6)),b"\x00")
        expected=b"ACT1/bundle/v1\n"+lp(parts)
        self.assertEqual(self.one(f.registrar,"SELECT activation.bundle_bytes_v1("
            "jsonb_populate_record(NULL::activation.notice_bundles,%s::jsonb))",
            (json.dumps(value),)),(expected,))
        value["supersedes_bundle_id"]=str(zero)
        present=b"ACT1/bundle/v1\n"+lp(parts[:-1]+(b"\x01"+bytes(16),))
        self.assertEqual(self.one(f.registrar,"SELECT activation.bundle_bytes_v1("
            "jsonb_populate_record(NULL::activation.notice_bundles,%s::jsonb))",
            (json.dumps(value),)),(present,))
        self.assertNotEqual(sha256(expected).digest(),sha256(present).digest())

    def test_actual_creator_future_sequence_defaults(self):
        f=self.f
        probe="activation.act1_future_sequence_probe"
        self.assertEqual(self.one(f.observer,"SELECT relowner::regrole::text FROM "
            "pg_catalog.pg_class WHERE oid=%s::regclass",(probe,)),(f.creator,))
        for principal in ("spine_app","spine_activation_registrar","spine_activation_invalidator"):
            for privilege in ("USAGE","SELECT","UPDATE"):
                self.assertEqual(self.one(f.observer,"SELECT has_sequence_privilege(%s,%s,%s)",
                                         (principal,probe,privilege)),(False,))
        self.sql_error(f.app,"SELECT nextval('activation.act1_future_sequence_probe'::regclass)",
                       (),"42501")

    def test_invalidator_has_no_authority_or_source_acl(self):
        f=self.f
        role="spine_activation_invalidator"
        for table in ("activation.notice_bundles","activation.notice_acts","spine.tenants",
                      "spine.operators","spine.notices","spine.approval_tokens",
                      "spine.send_policy","spine.tenant_send_freeze"):
            for privilege in ("INSERT","UPDATE","DELETE","TRUNCATE"):
                self.assertEqual(self.one(f.observer,"SELECT has_table_privilege(%s,%s,%s)",
                                         (role,table,privilege)),(False,))
        for column in ("authority_revision","last_act_id","last_act_digest","tenant_id"):
            self.assertEqual(self.one(f.observer,"SELECT has_column_privilege(%s,"
                "'activation.campus_control',%s,'UPDATE')",(role,column)),(False,))
        self.assertEqual(self.one(f.observer,"SELECT has_column_privilege(%s,"
            "'activation.campus_control','source_epoch','UPDATE')",(role,)),(True,))
        self.assertEqual(self.one(f.observer,"SELECT has_column_privilege(%s,"
            "'activation.global_source_epoch','epoch','UPDATE')",(role,)),(True,))

    def test_missing_owner_provisioned_control_refuses(self):
        f,a=self.f,self.f.authority
        self.read("MISSING_BINDING")
        req=a.build_bundle_request(context=self.context,bundle_id=uuid4(),
                                  notice_id=f.notice_id,approval_id=f.approval_id)
        self.service_refusal("MISSING_BINDING",a.record_fixture_bundle,
                             f.registrar,self.context,req)

    def test_revoke_after_ended_notice_and_source_restore(self):
        _,b,_,auth=self.live()
        f=self.f
        self.rows(f.writer,"UPDATE spine.notices SET state='notice_resolved' "
            "WHERE tenant_id=%s AND notice_id=%s",(f.tenant_id,f.notice_id))
        self.read({"STALE_SOURCE","UNAUTHORIZED"})
        self.act(b.bundle_id,"revoke",2,auth.act_id)
        self.rows(f.writer,"UPDATE spine.notices SET state='approved' WHERE tenant_id=%s "
            "AND notice_id=%s",(f.tenant_id,f.notice_id))
        self.read({"STALE_SOURCE","REVOKED"})

    def test_revoke_when_global_policy_is_missing(self):
        _,b,_,auth=self.live()
        f=self.f
        if self.one(f.observer,"SELECT current_user,spine.current_tenant()")!=(f.creator,f.tenant_id):
            raise UnqualifiedSetup("source maintenance principal/context not frozen creator")
        # A missing required cap is lawful; 0083 protects the global switch from absence.
        original=self.one(f.observer,"SELECT to_jsonb(p) FROM spine.send_policy p "
                          "WHERE policy_key='blast_radius_cap'")[0]
        self.rows(f.observer,"DELETE FROM spine.send_policy WHERE policy_key='blast_radius_cap'")
        self.assertEqual(self.rows(f.observer,"SELECT policy_key FROM spine.send_policy "
            "WHERE policy_key='blast_radius_cap'"),[])
        try:
            self.read({"STALE_SOURCE","MALFORMED_SOURCE","MISSING_BINDING"})
            self.act(b.bundle_id,"revoke",2,auth.act_id)
        finally:
            self.rows(f.observer,"INSERT INTO spine.send_policy SELECT "
                "(jsonb_populate_record(NULL::spine.send_policy,%s::jsonb)).*",
                (json.dumps(original),))
        self.assertEqual(self.one(f.observer,"SELECT to_jsonb(p) FROM spine.send_policy p "
            "WHERE policy_key='blast_radius_cap'")[0],original)
        self.read({"REVOKED","STALE_SOURCE"})

    def test_revoke_exact_target_and_no_second_revoke(self):
        _,b,_,auth=self.live()
        f=self.f
        sql=("INSERT INTO activation.notice_acts (tenant_id,request_id,act_id,bundle_id,"
             "act_kind,actor_operator_id,expected_revision,prior_act_id) "
             "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)")
        self.sql_error(f.registrar,sql,(f.tenant_id,uuid4(),uuid4(),b.bundle_id,"revoke",
            f.actor_operator_id,2,uuid4()),"P0001")
        self.act(b.bundle_id,"revoke",2,auth.act_id)
        self.sql_error(f.registrar,sql,(f.tenant_id,uuid4(),uuid4(),b.bundle_id,"revoke",
            f.actor_operator_id,3,auth.act_id),"P0001")
        self.assertEqual(self.one(f.app,"SELECT authority_revision FROM activation.campus_control "
                                 "WHERE tenant_id=%s",(f.tenant_id,)),(3,))

    def test_revoke_tenant_then_control_and_no_global_readiness_lock(self):
        from threading import Event,Thread
        _,b,_,auth=self.live()
        f=self.f
        done,changed=Event(),Event()
        failures=[]
        result=[]
        self.rows(f.observer,"BEGIN")
        self.one(f.observer,"SELECT epoch FROM activation.global_source_epoch WHERE singleton=1 FOR UPDATE")
        self.rows(f.observer,"SAVEPOINT tenant_guard")
        self.one(f.observer,"SELECT tenant_id FROM spine.tenants WHERE tenant_id=%s FOR UPDATE",
                 (f.tenant_id,))

        def revoke():
            try:
                result.append(self.act(b.bundle_id,"revoke",2,auth.act_id)[1])
            except Exception as exc:
                failures.append(exc)
            finally:
                done.set()

        def disable():
            try:
                self.rows(f.writer,"UPDATE spine.operators SET active=false WHERE tenant_id=%s "
                    "AND operator_id=%s",(f.tenant_id,f.actor_operator_id))
            except Exception as exc:
                failures.append(exc)
            finally:
                changed.set()

        stop,source=Thread(target=revoke),Thread(target=disable)
        try:
            stop.start()
            self.wait_blocked(f.registrar,f.observer)
            source.start()
            if not changed.wait(3):
                if self.one(f.observer,"SELECT %s=ANY(pg_blocking_pids(%s))",
                    (f.registrar.info.backend_pid,f.writer.info.backend_pid))[0]:
                    self.fail("revoke took control before waiting for tenant")
                raise UnqualifiedSetup("source writer timing barrier not reached")
            if failures:
                raise failures[0]
            # Release tenant while deliberately retaining the earlier global guard.
            self.rows(f.observer,"ROLLBACK TO SAVEPOINT tenant_guard")
            if not done.wait(3):
                if self.one(f.observer,"SELECT %s=ANY(pg_blocking_pids(%s))",
                    (f.observer.info.backend_pid,f.registrar.info.backend_pid))[0]:
                    self.fail("revoke waited for global readiness guard")
                raise UnqualifiedSetup("revoke timing barrier not reached")
            if failures:
                raise failures[0]
            self.assertEqual(result[0].revision,3)
        finally:
            f.observer.rollback()
            for worker,conn in ((stop,f.registrar),(source,f.writer)):
                if worker.is_alive():
                    conn.cancel()
                if worker.ident is not None:
                    worker.join(5)
                if worker.is_alive():
                    raise UnqualifiedSetup("revoke workers not quiescent; owner recovery required")

    def wait_exact_blocker(self, waiting, expected):
        deadline=time.monotonic()+5
        while time.monotonic()<deadline:
            blockers=self.one(self.f.observer,"SELECT pg_blocking_pids(%s)",
                              (waiting.info.backend_pid,))[0]
            if blockers:
                self.assertEqual(set(blockers),{expected.info.backend_pid},
                                 "production operation blocked on the wrong guard")
                return
            time.sleep(0.01)
        raise UnqualifiedSetup("actual production guard barrier not reached")

    def test_production_reader_owns_global_tenant_control_order(self):
        from threading import Event,Thread
        _,bundle,_,auth=self.live()
        f=self.f
        done=Event()
        results,failures=[],[]
        # Independent blockers only. App enters the actual reader without a
        # witness lock or SELECT, so omitted/reversed product guards are visible.
        self.rows(f.observer,"BEGIN")
        self.one(f.observer,"SELECT epoch FROM activation.global_source_epoch "
                 "WHERE singleton=1 FOR UPDATE")
        self.rows(f.registrar,"BEGIN")
        self.one(f.registrar,"SELECT tenant_id FROM spine.tenants "
                 "WHERE tenant_id=%s FOR UPDATE",(f.tenant_id,))
        self.rows(f.writer,"BEGIN")
        self.one(f.writer,"SELECT tenant_id FROM activation.campus_control "
                 "WHERE tenant_id=%s FOR UPDATE",(f.tenant_id,))

        def reader():
            try:
                self.rows(f.app,"BEGIN")
                with f.app.cursor() as cur:
                    results.append(f.authority.require_notice_authority(cur,
                        f.authority.WitnessedTenantV1(tenant_id=f.tenant_id),
                        f.notice_id,f.approval_id))
                f.app.commit()
            except Exception as exc:
                f.app.rollback()
                failures.append(exc)
            finally:
                done.set()

        worker=Thread(target=reader)
        try:
            worker.start()
            self.wait_exact_blocker(f.app,f.observer)
            f.observer.rollback()
            self.wait_exact_blocker(f.app,f.registrar)
            f.registrar.rollback()
            self.wait_exact_blocker(f.app,f.writer)
            f.writer.rollback()
            if not done.wait(5):
                raise UnqualifiedSetup("production reader did not finish after guards released")
            if failures:
                raise failures[0]
            self.assertEqual(len(results),1)
            self.assertIsInstance(results[0],f.authority.FixtureDecisionV1)
            self.assertEqual((results[0].bundle_id,results[0].authorize_act_id,
                              results[0].authority_revision),(bundle.bundle_id,auth.act_id,2))
        finally:
            f.observer.rollback()
            f.registrar.rollback()
            f.writer.rollback()
            if worker.is_alive():
                f.app.cancel()
            if worker.ident is not None:
                worker.join(5)
            if worker.is_alive():
                raise UnqualifiedSetup("production reader not quiescent; owner recovery required")

    def test_exact_sql_nested_numeric_text_vector(self):
        # A finite SQL-text preservation vector, not broad JSONB/serializer proof.
        raw='[1.000, 9007199254740993.125, ["fixture\\ntext", "é", true, null, []]]'
        exact=self.one(self.f.registrar,"SELECT %s::jsonb::text",(raw,))[0]
        self.assertEqual(exact,raw)
        header=b"ACT1/source/v1/notice_words\n"
        expected=sha256(header+raw.encode("utf8")).digest()
        actual=self.one(self.f.registrar,"SELECT sha256(convert_to(%s,'UTF8') || "
            "convert_to(%s::jsonb::text,'UTF8'))",(header.decode("utf8"),raw))[0]
        self.assertEqual(bytes(actual),expected)

    def actual_service_mixed_cycle(self, operation):
        # 0083 refuses a freeze no-op. The ordinary cap row admits this
        # actual version mutation; 0068 owns its +1 bump and the same global
        # invalidation hook supplies the cycle's global-epoch lock.
        from threading import Event,Thread
        f,a=self.f,self.f.authority
        bundle_id=uuid4()
        if operation=="act":
            _,existing=self.bundle()
            bundle_id=existing.bundle_id
            request=a.ActRequestV1(tenant_id=f.tenant_id,request_id=uuid4(),act_id=uuid4(),
                bundle_id=bundle_id,act_kind="ratify",actor_operator_id=f.actor_operator_id,
                expected_revision=0)
        elif operation=="bundle":
            request=a.build_bundle_request(context=self.context,bundle_id=bundle_id,
                                           notice_id=f.notice_id,approval_id=f.approval_id)
        else:
            raise ValueError("finite service operation required")
        before=self.one(f.app,"SELECT t.timezone,c.source_epoch,g.epoch,p.version,"
            "c.authority_revision,c.last_act_id,c.last_act_digest FROM spine.tenants t "
            "JOIN activation.campus_control c USING(tenant_id) "
            "CROSS JOIN activation.global_source_epoch g CROSS JOIN spine.send_policy p "
            "WHERE t.tenant_id=%s AND p.policy_key='blast_radius_cap'",(f.tenant_id,))
        self.assertEqual(before[4:],(0,None,None))
        written,seek_global=Event(),Event()
        outcomes,failures={},[]

        def writer():
            try:
                self.rows(f.writer,"BEGIN")
                self.rows(f.writer,"UPDATE spine.tenants SET timezone='Etc/UTC' WHERE tenant_id=%s",
                          (f.tenant_id,))
                written.set()
                if not seek_global.wait(5):
                    raise UnqualifiedSetup("owned service cycle writer barrier not reached")
                self.rows(f.writer,"UPDATE spine.send_policy SET version=version+1 "
                          "WHERE policy_key='blast_radius_cap'")
                f.writer.commit()
                outcomes["writer"]="committed"
            except Exception as exc:
                f.writer.rollback()
                if getattr(exc,"sqlstate",None)=="40P01":
                    if type(exc).__name__!="DeadlockDetected":
                        failures.append(AssertionError("writer must expose original native DeadlockDetected"))
                    else:
                        outcomes["writer"]="40P01"
                else:
                    failures.append(exc)
                written.set()

        def service():
            try:
                # The exact production service owns its transaction and guards.
                # No registrar prelock, proxy connection, failpoint or fake API.
                if operation=="bundle":
                    result=a.record_fixture_bundle(f.registrar,self.context,request)
                else:
                    result=a.apply_fixture_act(f.registrar,self.context,request)
                outcomes["receipt"]=result
                outcomes["service"]="committed"
            except Exception as exc:
                if getattr(exc,"sqlstate",None)=="40P01":
                    if isinstance(exc,a.ActivationRefusal) or type(exc).__name__!="DeadlockDetected":
                        failures.append(AssertionError("service must expose original native DeadlockDetected"))
                    else:
                        # Original native class/state; withhold raw diagnostics.
                        outcomes["service"]="40P01"
                else:
                    failures.append(exc)

        w,s=Thread(target=writer),Thread(target=service)
        try:
            w.start()
            if not written.wait(5):
                raise UnqualifiedSetup("service cycle earlier source/control writes not reached")
            if failures:
                raise failures[0]
            s.start()
            self.wait_exact_blocker(f.registrar,f.writer)
            seek_global.set()
            w.join(10)
            s.join(10)
            if w.is_alive() or s.is_alive():
                raise UnqualifiedSetup("service native cycle lifecycle exceeded; no victim result")
        finally:
            seek_global.set()
            for worker,conn in ((w,f.writer),(s,f.registrar)):
                if worker.is_alive():
                    conn.cancel()
                if worker.ident is not None:
                    worker.join(5)
                if worker.is_alive():
                    raise UnqualifiedSetup("service cycle workers not quiescent; owner recovery required")
        if failures:
            raise failures[0]
        self.assertEqual(sum(outcomes.get(k)=="40P01" for k in ("writer","service")),1,
                         "one original deadlock error must escape; hidden retry is forbidden")
        victim="service" if outcomes["service"]=="40P01" else "writer"
        print("ACT1",operation,"actual 40P01 victim:",victim)
        self.assertEqual(f.registrar.info.transaction_status,0,"service must restore IDLE")
        self.assertEqual(self.one(f.registrar,"SELECT current_user,spine.current_tenant()"),
                         ("spine_activation_registrar",f.tenant_id))
        state=self.one(f.app,"SELECT t.timezone,c.source_epoch,g.epoch,p.version,"
            "c.authority_revision,c.last_act_id,c.last_act_digest FROM spine.tenants t "
            "JOIN activation.campus_control c USING(tenant_id) "
            "CROSS JOIN activation.global_source_epoch g CROSS JOIN spine.send_policy p "
            "WHERE t.tenant_id=%s AND p.policy_key='blast_radius_cap'",(f.tenant_id,))
        if victim=="service":
            self.assertNotIn("receipt",outcomes)
            self.assertEqual(state,("Etc/UTC",before[1]+1,before[2]+1,before[3]+1,0,None,None))
            if operation=="bundle":
                self.assertEqual(self.rows(f.app,"SELECT bundle_id FROM activation.notice_bundles "
                    "WHERE tenant_id=%s AND bundle_id=%s",(f.tenant_id,bundle_id)),[])
            else:
                self.assertEqual(self.rows(f.app,"SELECT request_id FROM activation.notice_acts "
                    "WHERE tenant_id=%s AND (request_id=%s OR act_id=%s)",
                    (f.tenant_id,request.request_id,request.act_id)),[])
                # Explicit subsequent evaluation retains request/revision identity;
                # the committed writer has staled its pre-existing source pin.
                self.service_refusal("STALE_SOURCE",a.apply_fixture_act,
                                     f.registrar,self.context,request)
        else:
            self.assertEqual(state[:4],before[:4])
            receipt=outcomes["receipt"]
            if operation=="bundle":
                self.assertIsInstance(receipt,a.BundleReceiptV1)
                self.assertEqual(state[4:],before[4:])
                self.assertEqual((receipt.bundle_id,receipt.source_epoch,receipt.global_source_epoch),
                                 (bundle_id,before[1],before[2]))
                self.assertEqual(self.one(f.app,"SELECT bundle_digest FROM activation.notice_bundles "
                    "WHERE tenant_id=%s AND bundle_id=%s",(f.tenant_id,bundle_id)),
                    (receipt.bundle_digest,))
            else:
                self.assertIsInstance(receipt,a.ActReceiptV1)
                self.assertEqual((receipt.request_id,receipt.act_id,receipt.revision),
                                 (request.request_id,request.act_id,1))
                self.assertEqual(state[4:],(1,receipt.act_id,receipt.act_digest))
                self.assertEqual(self.one(f.app,"SELECT count(*) FROM activation.notice_acts "
                    "WHERE tenant_id=%s AND request_id=%s",(f.tenant_id,request.request_id)),(1,))
        # Every source/authority outcome is checked before teardown rollback.
        # This run earns only the recorded actual victim; the other branch stays
        # unobserved unless a later independent native capture actually obtains it.

    def test_record_fixture_bundle_actual_mixed_cycle(self):
        self.actual_service_mixed_cycle("bundle")

    def test_apply_fixture_act_actual_mixed_cycle(self):
        self.actual_service_mixed_cycle("act")

    def test_same_tenant_actor_prior_bundle_binding_negatives(self):
        f=self.f
        variants=f.source_variants
        if not isinstance(variants,SourceVariants) or type(variants.other_operator_id) is not UUID:
            raise UnqualifiedSetup("dedicated active same-tenant other actor fixture required")
        other=variants.other_operator_id
        self.assertNotEqual(other,f.actor_operator_id)
        actor=self.one(f.app,"SELECT tenant_id,active,display_name FROM spine.operators "
                       "WHERE tenant_id=%s AND operator_id=%s",(f.tenant_id,other))
        self.assertEqual(actor[:2],(f.tenant_id,True))
        self.assertTrue(actor[2].strip())
        _,b1=self.bundle()
        _,r1=self.act(b1.bundle_id,"ratify",0)
        _,b2=self.bundle(predecessor=b1.bundle_id)
        _,r2=self.act(b2.bundle_id,"ratify",1)
        sql=("INSERT INTO activation.notice_acts (tenant_id,request_id,act_id,bundle_id,"
             "act_kind,actor_operator_id,expected_revision,prior_act_id) "
             "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)")
        for label,bundle,prior,operator in (
            ("actor",b1.bundle_id,r1.act_id,other),
            ("prior",b1.bundle_id,r2.act_id,f.actor_operator_id),
            ("bundle",b2.bundle_id,r1.act_id,f.actor_operator_id)):
            with self.subTest(binding=label):
                self.sql_error(f.registrar,sql,(f.tenant_id,uuid4(),uuid4(),bundle,
                    "authorize",operator,2,prior),"P0001")
        self.assertEqual(self.one(f.app,"SELECT authority_revision FROM activation.campus_control "
                                 "WHERE tenant_id=%s",(f.tenant_id,)),(2,))
        self.read("UNAUTHORIZED")

    def test_fresh_ratify_authorize_after_elapsed_and_frozen_readiness(self):
        f,a=self.f,self.f.authority
        original=self.one(f.app,"SELECT expiry FROM spine.notices WHERE tenant_id=%s "
                          "AND notice_id=%s",(f.tenant_id,f.notice_id))[0]
        self.rows(f.writer,"UPDATE spine.notices SET expiry=clock_timestamp()+interval '2 seconds' "
                  "WHERE tenant_id=%s AND notice_id=%s",(f.tenant_id,f.notice_id))
        _,expired=self.bundle()
        _,ratified=self.act(expired.bundle_id,"ratify",0)
        expiry=self.one(f.app,"SELECT expiry FROM spine.notices WHERE tenant_id=%s "
                        "AND notice_id=%s",(f.tenant_id,f.notice_id))[0]
        remaining=(expiry-self.one(f.app,"SELECT clock_timestamp()")[0]).total_seconds()
        if not 0<remaining<=2:
            raise UnqualifiedSetup("short-expiry fresh-act positive timing not reached")
        time.sleep(remaining+0.05)
        for kind,prior in (("ratify",None),("authorize",ratified.act_id)):
            req=a.ActRequestV1(tenant_id=f.tenant_id,request_id=uuid4(),act_id=uuid4(),
                bundle_id=expired.bundle_id,act_kind=kind,actor_operator_id=f.actor_operator_id,
                expected_revision=1,prior_act_id=prior)
            self.service_refusal("EXPIRED",a.apply_fixture_act,f.registrar,self.context,req)
        self.rows(f.writer,"UPDATE spine.notices SET expiry=%s WHERE tenant_id=%s AND notice_id=%s",
                  (original,f.tenant_id,f.notice_id))
        _,current=self.bundle(predecessor=expired.bundle_id)
        _,r2=self.act(current.bundle_id,"ratify",1)
        self.committed_global_freeze()
        # Freeze also changes the global source pin; the contract selects no
        # universal precedence between these two actually applicable refusals.
        for kind,prior in (("ratify",None),("authorize",r2.act_id)):
            req=a.ActRequestV1(tenant_id=f.tenant_id,request_id=uuid4(),act_id=uuid4(),
                bundle_id=current.bundle_id,act_kind=kind,actor_operator_id=f.actor_operator_id,
                expected_revision=2,prior_act_id=prior)
            with self.assertRaises(a.ActivationRefusal) as caught:
                a.apply_fixture_act(f.registrar,self.context,req)
            self.assertIn(caught.exception.code,{"FROZEN","STALE_SOURCE"})
        self.assertEqual(self.one(f.app,"SELECT authority_revision FROM activation.campus_control "
                                 "WHERE tenant_id=%s",(f.tenant_id,)),(2,))
        self.assertEqual(self.one(f.app,"SELECT count(*) FROM activation.notice_acts "
            "WHERE tenant_id=%s AND act_kind='authorize'",(f.tenant_id,)),(0,))

    def test_actual_app_and_registrar_cannot_set_role_invalidator(self):
        f=self.f
        for conn in (f.app,f.registrar):
            auth=self.one(conn,"SELECT r.rolsuper,pg_has_role(session_user,"
                "'spine_activation_invalidator','MEMBER') FROM pg_catalog.pg_roles r "
                "WHERE r.rolname=session_user")
            if auth!=(False,False):
                raise UnqualifiedSetup("SET ROLE control requires nonprivileged authenticated fixture custody")
            self.sql_error(conn,"SET ROLE spine_activation_invalidator",(),"42501")

    def test_registrar_grant_attempt_leaves_forbidden_effective_acl_unchanged(self):
        f=self.f
        check="SELECT has_table_privilege('spine_app','activation.notice_acts','INSERT')"
        self.assertEqual(self.one(f.registrar,check),(False,))
        self.rows(f.registrar,"BEGIN")
        try:
            try:
                self.rows(f.registrar,"GRANT INSERT ON activation.notice_acts TO spine_app")
            except Exception as exc:
                if getattr(exc,"sqlstate",None)!="42501":
                    raise
                f.registrar.rollback()
            # GRANT may warn and grant nothing. Its effective result is the
            # negative; no assumption that it must raise is made.
            self.assertEqual(self.one(f.registrar,check),(False,))
        finally:
            f.registrar.rollback()
        self.sql_error(f.app,"INSERT INTO activation.notice_acts "
            "(tenant_id,request_id,act_id,bundle_id,act_kind,actor_operator_id,expected_revision) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s)",(f.tenant_id,uuid4(),uuid4(),uuid4(),"ratify",
                                          f.actor_operator_id,0),"42501")


    def test_installed_function_trigger_and_constraint_closure(self):
        # G1: independent finite map; native catalogs are the observed side.
        f = self.f
        app, registrar, invalidator = (
            "spine_app", "spine_activation_registrar", "spine_activation_invalidator")
        if self.one(f.observer, "SELECT current_user,session_user") != (f.creator,f.creator):
            raise UnqualifiedSetup("actual independently authenticated creator observer required")
        self.assertEqual(self.one(f.observer, "SELECT nspowner::regrole::text FROM "
            "pg_catalog.pg_namespace WHERE nspname='activation'"), (f.creator,))
        functions = (
            ("bundle_bytes_v1", ("activation.notice_bundles",), "bytea", (registrar,)),
            ("request_bytes_v1", ("activation.notice_acts",), "bytea", (registrar,)),
            ("act_bytes_v1", ("activation.notice_acts",), "bytea", (registrar,)),
            ("source_commitments_v1", ("uuid",)*4, "record", (app, registrar)),
            ("refuse_mutation", (), "trigger", (app, registrar, invalidator)),
            ("control_before_insert", (), "trigger", ()),
            ("global_epoch_before_update", (), "trigger", (invalidator,)),
            ("control_before_update", (), "trigger", (registrar, invalidator)),
            ("bundle_before_insert", (), "trigger", (registrar,)),
            ("act_before_insert", (), "trigger", (registrar,)),
            ("act_after_insert", (), "trigger", (registrar,)),
            ("check_deferred_chain", (), "trigger", (registrar,)),
            ("read_notice_authority_v1", ("uuid",)*3, "record", (app, registrar)),
            ("invalidate_owned_source", (), "trigger", (invalidator,)),
        )
        outputs = {
            "source_commitments_v1": tuple((n, "bytea") for n in (
                "tenant_digest", "actor_digest", "notice_digest", "approval_digest",
                "policy_digest", "case_tokens_digest")) + (
                    ("source_epoch", "bigint"), ("global_source_epoch", "bigint")),
            "read_notice_authority_v1": (
                ("ok", "boolean"), ("reason", "text"), ("tenant_id", "uuid"),
                ("notice_id", "uuid"), ("approval_id", "uuid"), ("bundle_id", "uuid"),
                ("authorize_act_id", "uuid"), ("authority_revision", "bigint"),
                ("source_epoch", "bigint"), ("global_source_epoch", "bigint"),
                ("bundle_digest", "bytea"), ("provenance_class", "text"),
                ("observed_at", "timestamp with time zone")),
        }
        type_oids = {}
        for typename in {v for _, args, ret, _ in functions for v in args+(ret,)} | {
                typ for fields in outputs.values() for _, typ in fields}:
            type_oids[typename] = self.one(f.observer,
                "SELECT %s::regtype::oid", (typename,))[0]
        function_oids = {}
        for name, arguments, returns, allowed in functions:
            signature = "activation."+name+"("+",".join(arguments)+")"
            with self.subTest(signature=signature):
                row = self.one(f.observer, "SELECT p.oid,n.nspname,p.proname,"
                    "p.proargtypes::oid[],p.prorettype,p.proretset,p.prokind,"
                    "p.proowner::regrole::text,p.prosecdef,p.proconfig,l.lanname,"
                    "p.proallargtypes,p.proargmodes,p.proargnames FROM pg_catalog.pg_proc p "
                    "JOIN pg_catalog.pg_namespace n ON n.oid=p.pronamespace "
                    "JOIN pg_catalog.pg_language l ON l.oid=p.prolang "
                    "WHERE p.oid=%s::regprocedure", (signature,))
                oid = function_oids[name] = row[0]
                owner = invalidator if name == "invalidate_owned_source" else f.creator
                self.assertEqual(row[1:4], ("activation", name,
                    [type_oids[t] for t in arguments]))
                self.assertEqual(row[4:11], (type_oids[returns], name in outputs,
                    "f", owner, name == "invalidate_owned_source",
                    ["search_path=pg_catalog, pg_temp"],
                    "sql" if name in ("bundle_bytes_v1","request_bytes_v1","act_bytes_v1")
                          else "plpgsql"))
                actual_outputs = tuple((n, typ) for n, typ, mode in
                    zip(row[13] or (), row[11] or (), row[12] or ()) if mode == "t")
                self.assertEqual(actual_outputs, tuple((n, type_oids[t])
                    for n, t in outputs.get(name, ())))
                self.assertEqual(self.one(f.observer, "SELECT count(*) FROM "
                    "pg_catalog.pg_proc p,LATERAL pg_catalog.aclexplode("
                    "coalesce(p.proacl,pg_catalog.acldefault('f',p.proowner))) a "
                    "WHERE p.oid=%s AND a.privilege_type='EXECUTE' "
                    "AND (a.grantee=0 OR a.is_grantable)", (oid,)), (0,))
                for role in (app, registrar, invalidator):
                    self.assertEqual(self.one(f.observer, "SELECT "
                        "has_function_privilege(%s,%s,'EXECUTE'),"
                        "has_function_privilege(%s,%s,'EXECUTE WITH GRANT OPTION')",
                        (role, oid, role, oid)), (
                            role in allowed, role == owner))
        self.assertEqual(len(function_oids), 14)
        # Exclude only these two independently declared harmless future probes.
        probes = {self.one(f.observer, "SELECT to_regprocedure(%s)::oid", (sig,))[0]
            for sig in ("activation.act1_future_function_probe()",
                        "activation.act1_allowed_reader_probe()")}
        probes.discard(None)
        installed = {row[0] for row in self.rows(f.observer, "SELECT p.oid FROM "
            "pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid=p.pronamespace "
            "WHERE n.nspname='activation'")}
        self.assertEqual(installed-probes, set(function_oids.values()))
        for role in (app, registrar, invalidator):
            self.assertEqual(self.one(f.observer, "SELECT has_function_privilege(%s,"
                "'spine.current_tenant()','EXECUTE'),has_schema_privilege(%s,'spine','USAGE'),"
                "has_schema_privilege(%s,'activation','USAGE')", (role,role,role)),
                (True,True,True))  # external edge; no unread transitive body claim

        # tgtype bits: ROW=1, BEFORE=2, INSERT=4, DELETE=8, UPDATE=16, TRUNCATE=32.
        attachments = (
            ("spine.tenants","activation_lock_guard_no_update","refuse_mutation",18,
             ("activation_lock_guard",),False),
            ("activation.global_source_epoch","activation_lock_guard_no_update",
             "refuse_mutation",18,("activation_lock_guard",),False),
            ("activation.campus_control","activation_lock_guard_no_update",
             "refuse_mutation",18,("activation_lock_guard",),False),
            ("activation.global_source_epoch","global_epoch_no_reprovision",
             "refuse_mutation",46,(),False),
            ("activation.global_source_epoch","global_epoch_before_update",
             "global_epoch_before_update",19,(),False),
            ("activation.campus_control","control_before_insert","control_before_insert",7,(),False),
            ("activation.campus_control","control_no_delete","refuse_mutation",42,(),False),
            ("activation.campus_control","control_before_update","control_before_update",19,(),False),
            ("activation.notice_bundles","bundles_insert_only","refuse_mutation",58,(),False),
            ("activation.notice_bundles","bundle_before_insert","bundle_before_insert",7,(),False),
            ("activation.notice_acts","acts_insert_only","refuse_mutation",58,(),False),
            ("activation.notice_acts","act_before_insert","act_before_insert",7,(),False),
            ("activation.notice_acts","act_after_insert","act_after_insert",5,(),False),
            ("activation.notice_acts","acts_deferred_chain","check_deferred_chain",5,(),True),
            ("spine.tenants","activation_tenant_source","invalidate_owned_source",17,
             ("synthetic","timezone"),False),
            ("spine.operators","activation_operator_source","invalidate_owned_source",29,
             ("tenant_id","operator_id","active","display_name"),False),
            ("spine.notices","activation_notice_source","invalidate_owned_source",17,
             ("approval_id","card_id","template_release","template_id","template_slots",
              "instruction","urgency","safety_adjacent","harm_correction","expiry","state"),False),
            ("spine.approval_tokens","activation_case_source","invalidate_owned_source",29,
             ("tenant_id","token_id","approval_id","kind","digest","revoked_at"),False),
            ("spine.tenant_send_freeze","activation_freeze_source","invalidate_owned_source",29,
             ("tenant_id","frozen","version"),False),
            ("spine.send_policy","activation_policy_source","invalidate_owned_source",29,
             ("policy_key","value","version"),False),
        )
        relations = {name:self.one(f.observer,"SELECT %s::regclass::oid",(name,))[0]
            for name in {v[0] for v in attachments} | {"spine.approvals"}}

        def attributes(relation, names):
            result = []
            for name in names:
                result.append(self.one(f.observer, "SELECT attnum FROM pg_catalog.pg_attribute "
                    "WHERE attrelid=%s AND attname=%s AND NOT attisdropped AND attnum>0",
                    (relations[relation],name))[0])
            return tuple(result)

        expected_triggers = set()
        for relation, name, function, bits, columns, deferred in attachments:
            expected_triggers.add((relations[relation],name,function_oids[function],bits,
                "A",False,tuple(sorted(attributes(relation,columns))),deferred,deferred,
                deferred,0,b"",None,None,None))
        actual_triggers = {tuple(row[:6])+(tuple(sorted(row[6])),)+tuple(row[7:])
            for row in self.rows(f.observer, "SELECT tgrelid,tgname,tgfoid,tgtype,tgenabled,"
                "tgisinternal,tgattr::smallint[],tgdeferrable,tginitdeferred,tgconstraint<>0,"
                "tgnargs,tgargs,tgqual::text,tgoldtable,tgnewtable FROM pg_catalog.pg_trigger "
                "WHERE tgfoid=ANY(%s::oid[])", (list(function_oids.values()),))}
        self.assertEqual(len(expected_triggers),20)
        self.assertEqual(actual_triggers, expected_triggers,
                         "no extra, missing, disabled or rebound ACT1 attachment")

        foreign_keys = (
            ("activation.campus_control",("tenant_id",),"spine.tenants",("tenant_id",),False),
            ("activation.campus_control",("tenant_id","last_act_id"),"activation.notice_acts",
             ("tenant_id","act_id"),True),
            ("activation.notice_bundles",("tenant_id","notice_id"),"spine.notices",
             ("tenant_id","notice_id"),False),
            ("activation.notice_bundles",("tenant_id","approval_id"),"spine.approvals",
             ("tenant_id","approval_id"),False),
            ("activation.notice_bundles",("tenant_id","actor_operator_id"),"spine.operators",
             ("tenant_id","operator_id"),False),
            ("activation.notice_bundles",("tenant_id","supersedes_bundle_id"),
             "activation.notice_bundles",("tenant_id","bundle_id"),False),
            ("activation.notice_acts",("tenant_id","bundle_id"),"activation.notice_bundles",
             ("tenant_id","bundle_id"),False),
            ("activation.notice_acts",("tenant_id","prior_act_id"),"activation.notice_acts",
             ("tenant_id","act_id"),False),
            ("activation.notice_acts",("tenant_id","actor_operator_id"),"spine.operators",
             ("tenant_id","operator_id"),False),
        )
        expected_fks = {(relations[rel],attributes(rel,cols),relations[target],
            attributes(target,targetcols),"a","a","s",deferred,deferred,True)
            for rel,cols,target,targetcols,deferred in foreign_keys}
        actual_fks = {(row[0],tuple(row[1]),row[2],tuple(row[3]))+tuple(row[4:])
            for row in self.rows(f.observer, "SELECT conrelid,conkey,confrelid,confkey,"
                "confupdtype,confdeltype,confmatchtype,condeferrable,condeferred,convalidated "
                "FROM pg_catalog.pg_constraint WHERE contype='f' "
                "AND conrelid=ANY(%s::oid[])", ([relations["activation."+t] for t in TABLES],))}
        self.assertEqual(len(expected_fks),9)
        self.assertEqual(actual_fks,expected_fks)
        unique = self.one(f.observer, "SELECT contype,conkey,condeferrable,condeferred,"
            "convalidated FROM pg_catalog.pg_constraint WHERE conrelid=%s "
            "AND conname='operators_activation_tenant_operator_unique'",
            (relations["spine.operators"],))
        self.assertEqual((unique[0],tuple(unique[1]))+unique[2:],
            ("u",attributes("spine.operators",("tenant_id","operator_id")),False,False,True))
        # Pair installed closure with the real registrar chain, app read and epoch hook.
        self.source_change("UPDATE spine.tenants SET timezone='Etc/UTC' WHERE tenant_id=%s",
                           (f.tenant_id,))

    def test_ordinary_bypass_and_hostile_search_path_controls(self):
        # G2: ordinary authenticated callers, never an owner attachment or extra grant.
        f, a = self.f, self.f.authority
        _, bundle, _, authorization = self.live()
        metadata_sql = ("SELECT p.oid,p.proowner,p.prosecdef,p.proconfig,"
            "pg_catalog.pg_get_functiondef(p.oid) FROM pg_catalog.pg_proc p "
            "WHERE p.oid IN ('activation.invalidate_owned_source()'::regprocedure,"
            "'activation.refuse_mutation()'::regprocedure) ORDER BY p.oid")
        attachments_sql = ("SELECT oid,tgrelid,tgfoid,tgtype,tgenabled,tgattr::text,"
            "tgdeferrable,tginitdeferred FROM pg_catalog.pg_trigger WHERE tgfoid IN "
            "('activation.invalidate_owned_source()'::regprocedure,"
            "'activation.refuse_mutation()'::regprocedure) ORDER BY oid")
        state_sql = ("SELECT c.source_epoch,c.authority_revision,c.last_act_id,"
            "c.last_act_digest,g.epoch,t.timezone,"
            "(SELECT count(*) FROM activation.notice_bundles WHERE tenant_id=c.tenant_id),"
            "(SELECT count(*) FROM activation.notice_acts WHERE tenant_id=c.tenant_id) "
            "FROM activation.campus_control c JOIN spine.tenants t USING(tenant_id) "
            "CROSS JOIN activation.global_source_epoch g WHERE c.tenant_id=%s")
        metadata = self.rows(f.observer,metadata_sql)
        attachments = self.rows(f.observer,attachments_sql)
        before = self.one(f.app,state_sql,(f.tenant_id,))
        decision = self.read()[:12]
        replacement = ("CREATE OR REPLACE FUNCTION activation.refuse_mutation() RETURNS trigger "
            "LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp "
            "AS $$ BEGIN RETURN NEW; END $$")
        trigger = ("CREATE TRIGGER act1_g2_forbidden_attachment AFTER UPDATE OF timezone "
            "ON spine.tenants FOR EACH ROW EXECUTE FUNCTION activation.invalidate_owned_source()")
        for conn,role in ((f.app,"spine_app"),(f.registrar,"spine_activation_registrar")):
            self.assertEqual(self.one(conn,"SELECT current_user,session_user,spine.current_tenant()"),
                             (role,role,f.tenant_id))
            self.assertEqual(self.one(conn,"SELECT pg_has_role(session_user,"
                "'spine_activation_invalidator','MEMBER')"),(False,))
            self.assertEqual(self.one(conn,"SELECT has_function_privilege(current_user,"
                "'activation.invalidate_owned_source()','EXECUTE')"),(False,))
            for label,statement in (("definer","SELECT activation.invalidate_owned_source()"),
                    ("replace",replacement),("attach",trigger),
                    ("protected-role","SELECT pg_catalog.set_config("
                     "'role','spine_activation_invalidator',true)")):
                with self.subTest(role=role,bypass=label):
                    self.sql_error(conn,statement,(),"42501")
                    self.assertEqual(self.one(conn,"SELECT current_user,session_user,"
                        "spine.current_tenant()"),(role,role,f.tenant_id))
                    self.assertEqual(conn.info.transaction_status,0)
                    self.assertEqual(self.rows(f.observer,metadata_sql),metadata)
                    self.assertEqual(self.rows(f.observer,attachments_sql),attachments)
                    self.assertEqual(self.one(f.app,state_sql,(f.tenant_id,)),before)
                    self.assertEqual(self.read()[:12],decision)
            original_actor = self.one(conn,"SELECT current_setting('app.actor',true)")
            self.rows(conn,"BEGIN")
            try:
                self.rows(conn,"SELECT pg_catalog.set_config('app.actor',"
                          "'spine_activation_invalidator',true)")
                self.assertEqual(self.one(conn,"SELECT current_user,session_user,"
                    "spine.current_tenant(),current_setting('app.actor')"),
                    (role,role,f.tenant_id,"spine_activation_invalidator"))
                try:
                    self.rows(conn,"UPDATE activation.campus_control "
                        "SET activation_lock_guard=true WHERE tenant_id=%s",(f.tenant_id,))
                except Exception as exc:
                    if getattr(exc,"sqlstate",None)!="P0001":
                        raise
                    self.assertEqual(exc.diag.message_primary,"ACT1 refusal")
                    self.assertEqual(exc.diag.message_detail,"UNAUTHORIZED")
                else:
                    self.fail("custom actor GUC impersonated a protected role")
            finally:
                conn.rollback()
            # An unset custom setting may become the empty string after local reset.
            self.assertEqual(self.one(conn,"SELECT nullif(current_setting('app.actor',true),'')"),
                             (original_actor[0] or None,))
            self.assertEqual(self.one(conn,"SELECT current_user,session_user,spine.current_tenant()"),
                             (role,role,f.tenant_id))
            self.assertEqual(self.one(f.app,state_sql,(f.tenant_id,)),before)
            self.assertEqual(self.rows(f.observer,metadata_sql),metadata)
            self.assertEqual(self.rows(f.observer,attachments_sql),attachments)
            self.assertEqual(self.read()[:12],decision)
        # Granted trigger-returning helpers cannot be called as ordinary functions.
        for conn,role,names,state in (
            (f.registrar,"spine_activation_registrar",
             ("bundle_before_insert","act_before_insert","act_after_insert",
              "control_before_update","check_deferred_chain","refuse_mutation"),"0A000"),
            (f.app,"spine_app",
             ("bundle_before_insert","act_before_insert","act_after_insert",
              "control_before_update","check_deferred_chain"),"42501")):
            for name in names:
                with self.subTest(role=role,trigger_only=name):
                    self.sql_error(conn,"SELECT activation."+name+"()",(),state)
                    self.assertEqual(self.one(f.app,state_sql,(f.tenant_id,)),before)
                    self.assertEqual(self.read()[:12],decision)

        paths = [(conn,self.one(conn,"SELECT current_setting('search_path')")[0])
                 for conn in (f.app,f.registrar,f.writer)]
        commitments_sql = "SELECT * FROM activation.source_commitments_v1(%s,%s,%s,%s)"
        source_args = (f.tenant_id,f.notice_id,f.approval_id,f.actor_operator_id)
        commitments = self.one(f.app,commitments_sql,source_args)
        try:
            for conn,_ in paths:
                self.rows(conn,"SELECT pg_catalog.set_config("
                          "'search_path','pg_temp,public,pg_catalog',false)")
            observed = self.read()
            self.assertEqual(observed[:12],decision)
            self.assertEqual(self.one(f.app,commitments_sql,source_args),commitments)
            self.assertEqual(self.one(f.app,state_sql,(f.tenant_id,)),before)
            self.rows(f.writer,"UPDATE spine.tenants SET timezone='Etc/UTC' WHERE tenant_id=%s",
                      (f.tenant_id,))
            changed = self.one(f.app,state_sql,(f.tenant_id,))
            self.assertEqual(changed,(before[0]+1,)+before[1:5]+("Etc/UTC",)+before[6:])
            self.read("STALE_SOURCE")
            _,revoked = self.act(bundle.bundle_id,"revoke",2,authorization.act_id)
            _,fresh = self.bundle(predecessor=bundle.bundle_id)
            _,ratify = self.act(fresh.bundle_id,"ratify",3)
            _,authorized = self.act(fresh.bundle_id,"authorize",4,ratify.act_id)
            lawful = self.read()
            self.assertEqual(lawful[5:10],
                             (fresh.bundle_id,authorized.act_id,5,before[0]+1,before[4]))
            self.assertGreaterEqual(lawful[12],observed[12])
            self.assertEqual(revoked.revision,3)
            self.assertEqual(self.rows(f.observer,metadata_sql),metadata)
            self.assertEqual(self.rows(f.observer,attachments_sql),attachments)
            hostile_decision = lawful[:12]
        finally:
            for conn,path in paths:
                conn.rollback()
                self.rows(conn,"SELECT pg_catalog.set_config('search_path',%s,false)",(path,))
        self.assertEqual(self.read()[:12],hostile_decision)
        for conn,role in ((f.app,"spine_app"),(f.registrar,"spine_activation_registrar"),
                          (f.writer,"spine_app")):
            self.assertEqual(self.one(conn,"SELECT current_user,session_user,spine.current_tenant()"),
                             (role,role,f.tenant_id))

    def test_stored_foreign_and_self_bundle_predecessors_refuse(self):
        # G4 requires the same genuine B-chain and actual B-app observer setup as
        # the existing foreign-campus selector. No owner impersonation or fake ID.
        f,a = self.f,self.f.authority
        if self.one(f.observer,"SELECT current_user,session_user,spine.current_tenant()") != (
                "spine_app","spine_app",f.foreign_tenant_id):
            raise UnqualifiedSetup("genuine B-chain and actual trusted B app observer required")
        self.assertEqual(self.one(f.observer,"SELECT rolsuper,rolbypassrls FROM "
            "pg_catalog.pg_roles WHERE rolname=current_user"),(False,False))
        foreign = self.one(f.observer,"SELECT b.bundle_id,r.act_id,a.act_id,c.authority_revision "
            "FROM activation.notice_bundles b JOIN activation.notice_acts r "
            "ON r.tenant_id=b.tenant_id AND r.bundle_id=b.bundle_id AND r.act_kind='ratify' "
            "JOIN activation.notice_acts a ON a.tenant_id=r.tenant_id AND a.prior_act_id=r.act_id "
            "AND a.bundle_id=b.bundle_id AND a.act_kind='authorize' "
            "JOIN activation.campus_control c ON c.tenant_id=b.tenant_id "
            "AND c.last_act_id=a.act_id AND c.authority_revision=a.revision "
            "WHERE b.tenant_id=%s AND b.notice_id=%s AND b.approval_id=%s "
            "AND b.actor_operator_id=%s",(f.foreign_tenant_id,f.foreign_notice_id,
                f.foreign_approval_id,f.foreign_operator_id))
        self.assertEqual(foreign[3],2)
        foreign_decision = self.one(f.observer,
            "SELECT * FROM activation.read_notice_authority_v1(%s,%s,%s)",
            (f.foreign_tenant_id,f.foreign_notice_id,f.foreign_approval_id))[:12]
        self.assertEqual(foreign_decision[:2],(True,None))
        self.assertEqual(foreign_decision[5:8],(foreign[0],foreign[2],2))
        _,base,_,_ = self.live()
        decision = self.read()[:12]
        control_sql = ("SELECT c.source_epoch,c.authority_revision,c.last_act_id,"
            "c.last_act_digest,g.epoch FROM activation.campus_control c "
            "CROSS JOIN activation.global_source_epoch g WHERE c.tenant_id=%s")
        before = self.one(f.app,control_sql,(f.tenant_id,))
        foreign_control = self.one(f.observer,control_sql,(f.foreign_tenant_id,))
        sources_sql = "SELECT * FROM activation.source_commitments_v1(%s,%s,%s,%s)"
        source_args = (f.tenant_id,f.notice_id,f.approval_id,f.actor_operator_id)
        sources = self.one(f.app,sources_sql,source_args)
        bundles_before = self.rows(f.app,"SELECT bundle_id,bundle_digest,supersedes_bundle_id "
            "FROM activation.notice_bundles WHERE tenant_id=%s ORDER BY bundle_id",(f.tenant_id,))
        self.assertEqual(self.rows(f.app,"SELECT bundle_id FROM activation.notice_bundles "
            "WHERE tenant_id=%s AND bundle_id=%s",(f.foreign_tenant_id,foreign[0])),[])
        insert = ("INSERT INTO activation.notice_bundles (tenant_id,bundle_id,notice_id,"
            "approval_id,actor_operator_id,supersedes_bundle_id) VALUES (%s,%s,%s,%s,%s,%s)")
        foreign_request = a.build_bundle_request(context=self.context,bundle_id=uuid4(),
            notice_id=f.notice_id,approval_id=f.approval_id,supersedes_bundle_id=foreign[0])
        self.assertIsInstance(foreign_request,a.BundleRequestV1)
        self_id = uuid4()
        for label,bundle_id,predecessor in (
                ("stored-foreign",foreign_request.bundle_id,foreign[0]),
                ("direct-self",self_id,self_id)):
            with self.subTest(predecessor=label):
                # Direct SQL intentionally reaches the store's self-reference guard,
                # rather than BundleRequestV1's constructor validation.
                self.sql_error(f.registrar,insert,(f.tenant_id,bundle_id,f.notice_id,
                    f.approval_id,f.actor_operator_id,predecessor),
                    "P0001","SCOPE_MISMATCH")
                self.assertEqual(self.rows(f.app,"SELECT bundle_id FROM activation.notice_bundles "
                    "WHERE tenant_id=%s AND bundle_id=%s",(f.tenant_id,bundle_id)),[])
                self.assertEqual(self.one(f.app,control_sql,(f.tenant_id,)),before)
                self.assertEqual(self.one(f.app,sources_sql,source_args),sources)
                self.assertEqual(self.rows(f.app,"SELECT bundle_id,bundle_digest,supersedes_bundle_id "
                    "FROM activation.notice_bundles WHERE tenant_id=%s ORDER BY bundle_id",
                    (f.tenant_id,)),bundles_before)
                self.assertEqual(self.read()[:12],decision)
                self.assertEqual(self.one(f.observer,control_sql,(f.foreign_tenant_id,)),
                                 foreign_control)
                self.assertEqual(self.one(f.observer,
                    "SELECT * FROM activation.read_notice_authority_v1(%s,%s,%s)",
                    (f.foreign_tenant_id,f.foreign_notice_id,f.foreign_approval_id))[:12],
                    foreign_decision)
        _,lawful = self.bundle(predecessor=base.bundle_id)
        self.assertEqual(self.one(f.app,"SELECT supersedes_bundle_id,bundle_digest "
            "FROM activation.notice_bundles WHERE tenant_id=%s AND bundle_id=%s",
            (f.tenant_id,lawful.bundle_id)),(base.bundle_id,lawful.bundle_digest))
        self.assertEqual(self.one(f.app,control_sql,(f.tenant_id,)),before)
        self.assertEqual(self.one(f.app,sources_sql,source_args),sources)
        self.assertEqual(self.read()[:12],decision)
