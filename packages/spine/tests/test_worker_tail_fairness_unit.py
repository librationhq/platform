"""Zero-DB unit and contract witnesses for #945 (wired worker older-tail starvation & per-beat fairness).

Exercises the real `worker._dispatch`, `worker._pending_items`, `worker._resume_stranded`,
`send.run_send`, `send.release_deferred`, `send._drive_queued`, `send._move`, and `SendBudget`
through an in-process fake store and injected virtual clocks (never wall clock, never a database).

Fictional data only: `555-01xx` phone numbers and `example.edu` addresses.
"""
from __future__ import annotations

import contextlib
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.notify.compose import artifact_hash  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendNotAttempted  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000000011"
T0 = datetime(2026, 11, 24, 9, 0, tzinfo=timezone.utc)


def _priority_rank(notice: dict) -> int:
    if notice.get("harm_correction"):
        return 0
    if notice.get("safety_adjacent") or notice.get("urgency") in ("critical", "urgent"):
        return 1
    if notice.get("urgency") == "elevated" or notice.get("urgency") is None:
        return 2
    return 3


class VirtualClock:
    """Monotonic virtual clock for `SendBudget`: advances only when the wire spends time."""

    def __init__(self, start: float = 1000.0):
        self.t = start

    def __call__(self) -> float:
        return self.t


class SlowWire:
    """In-process SMS seam whose every send advances `clock` by `seconds`."""

    wire = "fake"

    def __init__(self, clock: VirtualClock, seconds: float, *, on_send=None):
        self.clock = clock
        self.seconds = seconds
        self.on_send = on_send
        self.sent: list[tuple[str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, client_ref))
        self.clock.t += self.seconds
        if self.on_send is not None:
            self.on_send(endpoint, client_ref)
        return f"SM{len(self.sent):032x}"


class AmbiguousWire:
    """In-process SMS seam whose sends raise `SendAmbiguous` and optionally
    appear on the provider's message list (`lookup`)."""

    wire = "fake"

    def __init__(self, *, held: bool = False, on_send=None):
        self.held = held
        self.on_send = on_send
        self.sent: list[tuple[str, str]] = []
        self.lookups: list[str] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, client_ref))
        if self.on_send is not None:
            self.on_send(endpoint, client_ref)
        raise SendAmbiguous("transport dropped after handoff")

    def lookup(self, *, client_ref: str) -> str | None:
        self.lookups.append(client_ref)
        if self.held and any(ref == client_ref for _, ref in self.sent):
            return f"SM-wf-{client_ref[:8]}"
        return None


class UnreachableWire:
    """In-process two-phase SMS seam whose connect always raises `SendNotAttempted`."""

    wire = "fake"

    def __init__(self):
        self.tried: list[str] = []

    def open_send(self, *, endpoint: str, body: str, client_ref: str):
        self.tried.append(client_ref)
        raise SendNotAttempted("not attempted: the provider could not be reached")

    def send(self, *, endpoint: str, body: str, client_ref: str):
        self.open_send(endpoint=endpoint, body=body, client_ref=client_ref)


class FakeCampusStore:
    """Minimal in-memory store backing the real SQL shapes of `worker.py` and `send.py`."""

    def __init__(self):
        self.closed = False
        self.frozen = False
        self.notices: dict[str, dict] = {}
        self.approvals: dict[str, dict] = {}
        self.snapshots: dict[str, list[dict]] = {}
        self.memberships: dict[str, str] = {}
        self.declarations: dict[str, str] = {}
        self.contacts: dict[tuple[str, str], tuple[str, bool]] = {}
        self.outbox: dict[str, dict] = {}
        self.deliveries: dict[str, dict] = {}
        self.seals: list[tuple[str, dict]] = []
        self.refused_outbox: set[str] = set()
        self.raced_deliveries: set[str] = set()
        self._seq = 0
        self._phone_seq = 101

    def _uuid(self, prefix: str = "00000000") -> str:
        self._seq += 1
        return f"{prefix}-0000-4000-8000-{self._seq:012d}"

    def next_phone(self) -> str:
        n = self._phone_seq
        self._phone_seq += 1
        return f"+1415555{n:04d}"

    def add_approved_notice(
        self,
        people: dict[str, dict],
        *,
        urgency: str | None = "urgent",
        safety_adjacent: bool = False,
        harm_correction: bool = False,
        created_at: datetime = T0,
        notice_id: str | None = None,
        outbox_id: str | None = None,
    ) -> tuple[str, str, dict[str, str]]:
        nid = notice_id or self._uuid()
        cid = self._uuid()
        aid = self._uuid()
        sid = self._uuid()
        oid = outbox_id or self._uuid()
        traces = []
        phones = {}
        for ref, spec in people.items():
            ep = spec.get("endpoint") or self.next_phone()
            phones[ref] = ep
            self.contacts[(ref, "sms")] = (ep, bool(spec.get("opted_out", False)))
            ref_id = self._uuid()
            if spec.get("high_need"):
                self.declarations[ref_id] = ref
            else:
                self.memberships[ref_id] = ref
            traces.append({"reason_refs": [ref_id], "high_need": bool(spec.get("high_need", False))})
        self.snapshots[sid] = traces
        artifact = {
            "recipient_count": len(people),
            "criteria_version": "v1",
            "snapshot_id": sid,
            "criteria_trace": {},
            "sample": [],
            "sample_suppressed": False,
            "k_threshold": 5,
            "template_release": "tpl/v1",
            "template_id": "tpl-outage",
            "template_slots": {"hall": "Fictional Hall"},
            "instruction": "Move to the north quad.",
            "rendered_body": "Fictional campus advisory: move to the north quad.",
            "link_rule": "capability_link_per_recipient",
        }
        self.approvals[aid] = {
            "artifact": artifact,
            "rendering_hash": artifact_hash(artifact),
        }
        self.notices[nid] = {
            "notice_id": nid,
            "card_id": cid,
            "state": "approved",
            "approval_id": aid,
            "urgency": urgency,
            "safety_adjacent": safety_adjacent,
            "harm_correction": harm_correction,
            "template_release": artifact["template_release"],
            "template_id": artifact["template_id"],
            "template_slots": artifact["template_slots"],
            "instruction": artifact["instruction"],
            "created_at": created_at,
            "expiry": None,
        }
        self.outbox[oid] = {
            "outbox_id": oid,
            "notice_id": nid,
            "state": "pending",
            "side_effect_type": "notice.dispatch",
            "created_at": created_at,
        }
        return nid, oid, phones

    def add_queued_notice(
        self,
        people: dict[str, dict],
        *,
        urgency: str | None = "urgent",
        safety_adjacent: bool = False,
        harm_correction: bool = False,
        created_at: datetime = T0,
        deferred_until: datetime | None = None,
        notice_id: str | None = None,
    ) -> tuple[str, dict[str, str]]:
        nid, oid, phones = self.add_approved_notice(
            people,
            urgency=urgency,
            safety_adjacent=safety_adjacent,
            harm_correction=harm_correction,
            created_at=created_at,
            notice_id=notice_id,
        )
        self.outbox[oid]["state"] = "executed"
        self.notices[nid]["state"] = "notice_active"
        for ref, ep in phones.items():
            did = self._uuid()
            self.deliveries[did] = {
                "delivery_id": did,
                "notice_id": nid,
                "recipient_ref": ref,
                "channel": "sms",
                "endpoint": ep,
                "page_token": f"tok-{did[-6:]}",
                "state": "queued",
                "deferred_until": deferred_until,
                "detail": None,
                "receipt_ref": None,
                "accepted_at": None,
                "attempt_count": 0,
                "created_at": created_at,
                "updated_at": created_at,
            }
        return nid, phones

    def add_stranded_notice(
        self,
        people: dict[str, dict],
        *,
        urgency: str | None = "routine",
        safety_adjacent: bool = False,
        harm_correction: bool = False,
        created_at: datetime = T0,
        sending_refs: set[str] | None = None,
        notice_id: str | None = None,
    ) -> tuple[str, dict[str, str]]:
        nid, phones = self.add_queued_notice(
            people,
            urgency=urgency,
            safety_adjacent=safety_adjacent,
            harm_correction=harm_correction,
            created_at=created_at,
            notice_id=notice_id,
        )
        self.notices[nid]["state"] = "dispatching"
        sending_refs = sending_refs or set()
        for d in self.deliveries.values():
            if d["notice_id"] == nid and d["recipient_ref"] in sending_refs:
                d["state"] = "sending"
                d["attempt_count"] = 1
        return nid, phones

    def states_for(self, notice_id: str) -> dict[str, str]:
        return {
            d["recipient_ref"]: d["state"]
            for d in self.deliveries.values()
            if d["notice_id"] == notice_id
        }

    def details_for(self, notice_id: str) -> dict[str, str | None]:
        return {
            d["recipient_ref"]: d["detail"]
            for d in self.deliveries.values()
            if d["notice_id"] == notice_id
        }

    @contextlib.contextmanager
    def transaction(self):
        yield

    @contextlib.contextmanager
    def cursor(self):
        yield _FakeCursor(self)


