"""Issue #2299 — `notify/send.py` unlocked `spine.tenants.synthetic` cutover TOCTOU.

Proves that when any send seam declares `fictional_only = True` (such as
`TwilioShapedSms`, `wire='fake'`), every committing send-side transaction in
`packages/spine/notify/send.py` locks `spine.tenants` `FOR SHARE` inside the
transaction, strictly AFTER `lock_notice_parent()` (preserving the repository's
canonical acyclic lock order `cards -> notices -> tenants`, matching
`ride_back.py` PR #2224 and tenant cutover):

  1. `_move(..., to='sending', fictional_only=True)` acquires
     `lock_notice_parent()` (`cards -> notices`) then
     `SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE`
     (never `FOR KEY SHARE`, which does NOT conflict with
     `UPDATE spine.tenants SET synthetic = false`'s `FOR NO KEY UPDATE` lock),
     and raises `NotFictional` (rolling back cleanly, calling zero wires,
     committing zero `'sending'`/`'dispatched'` rows) unless `synthetic IS TRUE`;
  2. `run_send()`'s mint transaction (`notices -> dispatching` +
     `delivery_projections` INSERTs + `notice.dispatched` seal) locks
     `lock_notice_parent()` -> `spine.tenants FOR SHARE` when any configured
     seam is `fictional_only = True`, aborting cleanly on concurrent cutover
     before minting any rows or opening any wire;
  3. `_drive_queued()` checks the enclosure before opening each recipient's
     wire AND threads `fictional_only` into `_move(..., to='sending')` (for
     both normal handoffs and past-bound failures), plus withheld/not-attempted
     writes and `_activate()`, so a mid-fan-out cutover between recipients or
     notices stops the next recipient with `NotFictional`, closes any opened
     wire unwritten, and commits zero post-cutover `'sending'`/`'dispatched'`
     rows across `run_send()`, `resume_send()`, and `release_deferred()`;
  4. Non-`fictional_only` wires on a live (`synthetic=false`) campus and
     `fictional_only` wires on a synthetic (`synthetic=true`) campus under
     restricted non-superuser `spine_app` (`NOBYPASSRLS`, `FORCE RLS`) continue
     to dispatch cleanly without AB-BA deadlocks.

Fictional data only (`example.edu`, `555-01xx` register).
"""
from __future__ import annotations

import pathlib
import sys
import threading
import time
import unittest
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import worker as worker_mod  # noqa: E402
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import artifact_hash, record_approval  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale,
    claim_for_send,
    proceed_to_wire,
)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendNotAttempted  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    NOT_ATTEMPTED_BOUND,
    RECONCILIATION_WINDOW,
    LegacySeal,
    NotFictional,
    _drive_queued,
    _move,
    mark_ambiguous,
    reconcile_ambiguous,
    record_unsendable,
    release_deferred,
    resume_send,
    run_send,
)
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.mint_statement import minted_rows  # noqa: E402

T = db_util.TENANT
CARD = "00000000-0000-4000-8000-000000002291"
NOTICE = "00000000-0000-4000-8000-000000002292"
NOTICE2 = "00000000-0000-4000-8000-000000002293"
APPROVAL = "00000000-0000-4000-8000-000000002294"
SNAPSHOT = "00000000-0000-4000-8000-000000002295"
OUTBOX = "00000000-0000-4000-8000-000000002296"
MEMBER_REF_1 = "00000000-0000-4000-8000-000000002297"
MEMBER_REF_2 = "00000000-0000-4000-8000-000000002298"
DELIV_1 = "00000000-0000-4000-8000-0000000022a1"
DELIV_2 = "00000000-0000-4000-8000-0000000022a2"
TOKEN_1 = "00000000-0000-4000-8000-0000000022b1"
TOKEN_2 = "00000000-0000-4000-8000-0000000022b2"

FIXED_NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"
RELEASE = "notify-2299-graph/v1"


def _fictional_phone(last_two: int) -> str:
    return "+1201" + f"55501{last_two:02d}"


PHONE_1 = _fictional_phone(71)
PHONE_2 = _fictional_phone(72)
EMAIL_1 = "resident-2299-1@example.edu"
EMAIL_2 = "resident-2299-2@example.edu"


def _signed_artifact() -> tuple[dict, bytes]:
    artifact = {
        "recipient_count": 2,
        "criteria_version": "v1",
        "snapshot_id": SNAPSHOT,
        "criteria_trace": {},
        "sample": [],
        "sample_suppressed": False,
        "k_threshold": 5,
        "template_release": "tmpl/v1",
        "template_id": "t-outage",
        "template_slots": {"place": "Alder Hall"},
        "instruction": "Avoid Alder Hall east entry until cleared.",
        "rendered_body": "Campus alert: avoid Alder Hall east entry until cleared.",
        "link_rule": "append:{base}/n/{page_token}",
    }
    return artifact, artifact_hash(artifact)


class _FakeOpenHandle:
    def __init__(self, endpoint, client_ref, *, on_send=None):
        self.endpoint = endpoint
        self.client_ref = client_ref
        self.on_send = on_send
        self.sent = False
        self.closed = False

    def send(self) -> str:
        self.sent = True
        if self.on_send is not None:
            self.on_send(self.endpoint, self.client_ref)
        return f"SM-{self.client_ref[:8]}"

    def close(self) -> None:
        self.closed = True


class _FictionalTwoPhaseAdapter:
    """Two-phase seam (`open_send` + `fictional_only = True`), matching `TwilioShapedSms`."""

    wire = "fake"
    fictional_only = True

    def __init__(self, *, on_open=None, on_send=None):
        self.on_open = on_open
        self.on_send = on_send
        self.opened: list[tuple[str, str]] = []
        self.handles: list[_FakeOpenHandle] = []
        self.sent: list[tuple[str, str]] = []

    def open_send(self, *, endpoint, body, client_ref):
        self.opened.append((endpoint, client_ref))
        if self.on_open is not None:
            self.on_open(endpoint, client_ref)
        handle = _FakeOpenHandle(endpoint, client_ref, on_send=self._record_send)
        self.handles.append(handle)
        return handle

    def _record_send(self, endpoint, client_ref):
        self.sent.append((endpoint, client_ref))
        if self.on_send is not None:
            self.on_send(endpoint, client_ref)

    def send(self, *, endpoint, body, client_ref):
        handle = self.open_send(endpoint=endpoint, body=body, client_ref=client_ref)
        try:
            return handle.send()
        finally:
            handle.close()


class _FictionalOnePhaseEmailAdapter:
    wire = "fake"
    fictional_only = True

    def __init__(self):
        self.sent: list[tuple[str, str]] = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append((endpoint, client_ref))
        return f"SES-{client_ref[:8]}"


class _FictionalUnreachableAdapter:
    wire = "fake"
    fictional_only = True

    def __init__(self):
        self.opens = 0

    def open_send(self, *, endpoint, body, client_ref):
        self.opens += 1
        raise SendNotAttempted("not attempted: loopback unreachable")

    def send(self, *, endpoint, body, client_ref):
        return self.open_send(endpoint=endpoint, body=body, client_ref=client_ref)


class _RealOnePhaseAdapter:
    wire = "live_sms"
    fictional_only = False

    def __init__(self):
        self.sent: list[tuple[str, str]] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, client_ref))
        return f"LIVE-{client_ref[:8]}"


class _FictionalLookupAdapter:
    wire = "fake"
    fictional_only = True

    def __init__(self, *, lookup_result=None, on_lookup=None):
        self.lookup_result = lookup_result
        self.on_lookup = on_lookup
        self.lookup_calls: list[str] = []

    def lookup(self, *, client_ref):
        self.lookup_calls.append(client_ref)
        if self.on_lookup is not None:
            self.on_lookup(client_ref)
        return self.lookup_result

    def send(self, *, endpoint, body, client_ref):
        return f"SM-{client_ref[:8]}"


