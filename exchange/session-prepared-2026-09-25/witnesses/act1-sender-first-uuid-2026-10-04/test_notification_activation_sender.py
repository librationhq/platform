"""Four independent initial ACT1 sender witnesses; no automatic native setup.

Importing this file imports only the standard library. A separately qualified
caller supplies one fresh real fixture for each selected method. Missing setup
is an error, never a skip or a substitute refusal. These tests qualify only the
fixed fictional local transport; full S2-S12/D1 and repair controls remain owed.
"""
from dataclasses import FrozenInstanceError, dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from types import ModuleType
import unittest
from uuid import UUID


@dataclass(frozen=True, kw_only=True)
class ModulePin:
    name: str
    path: str
    size: int
    digest: str

    def __post_init__(self):
        if (type(self.name) is not str or type(self.path) is not str
                or not Path(self.path).is_absolute() or type(self.size) is not int
                or self.size < 0 or type(self.digest) is not str
                or re.fullmatch(r"[0-9a-f]{64}", self.digest) is None):
            raise ValueError("exact absolute module source pin required")


@dataclass(frozen=True, kw_only=True)
class NativeSenderFixture:
    """Facts/resources from the external owner; no factory, decision or callback.

    Sender pins must match the current frozen repaired source,
    not the original proposal. Caller custody qualifies the complete import and
    migration closure; this finite record does not replace that evidence.
    """
    driver: ModuleType
    authority: ModuleType
    send: ModuleType
    entry: ModuleType
    cascade: ModuleType
    compose: ModuleType
    token: ModuleType
    module_pins: tuple[ModulePin, ...]
    product_root: str
    data: object
    guard: object
    registrar: object
    observer: object
    database: str
    tenant_id: UUID
    card_id: UUID
    notice_id: UUID
    approval_id: UUID
    snapshot_id: UUID
    case_token_id: UUID
    operator_id: UUID
    outbox_id: UUID
    member_ref: str
    endpoint: str
    witnessed_tenant: object
    claimant: str = "act1-sender-fixture"
    page_base_url: str = "https://notice.example.edu"

    def __post_init__(self):
        for name in ("tenant_id", "card_id", "notice_id", "approval_id",
                     "snapshot_id", "case_token_id", "operator_id", "outbox_id"):
            if type(getattr(self, name)) is not UUID:
                raise ValueError("actual source UUID objects required")
        if (type(self.member_ref) is not str or not self.member_ref.endswith("@example.edu")
                or type(self.endpoint) is not str
                or re.fullmatch(r"555-01[0-9]{2}", self.endpoint) is None
                or type(self.database) is not str or not self.database
                or type(self.product_root) is not str
                or not Path(self.product_root).is_absolute()
                or type(self.module_pins) is not tuple
                or any(type(pin) is not ModulePin for pin in self.module_pins)
                or self.claimant != "act1-sender-fixture"
                or self.page_base_url != "https://notice.example.edu"):
            raise ValueError("exact fictional fixture facts required")


_UNCHANGED = {
    "packages.spine.activation.authority": (16942, "150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2"),
    "packages.spine.notify.compose": (53354, "ddec23b8b4692840b36ee30fa03a5110fed5a8d409702ea34176da5e47dc9452"),
    "packages.spine.notify.token": (25480, "cdeefa6c2cd7cdaca35c34760d4a1cd2caebe65a7e74ac4d7115c8b0c19665ac"),
    "packages.spine.notify.cascade": (10932, "67d2ee066a6818b1097509c287367c4150d4269a355bef5569a95306fdfab962"),
}
_REPAIRED = {
    "packages.spine.notify.send": (96444, "d81b284c0f8a61aa9dc83da6975bf710c8c8a444f6274bd72ae4f4d7c2182c1f"),
    "packages.spine.notify.entry": (17380, "896a86ccb5d84c06b85958da55c2dd2cdc491a56c3b5a53742fd6535e4319cf1"),
}
_ORIGIN = ("origin_notice_id", "origin_approval_id", "origin_bundle_id",
           "origin_authorize_act_id", "origin_authority_revision", "origin_source_epoch",
           "origin_global_source_epoch", "origin_bundle_digest", "origin_provenance_class")