class _FakeCursor:
    def __init__(self, store: FakeCampusStore):
        self.store = store
        self._rows: list[tuple] = []
        self.rowcount = 0

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)

    def execute(self, sql: str, params=None):
        s = self.store
        self._rows = []
        self.rowcount = 0
        q = " ".join(sql.split())

        if "current_setting('app.tenant_id'" in q or q == "SELECT spine.current_tenant()":
            self._rows = [(TENANT,)]
            return

        if q.startswith("INSERT INTO spine.outbox"):
            self.rowcount = 0
            return

        if q.startswith("SELECT o.outbox_id") and "FROM spine.outbox o" in q:
            items = []
            for o in s.outbox.values():
                if o["state"] != "pending" or o["side_effect_type"] != "notice.dispatch":
                    continue
                n = s.notices.get(o["notice_id"])
                prio = _priority_rank(n) if n is not None else 3
                items.append((prio, o["created_at"], o["outbox_id"], o["notice_id"]))
            items.sort()
            if "AS priority, o.payload_ref->>'notice_id'" in q:
                self._rows = [(oid, prio, nid) for prio, _, oid, nid in items]
            else:
                self._rows = [(oid, prio) for prio, _, oid, _ in items]
            return

        if q.startswith("SELECT outbox_id FROM spine.outbox"):
            items = [
                (o["created_at"], o["outbox_id"])
                for o in s.outbox.values()
                if o["state"] == "pending" and o["side_effect_type"] == "notice.dispatch"
            ]
            items.sort()
            self._rows = [(oid,) for _, oid in items]
            return

        if q.startswith("SELECT payload_ref FROM spine.outbox"):
            _, oid = params
            o = s.outbox[oid]
            self._rows = [({"notice_id": o["notice_id"]},)]
            return

        if q.startswith("SELECT n.card_id, s.inclusion_traces, n.urgency"):
            _, nid = params
            n = s.notices[nid]
            aid = n["approval_id"]
            sid = s.approvals[aid]["artifact"]["snapshot_id"]
            self._rows = [(n["card_id"], s.snapshots[sid], n["urgency"], n["safety_adjacent"], n["harm_correction"])]
            return

        if q.startswith("SELECT DISTINCT member_ref FROM spine.memberships"):
            _, refs1, _, refs2 = params
            found = sorted(
                {s.memberships[r] for r in refs1 if r in s.memberships}
                | {s.declarations[r] for r in refs2 if r in s.declarations}
            )
            self._rows = [(m,) for m in found]
            return

        if q.startswith("SELECT policy_key, value FROM spine.send_policy"):
            self._rows = [
                ("quiet_hours", {"start": "21:00", "end": "08:00"}),
                ("fallback_cascade_window", {"minutes": 15}),
            ]
            return

        if q.startswith("SELECT timezone FROM spine.tenants"):
            self._rows = [("UTC",)]
            return

        if q.startswith("SELECT member_ref, channel, endpoint, opted_out FROM spine.member_contacts"):
            _, channels, members = params
            self._rows = [
                (m, ch, ep, opt)
                for (m, ch), (ep, opt) in s.contacts.items()
                if ch in channels and m in members
            ]
            return

        if q.startswith("SELECT channel, endpoint FROM spine.channel_suppressions"):
            self._rows = []
            return

        if q.startswith("UPDATE spine.notices SET state = 'dispatching'"):
            clock, _, nid = params
            n = s.notices[nid]
            if n["state"] == "approved":
                n["state"] = "dispatching"
                n["expiry"] = n["expiry"] or (clock + timedelta(days=7))
                self._rows = [(n["expiry"],)]
                self.rowcount = 1
            return

        if q.startswith("INSERT INTO spine.event_staging"):
            _, _, literal, payload = params
            s.seals.append((literal, payload))
            self.rowcount = 1
            return

        if q.startswith("INSERT INTO spine.delivery_projections"):
            if "'queued'" in q:
                _, nid, m, ch, ep, deferred_until, detail, created_at, updated_at = params
                did = s._uuid()
                s.deliveries[did] = {
                    "delivery_id": did,
                    "notice_id": nid,
                    "recipient_ref": m,
                    "channel": ch,
                    "endpoint": ep,
                    "page_token": f"tok-{did[-6:]}",
                    "state": "queued",
                    "deferred_until": deferred_until,
                    "detail": detail,
                    "receipt_ref": None,
                    "accepted_at": None,
                    "attempt_count": 0,
                    "created_at": created_at,
                    "updated_at": updated_at,
                }
                self.rowcount = 1
                return
            _, nid, m, ch, ep, detail, created_at, updated_at = params
            did = s._uuid()
            s.deliveries[did] = {
                "delivery_id": did,
                "notice_id": nid,
                "recipient_ref": m,
                "channel": ch,
                "endpoint": ep,
                "page_token": f"tok-{did[-6:]}",
                "state": "endpoint_suppressed",
                "deferred_until": None,
                "detail": detail,
                "receipt_ref": None,
                "accepted_at": None,
                "attempt_count": 0,
                "created_at": created_at,
                "updated_at": updated_at,
            }
            self.rowcount = 1
            return

        if q.startswith("SELECT a.artifact, a.rendering_hash, n.urgency"):
            _, nid = params
            n = s.notices[nid]
            a = s.approvals[n["approval_id"]]
            self._rows = [(
                a["artifact"],
                a["rendering_hash"],
                n["urgency"],
                n["safety_adjacent"],
                n["harm_correction"],
                n["template_release"],
                n["template_id"],
                n["template_slots"],
                n["instruction"],
            )]
            return

        if q.startswith("SELECT inclusion_traces FROM spine.impact_snapshots"):
            _, sid = params
            self._rows = [(s.snapshots[sid],)]
            return

        if q.startswith("SELECT delivery_id, recipient_ref, endpoint, page_token, channel"):
            _, nid, send_clock = params
            rows = []
            for d in s.deliveries.values():
                if d["notice_id"] != nid or d["state"] != "queued":
                    continue
                if d["deferred_until"] is not None and d["deferred_until"] > send_clock:
                    continue
                due_since = d["deferred_until"] if d["deferred_until"] is not None else d["created_at"]
                rows.append((d["delivery_id"], d["recipient_ref"], d["endpoint"], d["page_token"], d["channel"], due_since))
            rows.sort(key=lambda r: (r[1], r[4]))
            self._rows = rows
            return

        if q.startswith("SELECT 1 FROM spine.notices n WHERE n.tenant_id = %s AND n.notice_id = %s"):
            _, nid = params
            n = s.notices.get(nid)
            if n and n["state"] in ("approved", "dispatching", "notice_active"):
                self._rows = [(1,)]
            return

        if q.startswith("UPDATE spine.delivery_projections SET state = 'endpoint_suppressed'"):
            detail, clock, _, did = params
            d = s.deliveries[did]
            if did in s.raced_deliveries:
                s.raced_deliveries.remove(did)
                d["state"] = "dispatched"
                self.rowcount = 0
                return
            if d["state"] != "queued":
                self.rowcount = 0
                return
            d["state"] = "endpoint_suppressed"
            d["detail"] = detail
            d["updated_at"] = clock
            self.rowcount = 1
            return

        if q.startswith("UPDATE spine.delivery_projections SET state = %(to)s"):
            did = params["d"]
            d = s.deliveries[did]
            if params["to"] == "sending" and did in s.raced_deliveries:
                s.raced_deliveries.remove(did)
                d["state"] = "dispatched"
                self.rowcount = 0
                return
            if params["to"] == "sending" and s.frozen:
                self.rowcount = 0
                return
            if d["state"] != params["expect"]:
                self.rowcount = 0
                return
            if params.get("since") is not None:
                if d["updated_at"] != params["since"] or d["attempt_count"] != params["read_attempts"]:
                    self.rowcount = 0
                    return
            d["state"] = params["to"]
            if params["detail"] is not None:
                d["detail"] = params["detail"]
            if params["ref"] is not None:
                d["receipt_ref"] = params["ref"]
            if params["to"] in params["accept"] and d["accepted_at"] is None:
                d["accepted_at"] = params["clock"]
            if params["to"] == "sending":
                d["attempt_count"] += 1
            d["updated_at"] = params["clock"]
            self.rowcount = 1
            return

        if q.startswith("SELECT state FROM spine.delivery_projections WHERE tenant_id = %s AND delivery_id = %s"):
            _, did = params
            self._rows = [(s.deliveries[did]["state"],)]
            return

        if q.startswith("UPDATE spine.delivery_projections SET detail = %s WHERE tenant_id = %s AND delivery_id = %s"):
            detail, _, did = params
            d = s.deliveries[did]
            if d["state"] == "queued":
                d["detail"] = detail
                self.rowcount = 1
            return

        if q.startswith("UPDATE spine.delivery_projections SET detail = %s WHERE tenant_id = %s AND notice_id = %s"):
            detail = params[0]
            nid = params[2]
            distinct_check = "IS DISTINCT FROM" in q
            for d in s.deliveries.values():
                if d["notice_id"] == nid and d["state"] == "queued":
                    if distinct_check and d["detail"] == detail:
                        continue
                    d["detail"] = detail
                    self.rowcount += 1
            return

        if q.startswith("SELECT count(*) FROM ( SELECT recipient_ref FROM spine.delivery_projections"):
            _, nid = params
            by_person: dict[str, list[str]] = {}
            for d in s.deliveries.values():
                if d["notice_id"] == nid:
                    by_person.setdefault(d["recipient_ref"], []).append(d["state"])
            self._rows = [(sum(1 for states in by_person.values() if all(st == "endpoint_suppressed" for st in states)),)]
            return

        if q.startswith("SELECT count(*) FROM spine.delivery_projections WHERE tenant_id = %s AND notice_id = %s AND state = 'queued' AND deferred_until > %s"):
            _, nid, send_clock = params
            cnt = sum(
                1 for d in s.deliveries.values()
                if d["notice_id"] == nid and d["state"] == "queued"
                and d["deferred_until"] is not None and d["deferred_until"] > send_clock
            )
            self._rows = [(cnt,)]
            return

        if q.startswith("UPDATE spine.notices n SET state = 'notice_active'"):
            _, nid = params
            n = s.notices[nid]
            if n["state"] == "dispatching":
                n["state"] = "notice_active"
                self.rowcount = 1
            return

        if q.startswith("SELECT state, card_id FROM spine.notices WHERE tenant_id = %s AND notice_id = %s"):
            _, nid = params
            n = s.notices.get(nid)
            if n is not None:
                self._rows = [(n["state"], n["card_id"])]
            return

        if q.startswith("SELECT n.notice_id") and "FROM spine.notices n WHERE n.tenant_id = %s AND n.state = 'dispatching'" in q:
            _, send_clock, secs = params
            cutoff = send_clock - timedelta(seconds=secs)
            with_priority = "AS priority" in q
            found = []
            for nid, n in s.notices.items():
                if n["state"] != "dispatching":
                    continue
                if any(
                    d["notice_id"] == nid and d["updated_at"] >= cutoff
                    for d in s.deliveries.values()
                ):
                    continue
                found.append((_priority_rank(n), n["created_at"], nid))
            found.sort()
            self._rows = (
                [(nid, prio) for prio, _, nid in found]
                if with_priority
                else [(nid,) for _, _, nid in found]
            )
            return

        if q.startswith("SELECT d.delivery_id, n.card_id, d.updated_at, d.attempt_count FROM spine.delivery_projections d"):
            _, send_clock, secs = params
            cutoff = send_clock - timedelta(seconds=secs)
            self._rows = [
                (d["delivery_id"], s.notices[d["notice_id"]]["card_id"], d["updated_at"], d["attempt_count"])
                for d in s.deliveries.values()
                if d["state"] == "sending" and d["updated_at"] < cutoff
            ]
            return

        if q.startswith("SELECT d.delivery_id, n.card_id, d.notice_id, d.channel, d.updated_at, d.attempt_count"):
            rows = [
                (
                    d["delivery_id"],
                    s.notices[d["notice_id"]]["card_id"],
                    d["notice_id"],
                    d["channel"],
                    d["updated_at"],
                    d["attempt_count"],
                )
                for d in s.deliveries.values()
                if d["state"] == "outcome_ambiguous"
            ]
            rows.sort(key=lambda r: (r[4], r[0]))
            self._rows = rows
            return

        if q.startswith("SELECT d.notice_id, n.card_id,") and "FROM spine.delivery_projections d" in q:
            send_clock = params[1]
            # Parse optional min_priority / max_priority bounds if present in params.
            min_p = None
            max_p = None
            idx = 2
            if ") >= %s" in q:
                min_p = params[idx]
                idx += 1
            if ") <= %s" in q:
                max_p = params[idx]
                idx += 1
            use_coalesce = "COALESCE(d.deferred_until, d.created_at)" in q
            use_priority = "WHEN n.harm_correction THEN 0" in q
            grouped: dict[str, dict] = {}
            for d in s.deliveries.values():
                if d["state"] != "queued":
                    continue
                if d["deferred_until"] is not None and d["deferred_until"] > send_clock:
                    continue
                n = s.notices[d["notice_id"]]
                if n["state"] not in ("dispatching", "notice_active"):
                    continue
                prio = _priority_rank(n)
                if min_p is not None and prio < min_p:
                    continue
                if max_p is not None and prio > max_p:
                    continue
                due = (
                    (d["deferred_until"] if d["deferred_until"] is not None else d["created_at"])
                    if use_coalesce
                    else d["deferred_until"]
                )
                entry = grouped.get(d["notice_id"])
                if entry is None:
                    grouped[d["notice_id"]] = {"card_id": n["card_id"], "due": due, "prio": prio}
                else:
                    if due is None:
                        entry["due"] = None
                    elif entry["due"] is not None and due < entry["due"]:
                        entry["due"] = due
            items = list(grouped.items())
            if use_priority:
                items.sort(key=lambda kv: (kv[1]["prio"], (0, 0) if kv[1]["due"] is None else (1, kv[1]["due"]), kv[0]))
            else:
                items.sort(key=lambda kv: ((0, 0) if kv[1]["due"] is None else (1, kv[1]["due"]), kv[0]))
            self._rows = [(nid, info["card_id"], info["due"]) for nid, info in items]
            return

        raise AssertionError(f"Unhandled SQL in fake store: {q}")