class _SendLockStore:
    """In-memory connection/cursor double recording transaction boundaries,
    `spine.cards` / `spine.notices` / `spine.tenants` lock order, SQL, and writes."""

    def __init__(self, *, synthetic: bool = True, notice_state: str = "dispatching",
                 deliveries: list[dict] | None = None, on_tenant_lock=None,
                 on_notice_lock=None, outbox_state: str = "pending",
                 outbox_claimant: str | None = None,
                 outbox_epoch: dict | None = None):
        self.synthetic = synthetic
        self.notice_state = notice_state
        self.outbox_state = outbox_state
        self.outbox_claimant = outbox_claimant
        self.outbox_epoch = outbox_epoch or {
            "approval": {"approval_id": APPROVAL, "live_tokens": [], "signed_snapshot_id": SNAPSHOT},
            "freeze_state": {"global": False, "tenant": False},
            "policy_cap": {"cap": 1000},
            "graph_release": RELEASE,
        }
        self.on_tenant_lock = on_tenant_lock
        self.on_notice_lock = on_notice_lock
        self.artifact, self.rendering_hash = _signed_artifact()
        self.traces = [
            {"reason_refs": [MEMBER_REF_1]},
            {"reason_refs": [MEMBER_REF_2]},
        ]
        self.members = ["m-2299-1", "m-2299-2"]
        self.contacts = [
            ("m-2299-1", "sms", PHONE_1, False),
            ("m-2299-2", "sms", PHONE_2, False),
            ("m-2299-1", "email", EMAIL_1, False),
            ("m-2299-2", "email", EMAIL_2, False),
        ]
        self.deliveries: dict[str, dict] = {}
        for row in (deliveries or []):
            self.deliveries[row["delivery_id"]] = dict(row)
        self.statements: list[tuple[bool, str]] = []
        self.order: list[str] = []
        self.locked_tenant_reads: list[str] = []
        self.unlocked_tenant_reads: list[str] = []
        self.writes: list[str] = []
        self.rows: list[tuple] = []
        self.rowcount = 0
        self.autocommit = True
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self._tx_snapshot: dict | None = None

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        if self.info.transaction_status == TransactionStatus.INTRANS:
            yield
            return
        self.info.transaction_status = TransactionStatus.INTRANS
        self._tx_snapshot = {
            "notice_state": self.notice_state,
            "outbox_state": self.outbox_state,
            "outbox_claimant": self.outbox_claimant,
            "deliveries": {k: dict(v) for k, v in self.deliveries.items()},
            "writes_len": len(self.writes),
        }
        self.order.append("begin")
        try:
            yield
        except BaseException:
            # Mirror PostgreSQL transaction rollback cleanly.
            self.notice_state = self._tx_snapshot["notice_state"]
            self.outbox_state = self._tx_snapshot["outbox_state"]
            self.outbox_claimant = self._tx_snapshot["outbox_claimant"]
            self.deliveries = self._tx_snapshot["deliveries"]
            del self.writes[self._tx_snapshot["writes_len"]:]
            self.order.append("rollback")
            raise
        else:
            self.order.append("commit")
        finally:
            self.info.transaction_status = TransactionStatus.IDLE
            self._tx_snapshot = None

    def execute(self, sql, args=()):
        in_tx = self.info.transaction_status == TransactionStatus.INTRANS
        self.statements.append((in_tx, sql))
        self.rows = []
        self.rowcount = 0

        if sql == "SELECT spine.current_tenant()":
            self.rows = [(T,)]
        elif sql == "SHOW transaction_isolation":
            self.rows = [("read committed",)]
        elif sql.startswith("SELECT synthetic FROM spine.tenants"):
            assert "FOR KEY SHARE" not in sql, (
                "FOR KEY SHARE does not conflict with UPDATE spine.tenants SET "
                "synthetic = false (FOR NO KEY UPDATE)"
            )
            if sql.endswith("FOR SHARE"):
                assert in_tx, "FOR SHARE on spine.tenants must run inside a transaction"
                if self.on_tenant_lock is not None:
                    self.on_tenant_lock(self)
                self.locked_tenant_reads.append(sql)
                self.order.append("tenant lock")
            else:
                self.unlocked_tenant_reads.append(sql)
                self.order.append("tenant unlocked read")
            self.rows = [(self.synthetic,)]
        elif sql.startswith("SELECT card_id, audience_idx, harm_correction FROM spine.notices"):
            self.rows = [(CARD, 1, False)]
        elif sql.startswith("SELECT base, protect FROM spine.cards") and "FOR NO KEY UPDATE" in sql:
            assert in_tx, "card lock must run inside a transaction"
            self.order.append("card lock")
            self.rows = [("triaged", "protect_none")]
        elif (sql.startswith("SELECT card_id, audience_idx, harm_correction, state, approval_id")
              and "FOR NO KEY UPDATE" in sql):
            assert in_tx, "notice lock must run inside a transaction"
            if self.on_notice_lock is not None:
                self.on_notice_lock(self)
            self.order.append("notice lock")
            self.rows = [(CARD, 1, False, self.notice_state, APPROVAL)]
        elif sql.startswith("SELECT notice_id::text FROM spine.delivery_projections"):
            row = self.deliveries.get(str(args[1]))
            self.rows = [(row["notice_id"],)] if row else []
        elif sql.startswith("SELECT 1 FROM spine.delivery_projections") and "FOR NO KEY UPDATE" in sql:
            assert in_tx, "the row lock must run inside a transaction"
            row = self.deliveries.get(str(args["d"]))
            self.rows = [(1,)] if row and row["state"] == args["expect"] else []
        elif sql.startswith("UPDATE spine.delivery_projections SET state = %(to)s"):
            assert in_tx, "_move UPDATE must run inside a transaction"
            did = str(args["d"])
            expect = args["expect"]
            to = args["to"]
            row = self.deliveries.get(did)
            if row is not None and row["state"] == expect:
                row["state"] = to
                if args.get("detail") is not None:
                    row["detail"] = args["detail"]
                if args.get("ref") is not None:
                    row["receipt_ref"] = args["ref"]
                self.rowcount = 1
                self.writes.append(f"delivery:{did}:{expect}->{to}")
                self.order.append(f"write delivery:{to}")
        elif sql.startswith("UPDATE spine.delivery_projections SET detail = %s"):
            self.writes.append(f"delivery_detail:{args[2]}")
            self.order.append("write detail")
            self.rowcount = 1
        elif sql.startswith("UPDATE spine.delivery_projections SET state = 'queued'"):
            assert in_tx
            did = str(args[3])
            row = self.deliveries.get(did)
            if row is not None and row["state"] == "outcome_ambiguous":
                row["state"] = "queued"
                self.writes.append(f"delivery:{did}:outcome_ambiguous->queued")
                self.order.append("write delivery:queued")
                self.rowcount = 1
        elif sql.startswith("SELECT n.state,") and sql.endswith("FOR SHARE"):
            assert in_tx
            self.order.append("notice share lock")
            self.rows = [(self.notice_state, True)]
        elif sql.startswith("SELECT d.delivery_id, n.card_id, d.notice_id, d.channel"):
            self.rows = [
                (
                    d["delivery_id"],
                    CARD,
                    d["notice_id"],
                    d["channel"],
                    d["due_since"],
                    d.get("attempt_count", 1),
                )
                for d in self.deliveries.values()
                if d["state"] == "outcome_ambiguous"
            ]
        elif sql.startswith("SELECT payload_ref, claimed_epoch, state, claimant FROM spine.outbox"):
            self.rows = [({"notice_id": NOTICE}, self.outbox_epoch, self.outbox_state, self.outbox_claimant)]
        elif sql.startswith("UPDATE spine.outbox SET state = 'claimed'"):
            if self.outbox_state == "pending":
                self.outbox_state = "claimed"
                self.outbox_claimant = args[0]
                self.writes.append("outbox:pending->claimed")
                self.order.append("write outbox:claimed")
                self.rowcount = 1
        elif sql.startswith("UPDATE spine.outbox o SET state = 'executed'"):
            if self.outbox_state == "claimed" and self.outbox_claimant == args["c"]:
                self.outbox_state = "executed"
                self.writes.append("outbox:claimed->executed")
                self.order.append("write outbox:executed")
                self.rowcount = 1
        elif sql.startswith("UPDATE spine.outbox SET state = 'pending'"):
            if self.outbox_state == "claimed" and self.outbox_claimant == args[2]:
                self.outbox_state = "pending"
                self.outbox_claimant = None
                self.writes.append("outbox:claimed->pending")
                self.order.append("release outbox:pending")
                self.rowcount = 1
        elif sql.startswith("INSERT INTO spine.outbox"):
            self.writes.append("outbox:armed")
            self.order.append("write outbox:armed")
            self.rowcount = 1
        elif sql.startswith("SELECT d.delivery_id, n.card_id, d.updated_at, d.attempt_count"):
            self.rows = [
                (
                    d["delivery_id"],
                    CARD,
                    d["due_since"],
                    d.get("attempt_count", 1),
                )
                for d in self.deliveries.values()
                if d["state"] == "sending"
            ]
        elif sql.startswith("INSERT INTO spine.event_staging"):
            assert in_tx
            self.writes.append(f"event:{args[2]}")
            self.order.append(f"stage:{args[2]}")
            self.rowcount = 1
        elif sql.startswith("SELECT payload_ref FROM spine.outbox"):
            self.rows = [({"notice_id": NOTICE},)]
        elif sql.startswith("SELECT n.card_id, s.inclusion_traces, n.urgency"):
            self.rows = [(CARD, self.traces, "urgent", True, False)]
        elif sql.startswith("SELECT DISTINCT member_ref FROM spine.memberships"):
            self.rows = [(m,) for m in self.members]
        elif sql.startswith("SELECT member_ref, membership_id::text FROM spine.memberships"):
            self.rows = [(m, t["reason_refs"][0]) for m, t in zip(self.members, self.traces)]
        elif sql.startswith("SELECT policy_key, value FROM spine.send_policy"):
            self.rows = [
                ("fallback_cascade_window", {"minutes": 15}),
                ("quiet_hours", {"enabled": False, "start": "22:00", "end": "07:00"}),
            ]
        elif sql.startswith("SELECT timezone FROM spine.tenants"):
            self.rows = [("America/Los_Angeles",)]
        elif sql.startswith("SELECT member_ref, channel, endpoint, opted_out FROM spine.member_contacts"):
            channels = set(args[1])
            members = set(args[2])
            self.rows = [c for c in self.contacts if c[0] in members and c[1] in channels]
        elif sql.startswith("SELECT channel, endpoint FROM spine.channel_suppressions"):
            self.rows = []
        elif sql.startswith("UPDATE spine.notices SET state = 'dispatching'"):
            assert in_tx
            if self.notice_state == "approved":
                self.notice_state = "dispatching"
                self.writes.append("notice:approved->dispatching")
                self.order.append("write notice:dispatching")
                self.rows = [(FIXED_NOW + timedelta(days=7),)]
                self.rowcount = 1
        elif sql.startswith("INSERT INTO spine.delivery_projections"):
            assert in_tx
            rows = minted_rows(sql, args)
            for row in rows:
                did = f"mint-{len(self.deliveries) + 1}"
                self.deliveries[did] = {
                    "delivery_id": did,
                    "notice_id": str(row["notice_id"]),
                    "recipient_ref": row["recipient_ref"],
                    "channel": row["channel"],
                    "endpoint": row["endpoint"],
                    "page_token": TOKEN_1 if len(self.deliveries) == 0 else TOKEN_2,
                    "state": row["state"],
                    "due_since": FIXED_NOW,
                }
                self.writes.append(f"mint:{row['recipient_ref']}:{row['channel']}")
                self.order.append("mint delivery")
            self.rowcount = len(rows)
        elif sql.startswith("SELECT a.artifact, a.rendering_hash, n.urgency"):
            self.rows = [(
                self.artifact,
                self.rendering_hash,
                "urgent",
                True,
                False,
                self.artifact["template_release"],
                self.artifact["template_id"],
                self.artifact["template_slots"],
                self.artifact["instruction"],
            )]
        elif sql.startswith("SELECT inclusion_traces FROM spine.impact_snapshots"):
            self.rows = [(self.traces,)]
        elif sql.startswith("SELECT delivery_id, recipient_ref, endpoint, page_token, channel"):
            notice_id = str(args[1])
            rows = [
                (
                    d["delivery_id"],
                    d["recipient_ref"],
                    d["endpoint"],
                    d["page_token"],
                    d["channel"],
                    d["due_since"],
                )
                for d in sorted(
                    self.deliveries.values(),
                    key=lambda x: (x["recipient_ref"], x["channel"]),
                )
                if d["notice_id"] == notice_id and d["state"] == "queued"
            ]
            self.rows = rows
        elif sql.startswith("SELECT 1 FROM spine.notices n WHERE n.tenant_id = %s"):
            self.rows = [(1,)]
        elif sql.startswith("SELECT state, card_id FROM spine.notices WHERE"):
            self.rows = [(self.notice_state, CARD)]
        elif sql.startswith("SELECT state, approval_id FROM spine.notices"):
            self.rows = [(self.notice_state, APPROVAL)]
        elif sql.startswith("UPDATE spine.notices n SET state = 'notice_active'"):
            assert in_tx
            if self.notice_state == "dispatching":
                self.notice_state = "notice_active"
                self.writes.append("notice:dispatching->notice_active")
                self.order.append("write notice:notice_active")
                self.rowcount = 1
        elif sql.startswith("SELECT d.notice_id, n.card_id,"):
            seen = []
            for d in self.deliveries.values():
                if d["state"] == "queued" and d["notice_id"] not in seen:
                    seen.append(d["notice_id"])
            self.rows = [(nid, CARD, FIXED_NOW) for nid in seen]
        elif sql.startswith("SELECT count(*) FROM ("):
            self.rows = [(0,)]
        elif sql.startswith("SELECT count(*) FROM spine.delivery_projections"):
            self.rows = [(0,)]
        elif sql == "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY":
            self.rows = []
        elif sql.startswith("WITH RECURSIVE seed_snap AS"):
            # Phase 3 [P1] serious-event mode lookup: no active episode in double.
            self.rows = []
        elif sql.startswith("SELECT o.outbox_id, o.created_at, n.notice_id"):
            self.rows = []
        elif (sql.startswith("SELECT tenant_id, mode_id, activated_by")
              and "FROM spine.serious_event_modes" in sql):
            self.rows = []
        elif sql.startswith("SELECT pg_advisory_xact_lock("):
            assert in_tx, "aggregate-cap advisory lock must run inside a transaction"
            self.rows = [(None,)]
        elif sql.startswith("SELECT value, version FROM spine.send_policy"):
            self.rows = [({"cap": 150}, 1)]
        elif sql == "SELECT clock_timestamp()":
            self.rows = [(FIXED_NOW,)]
        elif sql.startswith("SELECT o.payload_ref->'aggregate_cap_hold' FROM spine.outbox"):
            self.rows = []
        elif sql.startswith("SELECT n.approval_id, a.approver_ref, a.artifact,"):
            self.rows = [(APPROVAL, APPROVER, self.artifact, len(self.members), self.traces)]
        elif sql.startswith("SELECT DISTINCT recipient_ref,"):
            self.rows = []
        elif sql.startswith("SELECT n.notice_id::text,"):
            self.rows = []
        elif sql.startswith("SELECT d.notice_id::text,"):
            self.rows = []
        elif sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.delivery_projections"):
            nid = str(args[1])
            routable = set(args[3])
            has_row = any(
                d["notice_id"] == nid
                and d["state"] == "queued"
                and d["channel"] in routable
                for d in self.deliveries.values()
            )
            self.rows = [(has_row,)]
        else:
            raise AssertionError(f"unexpected SQL in double: {sql}")

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return list(self.rows)


