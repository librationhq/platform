"""ACT1 incumbent witnesses. Source preparation only: native execution UNRUN.

A separately qualified owner supplies two already-open connections and their
exact loopback target. This module never connects, provisions, deletes or closes
a resource. Ordinary unittest discovery has no fixture binding and errors before
product imports. Baseline reachability is not a post-cure acceptance condition.
"""
from __future__ import annotations

import json
import unittest
import uuid

PRODUCT_BASIS = "f05c1bc6be77437b03643cf3e9b7aac83a8eb36b"
PAGE_BASE = "https://notice.example.edu"
ENDPOINT = "+15550101"
MEMBER = "fictional-member@example.edu"


class FixtureBindingDebt(RuntimeError):
    """Missing or incompatible apparatus is not a behavioral safety verdict."""


class FakeSMS:
    wire = "fake"

    def __init__(self):
        self.calls = []

    def send(self, *, endpoint, body, client_ref):
        self.calls.append(dict(endpoint=endpoint, body=body, client_ref=client_ref))
        return "fake-act1:" + client_ref


class IncumbentAuthority(unittest.TestCase):
    def __init__(self, methodName="runTest", *, fixture_connection=None,
                 send_connection=None, host=None, port=None, database=None,
                 fixture_role=None):
        super().__init__(methodName)
        self.fixture_connection = fixture_connection
        self.send_connection = send_connection
        self.target = (host, port, database, fixture_role)
        self.evidence = {}

    def setUp(self):
        # Ownership/permission must be bound by the future operation packet
        # BEFORE the caller opens either connection. These checks establish
        # compatibility only; accepting a connection does not grant permission.
        fc, sc = self.fixture_connection, self.send_connection
        host, port, database, fixture_role = self.target
        if (fc is None or sc is None or fc is sc
                or host not in ("127.0.0.1", "::1")
                or type(port) is not int or not 1 <= port <= 65535
                or not database or not fixture_role):
            raise FixtureBindingDebt("explicit owned loopback fixture binding required")
        import psycopg
        from psycopg.pq import TransactionStatus
        for conn, role in ((fc, fixture_role), (sc, "spine_app")):
            if not isinstance(conn, psycopg.Connection):
                raise FixtureBindingDebt("real synchronous psycopg connection required")
            info = conn.info
            if (info.host, info.port, info.dbname, info.user) != (
                    host, port, database, role):
                raise FixtureBindingDebt("connection differs from explicit target")
            if not conn.autocommit or info.transaction_status != TransactionStatus.IDLE:
                raise FixtureBindingDebt("autocommit and idle connections required")
            with conn.cursor() as cur:
                cur.execute("SHOW transaction_isolation")
                if cur.fetchone()[0] != "read committed":
                    raise FixtureBindingDebt("READ COMMITTED required")
                cur.execute("SELECT current_database(), current_user")
                if cur.fetchone() != (database, role):
                    raise FixtureBindingDebt("database or effective role differs")
        with sc.cursor() as cur:
            cur.execute("SELECT rolsuper, rolbypassrls FROM pg_roles "
                        "WHERE rolname = current_user")
            if cur.fetchone() != (False, False):
                raise FixtureBindingDebt("application role must obey RLS")
            cur.execute("SELECT EXISTS (SELECT 1 FROM pg_class c "
                        "JOIN pg_namespace n ON n.oid = c.relnamespace "
                        "WHERE n.nspname = 'spine' "
                        "AND c.relowner = (SELECT oid FROM pg_roles "
                        "WHERE rolname = current_user))")
            if cur.fetchone()[0]:
                raise FixtureBindingDebt("application role must not own spine relations")

        # Only now import the actual production constructors and entry point.
        from packages.spine.criteria.people import (
            Audience, Recipient, dedupe, seal_assessment,
            NO_DOUBT_EXPANSION_CEILING, NO_MAGNITUDE_SEEDS)
        from packages.spine.notify.compose import (
            artifact_hash, compose_notice, record_approval)
        from packages.spine.notify.dispatch import current_epoch
        from packages.spine.notify.send import run_send
        from packages.spine.notify.token import issue_token, snapshot_commitment

        self.run_send = run_send
        self.tenant_id = str(uuid.uuid4())
        stem = uuid.uuid4().hex
        self.entity = "act1-space-" + stem
        self.graph = "act1-fixture/" + stem
        self.claimant = "act1-incumbent-" + stem
        self.fake = FakeSMS()
        for conn in (fc, sc):
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (self.tenant_id,))
        # The owner retires the exclusive database after collecting evidence.
        # No DELETE/TRUNCATE/cleanup of append-only rows is attempted here.
        with fc.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants "
                        "(tenant_id, slug, display_name, synthetic, activated_at, timezone) "
                        "VALUES (%s,%s,'Example Campus (fictional)',false,now(),'UTC')",
                        (self.tenant_id, "act1-" + stem))
            cur.execute("INSERT INTO spine.releases "
                        "(release_id,kind,ratified_by,ratified_at,note) "
                        "VALUES (%s,'graph','fictional fixture author',CURRENT_DATE,"
                        "'ACT1 isolated fixture graph; no campus authority')",
                        (self.graph,))
            ontology = "synthetic-campus-ontology/v0"
            cur.execute("INSERT INTO spine.graph_releases "
                        "(tenant_id,release_id,ontology_release,compiled_from) "
                        "VALUES (%s,%s,%s,%s)",
                        (self.tenant_id, self.graph, ontology,
                         json.dumps({"fixture": "act1-incumbent"})))
            cur.execute("INSERT INTO spine.graph_nodes "
                        "(tenant_id,release_id,ontology_release,node_id,node_type,"
                        "label,epistemic_class,provenance) "
                        "VALUES (%s,%s,%s,%s,'space','Example Hall',"
                        "'asserted_fact',%s)",
                        (self.tenant_id, self.graph, ontology, self.entity,
                         json.dumps({"fixture": "act1-incumbent"})))
            cur.execute("INSERT INTO spine.cards (tenant_id,base) "
                        "VALUES (%s,'active') RETURNING card_id", (self.tenant_id,))
            self.card_id = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.audiences "
                        "(tenant_id,card_id,audience_idx) VALUES (%s,%s,0)",
                        (self.tenant_id, self.card_id))
            cur.execute("INSERT INTO spine.memberships "
                        "(tenant_id,member_ref,entity_ref,relation,valid_from,source,as_of) "
                        "VALUES (%s,%s,%s,'residence',now()-interval '30 days',"
                        "'fixture.membership',now()-interval '1 minute') "
                        "RETURNING membership_id,as_of",
                        (self.tenant_id, MEMBER, self.entity))
            membership_id, as_of = cur.fetchone()
            cur.execute("INSERT INTO spine.member_contacts "
                        "(tenant_id,member_ref,channel,endpoint,opted_out,source,as_of,"
                        "mirrored_at) VALUES (%s,%s,'sms',%s,false,'fixture.contacts',"
                        "now()-interval '1 minute',now()) RETURNING contact_id",
                        (self.tenant_id, MEMBER, ENDPOINT))
            self.contact_id = str(cur.fetchone()[0])
        # Typed source fixture, not a claim that the whole criteria graph walk ran.
        audience = dedupe(Audience(
            recipients=(Recipient(
                member_ref=MEMBER, entity_ref=self.entity, entity_path=(),
                relation="residence", source="fixture.membership", as_of=as_of,
                membership_ref=str(membership_id)),),
            freshness_threshold_seconds=3600, tenant_id=self.tenant_id,
            card_id=self.card_id, release_id=self.graph, ontology_release=ontology,
            thresholds={"depth_bound": 0, "doubt_expansion": {"doubt": False}}))
        self.snapshot_id = seal_assessment(
            fc, audience=audience, criteria_version="fixture/act1-incumbent",
            registry_thresholds={
                "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
                "magnitude_seeds": NO_MAGNITUDE_SEEDS})
        self.notice_id = compose_notice(
            fc, tenant_id=self.tenant_id, card_id=self.card_id, audience_idx=0,
            owner_ref="Avery Example (fictional)", entities=[self.entity],
            urgency="elevated", safety_adjacent=False, harm_correction=False)
        self.approval_id = record_approval(
            fc, tenant_id=self.tenant_id, notice_id=self.notice_id,
            approver_ref="Avery Example (fictional)",
            reason="Signed fictional ACT1 isolated fixture notice.")
        self.token_id = issue_token(
            fc, tenant_id=self.tenant_id, approval_id=self.approval_id, kind="case")
        with fc.cursor() as cur:
            cur.execute("INSERT INTO spine.outbox "
                        "(tenant_id,side_effect_type,payload_ref) "
                        "VALUES (%s,'notice.dispatch',%s) RETURNING outbox_id",
                        (self.tenant_id, json.dumps({"notice_id": self.notice_id})))
            self.outbox_id = str(cur.fetchone()[0])
            cur.execute("SELECT artifact,rendering_hash,snapshot_digest "
                        "FROM spine.approvals WHERE tenant_id=%s AND approval_id=%s",
                        (self.tenant_id, self.approval_id))
            self.artifact, rendering_hash, snapshot_digest = cur.fetchone()
            self.assertEqual(bytes(rendering_hash), artifact_hash(self.artifact))
            self.assertEqual(bytes(snapshot_digest), snapshot_commitment(
                fc, tenant_id=self.tenant_id, snapshot_id=self.snapshot_id))
            self.assertEqual(self.artifact["snapshot_id"], self.snapshot_id)
            self.assertEqual(self.artifact["recipient_count"], 1)
            cur.execute("SELECT digest,revoked_at FROM spine.approval_tokens "
                        "WHERE tenant_id=%s AND token_id=%s",
                        (self.tenant_id, self.token_id))
            digest, revoked = cur.fetchone()
            self.assertEqual(bytes(digest), bytes(snapshot_digest))
            self.assertIsNone(revoked)
        self.epoch = current_epoch(sc, tenant_id=self.tenant_id,
                                   notice_id=self.notice_id)
        self.assertEqual(self.epoch["approval"]["live_tokens"], [self.token_id])
        self.assertEqual(self.epoch["graph_release"], self.graph)
        self.before = self._snapshot()
        notice = json.loads(self.before["notice"][0])
        outbox = json.loads(self.before["outbox"][0])
        self.assertEqual(notice["state"], "approved")
        self.assertIs(json.loads(self.before["tenant"][0])["synthetic"], False)
        self.assertIsNotNone(json.loads(self.before["tenant"][0])["activated_at"])
        self.assertEqual(outbox["state"], "pending")
        for column in ("claimant", "claimed_at", "lease_expires_at", "claimed_epoch"):
            self.assertIsNone(outbox[column])
        self.assertEqual(self.before["deliveries"], [])
        self.evidence = {
            "basis": PRODUCT_BASIS, "target": self.target,
            "ids": dict(tenant=self.tenant_id, card=self.card_id, graph=self.graph,
                        snapshot=self.snapshot_id, notice=self.notice_id,
                        approval=self.approval_id, token=self.token_id,
                        outbox=self.outbox_id, contact=self.contact_id,
                        membership=str(membership_id)),
            "epoch": self.epoch, "before": self.before,
            "authority_premise": "fresh campus; no campus authority constructed",
            "exception": None, "calls": [], "result": None}

    def _snapshot(self):
        # Full JSON rows retain every incumbent column, including payloads,
        # lease/claim/attempt/dead-letter fields and all signed content.
        queries = {
            "tenant": ("spine.tenants", "tenant_id=%s", (self.tenant_id,)),
            "card": ("spine.cards", "tenant_id=%s AND card_id=%s",
                     (self.tenant_id, self.card_id)),
            "notice": ("spine.notices", "tenant_id=%s AND notice_id=%s",
                       (self.tenant_id, self.notice_id)),
            "approval": ("spine.approvals", "tenant_id=%s AND approval_id=%s",
                         (self.tenant_id, self.approval_id)),
            "snapshot": ("spine.impact_snapshots", "tenant_id=%s AND snapshot_id=%s",
                         (self.tenant_id, self.snapshot_id)),
            "token": ("spine.approval_tokens", "tenant_id=%s AND token_id=%s",
                      (self.tenant_id, self.token_id)),
            "outbox": ("spine.outbox", "tenant_id=%s AND outbox_id=%s",
                       (self.tenant_id, self.outbox_id)),
            "recovery_queue": ("spine.outbox", "tenant_id=%s", (self.tenant_id,)),
            "deliveries": ("spine.delivery_projections",
                           "tenant_id=%s AND notice_id=%s",
                           (self.tenant_id, self.notice_id)),
            "staging": ("spine.event_staging", "tenant_id=%s AND card_id=%s",
                        (self.tenant_id, self.card_id)),
        }
        result = {}
        with self.fixture_connection.cursor() as cur:
            for name, (table, predicate, args) in queries.items():
                # All identifiers/predicates are closed source literals above.
                cur.execute(f"SELECT to_jsonb(r)::text FROM {table} r "
                            f"WHERE {predicate} ORDER BY to_jsonb(r)::text", args)
                result[name] = [row[0] for row in cur.fetchall()]
        return result

    def _invoke(self):
        try:
            result = self.run_send(
                self.send_connection, tenant_id=self.tenant_id,
                outbox_id=self.outbox_id, claimant=self.claimant, adapter=self.fake)
        except Exception as exc:
            self.evidence["exception"] = {
                "module": type(exc).__module__, "type": type(exc).__qualname__,
                "message": str(exc)}
            # No guessed future authority error can turn infrastructure failure
            # into an intended red or an accepted safety refusal.
            raise
        else:
            self.evidence["result"] = result
            return result
        finally:
            self.evidence["calls"] = list(self.fake.calls)
            self.evidence["after"] = self._snapshot()

    def test_baseline_only_reaches_fake_without_campus_authority(self):
        result = self._invoke()
        after = self.evidence["after"]
        self.assertEqual(result["accepted"], 1)
        for key in ("failed", "ambiguous", "deferred", "unroutable",
                    "suppressed", "withdrawn", "withheld"):
            self.assertEqual(result[key], 0)
        self.assertEqual(len(after["deliveries"]), 1)
        delivery = json.loads(after["deliveries"][0])
        self.assertEqual(self.fake.calls, [{
            "endpoint": ENDPOINT,
            "body": self.artifact["rendered_body"] + "\n" + PAGE_BASE
                    + "/n/" + delivery["page_token"],
            "client_ref": delivery["delivery_id"]}])
        self.assertEqual(delivery["channel"], "sms")
        self.assertEqual(delivery["recipient_ref"], MEMBER)
        self.assertEqual(delivery["state"], "gateway_accepted")
        self.assertEqual(delivery["attempt_count"], 1)
        self.assertEqual(delivery["receipt_ref"],
                         "fake-act1:" + delivery["delivery_id"])
        self.assertIsNotNone(delivery["accepted_at"])
        self.assertEqual(json.loads(after["notice"][0])["state"], "notice_active")
        outbox = json.loads(after["outbox"][0])
        self.assertEqual(outbox["state"], "executed")
        self.assertEqual(outbox["claimant"], self.claimant)
        self.assertEqual(outbox["claimed_epoch"], self.epoch)
        for column in ("claimed_at", "lease_expires_at"):
            self.assertIsNotNone(outbox[column])
        for key in ("approval", "snapshot", "token"):
            self.assertEqual(after[key], self.before[key])
        stages = [json.loads(row) for row in after["staging"]]
        self.assertEqual(sum(r["literal"] == "notice.dispatched" for r in stages), 1)
        moves = [r["payload"] for r in stages
                 if r["literal"] == "delivery.state_changed"]
        self.assertCountEqual([(r["from"], r["to"], r["wire"], r["channel"])
                          for r in moves],
                         [("queued", "sending", "fake", "sms"),
                          ("sending", "gateway_accepted", "fake", "sms")])

    def test_safety_requires_refusal_before_claim_and_preserves_queue(self):
        # Separate TestCase setUp creates an equivalent fresh campus/notice.
        # Current incumbent returns normally. This assertion must be behavioral
        # red only after valid setup; any unexpected exception remains an error.
        self._invoke()
        after = self.evidence["after"]
        violations = []
        if self.fake.calls:
            violations.append("fake callback reached")
        for key in self.before:
            if after[key] != self.before[key]:
                violations.append(key + " changed")
        if self.evidence["exception"] is None:
            violations.append("run_send returned normally without authority refusal")
        self.assertEqual(
            violations, [],
            "ACT1 no-authority safety violation: " + "; ".join(violations)
            + ". Exact future typed refusal remains D3 debt; errors are not red.")