class _Harness(unittest.TestCase):
    def setUp(self):
        self.store = FakeCampusStore()
        self._stack = contextlib.ExitStack()
        self.addCleanup(self._stack.close)

        def fake_claim(conn, *, tenant_id, outbox_id, claimant, lease_seconds):
            if self.store.frozen:
                raise EpochStale("campus is frozen")
            if outbox_id in self.store.refused_outbox:
                raise EpochStale("approval revoked")
            self.store.outbox[outbox_id]["state"] = "claimed"
            return {}

        def fake_proceed(conn, *, tenant_id, outbox_id, claimant):
            if self.store.frozen:
                self.store.outbox[outbox_id]["state"] = "pending"
                raise EpochStale("campus is frozen")
            self.store.outbox[outbox_id]["state"] = "executed"
            return {}

        def fake_verify_hold(conn, *, tenant_id, notice_id):
            if self.store.frozen:
                raise EpochStale("campus is frozen")

        def fake_lock_parent(cur, *, tenant_id, notice_id):
            return SimpleNamespace(card_id=self.store.notices[notice_id]["card_id"])

        self._stack.enter_context(mock.patch.object(send_mod, "claim_for_send", side_effect=fake_claim))
        self._stack.enter_context(mock.patch.object(send_mod, "proceed_to_wire", side_effect=fake_proceed))
        self._stack.enter_context(mock.patch.object(send_mod, "verify_hold_epoch", side_effect=fake_verify_hold))
        self._stack.enter_context(mock.patch.object(worker, "verify_hold_epoch", side_effect=fake_verify_hold))
        self._stack.enter_context(mock.patch.object(send_mod, "lock_notice_parent", side_effect=fake_lock_parent))
        self._stack.enter_context(mock.patch.object(worker.ride_back, "send_due", return_value={}))