class NotifySendSyntheticToctouContract(unittest.TestCase):
    """Zero-DB contract, SQL lock-order, and cutover-refusal tests for #2299."""

    def _two_queued_deliveries(self, *, due_since=FIXED_NOW):
        return [
            {
                "delivery_id": DELIV_1,
                "notice_id": NOTICE,
                "recipient_ref": "m-2299-1",
                "channel": "sms",
                "endpoint": PHONE_1,
                "page_token": TOKEN_1,
                "state": "queued",
                "due_since": due_since,
            },
            {
                "delivery_id": DELIV_2,
                "notice_id": NOTICE,
                "recipient_ref": "m-2299-2",
                "channel": "sms",
                "endpoint": PHONE_2,
                "page_token": TOKEN_2,
                "state": "queued",
                "due_since": due_since,
            },
        ]

    def test_move_to_sending_locks_tenant_for_share_after_notice_parent_when_fictional_only(self):
        # Positive synthetic campus: lock order must be begin -> card -> notice -> tenant FOR SHARE -> write -> stage -> commit.
        store = _SendLockStore(synthetic=True, deliveries=self._two_queued_deliveries()[:1])
        _move(
            store,
            tenant_id=T,
            card_id=CARD,
            delivery_id=DELIV_1,
            expect="queued",
            to="sending",
            wire="fake",
            channel="sms",
            notice_id=NOTICE,
            send_clock=FIXED_NOW,
            fictional_only=True,
        )
        self.assertEqual(
            store.locked_tenant_reads,
            ["SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE"],
        )
        self.assertEqual(
            store.order,
            [
                "begin",
                "card lock",
                "notice lock",
                "tenant lock",
                "write delivery:sending",
                "stage:delivery.state_changed",
                "commit",
            ],
        )
        self.assertEqual(store.deliveries[DELIV_1]["state"], "sending")

        # Cutover flips synthetic True -> False right as tenant lock is acquired: must raise NotFictional and roll back.
        def flip_off(s):
            s.synthetic = False

        raced = _SendLockStore(
            synthetic=True,
            deliveries=self._two_queued_deliveries()[:1],
            on_tenant_lock=flip_off,
        )
        with self.assertRaises(NotFictional):
            _move(
                raced,
                tenant_id=T,
                card_id=CARD,
                delivery_id=DELIV_1,
                expect="queued",
                to="sending",
                wire="fake",
                channel="sms",
                notice_id=NOTICE,
                send_clock=FIXED_NOW,
                fictional_only=True,
            )
        self.assertEqual(raced.writes, [], "cutover refusal must commit zero writes")
        self.assertEqual(raced.deliveries[DELIV_1]["state"], "queued")
        self.assertEqual(
            raced.order,
            ["begin", "card lock", "notice lock", "tenant lock", "rollback"],
        )

    def test_move_skips_tenant_lock_for_live_wire_and_for_post_send_outcome_moves(self):
        # Non-fictional wire on live campus succeeds without locking spine.tenants.
        live_store = _SendLockStore(synthetic=False, deliveries=self._two_queued_deliveries()[:1])
        _move(
            live_store,
            tenant_id=T,
            card_id=CARD,
            delivery_id=DELIV_1,
            expect="queued",
            to="sending",
            wire="live_sms",
            channel="sms",
            notice_id=NOTICE,
            send_clock=FIXED_NOW,
            fictional_only=False,
        )
        self.assertEqual(live_store.locked_tenant_reads, [])
        self.assertEqual(live_store.deliveries[DELIV_1]["state"], "sending")

        # Recording an already-sent outcome (`sending -> dispatched`) must not strand a row even if synthetic flipped.
        _move(
            live_store,
            tenant_id=T,
            card_id=CARD,
            delivery_id=DELIV_1,
            expect="sending",
            to="dispatched",
            provider_ref="SM-1",
            wire="fake",
            channel="sms",
            notice_id=NOTICE,
            send_clock=FIXED_NOW,
            fictional_only=True,
        )
        self.assertEqual(live_store.locked_tenant_reads, [])
        self.assertEqual(live_store.deliveries[DELIV_1]["state"], "dispatched")

    def test_run_send_mint_locks_notice_parent_then_tenant_for_share_and_aborts_on_cutover(self):
        # Cutover arrives AFTER claim_for_send() (during read-only mint prep / before mint tx):
        # the ONE atomic mint tx locks cards -> notices -> outbox -> tenants FOR SHARE, rolls back
        # outbox/notices/deliveries, and releases outbox back to 'pending' (never stranded 'executed')!
        lock_calls = 0

        def flip_off_at_mint(s):
            nonlocal lock_calls
            lock_calls += 1
            if lock_calls >= 2:  # 1st lock is claim_for_send (still synthetic), 2nd is atomic mint tx
                s.synthetic = False

        store = _SendLockStore(
            synthetic=True,
            notice_state="approved",
            outbox_state="pending",
            on_tenant_lock=flip_off_at_mint,
        )
        adapter = _FictionalTwoPhaseAdapter()
        with patch.object(dispatch_mod, "current_epoch", return_value=store.outbox_epoch):
            with self.assertRaises(NotFictional):
                run_send(
                    store,
                    tenant_id=T,
                    outbox_id=OUTBOX,
                    claimant="worker-2299",
                    adapter=adapter,
                    send_clock=FIXED_NOW,
                )
        self.assertEqual(
            store.locked_tenant_reads,
            [
                "SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE",
                "SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE",
            ],
        )
        self.assertEqual(store.outbox_state, "pending",
                         "outbox must be released to pending, never stranded executed")
        self.assertIsNone(store.outbox_claimant)
        self.assertEqual(store.notice_state, "approved")
        self.assertEqual(store.deliveries, {})
        self.assertEqual(adapter.opened, [])
        self.assertEqual(adapter.sent, [])
        self.assertEqual(
            store.order[-7:],
            [
                "begin",
                "write outbox:executed",
                "card lock",
                "notice lock",
                "tenant lock",
                "rollback",
                "release outbox:pending",
            ],
        )

        # Also prove a fictional_only email_adapter alongside a non-fictional SMS adapter enforces the same atomic mint.
        lock_calls_email = 0

        def flip_off_at_mint_email(s):
            nonlocal lock_calls_email
            lock_calls_email += 1
            if lock_calls_email >= 2:
                s.synthetic = False

        email_store = _SendLockStore(
            synthetic=True,
            notice_state="approved",
            outbox_state="pending",
            on_tenant_lock=flip_off_at_mint_email,
        )
        real_sms = _RealOnePhaseAdapter()
        fictional_email = _FictionalOnePhaseEmailAdapter()
        with patch.object(dispatch_mod, "current_epoch", return_value=email_store.outbox_epoch):
            with self.assertRaises(NotFictional):
                run_send(
                    email_store,
                    tenant_id=T,
                    outbox_id=OUTBOX,
                    claimant="worker-2299-email",
                    adapter=real_sms,
                    email_adapter=fictional_email,
                    send_clock=FIXED_NOW,
                )
        self.assertEqual(email_store.outbox_state, "pending")
        self.assertEqual(email_store.notice_state, "approved")
        self.assertEqual(email_store.deliveries, {})
        self.assertEqual(real_sms.sent, [])
        self.assertEqual(fictional_email.sent, [])

    def test_drive_queued_mid_fanout_cutover_stops_recipient_two_before_open_and_in_move(self):
        # Subcase A: cutover commits during recipient #1's wire send -> recipient #2 fails BEFORE open_send.
        store_a = _SendLockStore(synthetic=True, deliveries=self._two_queued_deliveries())

        def cutover_during_send_1(endpoint, _ref):
            if endpoint == PHONE_1:
                store_a.synthetic = False

        adapter_a = _FictionalTwoPhaseAdapter(on_send=cutover_during_send_1)
        with self.assertRaises(NotFictional):
            _drive_queued(
                store_a,
                tenant_id=T,
                card_id=CARD,
                notice_id=NOTICE,
                adapters={"sms": adapter_a, "email": None},
                send_clock=FIXED_NOW,
            )
        self.assertEqual(adapter_a.opened, [(PHONE_1, DELIV_1)],
                         "recipient #2 must not even open a socket after cutover committed")
        self.assertEqual(adapter_a.sent, [(PHONE_1, DELIV_1)])
        self.assertEqual(store_a.deliveries[DELIV_1]["state"], "dispatched")
        self.assertEqual(store_a.deliveries[DELIV_2]["state"], "queued")

        # Subcase B: cutover races BETWEEN recipient #2's open_send and _move(..., to='sending').
        # _move locks tenants FOR SHARE, raises NotFictional, rolls back, and closes wire_open unwritten!
        store_b = _SendLockStore(synthetic=True, deliveries=self._two_queued_deliveries())

        def cutover_after_open_2(endpoint, _ref):
            if endpoint == PHONE_2:
                store_b.synthetic = False

        adapter_b = _FictionalTwoPhaseAdapter(on_open=cutover_after_open_2)
        with self.assertRaises(NotFictional):
            _drive_queued(
                store_b,
                tenant_id=T,
                card_id=CARD,
                notice_id=NOTICE,
                adapters={"sms": adapter_b, "email": None},
                send_clock=FIXED_NOW,
            )
        self.assertEqual(adapter_b.sent, [(PHONE_1, DELIV_1)],
                         "recipient #2 must never call wire_open.send() after cutover")
        self.assertTrue(adapter_b.handles[1].closed,
                        "opened wire handle for recipient #2 must be closed unwritten")
        self.assertFalse(adapter_b.handles[1].sent)
        self.assertEqual(store_b.deliveries[DELIV_1]["state"], "dispatched")
        self.assertEqual(store_b.deliveries[DELIV_2]["state"], "queued")
        self.assertEqual(len(store_b.locked_tenant_reads), 2)

        # Subcase C: unreachable wire past NOT_ATTEMPTED_BOUND must also enforce FOR SHARE before failing row.
        def flip_off(s):
            s.synthetic = False

        store_c = _SendLockStore(
            synthetic=True,
            deliveries=self._two_queued_deliveries(due_since=FIXED_NOW - NOT_ATTEMPTED_BOUND)[:1],
            on_tenant_lock=flip_off,
        )
        unreachable = _FictionalUnreachableAdapter()
        with self.assertRaises(NotFictional):
            _drive_queued(
                store_c,
                tenant_id=T,
                card_id=CARD,
                notice_id=NOTICE,
                adapters={"sms": unreachable, "email": None},
                send_clock=FIXED_NOW,
            )
        self.assertEqual(store_c.deliveries[DELIV_1]["state"], "queued")
        self.assertEqual(store_c.writes, [])

    def test_resume_send_and_release_deferred_enforce_tenant_for_share_on_cutover(self):
        def flip_off(s):
            s.synthetic = False

        # 1. resume_send with queued row: _move acquires FOR SHARE and refuses on cutover.
        store_r = _SendLockStore(
            synthetic=True,
            notice_state="dispatching",
            deliveries=self._two_queued_deliveries()[:1],
            on_tenant_lock=flip_off,
        )
        adapter_r = _FictionalTwoPhaseAdapter()
        with patch.object(send_mod, "verify_hold_epoch"):
            with self.assertRaises(NotFictional):
                resume_send(
                    store_r,
                    tenant_id=T,
                    notice_id=NOTICE,
                    adapter=adapter_r,
                    send_clock=FIXED_NOW,
                )
        self.assertEqual(adapter_r.sent, [])
        self.assertEqual(store_r.deliveries[DELIV_1]["state"], "queued")
        self.assertEqual(store_r.notice_state, "dispatching")
        self.assertEqual(store_r.writes, [])

        # 2. resume_send with zero due rows: _activate acquires FOR SHARE and refuses on cutover.
        store_act = _SendLockStore(
            synthetic=True,
            notice_state="dispatching",
            deliveries=[],
            on_tenant_lock=flip_off,
        )
        with patch.object(send_mod, "verify_hold_epoch"):
            with self.assertRaises(NotFictional):
                resume_send(
                    store_act,
                    tenant_id=T,
                    notice_id=NOTICE,
                    adapter=_FictionalTwoPhaseAdapter(),
                    send_clock=FIXED_NOW,
                )
        self.assertEqual(store_act.notice_state, "dispatching")
        self.assertEqual(store_act.writes, [])

        # 3. release_deferred: NotFictional propagates (never swallowed as EpochStale / delivery.release_refused).
        store_d = _SendLockStore(
            synthetic=True,
            notice_state="notice_active",
            deliveries=self._two_queued_deliveries()[:1],
            on_tenant_lock=flip_off,
        )
        adapter_d = _FictionalTwoPhaseAdapter()
        with patch.object(send_mod, "verify_hold_epoch"):
            with self.assertRaises(NotFictional):
                release_deferred(
                    store_d,
                    tenant_id=T,
                    adapter=adapter_d,
                    send_clock=FIXED_NOW,
                )
        self.assertEqual(adapter_d.sent, [])
        self.assertEqual(store_d.deliveries[DELIV_1]["state"], "queued")
        self.assertEqual(store_d.writes, [])

    def test_fictional_only_detection_covers_class_instance_and_ignores_mocks(self):
        class ClassFictional:
            wire = "fake"
            fictional_only = True

        class ShadowedAttempt(ClassFictional):
            def __init__(self):
                self.fictional_only = False  # cannot bypass class-level declaration

        class InstanceFictional:
            wire = "fake"

            def __init__(self):
                self.fictional_only = True

        class RealWire:
            wire = "live_sms"
            fictional_only = False

        class SubclassBypass(ClassFictional):
            fictional_only = False  # [P2]: MRO check must block subclass override

        class TwilioSubclassBypass(TwilioShapedSms):
            fictional_only = False

        self.assertTrue(send_mod._any_fictional_only({"sms": ClassFictional()}))
        self.assertTrue(send_mod._any_fictional_only({"sms": ShadowedAttempt()}))
        self.assertTrue(send_mod._any_fictional_only({"sms": SubclassBypass()}))
        self.assertTrue(send_mod._any_fictional_only(
            {"sms": object.__new__(TwilioSubclassBypass)}
        ))
        self.assertTrue(send_mod._any_fictional_only({"email": InstanceFictional()}))
        self.assertFalse(send_mod._any_fictional_only({"sms": RealWire(), "email": None}))
        self.assertFalse(send_mod._any_fictional_only({"sms": MagicMock()}))

    def test_claim_for_send_and_proceed_to_wire_lock_tenant_for_share_and_release_to_pending_on_cutover(self):
        def flip_off(s):
            s.synthetic = False

        # 1. claim_for_send(fictional_only=True) locks spine.tenants FOR SHARE inside tx and rolls back to pending.
        store_claim = _SendLockStore(
            synthetic=True, notice_state="approved", outbox_state="pending",
            on_tenant_lock=flip_off,
        )
        with patch.object(dispatch_mod, "current_epoch", return_value=store_claim.outbox_epoch):
            with self.assertRaises(NotFictional):
                claim_for_send(
                    store_claim, tenant_id=T, outbox_id=OUTBOX, claimant="w-p0-1",
                    lease_seconds=60, fictional_only=True,
                )
        self.assertEqual(store_claim.outbox_state, "pending")
        self.assertIsNone(store_claim.outbox_claimant)
        self.assertEqual(store_claim.writes, [])
        self.assertEqual(
            store_claim.locked_tenant_reads,
            ["SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE"],
        )
        self.assertEqual(store_claim.order[-4:], ["begin", "write outbox:claimed", "tenant lock", "rollback"])

        # 2. proceed_to_wire(fictional_only=True) rolls back 'executed', durably releases 'claimed' -> 'pending'.
        store_proc = _SendLockStore(
            synthetic=True, notice_state="approved", outbox_state="claimed",
            outbox_claimant="w-p0-1", on_tenant_lock=flip_off,
        )
        with patch.object(dispatch_mod, "current_epoch", return_value=store_proc.outbox_epoch):
            with self.assertRaises(NotFictional):
                proceed_to_wire(
                    store_proc, tenant_id=T, outbox_id=OUTBOX, claimant="w-p0-1",
                    fictional_only=True,
                )
        self.assertEqual(store_proc.outbox_state, "pending")
        self.assertIsNone(store_proc.outbox_claimant)
        self.assertEqual(store_proc.writes, ["outbox:claimed->pending"])
        self.assertEqual(
            store_proc.locked_tenant_reads,
            ["SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE"],
        )
        self.assertEqual(
            store_proc.order[-5:],
            ["begin", "write outbox:executed", "tenant lock", "rollback", "release outbox:pending"],
        )

        # 3. run_send(fictional_only=True) claims with fictional_only=True and runs proceed_to_wire_in_tx inside mint.
        seen_calls: list[tuple[str, bool]] = []

        def fake_claim(*_a, **kw):
            seen_calls.append(("claim", kw.get("fictional_only")))
            return {}

        def fake_prepare(*_a, **_kw):
            seen_calls.append(("prepare_proceed", True))
            raise NotFictional("stopped in prepare")

        store_fwd = _SendLockStore(synthetic=True, notice_state="approved")
        with (patch.object(send_mod, "claim_for_send", side_effect=fake_claim),
              patch.object(send_mod, "prepare_proceed_to_wire", side_effect=fake_prepare),
              patch.object(send_mod, "_release") as m_release):
            with self.assertRaises(NotFictional):
                run_send(
                    store_fwd, tenant_id=T, outbox_id=OUTBOX, claimant="w-p0-1",
                    adapter=_FictionalTwoPhaseAdapter(), send_clock=FIXED_NOW,
                )
        self.assertEqual(seen_calls, [("claim", True), ("prepare_proceed", True)])
        m_release.assert_called_once()

    def test_reconcile_ambiguous_and_resend_on_ambiguity_lock_tenant_for_share_on_cutover(self):
        amb_row = {
            "delivery_id": DELIV_1,
            "notice_id": NOTICE,
            "recipient_ref": "m-2299-1",
            "channel": "sms",
            "endpoint": PHONE_1,
            "page_token": TOKEN_1,
            "state": "outcome_ambiguous",
            "due_since": FIXED_NOW - RECONCILIATION_WINDOW - timedelta(minutes=1),
            "attempt_count": 1,
        }

        # Subcase A: non-synthetic campus refuses BEFORE lookup() is ever called.
        store_non = _SendLockStore(synthetic=False, deliveries=[amb_row])
        adapter_non = _FictionalLookupAdapter(lookup_result="SM-found")
        with self.assertRaises(NotFictional):
            reconcile_ambiguous(store_non, tenant_id=T, adapter=adapter_non, now=FIXED_NOW)
        self.assertEqual(adapter_non.lookup_calls, [])
        self.assertEqual(store_non.writes, [])

        # Subcase B: lookup returns ref, cutover flips before _move(..., expect='outcome_ambiguous').
        def flip_off(s):
            s.synthetic = False

        store_rec = _SendLockStore(synthetic=True, deliveries=[amb_row], on_tenant_lock=flip_off)
        adapter_rec = _FictionalLookupAdapter(lookup_result="SM-found")
        with self.assertRaises(NotFictional):
            reconcile_ambiguous(store_rec, tenant_id=T, adapter=adapter_rec, now=FIXED_NOW)
        self.assertEqual(store_rec.deliveries[DELIV_1]["state"], "outcome_ambiguous")
        self.assertEqual(store_rec.writes, [])
        self.assertEqual(
            store_rec.locked_tenant_reads,
            ["SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE"],
        )
        self.assertEqual(
            store_rec.order[-5:],
            ["begin", "card lock", "notice lock", "tenant lock", "rollback"],
        )

        # Subcase C: no lookup ref past window -> _resend_on_ambiguity locks notices FOR SHARE -> tenants FOR SHARE.
        store_res = _SendLockStore(synthetic=True, deliveries=[amb_row], on_tenant_lock=flip_off)
        adapter_res = _FictionalLookupAdapter(lookup_result=None)
        with self.assertRaises(NotFictional):
            reconcile_ambiguous(store_res, tenant_id=T, adapter=adapter_res, now=FIXED_NOW)
        self.assertEqual(store_res.deliveries[DELIV_1]["state"], "outcome_ambiguous")
        self.assertEqual(store_res.writes, [])
        self.assertEqual(
            store_res.locked_tenant_reads,
            ["SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE"],
        )
        self.assertEqual(
            store_res.order[-4:],
            ["begin", "notice share lock", "tenant lock", "rollback"],
        )

    def test_release_deferred_refusal_paths_and_record_unsendable_lock_tenant_for_share_on_cutover(self):
        def flip_off(s):
            s.synthetic = False

        # Subcase A: release_deferred EpochStale arm locks cards -> notices -> tenants FOR SHARE before writing/sealing.
        store_ep = _SendLockStore(
            synthetic=True, notice_state="notice_active",
            deliveries=self._two_queued_deliveries()[:1], on_tenant_lock=flip_off,
        )
        with patch.object(send_mod, "verify_hold_epoch", side_effect=EpochStale("frozen")):
            with self.assertRaises(NotFictional):
                release_deferred(
                    store_ep, tenant_id=T, adapter=_FictionalTwoPhaseAdapter(),
                    send_clock=FIXED_NOW,
                )
        self.assertEqual(store_ep.writes, [], "cutover refusal must not write release refused detail or seal")
        self.assertEqual(
            store_ep.locked_tenant_reads,
            ["SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE"],
        )
        self.assertEqual(
            store_ep.order[-5:],
            ["begin", "card lock", "notice lock", "tenant lock", "rollback"],
        )

        # Subcase B: release_deferred Unsendable arm -> record_unsendable(fictional_only=True) locks FOR SHARE.
        store_uns = _SendLockStore(
            synthetic=True, notice_state="notice_active",
            deliveries=self._two_queued_deliveries()[:1], on_tenant_lock=flip_off,
        )
        with (patch.object(send_mod, "verify_hold_epoch"),
              patch.object(send_mod, "check_sendable", side_effect=LegacySeal("no signed words"))):
            with self.assertRaises(NotFictional):
                release_deferred(
                    store_uns, tenant_id=T, adapter=_FictionalTwoPhaseAdapter(),
                    send_clock=FIXED_NOW,
                )
        self.assertEqual(store_uns.writes, [], "cutover refusal must not write unsendable detail")
        self.assertEqual(
            store_uns.locked_tenant_reads,
            ["SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE"],
        )
        self.assertEqual(
            store_uns.order[-5:],
            ["begin", "card lock", "notice lock", "tenant lock", "rollback"],
        )

        # Direct record_unsendable(fictional_only=True) enforces the same lock.
        store_dir = _SendLockStore(synthetic=True, on_tenant_lock=flip_off)
        with self.assertRaises(NotFictional):
            record_unsendable(
                store_dir, tenant_id=T, notice_id=NOTICE,
                refused=LegacySeal("legacy"), fictional_only=True,
            )
        self.assertEqual(store_dir.writes, [])

    def test_worker_dispatch_aborts_on_not_fictional_without_swallowing_or_continuing(self):
        wire = _FictionalTwoPhaseAdapter()

        # Subcase A: NotFictional during run_send item #1 aborts beat before item #2 or later phases.
        store_a = _SendLockStore(synthetic=True)
        run_calls: list[str] = []

        def fake_run_send(_conn, *, outbox_id, **_kw):
            run_calls.append(outbox_id)
            raise NotFictional("cutover mid-run_send")

        with (patch.object(worker_mod, "_enclosure"),
              patch.object(worker_mod, "_arm_approved", return_value=0),
              patch.object(worker_mod, "_pending_items", return_value=[OUTBOX, "ob-2"]),
              patch.object(worker_mod, "run_send", side_effect=fake_run_send),
              patch.object(worker_mod, "_resume_stranded") as m_res,
              patch.object(worker_mod, "mark_ambiguous") as m_amb,
              patch.object(worker_mod, "reconcile_ambiguous") as m_rec,
              patch.object(worker_mod, "release_deferred") as m_rel,
              patch.object(worker_mod.ride_back, "send_due") as m_rb):
            out = worker_mod._dispatch(
                store_a, tenant_id=T, adapter=wire, claimant="w-p1-2", send_clock=FIXED_NOW,
            )
        self.assertEqual(out, {"enclosure": "not_fictional"})
        self.assertEqual(run_calls, [OUTBOX])
        for m in (m_res, m_amb, m_rec, m_rel, m_rb):
            m.assert_not_called()

        # Subcase B: NotFictional during _resume_stranded aborts immediately.
        with (patch.object(worker_mod, "_enclosure"),
              patch.object(worker_mod, "_arm_approved", return_value=0),
              patch.object(worker_mod, "_pending_items", return_value=[]),
              patch.object(worker_mod, "_resume_stranded", side_effect=NotFictional("cutover")),
              patch.object(worker_mod, "mark_ambiguous") as m_amb,
              patch.object(worker_mod, "reconcile_ambiguous") as m_rec,
              patch.object(worker_mod, "release_deferred") as m_rel,
              patch.object(worker_mod.ride_back, "send_due") as m_rb):
            out_b = worker_mod._dispatch(
                store_a, tenant_id=T, adapter=wire, claimant="w-p1-2", send_clock=FIXED_NOW,
            )
        self.assertEqual(out_b, {"enclosure": "not_fictional"})
        for m in (m_amb, m_rec, m_rel, m_rb):
            m.assert_not_called()

        # Subcase C: NotFictional during reconcile_ambiguous aborts immediately.
        with (patch.object(worker_mod, "_enclosure"),
              patch.object(worker_mod, "_arm_approved", return_value=0),
              patch.object(worker_mod, "_pending_items", return_value=[]),
              patch.object(worker_mod, "_resume_stranded", return_value={}),
              patch.object(worker_mod, "mark_ambiguous", return_value=0),
              patch.object(worker_mod, "reconcile_ambiguous", side_effect=NotFictional("cutover")),
              patch.object(worker_mod, "release_deferred") as m_rel,
              patch.object(worker_mod.ride_back, "send_due") as m_rb):
            out_c = worker_mod._dispatch(
                store_a, tenant_id=T, adapter=wire, claimant="w-p1-2", send_clock=FIXED_NOW,
            )
        self.assertEqual(out_c, {"enclosure": "not_fictional"})
        for m in (m_rel, m_rb):
            m.assert_not_called()

        # Subcase D: NotFictional during release_deferred aborts immediately.
        with (patch.object(worker_mod, "_enclosure"),
              patch.object(worker_mod, "_arm_approved", return_value=0),
              patch.object(worker_mod, "_pending_items", return_value=[]),
              patch.object(worker_mod, "_resume_stranded", return_value={}),
              patch.object(worker_mod, "mark_ambiguous", return_value=0),
              patch.object(worker_mod, "reconcile_ambiguous", return_value={}),
              patch.object(worker_mod, "release_deferred", side_effect=NotFictional("cutover")),
              patch.object(worker_mod.ride_back, "send_due") as m_rb):
            out_d = worker_mod._dispatch(
                store_a, tenant_id=T, adapter=wire, claimant="w-p1-2", send_clock=FIXED_NOW,
            )
        self.assertEqual(out_d, {"enclosure": "not_fictional"})
        m_rb.assert_not_called()

        # Subcase E: _resume_stranded passes fictional_only=True into record_unsendable().
        def flip_off(s):
            s.synthetic = False

        store_e = _SendLockStore(synthetic=True, on_tenant_lock=flip_off)

        class _StrandedCursor:
            def __init__(self, inner):
                self._inner = inner

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def execute(self, sql, args=()):
                if sql.startswith("SELECT n.notice_id FROM spine.notices n"):
                    self._rows = [(NOTICE,)]
                else:
                    self._inner.execute(sql, args)
                    self._rows = self._inner.rows

            def fetchall(self):
                return list(self._rows)

            def fetchone(self):
                return self._rows[0] if self._rows else None

        orig_cursor = store_e.cursor
        store_e.cursor = lambda: _StrandedCursor(store_e)
        with (patch.object(worker_mod, "verify_hold_epoch"),
              patch.object(worker_mod, "check_sendable", side_effect=LegacySeal("legacy"))):
            with self.assertRaises(NotFictional):
                worker_mod._resume_stranded(
                    store_e, tenant_id=T, adapter=wire, send_clock=FIXED_NOW,
                )
        store_e.cursor = orig_cursor
        self.assertEqual(store_e.writes, [])

    def test_arm_approved_locks_tenant_for_share_and_rolls_back_on_cutover(self):
        def flip_off(s):
            s.synthetic = False

        store = _SendLockStore(synthetic=True, on_tenant_lock=flip_off)
        with self.assertRaises(NotFictional):
            worker_mod._arm_approved(store, tenant_id=T, fictional_only=True)
        self.assertEqual(store.writes, [], "cutover refusal must roll back outbox arming INSERT")
        self.assertEqual(
            store.locked_tenant_reads,
            ["SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE"],
        )
        self.assertEqual(
            store.order[-4:],
            ["begin", "write outbox:armed", "tenant lock", "rollback"],
        )

        # worker._dispatch forwards fictional_only=True to _arm_approved and returns enclosure dict cleanly.
        wire = _FictionalTwoPhaseAdapter()
        store_d = _SendLockStore(synthetic=True, on_tenant_lock=flip_off)
        with (patch.object(worker_mod, "_enclosure"),
              patch.object(worker_mod, "_pending_items") as m_pend):
            out = worker_mod._dispatch(
                store_d, tenant_id=T, adapter=wire, claimant="w-p1-1", send_clock=FIXED_NOW,
            )
        self.assertEqual(out, {"enclosure": "not_fictional"})
        self.assertEqual(store_d.writes, [])
        m_pend.assert_not_called()

    def test_mark_ambiguous_locks_tenant_for_share_and_aborts_on_cutover(self):
        def flip_off(s):
            s.synthetic = False

        stuck_row = {
            "delivery_id": DELIV_1,
            "notice_id": NOTICE,
            "recipient_ref": "m-2299-1",
            "channel": "sms",
            "endpoint": PHONE_1,
            "page_token": TOKEN_1,
            "state": "sending",
            "due_since": FIXED_NOW - timedelta(minutes=5),
            "attempt_count": 1,
        }
        store = _SendLockStore(synthetic=True, deliveries=[stuck_row], on_tenant_lock=flip_off)
        with self.assertRaises(NotFictional):
            mark_ambiguous(
                store, tenant_id=T, older_than_seconds=60,
                send_clock=FIXED_NOW, fictional_only=True,
            )
        self.assertEqual(store.deliveries[DELIV_1]["state"], "sending")
        self.assertEqual(store.writes, [])
        self.assertEqual(
            store.locked_tenant_reads,
            ["SELECT synthetic FROM spine.tenants WHERE tenant_id = %s FOR SHARE"],
        )
        self.assertEqual(
            store.order[-4:],
            ["begin", "write delivery:outcome_ambiguous", "tenant lock", "rollback"],
        )

        # worker._dispatch forwards fictional_only=True to mark_ambiguous and catches NotFictional.
        wire = _FictionalTwoPhaseAdapter()
        store_d = _SendLockStore(synthetic=True)
        seen_fictional: list[bool] = []

        def fake_mark(_conn, **kw):
            seen_fictional.append(kw.get("fictional_only"))
            raise NotFictional("cutover during sweep")

        with (patch.object(worker_mod, "_enclosure"),
              patch.object(worker_mod, "_arm_approved", return_value=0),
              patch.object(worker_mod, "_pending_items", return_value=[]),
              patch.object(worker_mod, "_resume_stranded", return_value={}),
              patch.object(worker_mod, "mark_ambiguous", side_effect=fake_mark),
              patch.object(worker_mod, "reconcile_ambiguous") as m_rec,
              patch.object(worker_mod, "release_deferred") as m_rel,
              patch.object(worker_mod.ride_back, "send_due") as m_rb):
            out = worker_mod._dispatch(
                store_d, tenant_id=T, adapter=wire, claimant="w-p2-1", send_clock=FIXED_NOW,
            )
        self.assertEqual(seen_fictional, [True])
        self.assertEqual(out, {"enclosure": "not_fictional"})
        for m in (m_rec, m_rel, m_rb):
            m.assert_not_called()

    def test_worker_dispatch_preserves_committed_counts_and_partial_alarm_on_mid_beat_cutover(self):
        wire = _FictionalTwoPhaseAdapter()
        store = _SendLockStore(synthetic=True)

        # Subcase A: armed=2 and item #1 dispatched before item #2 hits NotFictional -> preserve counts!
        out_1 = {"notice_id": NOTICE, "accepted": 1}

        def fake_run(_conn, *, outbox_id, **_kw):
            if outbox_id == OUTBOX:
                return out_1
            raise NotFictional("cutover on item 2")

        with (patch.object(worker_mod, "_enclosure"),
              patch.object(worker_mod, "_arm_approved", return_value=2),
              patch.object(worker_mod, "_pending_items", return_value=[OUTBOX, "ob-2"]),
              patch.object(worker_mod, "run_send", side_effect=fake_run),
              patch.object(worker_mod, "_resume_stranded") as m_res,
              patch.object(worker_mod, "mark_ambiguous") as m_amb,
              patch.object(worker_mod, "reconcile_ambiguous") as m_rec,
              patch.object(worker_mod, "release_deferred") as m_rel,
              patch.object(worker_mod.ride_back, "send_due") as m_rb):
            report = worker_mod._dispatch(
                store, tenant_id=T, adapter=wire, claimant="w-p2-1a", send_clock=FIXED_NOW,
            )
        self.assertEqual(report["enclosure"], "not_fictional")
        self.assertEqual(report["armed"], 2)
        self.assertEqual(report["dispatched"], [out_1])
        for m in (m_res, m_amb, m_rec, m_rel, m_rb):
            m.assert_not_called()

        # Subcase B: prior unsendable alarm collected during _resume_stranded before cutover -> raise _Partial!
        def fake_resume(_conn, *, unsendable, **_kw):
            unsendable[NOTICE] = "legacy"
            raise NotFictional("cutover mid-resume")

        with (patch.object(worker_mod, "_enclosure"),
              patch.object(worker_mod, "_arm_approved", return_value=0),
              patch.object(worker_mod, "_pending_items", return_value=[]),
              patch.object(worker_mod, "_resume_stranded", side_effect=fake_resume),
              patch.object(worker_mod, "mark_ambiguous") as m_amb,
              patch.object(worker_mod.ride_back, "send_due") as m_rb):
            with self.assertRaises(worker_mod._Partial) as caught:
                worker_mod._dispatch(
                    store, tenant_id=T, adapter=wire, claimant="w-p2-1b", send_clock=FIXED_NOW,
                )
        self.assertEqual(caught.exception.report["enclosure"], "not_fictional")
        self.assertIn(NOTICE, str(caught.exception))
        self.assertIn("legacy", str(caught.exception))
        m_amb.assert_not_called()
        m_rb.assert_not_called()