# Exact fixed relations, not caller-selected SQL. PostgreSQL renders complete
# row JSON as text so baseline equality does not round-trip numbers through Python.
_TENANT_ROWS = {
    "outbox": "spine.outbox", "notices": "spine.notices",
    "deliveries": "spine.delivery_projections", "staging": "spine.event_staging",
    "events": "spine.events", "chain": "spine.chain_state",
    "admissions": "activation.notice_delivery_admissions",
    "bundles": "activation.notice_bundles", "acts": "activation.notice_acts",
    "control": "activation.campus_control", "approvals": "spine.approvals",
    "tokens": "spine.approval_tokens", "contacts": "spine.member_contacts",
    "tenants": "spine.tenants", "freeze": "spine.tenant_send_freeze",
    "suppressions": "spine.channel_suppressions", "memberships": "spine.memberships",
    "declarations": "spine.declared_dependencies", "snapshots": "spine.impact_snapshots",
}
_WORKFLOW = frozenset(("outbox", "notices", "deliveries", "staging", "admissions"))


class NotificationActivationSender(unittest.TestCase):
    fixtures: dict[str, NativeSenderFixture] = {}

    def _rows(self, conn, sql, params=()):
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _one(self, conn, sql, params=()):
        rows = self._rows(conn, sql, params)
        self.assertEqual(len(rows), 1, "missing/ambiguous actual fixture row")
        return rows[0]

    def _snapshot(self, f, conn):
        result = {}
        for key, relation in _TENANT_ROWS.items():
            result[key] = tuple(row[0] for row in self._rows(conn,
                "SELECT to_jsonb(q)::text FROM " + relation + " q WHERE tenant_id=%s ORDER BY 1",
                (f.tenant_id,)))
        result["global"] = tuple(row[0] for row in self._rows(conn,
            "SELECT to_jsonb(q)::text FROM activation.global_source_epoch q ORDER BY 1"))
        result["policies"] = tuple(row[0] for row in self._rows(conn,
            "SELECT to_jsonb(q)::text FROM spine.send_policy q ORDER BY 1"))
        return result

    def _sessions(self, f):
        stamps = []
        pids = []
        for label, conn, role in (("data", f.data, "spine_app"),
                                 ("guard", f.guard, "spine_app"),
                                 ("registrar", f.registrar, "spine_activation_registrar"),
                                 ("observer", f.observer, "spine_app")):
            self.assertIsInstance(conn, f.driver.Connection)
            self.assertFalse(conn.closed)
            self.assertIs(conn.autocommit, True)
            self.assertEqual(conn.info.transaction_status, 0)
            row = self._one(conn,
                "SELECT current_database(),current_user,session_user,pg_backend_pid(),"
                "inet_server_addr()::text,inet_server_port(),spine.current_tenant(),"
                "current_setting('app.tenant_id',true),current_setting('application_name'),"
                "current_setting('transaction_isolation'),r.rolsuper,r.rolbypassrls,"
                "r.rolcreatedb,r.rolcreaterole,r.rolreplication,"
                "EXISTS(SELECT 1 FROM pg_catalog.pg_namespace n WHERE "
                "n.nspname IN ('spine','activation') AND n.nspowner=r.oid),"
                "pg_has_role(session_user,'spine_activation_invalidator','MEMBER'),"
                "EXISTS(SELECT 1 FROM pg_catalog.pg_namespace n WHERE "
                "n.nspname IN ('spine','activation') AND pg_has_role(r.oid,n.nspowner,'MEMBER')),"
                "current_setting('TimeZone') "
                "FROM pg_catalog.pg_roles r WHERE r.rolname=session_user")
            self.assertEqual(row[:3], (f.database, role, role), label)
            self.assertEqual(row[6], f.tenant_id, label)
            self.assertEqual(UUID(row[7]), f.tenant_id, label)
            self.assertEqual(row[9], "read committed", label)
            self.assertEqual(row[10:18], (False,) * 8, label)
            self.assertEqual(row[18], "UTC", label)
            pids.append(row[3])
            stamps.append(row)
        self.assertEqual(len(set(pids)), 4)
        for stamp in stamps[1:]:
            self.assertEqual(stamps[0][4:6], stamp[4:6])
        return tuple(stamps)

    def _fixture(self, *, synthetic, granted):
        f = self.fixtures.get(self._testMethodName)
        if type(f) is not NativeSenderFixture:
            raise RuntimeError("external qualified fresh NativeSenderFixture required; no auto-setup")
        f.__post_init__()
        bindings = {"psycopg": f.driver, "packages.spine.activation.authority": f.authority,
            "packages.spine.notify.send": f.send, "packages.spine.notify.entry": f.entry,
            "packages.spine.notify.cascade": f.cascade, "packages.spine.notify.compose": f.compose,
            "packages.spine.notify.token": f.token}
        pins = {pin.name: pin for pin in f.module_pins}
        self.assertEqual(len(pins), len(f.module_pins))
        self.assertEqual(set(pins), set(bindings))
        for name, module in bindings.items():
            self.assertIs(type(module), ModuleType)
            self.assertEqual(module.__name__, name)
            pin = pins[name]
            path = Path(module.__file__).resolve()
            self.assertEqual(path, Path(pin.path).resolve())
            b = path.read_bytes()
            self.assertEqual((len(b), sha256(b).hexdigest()), (pin.size, pin.digest))
            if name != "psycopg":
                expected = Path(f.product_root) / (name.replace(".", "/") + ".py")
                self.assertEqual(path, expected.resolve())
            if name in _UNCHANGED or name in _REPAIRED:
                self.assertEqual((pin.size, pin.digest), (_UNCHANGED | _REPAIRED)[name])
        self.assertEqual((f.driver.__version__, f.driver.pq.__impl__), ("3.3.4", "binary"))
        self.assertIs(type(f.witnessed_tenant), f.authority.WitnessedTenantV1)
        self.assertEqual(f.witnessed_tenant.tenant_id, f.tenant_id)
        self.assertEqual(os.environ.get("SPINE_PAGE_BASE_URL", "https://notice.example.edu"), f.page_base_url)
        stamps = self._sessions(f)
        facts = self._one(f.observer,
            "SELECT n.card_id,n.approval_id,n.state,n.expiry,n.urgency,n.safety_adjacent,"
            "n.harm_correction,a.artifact,a.rendering_hash,a.snapshot_digest,t.synthetic,t.timezone,"
            "clock_timestamp(),n.template_release,n.template_id,n.template_slots,n.instruction "
            "FROM spine.notices n JOIN spine.approvals a "
            "ON (a.tenant_id,a.approval_id)=(n.tenant_id,n.approval_id) "
            "JOIN spine.tenants t ON t.tenant_id=n.tenant_id "
            "WHERE n.tenant_id=%s AND n.notice_id=%s", (f.tenant_id, f.notice_id))
        self.assertEqual(facts[:3], (f.card_id, f.approval_id, "approved"))
        expiry, urgency, safety, harm, artifact = facts[3:8]
        self.assertIs(type(expiry), datetime)
        self.assertGreater(expiry, facts[12])
        self.assertEqual((urgency, safety, harm), ("elevated", False, False))
        self.assertIs(facts[10], synthetic)
        self.assertIs(type(artifact), dict)
        self.assertEqual(UUID(artifact["snapshot_id"]), f.snapshot_id)
        self.assertEqual([artifact.get(k) for k in
            ("template_release", "template_id", "template_slots", "instruction")], list(facts[13:17]))
        self.assertIs(type(artifact["rendered_body"]), str)
        self.assertTrue(artifact["rendered_body"])
        self.assertEqual(len(bytes(facts[8])), 32)
        self.assertEqual(len(bytes(facts[9])), 32)
        self.assertEqual(self._one(f.observer,
            "SELECT approval_id,kind,digest,revoked_at FROM spine.approval_tokens "
            "WHERE tenant_id=%s AND token_id=%s", (f.tenant_id, f.case_token_id)),
            (f.approval_id, "case", facts[9], None))
        count, traces = self._one(f.observer,
            "SELECT recipient_count,inclusion_traces FROM spine.impact_snapshots "
            "WHERE tenant_id=%s AND snapshot_id=%s AND card_id=%s",
            (f.tenant_id, f.snapshot_id, f.card_id))
        self.assertEqual(count, 1)
        self.assertEqual(len(traces), 1)
        self.assertEqual(self._one(f.observer,
            "SELECT snapshot_id FROM spine.impact_snapshots WHERE tenant_id=%s AND card_id=%s "
            "AND NOT harm_correction ORDER BY created_at DESC,snapshot_id DESC LIMIT 1",
            (f.tenant_id, f.card_id)), (f.snapshot_id,))
        self.assertEqual(self._one(f.observer,
            "SELECT EXISTS(SELECT 1 FROM pg_catalog.pg_timezone_names WHERE name=%s)",
            (facts[11],)), (True,))
        active, display_name = self._one(f.observer,
            "SELECT active,display_name FROM spine.operators WHERE tenant_id=%s AND operator_id=%s",
            (f.tenant_id, f.operator_id))
        self.assertIs(active, True)
        self.assertIs(type(display_name), str)
        self.assertTrue(display_name.strip())
        frozen, freeze_version = self._one(f.observer,
            "SELECT frozen,version FROM spine.tenant_send_freeze WHERE tenant_id=%s", (f.tenant_id,))
        self.assertIs(frozen, False)
        self.assertIs(type(freeze_version), int)
        self.assertGreaterEqual(freeze_version, 0)
        readiness = {k: (v, version) for k, v, version in self._rows(f.observer,
            "SELECT policy_key,value,version FROM spine.send_policy WHERE policy_key IN "
            "('global_send_freeze','blast_radius_cap')")}
        self.assertEqual(set(readiness), {"global_send_freeze", "blast_radius_cap"})
        for value, version in readiness.values():
            self.assertIs(type(value), dict)
            self.assertIs(type(version), int)
            self.assertGreaterEqual(version, 0)
        self.assertIs(readiness["global_send_freeze"][0]["frozen"], False)
        cap = readiness["blast_radius_cap"][0]["cap"]
        self.assertIs(type(cap), int)
        self.assertGreaterEqual(cap, count)
        reason_refs = traces[0]["reason_refs"]
        self.assertTrue(reason_refs)
        self.assertEqual(self._rows(f.observer,
            "SELECT DISTINCT member_ref FROM spine.memberships WHERE tenant_id=%s "
            "AND membership_id=ANY(%s::uuid[]) ORDER BY member_ref", (f.tenant_id, reason_refs)),
            [(f.member_ref,)])
        self.assertEqual(self._rows(f.observer,
            "SELECT dep_id FROM spine.declared_dependencies WHERE tenant_id=%s "
            "AND dep_id=ANY(%s::uuid[])", (f.tenant_id, reason_refs)), [])
        self.assertEqual(self._rows(f.observer,
            "SELECT member_ref,channel,endpoint,opted_out FROM spine.member_contacts "
            "WHERE tenant_id=%s AND member_ref=%s AND superseded_at IS NULL",
            (f.tenant_id, f.member_ref)), [(f.member_ref, "sms", f.endpoint, False)])
        self.assertEqual(self._rows(f.observer,
            "SELECT suppression_id FROM spine.channel_suppressions WHERE tenant_id=%s "
            "AND channel='sms' AND endpoint=%s AND suppressed AND superseded_at IS NULL",
            (f.tenant_id, f.endpoint)), [])
        policy = dict(self._rows(f.observer,
            "SELECT policy_key,value FROM spine.send_policy WHERE policy_key IN "
            "('fallback_cascade_window','quiet_hours')"))
        plans = f.cascade.plan_channels(urgency=urgency, safety_adjacent=safety,
            harm_correction=harm, channels=["sms"], tenant_timezone=facts[11],
            quiet_hours=policy["quiet_hours"],
            cascade_window_minutes=int(policy["fallback_cascade_window"]["minutes"]), now=facts[12])
        self.assertEqual(len(plans), 1)
        self.assertEqual((plans[0].channel, plans[0].deferred_until, plans[0].refused), ("sms", None, False))
        self.assertEqual(self._one(f.observer,
            "SELECT state,claimant,claimed_epoch," + ",".join(_ORIGIN) +
            " FROM spine.outbox WHERE tenant_id=%s AND outbox_id=%s "
            "AND payload_ref->>'notice_id'=%s", (f.tenant_id, f.outbox_id, str(f.notice_id))),
            ("pending", None, None) + (None,) * 9)
        self.assertEqual(self._rows(f.observer,
            "SELECT delivery_id FROM spine.delivery_projections WHERE tenant_id=%s AND notice_id=%s",
            (f.tenant_id, f.notice_id)), [])
        self.assertEqual(self._rows(f.observer,
            "SELECT delivery_id FROM activation.notice_delivery_admissions WHERE tenant_id=%s",
            (f.tenant_id,)), [])
        grant = self._grant(f) if granted else None
        if not granted:
            self.assertEqual(self._one(f.observer,
                "SELECT authority_revision,last_act_id FROM activation.campus_control WHERE tenant_id=%s",
                (f.tenant_id,)), (0, None))
            self.assertEqual(self._rows(f.observer,
                "SELECT act_id FROM activation.notice_acts WHERE tenant_id=%s", (f.tenant_id,)), [])
            self.assertEqual(self._rows(f.observer,
                "SELECT bundle_id FROM activation.notice_bundles WHERE tenant_id=%s", (f.tenant_id,)), [])
        before = self._snapshot(f, f.observer)
        self.assertEqual(before, self._snapshot(f, f.data))
        return f, stamps, facts, grant, before

    def _grant(self, f):
        row = self._one(f.observer,
            "SELECT b.bundle_id,a.act_id,c.authority_revision,c.source_epoch,g.epoch,"
            "b.bundle_digest,b.source_epoch,b.global_source_epoch,a.revision,r.act_id,a.prior_act_id,"
            "b.actor_operator_id,a.actor_operator_id "
            "FROM activation.notice_bundles b JOIN activation.notice_acts a "
            "ON (a.tenant_id,a.bundle_id)=(b.tenant_id,b.bundle_id) AND a.act_kind='authorize' "
            "JOIN activation.notice_acts r ON (r.tenant_id,r.act_id)=(a.tenant_id,a.prior_act_id) "
            "AND r.act_kind='ratify' AND r.bundle_id=b.bundle_id "
            "JOIN activation.campus_control c ON c.tenant_id=b.tenant_id "
            "CROSS JOIN activation.global_source_epoch g "
            "WHERE b.tenant_id=%s AND b.notice_id=%s AND b.approval_id=%s "
            "AND NOT EXISTS(SELECT 1 FROM activation.notice_acts x WHERE x.tenant_id=b.tenant_id "
            "AND x.bundle_id=b.bundle_id AND x.act_kind='revoke')", (f.tenant_id, f.notice_id, f.approval_id))
        self.assertEqual(row[2], 2)
        self.assertEqual(row[3:5], row[6:8])
        self.assertEqual(row[8], 2)
        self.assertEqual(row[9], row[10])
        self.assertEqual(row[11:], (f.operator_id, f.operator_id))
        self.assertEqual(len(bytes(row[5])), 32)
        self.assertEqual(self._one(f.observer,
            "SELECT active FROM spine.operators WHERE tenant_id=%s AND operator_id=%s",
            (f.tenant_id, f.operator_id)), (True,))
        self.assertEqual(self._one(f.observer,
            "SELECT last_act_id FROM activation.campus_control WHERE tenant_id=%s", (f.tenant_id,)), (row[1],))
        return (f.notice_id, f.approval_id, row[0], row[1], row[2], row[3], row[4], bytes(row[5]), "fixture_declared")

    def _run(self, f, adapter, email_adapter=None):
        return f.send.run_send(f.data, tenant_id=str(f.tenant_id), outbox_id=str(f.outbox_id),
            claimant=f.claimant, adapter=adapter, email_adapter=email_adapter,
            guard_conn=f.guard, witnessed_tenant=f.witnessed_tenant)

    def _untouched(self, f, stamps, before):
        self.assertEqual(self._sessions(f), stamps)
        self.assertEqual(self._snapshot(f, f.observer), before)
        self.assertEqual(self._snapshot(f, f.data), before)
        f.data.rollback()
        f.guard.rollback()
        self.assertEqual(self._sessions(f), stamps)
        self.assertEqual(self._snapshot(f, f.observer), before)

    def test_positive_fixed_local_full_send(self):
        f, stamps, facts, origin, before = self._fixture(synthetic=True, granted=True)
        adapter = f.entry.LocalSmsReceiptV1()
        self.assertEqual(adapter.calls, ())
        result = self._run(f, adapter)
        self.assertEqual(result, {"notice_id": str(f.notice_id), "accepted": 1, "failed": 0,
            "ambiguous": 0, "unroutable": 0, "withheld": 0, "suppressed": 0, "deferred": 0, "withdrawn": 0})
        self.assertEqual(self._sessions(f), stamps)
        outbox = self._one(f.observer,
            "SELECT outbox_id,state,claimant," + ",".join(_ORIGIN) +
            " FROM spine.outbox WHERE tenant_id=%s AND outbox_id=%s", (f.tenant_id, f.outbox_id))
        self.assertEqual(outbox[:3], (f.outbox_id, "executed", f.claimant))
        self.assertEqual(outbox[3:10], origin[:7])
        self.assertEqual(bytes(outbox[10]), origin[7])
        self.assertEqual(outbox[11], origin[8])
        row = self._one(f.observer,
            "SELECT delivery_id,notice_id,recipient_ref,channel,endpoint,state,receipt_ref,"
            "attempt_count,deferred_until,page_token,accepted_at," + ",".join(_ORIGIN) +
            ",origin_outbox_id,preparation_transaction_id::text FROM spine.delivery_projections "
            "WHERE tenant_id=%s AND notice_id=%s",
            (f.tenant_id, f.notice_id))
        delivery, page_token = row[0], row[9]
        self.assertIs(type(delivery), UUID)
        self.assertIs(type(page_token), UUID)
        self.assertTrue(page_token)
        self.assertEqual(row[1:9], (f.notice_id, f.member_ref, "sms", f.endpoint,
            "gateway_accepted", "fixture:" + str(delivery), 1, None))
        self.assertIs(type(row[10]), datetime)
        self.assertEqual(row[11:18], origin[:7])
        self.assertEqual(bytes(row[18]), origin[7])
        self.assertEqual(row[19:21], ("fixture_declared", f.outbox_id))
        self.assertIs(type(row[21]), str)
        self.assertRegex(row[21], r"^[0-9]+$")
        admission = self._one(f.observer,
            "SELECT delivery_id,outbox_id,observed_authority_revision,observed_at,provenance_class "
            "FROM activation.notice_delivery_admissions WHERE tenant_id=%s", (f.tenant_id,))
        self.assertEqual(admission[:3], (delivery, f.outbox_id, origin[4]))
        self.assertEqual(admission[4], "fixture_declared")
        self.assertEqual(self._one(f.observer,
            "SELECT state,expiry FROM spine.notices WHERE tenant_id=%s AND notice_id=%s",
            (f.tenant_id, f.notice_id)), ("notice_active", facts[3]))
        self.assertIs(type(adapter.calls), tuple)
        self.assertEqual(len(adapter.calls), 1)
        call = adapter.calls[0]
        self.assertIs(type(call), f.entry.LocalSmsCallV1)
        expected = {"endpoint": f.endpoint, "body": facts[7]["rendered_body"] + "\n" + f.page_base_url + "/n/" + str(page_token),
            "client_ref": str(delivery), "tenant_id": f.tenant_id, "notice_id": f.notice_id,
            "approval_id": f.approval_id, "delivery_id": delivery, "outbox_id": f.outbox_id,
            "bundle_id": origin[2], "authorize_act_id": origin[3], "origin_authority_revision": origin[4],
            "observed_authority_revision": admission[2], "source_epoch": origin[5], "global_source_epoch": origin[6],
            "bundle_digest": origin[7], "provenance_class": "fixture_declared"}
        for name, value in expected.items():
            self.assertEqual(getattr(call, name), value, name)
        upper = self._one(f.observer, "SELECT clock_timestamp()")[0]
        self.assertIs(type(call.entered_at), datetime)
        self.assertEqual(call.entered_at.utcoffset(), timezone.utc.utcoffset(call.entered_at))
        self.assertLessEqual(facts[12], admission[3])
        self.assertLessEqual(admission[3], call.entered_at)
        self.assertLessEqual(call.entered_at, upper)
        with self.assertRaises(FrozenInstanceError):
            call.endpoint = "555-0199"
        after = self._snapshot(f, f.observer)
        for key in before.keys() - _WORKFLOW:
            self.assertEqual(after[key], before[key], key)
        self.assertTrue(set(before["staging"]).issubset(after["staging"]))
        new_events = [json.loads(row) for row in set(after["staging"]) - set(before["staging"])]
        self.assertEqual(sorted(e["literal"] for e in new_events),
            ["delivery.state_changed", "delivery.state_changed", "notice.dispatched"])
        origin_payload = {"origin_bundle_id": str(origin[2]), "origin_authorize_act_id": str(origin[3]),
            "origin_authority_revision": origin[4], "origin_source_epoch": origin[5],
            "origin_global_source_epoch": origin[6], "origin_bundle_digest": origin[7].hex(),
            "provenance_class": "fixture_declared"}
        transitions = []
        for event in new_events:
            payload = event["payload"]
            self.assertEqual(event["tenant_id"], str(f.tenant_id))
            self.assertEqual(event["card_id"], str(f.card_id))
            self.assertEqual(payload["_actor"], {"type": "system_job", "ref": "notify.send"})
            for name, value in origin_payload.items():
                self.assertEqual(payload[name], value, name)
            if event["literal"] == "notice.dispatched":
                self.assertEqual(payload["notice_id"], str(f.notice_id))
                self.assertEqual((payload["signed_count"], payload["recipient_count"], payload["withdrawn_count"]), (1, 1, 0))
                self.assertEqual(payload["channels"], {"sms": {"deferred_until": None, "reason": None}})
                self.assertEqual(payload["expiry"], facts[3].isoformat())
            else:
                self.assertEqual(payload["delivery_id"], str(delivery))
                self.assertEqual((payload["wire"], payload["channel"], payload["detail"]), ("fake", "sms", None))
                transitions.append((payload["from"], payload["to"]))
        self.assertEqual(sorted(transitions), [("queued", "sending"), ("sending", "gateway_accepted")])
        self.assertEqual(self._snapshot(f, f.data), after)
        f.data.rollback()
        f.guard.rollback()
        self.assertEqual(self._sessions(f), stamps)
        self.assertEqual(self._snapshot(f, f.observer), after)
        self.assertEqual(adapter.calls, (call,))

    def test_synthetic_without_grant_is_untouched_unauthorized(self):
        f, stamps, _, _, before = self._fixture(synthetic=True, granted=False)
        adapter = f.entry.LocalSmsReceiptV1()
        with self.assertRaises(f.authority.ActivationRefusal) as caught:
            self._run(f, adapter)
        self.assertIs(type(caught.exception), f.authority.ActivationRefusal)
        self.assertEqual((caught.exception.code, str(caught.exception)), ("UNAUTHORIZED", "UNAUTHORIZED"))
        self.assertEqual(adapter.calls, ())
        self._untouched(f, stamps, before)

    def test_fictional_nonsynthetic_is_untouched_missing_binding(self):
        f, stamps, _, _, before = self._fixture(synthetic=False, granted=False)
        adapter = f.entry.LocalSmsReceiptV1()
        with self.assertRaises(f.authority.ActivationRefusal) as caught:
            self._run(f, adapter)
        self.assertIs(type(caught.exception), f.authority.ActivationRefusal)
        self.assertEqual((caught.exception.code, str(caught.exception)), ("MISSING_BINDING", "MISSING_BINDING"))
        self.assertEqual(adapter.calls, ())
        self._untouched(f, stamps, before)

    def test_arbitrary_transport_properties_are_untouched_unbound(self):
        f, stamps, _, _, before = self._fixture(synthetic=True, granted=True)
        counters = {"send_only": 0, "provider_send": 0, "wire": 0, "send_property": 0,
                    "fake_send": 0, "sub_wire": 0, "sub_send": 0}

        class SendOnly:
            def send(self, **kwargs):
                counters["send_only"] += 1
                raise AssertionError("unsupported send-only object was invoked")

        class ProviderShaped:
            wire = "fictional-provider"
            def send(self, **kwargs):
                counters["provider_send"] += 1
                raise AssertionError("unsupported provider-shaped object was invoked")

        class MaliciousProperties:
            @property
            def wire(self):
                counters["wire"] += 1
                raise AssertionError("unsupported wire property was accessed")
            @property
            def send(self):
                counters["send_property"] += 1
                raise AssertionError("unsupported send property was accessed")

        class FakeLabel:
            wire = "fake"
            def send(self, **kwargs):
                counters["fake_send"] += 1
                raise AssertionError("fake label granted unsupported entry")

        class LocalSubclass(f.entry.LocalSmsReceiptV1):
            @property
            def wire(self):
                counters["sub_wire"] += 1
                raise AssertionError("subclass wire was accessed")
            @property
            def send(self):
                counters["sub_send"] += 1
                raise AssertionError("subclass send was accessed")

        local = f.entry.LocalSmsReceiptV1()
        subclass = LocalSubclass()
        cases = (("ordinary_send_only", SendOnly(), None),
                 ("provider_shaped", ProviderShaped(), None),
                 ("malicious_properties", MaliciousProperties(), None),
                 ("fake_label", FakeLabel(), None),
                 ("local_subclass", subclass, None),
                 ("supplied_email", local, MaliciousProperties()))
        for label, adapter, email in cases:
            with self.subTest(transport=label):
                with self.assertRaises(f.entry.EntryRefusal) as caught:
                    self._run(f, adapter, email)
                self.assertIs(type(caught.exception), f.entry.EntryRefusal)
                self.assertEqual((caught.exception.code, str(caught.exception)), ("TRANSPORT_UNBOUND", "TRANSPORT_UNBOUND"))
                self.assertEqual(counters, dict.fromkeys(counters, 0))
                self.assertEqual(local.calls, ())
                self.assertEqual(subclass.calls, ())
                self._untouched(f, stamps, before)