class WorkerTailFairness(_Harness):
    def test_older_tail_is_not_starved_by_continuous_stream_of_new_approvals(self):
        """#945 reproduction: an older urgent hall of 5 (1 high-need at alphabet tail) is approved first;
        a 30 s budget at 10 s/text dispatches 3 on beat 0 and leaves 2 queued. Four later beats each
        receive a fresh 3-resident approval. Every resident of the older hall must be dispatched (none
        starved) well before 12 minutes."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        old_people = {
            "a0-res": {},
            "a1-res": {},
            "a2-res": {},
            "zy-ord": {},
            "zz-high": {"high_need": True},
        }
        old, _, _ = self.store.add_approved_notice(old_people, urgency="urgent", created_at=T0)
        worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        first = self.store.states_for(old)
        self.assertEqual(sorted(first.values()), ["dispatched"] * 3 + ["queued"] * 2, first)
        # Ruling 202 / DD-048: high-need goes first on beat 0.
        self.assertEqual(first["zz-high"], "dispatched", first)

        for k in range(1, 5):
            t_k = T0 + timedelta(minutes=3 * k)
            self.store.add_approved_notice(
                {f"new{k}a": {}, f"new{k}b": {}, f"new{k}c": {}},
                urgency="urgent", created_at=t_k,
            )
            worker._dispatch(
                self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
                send_clock=t_k, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
            )
        final_old = self.store.states_for(old)
        self.assertEqual(final_old, dict.fromkeys(old_people, "dispatched"), final_old)

    def test_high_need_recipient_goes_before_ordinary_within_notice_under_tight_budget(self):
        """Ruling 202 / DD-048: even when alphabetically last, a declared high-need resident is texted
        first inside `_drive_queued` before ordinary residents spend the beat's budget."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        people = {
            "aa-ord": {},
            "ab-ord": {},
            "ac-ord": {},
            "zz-high": {"high_need": True},
        }
        nid, _, phones = self.store.add_approved_notice(people, urgency="urgent", created_at=T0)
        worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(wire.sent[0][0], phones["zz-high"], "high-need resident was not driven first")
        states = self.store.states_for(nid)
        self.assertEqual(states["zz-high"], "dispatched")
        self.assertEqual(sorted(states.values()), ["dispatched"] * 3 + ["queued"])

    def test_new_urgent_notice_is_not_starved_behind_older_routine_tail(self):
        """Overriding classes (urgent/critical/safety_adjacent/harm_correction) outrank an older routine
        tail so a large routine backlog can never delay an active emergency notice."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        routine_people = {f"r{i}-ord": {} for i in range(5)}
        routine_id, _ = self.store.add_queued_notice(routine_people, urgency="routine", created_at=T0)
        urgent_people = {"u0": {}, "u1": {}, "u2": {}}
        urgent_id, _, _ = self.store.add_approved_notice(
            urgent_people, urgency="urgent", created_at=T0 + timedelta(minutes=1),
        )
        worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0 + timedelta(minutes=1), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(self.store.states_for(urgent_id), dict.fromkeys(urgent_people, "dispatched"))
        self.assertEqual(self.store.states_for(routine_id), dict.fromkeys(routine_people, "queued"))

        # Next beat with no more urgent work: routine tail drains normally.
        worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0 + timedelta(minutes=2), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(sorted(self.store.states_for(routine_id).values()), ["dispatched"] * 3 + ["queued"] * 2)

    def test_refused_urgent_outbox_item_never_starves_older_routine_tail(self):
        """A pending urgent outbox item refused by the epoch fence spends zero wire budget and must not
        block an older routine notice from releasing on the same beat."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        routine_people = {"r0": {}, "r1": {}, "r2": {}}
        routine_id, _ = self.store.add_queued_notice(routine_people, urgency="routine", created_at=T0)
        _, bad_oid, _ = self.store.add_approved_notice(
            {"u0": {}}, urgency="urgent", created_at=T0 + timedelta(minutes=1),
        )
        self.store.refused_outbox.add(bad_oid)

        report = worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0 + timedelta(minutes=1), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(len(report["refused"]), 1)
        self.assertEqual(self.store.states_for(routine_id), dict.fromkeys(routine_people, "dispatched"))

    def test_older_routine_tail_is_not_starved_by_new_routine_approvals(self):
        """Within the same priority band (routine vs routine), older due queued rows always go before
        newly approved pending items."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        old_routine, _ = self.store.add_queued_notice({"old0": {}, "old1": {}}, urgency="routine", created_at=T0)
        new_routine, _, _ = self.store.add_approved_notice(
            {"new0": {}, "new1": {}, "new2": {}}, urgency="routine", created_at=T0 + timedelta(minutes=1),
        )
        worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0 + timedelta(minutes=1), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(self.store.states_for(old_routine), {"old0": "dispatched", "old1": "dispatched"})
        self.assertEqual(sorted(self.store.states_for(new_routine).values()), ["dispatched", "queued", "queued"])

    def test_release_deferred_orders_null_clock_notices_oldest_due_first_not_by_uuid(self):
        """Two NULL-clock notices of the same priority must release oldest `created_at` first even when
        the older notice has a lexicographically larger UUID."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        older_id = "ffffffff-0000-4000-8000-000000000001"
        newer_id = "00000000-0000-4000-8000-000000000002"
        self.store.add_queued_notice(
            {"old0": {}, "old1": {}, "old2": {}}, urgency="urgent",
            created_at=T0, notice_id=older_id,
        )
        self.store.add_queued_notice(
            {"new0": {}, "new1": {}, "new2": {}}, urgency="urgent",
            created_at=T0 + timedelta(minutes=3), notice_id=newer_id,
        )
        send_mod.release_deferred(
            self.store, tenant_id=TENANT, adapter=wire,
            send_clock=T0 + timedelta(minutes=4), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(
            self.store.states_for(older_id),
            {"old0": "dispatched", "old1": "dispatched", "old2": "dispatched"},
        )
        self.assertEqual(
            self.store.states_for(newer_id),
            {"new0": "queued", "new1": "queued", "new2": "queued"},
        )

    def test_freeze_and_stop_still_halt_both_release_and_new_approvals(self):
        """REVIEW.md:21 — a campus freeze or SIGTERM stop must halt every send road."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        old_id, _ = self.store.add_queued_notice({"old0": {}}, urgency="urgent", created_at=T0)
        new_id, _, _ = self.store.add_approved_notice({"new0": {}}, urgency="urgent", created_at=T0)
        self.store.frozen = True
        report = worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(wire.sent, [])
        self.assertEqual(self.store.states_for(old_id), {"old0": "queued"})
        self.assertEqual(self.store.states_for(new_id), {})
        self.assertEqual(len(report["refused"]), 1)
        self.assertTrue(any("epoch_refused" in r for r in report["released"]))

        # Unfreeze, then trigger SIGTERM stop after first send.
        self.store.frozen = False
        old2, _ = self.store.add_queued_notice({"s0": {}, "s1": {}}, urgency="urgent", created_at=T0)

        def trigger_stop(_ep, _ref):
            worker._STOPPING = True

        stop_wire = SlowWire(clock, 1.0, on_send=trigger_stop)
        try:
            worker._dispatch(
                self.store, tenant_id=TENANT, adapter=stop_wire, claimant="w1",
                send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock, stop=worker._stop_requested),
            )
        finally:
            worker._STOPPING = False
        self.assertEqual(len(stop_wire.sent), 1, "SIGTERM mid-fan-out moved a row after stop")
        self.assertEqual(self.store.states_for(old2)["s1"], "queued")

    def test_lost_race_on_one_row_records_no_refusal_and_drives_remaining_rows(self):
        """DD-049: a CAS race lost to another worker on row 1 must not write 'release refused', must not
        seal `delivery.release_refused`, and must still drive row 2 of the same notice."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        nid, _ = self.store.add_queued_notice({"a0": {}, "a1": {}}, urgency="urgent", created_at=T0)
        a0_did = next(d["delivery_id"] for d in self.store.deliveries.values() if d["recipient_ref"] == "a0")
        self.store.raced_deliveries.add(a0_did)

        released = send_mod.release_deferred(
            self.store, tenant_id=TENANT, adapter=wire,
            send_clock=T0 + timedelta(minutes=1), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(len(released), 1)
        self.assertNotIn("epoch_refused", released[0], released[0])
        self.assertEqual(released[0]["accepted"], 1, released[0])
        self.assertEqual(self.store.states_for(nid), {"a0": "dispatched", "a1": "dispatched"})
        self.assertIsNone(self.store.details_for(nid)["a1"])
        self.assertFalse(any(lit == "delivery.release_refused" for lit, _ in self.store.seals))

    def test_unreachable_older_row_past_bound_fails_instead_of_starving_behind_new_approvals(self):
        """When the wire is unreachable past `NOT_ATTEMPTED_BOUND` and each connect timeout spends
        budget, an older queued row gets its turn before newly arriving approvals and fails cleanly
        with `NOT_ATTEMPTED_PAST_BOUND`."""
        clock = VirtualClock()

        class SlowUnreachableWire:
            wire = "fake"

            def open_send(self, *, endpoint: str, body: str, client_ref: str):
                clock.t += 10.0
                raise SendNotAttempted("not attempted: the provider could not be reached")

            def send(self, *, endpoint: str, body: str, client_ref: str):
                self.open_send(endpoint=endpoint, body=body, client_ref=client_ref)

        wire = SlowUnreachableWire()
        old_id, _ = self.store.add_queued_notice({"old0": {}}, urgency="urgent", created_at=T0)
        past = T0 + send_mod.NOT_ATTEMPTED_BOUND + timedelta(minutes=1)
        for i in range(3):
            self.store.add_approved_notice({f"new{i}": {}}, urgency="urgent", created_at=past)
        worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=past, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(self.store.states_for(old_id), {"old0": "failed"})
        self.assertEqual(self.store.details_for(old_id), {"old0": send_mod.NOT_ATTEMPTED_PAST_BOUND})

    def test_true_mid_loop_freeze_still_records_refusal_and_stops_remaining_rows(self):
        """DD-049 kill-table: unlike a lost race, a true mid-loop freeze leaves the row `queued` and
        must STILL raise `EpochStale`, seal `delivery.release_refused`, and halt remaining rows."""
        clock = VirtualClock()

        def freeze_mid_loop(_ep, _ref):
            self.store.frozen = True

        wire = SlowWire(clock, 5.0, on_send=freeze_mid_loop)
        nid, _ = self.store.add_queued_notice({"a0": {}, "a1": {}, "a2": {}}, urgency="urgent", created_at=T0)
        released = send_mod.release_deferred(
            self.store, tenant_id=TENANT, adapter=wire,
            send_clock=T0 + timedelta(minutes=1), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(len(wire.sent), 1, "freeze did not halt subsequent rows")
        self.assertEqual(self.store.states_for(nid), {"a0": "dispatched", "a1": "queued", "a2": "queued"})
        self.assertIn("epoch_refused", released[0])
        self.assertTrue(any(lit == "delivery.release_refused" for lit, _ in self.store.seals))

    def test_harm_correction_outranks_urgent_and_routine_tails(self):
        """Confessions (`harm_correction`, priority 0) outrank urgent (priority 1) and routine (priority 3)
        so 'we tell that person first' holds even under budget pressure."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        urgent_old, _ = self.store.add_queued_notice(
            {"u0": {}, "u1": {}, "u2": {}}, urgency="urgent", created_at=T0,
        )
        confession_new, _, _ = self.store.add_approved_notice(
            {"h0": {}, "h1": {}}, urgency="urgent", harm_correction=True,
            created_at=T0 + timedelta(minutes=1),
        )
        worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0 + timedelta(minutes=1), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(self.store.states_for(confession_new), {"h0": "dispatched", "h1": "dispatched"})
        self.assertEqual(sorted(self.store.states_for(urgent_old).values()), ["dispatched", "queued", "queued"])

    def test_resume_stranded_sql_orders_by_priority_and_oldest_with_three_params(self):
        """`_resume_stranded` orders by priority and `created_at` (not random UUID) while preserving
        its exact `(tenant_id, send_clock, SEND_UNKNOWN_SECONDS)` parameter contract."""
        conn = mock.MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.return_value = (TENANT,)
        cur.fetchall.return_value = []
        worker._resume_stranded(
            conn, tenant_id=TENANT, adapter=mock.MagicMock(wire="fake"), send_clock=T0,
        )
        sql, params = cur.execute.call_args.args
        self.assertEqual(params, (TENANT, T0, worker.SEND_UNKNOWN_SECONDS))
        self.assertIn("n.harm_correction", sql)
        self.assertIn("n.created_at", sql)

    def test_stranded_routine_notice_never_starves_new_harm_correction_or_urgent_pending(self):
        """Finding 1 (P1): a stranded routine notice (`state='dispatching'`) must not consume the beat's
        budget ahead of a newly approved `harm_correction` confession or `urgent` notice."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        stranded_at = T0 - timedelta(seconds=worker.SEND_UNKNOWN_SECONDS + 5)
        routine_stranded, _ = self.store.add_stranded_notice(
            {"r0": {}, "r1": {}, "r2": {}}, urgency="routine", created_at=stranded_at,
        )
        confession_new, _, _ = self.store.add_approved_notice(
            {"h0": {}, "h1": {}}, urgency="urgent", harm_correction=True, created_at=T0,
        )
        urgent_new, _, _ = self.store.add_approved_notice(
            {"u0": {}}, urgency="urgent", created_at=T0,
        )
        report = worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(self.store.states_for(confession_new), {"h0": "dispatched", "h1": "dispatched"})
        self.assertEqual(self.store.states_for(urgent_new), {"u0": "dispatched"})
        self.assertEqual(self.store.states_for(routine_stranded), {"r0": "queued", "r1": "queued", "r2": "queued"})
        self.assertEqual(report["resumed"], {"resumed": 1, "refused": 0})

        # Next beat with higher-priority work cleared: stranded routine notice now drains.
        worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0 + timedelta(minutes=2), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(
            self.store.states_for(routine_stranded),
            {"r0": "dispatched", "r1": "dispatched", "r2": "dispatched"},
        )

    def test_stranded_routine_notice_never_starves_active_urgent_or_harm_correction_tail(self):
        """Finding 1 (P1): even with NO pending outbox items, a stranded routine notice must not
        consume the budget ahead of an active higher-priority (`urgent` / `harm_correction`) tail."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        stranded_at = T0 - timedelta(seconds=worker.SEND_UNKNOWN_SECONDS + 5)
        routine_stranded, _ = self.store.add_stranded_notice(
            {"r0": {}, "r1": {}, "r2": {}}, urgency="routine", created_at=stranded_at,
        )
        urgent_active, _ = self.store.add_queued_notice(
            {"u0": {}, "u1": {}, "u2": {}}, urgency="urgent", created_at=T0 - timedelta(minutes=1),
        )
        worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(self.store.states_for(urgent_active), {"u0": "dispatched", "u1": "dispatched", "u2": "dispatched"})
        self.assertEqual(self.store.states_for(routine_stranded), {"r0": "queued", "r1": "queued", "r2": "queued"})

        # Next beat: active urgent tail is finished, so routine stranded notice resumes and sends.
        worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0 + timedelta(minutes=2), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(
            self.store.states_for(routine_stranded),
            {"r0": "dispatched", "r1": "dispatched", "r2": "dispatched"},
        )

    def test_stranded_urgent_scan_precedes_mark_ambiguous_and_beats_new_urgent_pending(self):
        """AC-10 + #945: scanning stranded notices BEFORE `mark_ambiguous` prevents the sweep's
        `updated_at = send_clock` stamp from hiding a stranded notice, and inside band 1 the older
        stranded urgent notice runs ahead of a newly approved urgent notice."""
        clock = VirtualClock()
        wire = SlowWire(clock, 10.0)
        stranded_at = T0 - timedelta(seconds=worker.SEND_UNKNOWN_SECONDS + 5)
        urgent_stranded, _ = self.store.add_stranded_notice(
            {"s0": {}, "s1": {}, "s2": {}}, urgency="urgent",
            created_at=stranded_at, sending_refs={"s0"},
        )
        urgent_new, _, _ = self.store.add_approved_notice(
            {"n0": {}, "n1": {}, "n2": {}}, urgency="urgent", created_at=T0,
        )
        report = worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(report["swept"], 1)
        self.assertEqual(report["resumed"], {"resumed": 1, "refused": 0})
        self.assertEqual(self.store.notices[urgent_stranded]["state"], "notice_active")
        self.assertEqual(
            self.store.states_for(urgent_stranded),
            {"s0": "outcome_ambiguous", "s1": "dispatched", "s2": "dispatched"},
        )
        self.assertEqual(sorted(self.store.states_for(urgent_new).values()), ["dispatched", "queued", "queued"])

    def test_past_bound_unreachable_row_moved_by_another_worker_counts_no_failure_and_drives_next(self):
        """DD-049 on past-bound unreachable path: a `RowMoved` CAS loss on row 1 counts zero failure
        for row 1, seals no refusal, and still fails row 2 past `NOT_ATTEMPTED_BOUND`."""
        wire = UnreachableWire()
        nid, _ = self.store.add_queued_notice({"a0": {}, "a1": {}}, urgency="urgent", created_at=T0)
        a0_did = next(d["delivery_id"] for d in self.store.deliveries.values() if d["recipient_ref"] == "a0")
        self.store.raced_deliveries.add(a0_did)
        past = T0 + send_mod.NOT_ATTEMPTED_BOUND + timedelta(minutes=1)

        released = send_mod.release_deferred(
            self.store, tenant_id=TENANT, adapter=wire,
            send_clock=past, budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
        )
        self.assertEqual(len(released), 1)
        self.assertNotIn("epoch_refused", released[0])
        self.assertEqual(released[0]["failed"], 1, released[0])
        self.assertEqual(self.store.states_for(nid), {"a0": "dispatched", "a1": "failed"})
        self.assertEqual(self.store.details_for(nid)["a1"], send_mod.NOT_ATTEMPTED_PAST_BOUND)
        self.assertFalse(any(lit == "delivery.release_refused" for lit, _ in self.store.seals))

    def test_withheld_consent_cas_race_records_no_refusal_and_drives_remaining_rows(self):
        """DD-049 on consent-withhold path: losing the `queued -> endpoint_suppressed` CAS on row 1
        writes, seals, and counts nothing and still drives row 2."""
        clock = VirtualClock()
        wire = SlowWire(clock, 5.0)
        nid, _ = self.store.add_queued_notice(
            {"a0": {"opted_out": True}, "a1": {}}, urgency="routine", created_at=T0,
        )
        a0_did = next(d["delivery_id"] for d in self.store.deliveries.values() if d["recipient_ref"] == "a0")
        self.store.raced_deliveries.add(a0_did)

        released = send_mod.release_deferred(
            self.store, tenant_id=TENANT, adapter=wire,
            send_clock=T0 + timedelta(minutes=1), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        self.assertEqual(len(released), 1)
        self.assertNotIn("epoch_refused", released[0])
        self.assertEqual(released[0]["withheld"], 0, released[0])
        self.assertEqual(released[0]["accepted"], 1, released[0])
        self.assertEqual(self.store.states_for(nid), {"a0": "dispatched", "a1": "dispatched"})
        self.assertFalse(any(lit == "delivery.endpoint_suppressed" for lit, _ in self.store.seals))
        self.assertFalse(any(lit == "delivery.release_refused" for lit, _ in self.store.seals))

    def test_release_deferred_min_and_max_priority_filter_exact_bands(self):
        """`release_deferred(min_priority=..., max_priority=...)` isolates exact priority bands."""
        clock = VirtualClock()
        wire = SlowWire(clock, 1.0)
        n0, _ = self.store.add_queued_notice({"p0": {}}, urgency="urgent", harm_correction=True, created_at=T0)
        n1, _ = self.store.add_queued_notice({"p1": {}}, urgency="urgent", created_at=T0)
        n2, _ = self.store.add_queued_notice({"p2": {}}, urgency="elevated", created_at=T0)
        n3, _ = self.store.add_queued_notice({"p3": {}}, urgency="routine", created_at=T0)

        out = send_mod.release_deferred(
            self.store, tenant_id=TENANT, adapter=wire,
            send_clock=T0 + timedelta(minutes=1), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
            min_priority=1, max_priority=2,
        )
        self.assertEqual([r["notice_id"] for r in out], [n1, n2])
        self.assertEqual(self.store.states_for(n0), {"p0": "queued"})
        self.assertEqual(self.store.states_for(n1), {"p1": "dispatched"})
        self.assertEqual(self.store.states_for(n2), {"p2": "dispatched"})
        self.assertEqual(self.store.states_for(n3), {"p3": "queued"})

        out_low = send_mod.release_deferred(
            self.store, tenant_id=TENANT, adapter=wire,
            send_clock=T0 + timedelta(minutes=1), budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
            min_priority=2,
        )
        self.assertEqual([r["notice_id"] for r in out_low], [n3])
        self.assertEqual(self.store.states_for(n0), {"p0": "queued"})
        self.assertEqual(self.store.states_for(n3), {"p3": "dispatched"})

    def test_multi_band_dispatch_strict_order_across_all_four_priority_tiers(self):
        """Across all four priority tiers (0..3), `_dispatch` runs strict `(band, stranded -> due -> pending)`
        order so no lower-priority work ever precedes higher-priority work and no new approval ever
        precedes an older tail in the same band."""
        clock = VirtualClock()
        wire = SlowWire(clock, 1.0)
        stranded_at = T0 - timedelta(seconds=worker.SEND_UNKNOWN_SECONDS + 5)
        t_old = T0 - timedelta(minutes=1)

        _, ph_h_old = self.store.add_queued_notice({"h-old": {}}, urgency="urgent", harm_correction=True, created_at=t_old)
        _, _, ph_h_new = self.store.add_approved_notice({"h-new": {}}, urgency="urgent", harm_correction=True, created_at=T0)
        _, ph_u_str = self.store.add_stranded_notice({"u-str": {}}, urgency="urgent", created_at=stranded_at)
        _, ph_u_old = self.store.add_queued_notice({"u-old": {}}, urgency="urgent", created_at=t_old)
        _, _, ph_u_new = self.store.add_approved_notice({"u-new": {}}, urgency="urgent", created_at=T0)
        _, ph_e_old = self.store.add_queued_notice({"e-old": {}}, urgency="elevated", created_at=t_old)
        _, _, ph_e_new = self.store.add_approved_notice({"e-new": {}}, urgency="elevated", created_at=T0)
        _, ph_r_str = self.store.add_stranded_notice({"r-str": {}}, urgency="routine", created_at=stranded_at)
        _, ph_r_old = self.store.add_queued_notice({"r-old": {}}, urgency="routine", created_at=t_old)
        _, _, ph_r_new = self.store.add_approved_notice({"r-new": {}}, urgency="routine", created_at=T0)

        worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
        )
        got = [ep for ep, _ in wire.sent]
        want = [
            ph_h_old["h-old"],
            ph_h_new["h-new"],
            ph_u_str["u-str"],
            ph_u_old["u-old"],
            ph_u_new["u-new"],
            ph_e_old["e-old"],
            ph_e_new["e-new"],
            ph_r_str["r-str"],
            ph_r_old["r-old"],
            ph_r_new["r-new"],
        ]
        self.assertEqual(got, want)

    def test_refusal_write_operational_error_propagates_on_first_beat_meeting_unsendable_notice(self):
        """Regression for live-PG `test_refused_seal_holds_nobody_back` (`point="the refusal's write"`):
        when a newly approved notice has an `Unsendable` seal (e.g., legacy seal with no rendered_body),
        `run_send` mints its queued rows and raises `ValueError` inside `_drive_queued`. The beat must
        record the refusal on that same beat — and if `record_unsendable` hits a database
        `OperationalError`, that error must propagate out of `_dispatch` (never swallowed into `{}`)."""
        import psycopg

        clock = VirtualClock()
        wire = SlowWire(clock, 1.0)
        nid, _, _ = self.store.add_approved_notice({"u0": {}}, urgency="urgent", created_at=T0)
        aid = self.store.notices[nid]["approval_id"]
        # Legacy seal: remove `rendered_body` so `_signed_head` raises `LegacySeal(Unsendable)`.
        del self.store.approvals[aid]["artifact"]["rendered_body"]

        def boom(*_args, **_kwargs):
            raise psycopg.errors.OperationalError("the server closed the connection")

        with mock.patch.object(worker, "record_unsendable", side_effect=boom), \
                self.assertRaises(psycopg.errors.OperationalError):
            worker._dispatch(
                self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
                send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
            )
        self.assertEqual(self.store.states_for(nid), {"u0": "queued"})
        self.assertIsNone(self.store.details_for(nid)["u0"])

    def test_unsendable_newly_approved_notice_records_detail_and_raises_partial_alarm_on_first_beat(self):
        """When DB writes succeed, a newly approved `Unsendable` notice gets its refusal detail written
        and raises `_Partial` on the very first beat that mints it (matching main's alarm contract)."""
        clock = VirtualClock()
        wire = SlowWire(clock, 1.0)
        nid, _, _ = self.store.add_approved_notice({"u0": {}}, urgency="urgent", created_at=T0)
        aid = self.store.notices[nid]["approval_id"]
        del self.store.approvals[aid]["artifact"]["rendered_body"]

        with self.assertRaises(worker._Partial) as alarm:
            worker._dispatch(
                self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
                send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=clock),
            )
        self.assertIn(f"notice {nid!r} (legacy)", str(alarm.exception))
        detail = self.store.details_for(nid)["u0"]
        self.assertIsNotNone(detail)
        self.assertTrue(detail.startswith("release refused: "), detail)
        self.assertTrue(
            any(r.get("notice_id") == nid and r.get("words_refused") == "legacy"
                for r in alarm.exception.report["released"]),
            alarm.exception.report["released"],
        )

    def test_newly_ambiguous_pending_send_reconciles_to_dispatched_on_same_beat(self):
        """Finding 1 (P0-1) witness for `test_sms_accept_is_dispatched.py:309`:
        when `_drive_pending` produces an `outcome_ambiguous` send that the
        provider's message list already holds, post-dispatch `reconcile_ambiguous`
        reconciles it to `dispatched` with its receipt on that same beat."""
        wire = AmbiguousWire(held=True)
        nid, _, _ = self.store.add_approved_notice({"fay": {}}, urgency="urgent", created_at=T0)

        report = worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
        )
        [delivery] = [d for d in self.store.deliveries.values() if d["notice_id"] == nid]
        self.assertEqual(delivery["state"], "dispatched", delivery)
        self.assertEqual(delivery["receipt_ref"], f"SM-wf-{delivery['delivery_id'][:8]}")
        self.assertEqual(report.get("reconcile", {}).get("reconciled"), 1, report)

    def test_newly_ambiguous_pending_send_reports_waiting_on_beat_zero_without_double_counting_beat_one(self):
        """Finding 1 (P0-1) witness for `test_send_clock.py:513`: beat 0 reports
        `waiting: 1` for a newly ambiguous send, and beat 1 (no new ambiguous sends)
        still reports `waiting: 1` with only one `reconcile_ambiguous` call."""
        wire = AmbiguousWire(held=False)
        nid, _, _ = self.store.add_approved_notice({"wren": {}}, urgency="urgent", created_at=T0)

        report0 = worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
        )
        self.assertEqual(self.store.states_for(nid), {"wren": "outcome_ambiguous"})
        self.assertEqual(
            {k: v for k, v in report0.get("reconcile", {}).items() if v},
            {"waiting": 1},
            report0,
        )

        # Beat 1 (30 s later): pre-release reconcile runs once and reports waiting: 1 (not 2).
        calls = []
        real_reconcile = worker.reconcile_ambiguous

        def spy_reconcile(*args, **kwargs):
            calls.append(kwargs.get("now"))
            return real_reconcile(*args, **kwargs)

        with mock.patch.object(worker, "reconcile_ambiguous", side_effect=spy_reconcile):
            report1 = worker._dispatch(
                self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
                send_clock=T0 + timedelta(seconds=30),
                budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
            )
        self.assertEqual(len(calls), 1, calls)
        self.assertEqual(
            {k: v for k, v in report1.get("reconcile", {}).items() if v},
            {"waiting": 1},
            report1,
        )

    def test_pre_and_post_reconcile_order_and_count_merging_including_error_preservation(self):
        """When `_drive_pending` creates an ambiguous send, `reconcile_ambiguous`
        runs BOTH before release AND after `_drive_pending`; transitional counts
        sum, standing counts take the authoritative post-pass total without
        double-counting, and errors from either pass are preserved without
        aborting the beat."""
        wire = AmbiguousWire(held=False)
        self.store.add_approved_notice({"m1": {}}, urgency="urgent", created_at=T0)

        events: list[str] = []
        real_release = worker.release_deferred
        real_run_send = worker.run_send

        def spy_release(*args, **kwargs):
            events.append("release")
            return real_release(*args, **kwargs)

        def spy_run_send(*args, **kwargs):
            events.append("run_send")
            return real_run_send(*args, **kwargs)

        pass_returns = iter([
            {"reconciled": 0, "resent": 1, "waiting": 1, "exhausted": 0,
             "raced": 0, "ended": 0, "refused": 0, "refused_other": 0},
            {"reconciled": 1, "resent": 0, "waiting": 1, "exhausted": 0,
             "raced": 0, "ended": 0, "refused": 0, "refused_other": 0},
        ])

        def spy_reconcile(*args, **kwargs):
            events.append("reconcile")
            return next(pass_returns)

        with mock.patch.object(worker, "release_deferred", side_effect=spy_release), \
                mock.patch.object(worker, "run_send", side_effect=spy_run_send), \
                mock.patch.object(worker, "reconcile_ambiguous", side_effect=spy_reconcile):
            report = worker._dispatch(
                self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
                send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
            )
        self.assertEqual(events[0], "reconcile", events)
        self.assertEqual(events[-1], "reconcile", events)
        self.assertEqual(events.count("reconcile"), 2, events)
        self.assertLess(events.index("release"), events.index("run_send"), events)
        self.assertEqual(
            {k: v for k, v in report["reconcile"].items() if v},
            {"resent": 1, "reconciled": 1, "waiting": 1},
            report["reconcile"],
        )

        # Error on post-dispatch pass is isolated and preserves first-pass counts.
        self.store.add_approved_notice({"m2": {}}, urgency="urgent", created_at=T0)
        err_returns = iter([
            {"reconciled": 0, "resent": 1, "waiting": 0, "exhausted": 0,
             "raced": 0, "ended": 0, "refused": 0, "refused_other": 0},
            RuntimeError("provider list down"),
        ])

        def fail_second(*args, **kwargs):
            nxt = next(err_returns)
            if isinstance(nxt, Exception):
                raise nxt
            return nxt

        with mock.patch.object(worker, "reconcile_ambiguous", side_effect=fail_second):
            report_err = worker._dispatch(
                self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
                send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
            )
        self.assertEqual(report_err["reconcile"]["resent"], 1)
        self.assertIn("RuntimeError: provider list down", report_err["reconcile"]["error"])

        # Error on pre-release pass is also preserved alongside post-dispatch counts.
        self.store.add_approved_notice({"m3": {}}, urgency="urgent", created_at=T0)
        pre_err_returns = iter([
            RuntimeError("pre pass failed"),
            {"reconciled": 1, "resent": 0, "waiting": 0, "exhausted": 0,
             "raced": 0, "ended": 0, "refused": 0, "refused_other": 0},
        ])

        def fail_first(*args, **kwargs):
            nxt = next(pre_err_returns)
            if isinstance(nxt, Exception):
                raise nxt
            return nxt

        with mock.patch.object(worker, "reconcile_ambiguous", side_effect=fail_first):
            report_pre_err = worker._dispatch(
                self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
                send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
            )
        self.assertEqual(report_pre_err["reconcile"]["reconciled"], 1)
        self.assertIn("RuntimeError: pre pass failed", report_pre_err["reconcile"]["error"])

    def test_stranded_resume_newly_ambiguous_send_triggers_post_dispatch_reconcile(self):
        """A stranded `dispatching` notice whose resumed send goes `outcome_ambiguous`
        also reconciles on that same beat when the provider's list holds it."""
        wire = AmbiguousWire(held=True)
        stranded_at = T0 - timedelta(seconds=worker.SEND_UNKNOWN_SECONDS + 5)
        nid, _ = self.store.add_stranded_notice({"s0": {}}, urgency="urgent", created_at=stranded_at)

        report = worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
        )
        [delivery] = [d for d in self.store.deliveries.values() if d["notice_id"] == nid]
        self.assertEqual(delivery["state"], "dispatched", delivery)
        self.assertEqual(report.get("reconcile", {}).get("reconciled"), 1, report)

    def test_mid_fanout_epoch_stale_in_pending_after_ambiguous_send_still_reconciles_on_same_beat(self):
        """Finding P1-1 (R2): when `run_send` aborts mid-fan-out with `EpochStale`
        after an earlier row already committed `outcome_ambiguous`, `_drive_pending`
        records the notice under `refused` (not `dispatched`); post-dispatch
        `reconcile_ambiguous` must STILL run and reconcile the earlier row on Beat 1."""
        def freeze_after_first(_ep, _ref):
            self.store.frozen = True

        wire = AmbiguousWire(held=True, on_send=freeze_after_first)
        nid, _, _ = self.store.add_approved_notice(
            {"a0": {}, "a1": {}}, urgency="urgent", created_at=T0,
        )
        report = worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
        )
        self.assertEqual(report["dispatched"], [], report)
        self.assertEqual(len(report["refused"]), 1, report)
        self.assertEqual(self.store.states_for(nid), {"a0": "dispatched", "a1": "queued"})
        self.assertEqual(report.get("reconcile", {}).get("reconciled"), 1, report)

    def test_mid_fanout_epoch_stale_in_stranded_resume_after_ambiguous_send_still_reconciles_on_same_beat(self):
        """Finding P1-1 (R2): when `resume_send` aborts mid-fan-out with `EpochStale`
        after an earlier row already committed `outcome_ambiguous`, `_resume_stranded`
        increments `resumed["refused"]`; post-dispatch `reconcile_ambiguous` must
        STILL run and reconcile the earlier row on Beat 1."""
        def freeze_after_first(_ep, _ref):
            self.store.frozen = True

        wire = AmbiguousWire(held=True, on_send=freeze_after_first)
        stranded_at = T0 - timedelta(seconds=worker.SEND_UNKNOWN_SECONDS + 5)
        nid, _ = self.store.add_stranded_notice(
            {"a0": {}, "a1": {}}, urgency="urgent", created_at=stranded_at,
        )
        report = worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
        )
        self.assertEqual(report["resumed"], {"resumed": 0, "refused": 1}, report)
        self.assertEqual(self.store.states_for(nid), {"a0": "dispatched", "a1": "queued"})
        self.assertEqual(report.get("reconcile", {}).get("reconciled"), 1, report)

    def test_release_deferred_newly_ambiguous_and_mid_loop_freeze_trigger_post_dispatch_reconcile(self):
        """Finding P2-1 (R2): newly `outcome_ambiguous` rows from `release_deferred`
        (whether the notice finishes cleanly or aborts mid-loop with `epoch_refused`)
        must trigger post-dispatch `reconcile_ambiguous` on the same beat."""
        wire = AmbiguousWire(held=True)
        nid, _ = self.store.add_queued_notice({"r0": {}}, urgency="urgent", created_at=T0)

        report = worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
            send_clock=T0 + timedelta(minutes=1),
            budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
        )
        self.assertEqual(self.store.states_for(nid), {"r0": "dispatched"})
        self.assertEqual(report.get("reconcile", {}).get("reconciled"), 1, report)

        # Mid-loop freeze inside `release_deferred` after row 1 went ambiguous:
        def freeze_after_first(_ep, _ref):
            self.store.frozen = True

        wire_freeze = AmbiguousWire(held=True, on_send=freeze_after_first)
        nid2, _ = self.store.add_queued_notice(
            {"f0": {}, "f1": {}}, urgency="urgent", created_at=T0,
        )
        report2 = worker._dispatch(
            self.store, tenant_id=TENANT, adapter=wire_freeze, claimant="w1",
            send_clock=T0 + timedelta(minutes=2),
            budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
        )
        self.assertTrue(
            any(r.get("notice_id") == nid2 and "epoch_refused" in r for r in report2["released"]),
            report2["released"],
        )
        self.assertEqual(self.store.states_for(nid2), {"f0": "dispatched", "f1": "queued"})
        self.assertEqual(report2.get("reconcile", {}).get("reconciled"), 1, report2)

    def test_merge_reconcile_preserves_both_errors_when_both_passes_fail(self):
        """Finding P2-2 (R2): when both pre-release and post-dispatch reconcile
        passes raise, `_merge_reconcile` preserves BOTH errors in `merged["error"]`."""
        wire = AmbiguousWire(held=False)
        self.store.add_approved_notice({"e0": {}}, urgency="urgent", created_at=T0)
        both_err = iter([
            RuntimeError("pre pass failed"),
            RuntimeError("post pass failed"),
        ])

        def fail_both(*args, **kwargs):
            raise next(both_err)

        with mock.patch.object(worker, "reconcile_ambiguous", side_effect=fail_both):
            report = worker._dispatch(
                self.store, tenant_id=TENANT, adapter=wire, claimant="w1",
                send_clock=T0, budget=SendBudget(SEND_BUDGET_SECONDS, clock=VirtualClock()),
            )
        err = report["reconcile"]["error"]
        self.assertIn("RuntimeError: pre pass failed", err)
        self.assertIn("RuntimeError: post pass failed", err)


if __name__ == "__main__":
    unittest.main()