class NotifySendSyntheticToctouLivePG(unittest.TestCase):
    """Live PG18 2-thread cutover race, lock-order, and restricted `spine_app` tests."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.live_now = datetime.now(timezone.utc)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute("UPDATE spine.tenants SET synthetic = true, timezone = %s "
                        "WHERE tenant_id = %s", ("America/Los_Angeles", T))
            cur.execute(
                "UPDATE spine.send_policy SET value = jsonb_set(value, '{enabled}', 'false') "
                "WHERE policy_key = 'quiet_hours'"
            )
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (#2299)', '2026-08-12', 'notify 2299 campus')",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic fixture\",\"ingestion_run\":\"n2299\"}')",
                (T, RELEASE, cls.ontology),
            )
            for sfx in ("mint", "postclaim", "proc", "fan", "res", "rel", "rel_ep",
                        "rec_lk", "rec_rs", "armcut", "ambcut", "wdisp1", "wdisp2",
                        "dead", "ctrl_live", "ctrl_syn"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T, RELEASE, cls.ontology, f"space-2299-{sfx}", f"Hall 2299 {sfx}"),
                )

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else None

    def _set_synthetic(self, value: bool):
        self._q("UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s", value, T)

    def _app_conn(self):
        """Restricted non-superuser `spine_app` connection (`NOBYPASSRLS`, `FORCE RLS`)."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls FROM pg_roles "
                "WHERE rolname = current_user"
            )
            role, is_super, bypass = cur.fetchone()
            self.assertEqual((role, is_super, bypass), ("spine_app", False, False))
        return conn

    def _wait_for_lock(self, thread: threading.Thread, backend_pid: int,
                       timeout: float = 10.0) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and thread.is_alive():
            rows = self._q(
                "SELECT wait_event_type FROM pg_stat_activity "
                "WHERE datname = current_database() AND pid = %s",
                backend_pid,
            )
            if rows and rows[0][0] == "Lock":
                return True
            time.sleep(0.02)
        return False

    def _authorized_notice(self, sfx: str, *, people: int = 1, phone_base: int = 10):
        space = f"space-2299-{sfx}"
        phones = []
        refs = []
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                        "RETURNING card_id", (T,))
            card = str(cur.fetchone()[0])
            for i in range(people):
                ref = f"n2299-{sfx}-{i:02d}"
                phone = _fictional_phone(phone_base + i)
                refs.append(ref)
                phones.append(phone)
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                    "relation, valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                    (T, ref, space, self.live_now - timedelta(days=30),
                     self.live_now - timedelta(hours=1), self.live_now),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                    "endpoint, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                    (T, ref, phone, self.live_now - timedelta(hours=1), self.live_now),
                )
        drafted = assess_and_draft(
            self.conn, tenant_id=T, card_id=card, entities=[space],
            owner_ref="ops-lead", now=self.live_now,
        )
        notice = drafted["notice_id"]
        record_approval(
            self.conn, tenant_id=T, notice_id=notice,
            approver_ref=APPROVER, reason=f"notify 2299 fixture {sfx}",
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', jsonb_build_object('notice_id', %s::text)) "
                "RETURNING outbox_id",
                (T, notice),
            )
            outbox = str(cur.fetchone()[0])
        return card, notice, outbox, refs, phones

    def test_live_run_send_mint_serializes_against_cutover_under_spine_app(self):
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        card, notice, outbox, _refs, _phones = self._authorized_notice("mint", people=1, phone_base=10)
        app_conn = self._app_conn()
        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        wire = _FictionalTwoPhaseAdapter()
        result: dict = {}
        try:
            # Hold uncommitted cutover: unlocked _enclosure() sees committed synthetic=true via MVCC,
            # while run_send()'s mint transaction MUST block on SELECT ... FOR SHARE!
            with cutover.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))

            def worker_run():
                try:
                    result["value"] = run_send(
                        app_conn, tenant_id=T, outbox_id=outbox, claimant="w-2299-mint",
                        adapter=wire, send_clock=self.live_now,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=worker_run)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            cutover.commit()
            t.join(15)

            self.assertTrue(waited, "run_send mint did not block on spine.tenants FOR SHARE")
            self.assertNotIn("value", result, f"run_send raced past cutover: {result}")
            self.assertIsInstance(result.get("error"), NotFictional, result)
            self.assertEqual(wire.opened, [])
            self.assertEqual(wire.sent, [])
            [(nstate,)] = self._q(
                "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                T, notice,
            )
            self.assertEqual(nstate, "approved")
            [(ostate, oclaimant)] = self._q(
                "SELECT state, claimant FROM spine.outbox WHERE tenant_id = %s AND outbox_id = %s",
                T, outbox,
            )
            self.assertEqual((ostate, oclaimant), ("pending", None),
                             "outbox row must remain pending, never stranded claimed/executed")
            [(dcount,)] = self._q(
                "SELECT count(*) FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s",
                T, notice,
            )
            self.assertEqual(dcount, 0)
            [(dispatched_seals,)] = self._q(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'notice.dispatched'",
                T, card,
            )
            self.assertEqual(dispatched_seals, 0)
        finally:
            cutover.close()
            app_conn.close()
            self._set_synthetic(True)

    def test_live_mid_fanout_cutover_blocks_second_recipient_under_spine_app(self):
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        _card, notice, outbox, refs, phones = self._authorized_notice("fan", people=2, phone_base=20)
        app_conn = self._app_conn()
        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        cutover_started = threading.Event()
        result: dict = {}

        def start_uncommitted_cutover(endpoint, _client_ref):
            # Triggered during recipient #1's send: recipient #1 already committed `sending`
            # under synthetic=true, while recipient #2 will pass unlocked MVCC reads and
            # MUST block on _move(..., to='sending')'s FOR SHARE lock!
            if endpoint == phones[0]:
                with cutover.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                    cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s",
                                (T,))
                cutover_started.set()

        wire = _FictionalTwoPhaseAdapter(on_send=start_uncommitted_cutover)
        try:
            def worker_run():
                try:
                    result["value"] = run_send(
                        app_conn, tenant_id=T, outbox_id=outbox, claimant="w-2299-fan",
                        adapter=wire, send_clock=self.live_now,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=worker_run)
            t.start()
            self.assertTrue(cutover_started.wait(10.0), "recipient #1 never reached send")
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            cutover.commit()
            t.join(15)

            self.assertTrue(waited, "recipient #2 _move did not block on spine.tenants FOR SHARE")
            self.assertNotIn("value", result, f"mid-fanout run_send raced past cutover: {result}")
            self.assertIsInstance(result.get("error"), NotFictional, result)
            self.assertEqual([ep for ep, _ in wire.sent], [phones[0]],
                             "recipient #2 must never be sent after cutover")
            # Recipient #2's opened handle (opened while MVCC still saw committed true) was closed unwritten.
            self.assertEqual(len(wire.handles), 2)
            self.assertTrue(wire.handles[1].closed)
            self.assertFalse(wire.handles[1].sent)
            rows = dict(self._q(
                "SELECT recipient_ref, state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s",
                T, notice,
            ))
            self.assertEqual(rows, {refs[0]: "dispatched", refs[1]: "queued"})
        finally:
            cutover.close()
            app_conn.close()
            self._set_synthetic(True)

    def test_live_resume_send_serializes_against_cutover_under_spine_app(self):
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        _card, notice, outbox, refs, phones = self._authorized_notice("res", people=1, phone_base=30)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.outbox SET state = 'executed', "
                "payload_ref = payload_ref || jsonb_build_object('dispatched_at', %s::text) "
                "WHERE tenant_id = %s AND outbox_id = %s",
                (self.live_now.isoformat(), T, outbox),
            )
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = now() + interval '7 days' WHERE tenant_id = %s AND notice_id = %s",
                (T, notice),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, endpoint, state, created_at, updated_at) "
                "VALUES (%s, %s, %s, 'sms', %s, 'queued', %s, %s)",
                (T, notice, refs[0], phones[0], self.live_now, self.live_now),
            )
        app_conn = self._app_conn()
        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        wire = _FictionalTwoPhaseAdapter()
        result: dict = {}
        try:
            with cutover.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))

            def worker_run():
                try:
                    result["value"] = resume_send(
                        app_conn, tenant_id=T, notice_id=notice, adapter=wire,
                        send_clock=self.live_now,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=worker_run)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            cutover.commit()
            t.join(15)

            self.assertTrue(waited, "resume_send did not block on spine.tenants FOR SHARE")
            self.assertIsInstance(result.get("error"), NotFictional, result)
            self.assertEqual(wire.sent, [])
            [(dstate,)] = self._q(
                "SELECT state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s",
                T, notice,
            )
            self.assertEqual(dstate, "queued")
            [(nstate,)] = self._q(
                "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                T, notice,
            )
            self.assertEqual(nstate, "dispatching")
        finally:
            cutover.close()
            app_conn.close()
            self._set_synthetic(True)

    def test_live_release_deferred_serializes_against_cutover_under_spine_app(self):
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        card, notice, outbox, refs, phones = self._authorized_notice("rel", people=1, phone_base=40)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.outbox SET state = 'executed', "
                "payload_ref = payload_ref || jsonb_build_object('dispatched_at', %s::text) "
                "WHERE tenant_id = %s AND outbox_id = %s",
                ((self.live_now - timedelta(hours=1)).isoformat(), T, outbox),
            )
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = now() + interval '7 days' WHERE tenant_id = %s AND notice_id = %s",
                (T, notice),
            )
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T, notice),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, endpoint, state, "
                "deferred_until, created_at, updated_at) "
                "VALUES (%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                (T, notice, refs[0], phones[0], self.live_now - timedelta(minutes=5),
                 self.live_now - timedelta(hours=1), self.live_now - timedelta(hours=1)),
            )
        app_conn = self._app_conn()
        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        wire = _FictionalTwoPhaseAdapter()
        result: dict = {}
        try:
            with cutover.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))

            def worker_run():
                try:
                    result["value"] = release_deferred(
                        app_conn, tenant_id=T, adapter=wire, send_clock=self.live_now,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=worker_run)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            cutover.commit()
            t.join(15)

            self.assertTrue(waited, "release_deferred did not block on spine.tenants FOR SHARE")
            self.assertIsInstance(result.get("error"), NotFictional, result)
            self.assertEqual(wire.sent, [])
            [(dstate, detail)] = self._q(
                "SELECT state, detail FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s",
                T, notice,
            )
            self.assertEqual((dstate, detail), ("queued", None))
            [(refused_seals,)] = self._q(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'delivery.release_refused'",
                T, card,
            )
            self.assertEqual(refused_seals, 0)
        finally:
            cutover.close()
            app_conn.close()
            self._set_synthetic(True)

    def test_live_lock_order_cards_notices_tenants_avoids_abba_deadlock(self):
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        card, notice, outbox, refs, phones = self._authorized_notice("dead", people=1, phone_base=50)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.outbox SET state = 'executed', "
                "payload_ref = payload_ref || jsonb_build_object('dispatched_at', %s::text) "
                "WHERE tenant_id = %s AND outbox_id = %s",
                (self.live_now.isoformat(), T, outbox),
            )
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = now() + interval '7 days' WHERE tenant_id = %s AND notice_id = %s",
                (T, notice),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, endpoint, state, created_at, updated_at) "
                "VALUES (%s, %s, %s, 'sms', %s, 'queued', %s, %s)",
                (T, notice, refs[0], phones[0], self.live_now, self.live_now),
            )
        holder = psycopg.connect(db_util.DSN, autocommit=False)
        app_conn = self._app_conn()
        wire = _FictionalTwoPhaseAdapter()
        result: dict = {}
        try:
            # Holder locks cards -> notices first (matching lifecycle / ride_back / triage).
            with holder.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s "
                            "FOR UPDATE", (T, card))
                cur.execute("SELECT 1 FROM spine.notices WHERE tenant_id = %s AND notice_id = %s "
                            "FOR UPDATE", (T, notice))

            def worker_run():
                try:
                    result["value"] = resume_send(
                        app_conn, tenant_id=T, notice_id=notice, adapter=wire,
                        send_clock=self.live_now,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=worker_run)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            self.assertTrue(waited, "resume_send did not block on lock_notice_parent()")

            # Holder NOW acquires tenants FOR NO KEY UPDATE (cutover).
            # If _move locked tenants before cards/notices, PG18 would raise DeadlockDetected!
            with holder.cursor() as cur:
                cur.execute("SET LOCAL lock_timeout = '5s'")
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))
            holder.commit()
            t.join(15)

            self.assertNotIn("value", result)
            self.assertIsInstance(result.get("error"), NotFictional, result)
            self.assertEqual(wire.sent, [])
        finally:
            holder.close()
            app_conn.close()
            self._set_synthetic(True)

    def test_live_controls_real_wire_on_live_campus_and_fictional_wire_on_synthetic_campus(self):
        self.addCleanup(self._set_synthetic, True)
        app_conn = self._app_conn()
        try:
            # Control 1: fictional_only=True wire on synthetic=true campus succeeds under spine_app.
            self._set_synthetic(True)
            _c1, n1, ob1, r1, p1 = self._authorized_notice("ctrl_syn", people=1, phone_base=60)
            syn_wire = _FictionalTwoPhaseAdapter()
            out_syn = run_send(
                app_conn, tenant_id=T, outbox_id=ob1, claimant="w-2299-ctrl-syn",
                adapter=syn_wire, send_clock=self.live_now,
            )
            self.assertEqual(out_syn["accepted"], 1, out_syn)
            self.assertEqual([ep for ep, _ in syn_wire.sent], [p1[0]])
            [(s1,)] = self._q(
                "SELECT state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s",
                T, n1, r1[0],
            )
            self.assertEqual(s1, "dispatched")

            # Control 2: non-fictional_only wire on live (synthetic=false) campus succeeds under spine_app.
            self._set_synthetic(False)
            _c2, n2, ob2, r2, p2 = self._authorized_notice("ctrl_live", people=1, phone_base=65)
            live_wire = _RealOnePhaseAdapter()
            out_live = run_send(
                app_conn, tenant_id=T, outbox_id=ob2, claimant="w-2299-ctrl-live",
                adapter=live_wire, send_clock=self.live_now,
            )
            self.assertEqual(out_live["accepted"], 1, out_live)
            self.assertEqual([ep for ep, _ in live_wire.sent], [p2[0]])
            [(s2,)] = self._q(
                "SELECT state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s",
                T, n2, r2[0],
            )
            self.assertEqual(s2, "dispatched")
        finally:
            app_conn.close()
            self._set_synthetic(True)

    def test_live_proceed_to_wire_releases_claimed_outbox_to_pending_on_cutover_under_spine_app(self):
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        _card, notice, outbox, refs, phones = self._authorized_notice("proc", people=1, phone_base=75)
        app_conn = self._app_conn()
        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        result: dict = {}
        try:
            claim_for_send(
                app_conn, tenant_id=T, outbox_id=outbox, claimant="w-2299-proc",
                lease_seconds=60, fictional_only=True,
            )
            with cutover.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))

            def run_proceed():
                try:
                    result["value"] = proceed_to_wire(
                        app_conn, tenant_id=T, outbox_id=outbox, claimant="w-2299-proc",
                        fictional_only=True,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=run_proceed)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            cutover.commit()
            t.join(15)

            self.assertTrue(waited, "proceed_to_wire did not block on spine.tenants FOR SHARE")
            self.assertIsInstance(result.get("error"), NotFictional, result)
            [(ostate, oclaimant)] = self._q(
                "SELECT state, claimant FROM spine.outbox WHERE tenant_id = %s AND outbox_id = %s",
                T, outbox,
            )
            self.assertEqual((ostate, oclaimant), ("pending", None),
                             "proceed_to_wire must roll back executed and durably release to pending")

            # Live wire can now dispatch the exact same pending outbox item on the live campus.
            live_wire = _RealOnePhaseAdapter()
            out_live = run_send(
                app_conn, tenant_id=T, outbox_id=outbox, claimant="w-2299-proc-live",
                adapter=live_wire, send_clock=self.live_now,
            )
            self.assertEqual(out_live["accepted"], 1, out_live)
            self.assertEqual([ep for ep, _ in live_wire.sent], [phones[0]])
            [(dstate,)] = self._q(
                "SELECT state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s",
                T, notice, refs[0],
            )
            self.assertEqual(dstate, "dispatched")
        finally:
            cutover.close()
            app_conn.close()
            self._set_synthetic(True)

    def test_live_reconcile_ambiguous_serializes_against_cutover_under_spine_app(self):
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        for idx, (sfx, lookup_result, phone_base) in enumerate(
            (("rec_lk", "SM-reconciled-1", 78), ("rec_rs", None, 79))
        ):
            with self.subTest(sfx=sfx):
                self._set_synthetic(True)
                card, notice, _outbox, refs, phones = self._authorized_notice(
                    sfx, people=1, phone_base=phone_base,
                )
                # Ensure each subtest's own row sorts first by `d.updated_at`.
                old_ts = self.live_now - RECONCILIATION_WINDOW - timedelta(minutes=2 + idx)
                with self.conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = now() + interval '7 days' WHERE tenant_id = %s AND notice_id = %s",
                        (T, notice),
                    )
                    cur.execute(
                        "UPDATE spine.notices SET state = 'notice_active' "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T, notice),
                    )
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, endpoint, state, "
                        "attempt_count, created_at, updated_at) "
                        "VALUES (%s, %s, %s, 'sms', %s, 'outcome_ambiguous', 1, %s, %s)",
                        (T, notice, refs[0], phones[0], old_ts, old_ts),
                    )
                app_conn = self._app_conn()
                cutover = psycopg.connect(db_util.DSN, autocommit=False)
                adapter = _FictionalLookupAdapter(lookup_result=lookup_result)
                result: dict = {}
                try:
                    with cutover.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                        cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s",
                                    (T,))

                    def run_reconcile():
                        try:
                            result["value"] = reconcile_ambiguous(
                                app_conn, tenant_id=T, adapter=adapter, now=self.live_now,
                            )
                        except BaseException as exc:  # noqa: BLE001
                            result["error"] = exc

                    t = threading.Thread(target=run_reconcile)
                    t.start()
                    waited = self._wait_for_lock(t, app_conn.info.backend_pid)
                    cutover.commit()
                    t.join(15)

                    self.assertTrue(waited, f"reconcile_ambiguous({sfx}) did not block on FOR SHARE")
                    self.assertIsInstance(result.get("error"), NotFictional, result)
                    [(dstate,)] = self._q(
                        "SELECT state FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        T, notice,
                    )
                    self.assertEqual(dstate, "outcome_ambiguous")
                    [(seals,)] = self._q(
                        "SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "AND literal IN ('delivery.state_changed', 'delivery.resent_on_ambiguity')",
                        T, card,
                    )
                    self.assertEqual(seals, 0)
                finally:
                    cutover.close()
                    app_conn.close()
                    self._set_synthetic(True)

    def test_live_release_deferred_epoch_refusal_serializes_against_cutover_under_spine_app(self):
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        card, notice, _outbox, refs, phones = self._authorized_notice("rel_ep", people=1, phone_base=82)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.freeze_actor', 'test-2299', false), "
                        "set_config('app.freeze_reason', 'test epoch refusal cutover race', false)")
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = now() + interval '7 days' WHERE tenant_id = %s AND notice_id = %s",
                (T, notice),
            )
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T, notice),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, endpoint, state, "
                "deferred_until, created_at, updated_at) "
                "VALUES (%s, %s, %s, 'sms', %s, 'queued', %s, %s, %s)",
                (T, notice, refs[0], phones[0], self.live_now - timedelta(minutes=5),
                 self.live_now - timedelta(hours=1), self.live_now - timedelta(hours=1)),
            )
            cur.execute("UPDATE spine.tenant_send_freeze SET frozen = true, "
                        "reason = 'test-2299' WHERE tenant_id = %s AND NOT frozen", (T,))
            if cur.rowcount == 0:
                cur.execute(
                    "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen, reason) "
                    "VALUES (%s, true, 'test-2299') ON CONFLICT (tenant_id) DO NOTHING", (T,),
                )
        app_conn = self._app_conn()
        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        wire = _FictionalTwoPhaseAdapter()
        result: dict = {}
        try:
            with cutover.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))

            def run_rel():
                try:
                    result["value"] = release_deferred(
                        app_conn, tenant_id=T, adapter=wire, send_clock=self.live_now,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=run_rel)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            cutover.commit()
            t.join(15)

            self.assertTrue(waited, "release_deferred EpochStale arm did not block on FOR SHARE")
            self.assertIsInstance(result.get("error"), NotFictional, result)
            [(dstate, detail)] = self._q(
                "SELECT state, detail FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s",
                T, notice,
            )
            self.assertEqual((dstate, detail), ("queued", None))
            [(refused_seals,)] = self._q(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'delivery.release_refused'",
                T, card,
            )
            self.assertEqual(refused_seals, 0)
        finally:
            cutover.close()
            app_conn.close()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.freeze_actor', 'test-2299', false), "
                            "set_config('app.freeze_reason', 'cleanup', false)")
                cur.execute("UPDATE spine.tenant_send_freeze SET frozen = false "
                            "WHERE tenant_id = %s AND frozen", (T,))
            self._set_synthetic(True)

    def test_live_worker_dispatch_cutover_returns_enclosure_and_leaves_outbox_pending_under_spine_app(self):
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        _c1, n1, ob1, _r1, _p1 = self._authorized_notice("wdisp1", people=1, phone_base=85)
        _c2, n2, ob2, _r2, _p2 = self._authorized_notice("wdisp2", people=1, phone_base=86)
        app_conn = self._app_conn()
        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        wire = _FictionalTwoPhaseAdapter()
        result: dict = {}
        try:
            with cutover.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))

            def run_disp():
                try:
                    result["value"] = worker_mod._dispatch(
                        app_conn, tenant_id=T, adapter=wire, claimant="w-2299-disp",
                        send_clock=self.live_now,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=run_disp)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            cutover.commit()
            t.join(15)

            self.assertTrue(waited, "worker._dispatch did not block on spine.tenants FOR SHARE")
            self.assertNotIn("error", result, result)
            self.assertEqual(result["value"], {"enclosure": "not_fictional"})
            self.assertEqual(wire.sent, [])
            for ob, nid in ((ob1, n1), (ob2, n2)):
                [(ostate,)] = self._q(
                    "SELECT state FROM spine.outbox WHERE tenant_id = %s AND outbox_id = %s",
                    T, ob,
                )
                self.assertEqual(ostate, "pending")
                [(nstate,)] = self._q(
                    "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                    T, nid,
                )
                self.assertEqual(nstate, "approved")
        finally:
            cutover.close()
            app_conn.close()
            self._set_synthetic(True)

    def test_live_run_send_cutover_after_claim_releases_outbox_and_live_send_succeeds(self):
        """Side-Kick R1 [P0-1]: cutover arriving AFTER claim_for_send() (during read-only
        mint prep, before the atomic mint+proceed_to_wire tx) must roll back cleanly,
        release spine.outbox back to 'pending' (never stranded 'executed' against 0097),
        and allow an immediate live-campus (non-fictional) send to succeed."""
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        card, notice, outbox, refs, phones = self._authorized_notice(
            "postclaim", people=1, phone_base=88,
        )
        app_conn = self._app_conn()
        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        cutover_started = threading.Event()
        wire = _FictionalTwoPhaseAdapter()
        result: dict = {}
        orig_signed_audience = send_mod._signed_audience

        def pause_cutover_after_claim(cur, *, tenant_id, traces):
            # Runs during run_send()'s read-only mint prep — strictly AFTER claim_for_send()
            # has committed outbox.state = 'claimed' and BEFORE the atomic mint+proceed tx!
            if not cutover_started.is_set():
                with cutover.cursor() as ccur:
                    ccur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                    ccur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s",
                                 (T,))
                cutover_started.set()
            return orig_signed_audience(cur, tenant_id=tenant_id, traces=traces)

        try:
            def worker_run():
                try:
                    result["value"] = run_send(
                        app_conn, tenant_id=T, outbox_id=outbox, claimant="w-2299-postclaim",
                        adapter=wire, send_clock=self.live_now,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            with patch.object(send_mod, "_signed_audience", side_effect=pause_cutover_after_claim):
                t = threading.Thread(target=worker_run)
                t.start()
                self.assertTrue(cutover_started.wait(10.0), "run_send never reached read-only mint prep")
                waited = self._wait_for_lock(t, app_conn.info.backend_pid)
                cutover.commit()
                t.join(15)

            self.assertTrue(waited, "atomic mint+proceed tx did not block on spine.tenants FOR SHARE")
            self.assertNotIn("value", result, f"run_send raced past cutover: {result}")
            self.assertIsInstance(result.get("error"), NotFictional, result)
            self.assertEqual(wire.opened, [])
            self.assertEqual(wire.sent, [])
            [(ostate, oclaimant)] = self._q(
                "SELECT state, claimant FROM spine.outbox WHERE tenant_id = %s AND outbox_id = %s",
                T, outbox,
            )
            self.assertEqual((ostate, oclaimant), ("pending", None),
                             "outbox row was stranded instead of released to pending")
            [(nstate,)] = self._q(
                "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                T, notice,
            )
            self.assertEqual(nstate, "approved")
            [(dcount,)] = self._q(
                "SELECT count(*) FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s",
                T, notice,
            )
            self.assertEqual(dcount, 0)
            [(dispatched_seals,)] = self._q(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'notice.dispatched'",
                T, card,
            )
            self.assertEqual(dispatched_seals, 0)

            # Live campus (synthetic=false) immediately dispatches that exact notice on a real wire!
            live_wire = _RealOnePhaseAdapter()
            out_live = run_send(
                app_conn, tenant_id=T, outbox_id=outbox, claimant="w-2299-postclaim-live",
                adapter=live_wire, send_clock=self.live_now,
            )
            self.assertEqual(out_live["accepted"], 1, out_live)
            self.assertEqual([ep for ep, _ in live_wire.sent], [phones[0]])
            [(dstate,)] = self._q(
                "SELECT state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s",
                T, notice, refs[0],
            )
            self.assertEqual(dstate, "dispatched")
        finally:
            cutover.close()
            app_conn.close()
            self._set_synthetic(True)

    def test_live_worker_dispatch_arm_approved_rolls_back_on_cutover_under_spine_app(self):
        """Side-Kick R1 [P1-1]: _arm_approved() under fictional_only=True must lock
        spine.tenants FOR SHARE inside its transaction so cutover commits 0 outbox rows."""
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        space = "space-2299-armcut"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                        "RETURNING card_id", (T,))
            card = str(cur.fetchone()[0])
            ref = "n2299-armcut-00"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (T, ref, space, FIXED_NOW - timedelta(days=30),
                 FIXED_NOW - timedelta(hours=1), FIXED_NOW),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (T, ref, _fictional_phone(90), FIXED_NOW - timedelta(hours=1), FIXED_NOW),
            )
        drafted = assess_and_draft(
            self.conn, tenant_id=T, card_id=card, entities=[space],
            owner_ref="ops-lead", now=FIXED_NOW,
        )
        notice = drafted["notice_id"]
        record_approval(
            self.conn, tenant_id=T, notice_id=notice,
            approver_ref=APPROVER, reason="notify 2299 armcut fixture",
        )
        app_conn = self._app_conn()
        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        wire = _FictionalTwoPhaseAdapter()
        result: dict = {}
        try:
            with cutover.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))

            def run_disp():
                try:
                    result["value"] = worker_mod._dispatch(
                        app_conn, tenant_id=T, adapter=wire, claimant="w-2299-armcut",
                        send_clock=self.live_now,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=run_disp)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            cutover.commit()
            t.join(15)

            self.assertTrue(waited, "_arm_approved did not block on spine.tenants FOR SHARE")
            self.assertNotIn("error", result, result)
            self.assertEqual(result["value"], {"enclosure": "not_fictional"})
            self.assertEqual(wire.sent, [])
            [(outbox_rows_armed,)] = self._q(
                "SELECT count(*) FROM spine.outbox "
                "WHERE tenant_id = %s AND side_effect_type = 'notice.dispatch' "
                "AND payload_ref->>'notice_id' = %s",
                T, notice,
            )
            self.assertEqual(outbox_rows_armed, 0,
                             "_arm_approved committed an outbox row on live campus across cutover")
            [(nstate,)] = self._q(
                "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                T, notice,
            )
            self.assertEqual(nstate, "approved")
        finally:
            cutover.close()
            app_conn.close()
            self._set_synthetic(True)

    def test_live_mark_ambiguous_serializes_against_cutover_under_spine_app(self):
        """Side-Kick R1 [P2-1]: mark_ambiguous(fictional_only=True) must lock
        spine.tenants FOR SHARE inside its transaction so cutover rolls back cleanly."""
        self.addCleanup(self._set_synthetic, True)
        self._set_synthetic(True)
        card, notice, _outbox, refs, phones = self._authorized_notice(
            "ambcut", people=1, phone_base=91,
        )
        old_ts = self.live_now - timedelta(minutes=5)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = now() + interval '7 days' WHERE tenant_id = %s AND notice_id = %s",
                (T, notice),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, endpoint, state, "
                "attempt_count, created_at, updated_at) "
                "VALUES (%s, %s, %s, 'sms', %s, 'sending', 1, %s, %s)",
                (T, notice, refs[0], phones[0], old_ts, old_ts),
            )
        app_conn = self._app_conn()
        cutover = psycopg.connect(db_util.DSN, autocommit=False)
        result: dict = {}
        try:
            with cutover.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
                cur.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (T,))

            def run_sweep():
                try:
                    result["value"] = mark_ambiguous(
                        app_conn, tenant_id=T, older_than_seconds=60,
                        send_clock=self.live_now, fictional_only=True,
                    )
                except BaseException as exc:  # noqa: BLE001
                    result["error"] = exc

            t = threading.Thread(target=run_sweep)
            t.start()
            waited = self._wait_for_lock(t, app_conn.info.backend_pid)
            cutover.commit()
            t.join(15)

            self.assertTrue(waited, "mark_ambiguous did not block on spine.tenants FOR SHARE")
            self.assertIsInstance(result.get("error"), NotFictional, result)
            [(dstate,)] = self._q(
                "SELECT state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s",
                T, notice,
            )
            self.assertEqual(dstate, "sending")
            [(seals,)] = self._q(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'delivery.state_changed'",
                T, card,
            )
            self.assertEqual(seals, 0)
        finally:
            cutover.close()
            app_conn.close()
            self._set_synthetic(True)


if __name__ == "__main__":
    unittest.main()
