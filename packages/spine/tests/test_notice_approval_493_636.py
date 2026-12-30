"""Wave Y (#493 + #636) — zero-DB fail-first contract and concurrency tests for
notice approval integrity (DD-033) and seat approval authority.

Failure modes named first and driven through the public HTTP route
(`POST /api/console/notices/{id}/approve`, `GET /api/console/cards/{id}/notices`),
`console/notice_read.py::read_notices`, and `notify/compose.py::record_approval`:

  #493 (DD-033 — An approval signs only the notice its approver was shown):
    1. `read_notices` must expose `rendering_hash` (64 lowercase hex chars matching
       `compose.artifact_hash(compose.rendering_artifact(...)).hex()`) on every
       approvable draft / `pending_approval` notice, and `None` on signed,
       unwordable, zero-recipient, harm-correction, or off-span notices.
    2. Omitting `rendering_hash` from `POST /api/console/notices/{id}/approve`
       must be refused with HTTP 409 (plain routine sentence), writing zero rows
       and leaving the notice `draft`.
    3. Malformed `rendering_hash` (empty, whitespace, non-hex, wrong length,
       uppercase) must be refused with HTTP 409, writing zero rows.
    4. Changing the draft's `instruction` (or a newer lineage `impact_snapshots`
       row changing audience/count/traces) after the approver read the draft
       must invalidate the earlier `rendering_hash` and refuse HTTP 409, writing
       zero rows; re-reading returns the new `rendering_hash` which approves 200
       and seals `approvals.rendering_hash == bytes.fromhex(submitted)`.
    5. A concurrent content/snapshot change landing AFTER preflight and BEFORE
       `lock_notice_parent` acquires locks must be caught by under-lock artifact
       recomputation inside `record_approval`'s transaction (HTTP 409, zero rows).

  #636 (Only a seat with the approval right approves):
    6. A non-approver seat (`r-okafor` holding `on_call` only, or a seat with
       no roles) posting `/approve` EVEN WITH a valid current `rendering_hash`
       must be refused HTTP 403, writing zero rows.
    7. Non-approvers and shield seats posting `/approve` for a fabricated or
       cross-tenant notice UUID must still receive HTTP 403 (never 404), closing
       existence and state oracles.
    8. Ruling 140: `shield_officer` and `shield_backup` seats must be refused
       HTTP 403 with `{"code": "shield_seat", "message": ...}`, even if an
       `approver` role row also exists for that handle.
    9. Concurrent deactivation or role revocation landing between route pre-check
       and `record_approval`'s locked transaction must be caught under
       `spine.operators FOR SHARE` + `LOCK TABLE spine.operator_roles IN SHARE MODE`
       in canonical lock order before `lock_notice_parent` (`cards -> notices`),
       returning HTTP 403 and writing zero rows.
   10. Zone-scoped approver (`ops-lead` granted `bldg-aspen` / `zone-north`):
       - Allowed (200) when every snapshot seed resolves through `graph.edges`
         (`located_in` / `part_of` / reverse `contains`) to a granted zone.
       - Refused (403, zero rows) when any seed falls outside granted zones,
         when a multi-seed notice is only partially covered, or when snapshot
         seeds are empty/NULL (campus-wide approver `dean-rivera` still passes).
   11. Structural invariants preserved: `console_approve_notice` keeps
       `Depends(require_operator)`, `ApproveIn` keeps `extra="forbid"`, and
       existing refusal precedence (401, 422, 404, non-draft/off-span/lineage
       409) stays intact.
"""
from __future__ import annotations

import contextlib
import inspect
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import HTTPException  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg import pq  # noqa: E402

from packages.spine import roles as roles_mod  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.session import WitnessedOperator, require_operator  # noqa: E402
from packages.spine.console.notice_read import CardNotice, read_notices  # noqa: E402
from packages.spine.notify import compose, confession, lifecycle  # noqa: E402

_T1 = "00000000-0000-4000-8000-000000000001"
_CARD = "11111111-2222-4333-8444-555555550493"
_NOTICE = "aaaaaaaa-0000-4000-8000-000000000493"
_ABSENT = "99999999-0000-4000-8000-000000000493"
_SNAP_1 = "bbbbbbbb-0000-4000-8000-000000000493"
_SNAP_2 = "bbbbbbbb-0000-4000-8000-000000000636"
_APPR_NEW = "cccccccc-0000-4000-8000-000000000493"
_RELEASE = "meridian-ridge-graph/v0"
_APPROVED_AT = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)


def _witnessed(handle: str, *, tenant_id: str = _T1) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{tenant_id}:{handle}")),
        handle=handle,
        display_name=handle.title(),
        tenant_id=tenant_id,
        campus="Meridian Ridge University (synthetic)",
    )


def _default_state(**overrides) -> dict:
    """In-memory relational state matching migrations 0003..0157 for zero-DB
    SQL execution through `read_notices`, `console_approve_notice`, and
    `record_approval`."""
    state = {
        "tenant_id": _T1,
        "card_id": _CARD,
        "notice_id": _NOTICE,
        "notice_exists": True,
        "state": "draft",
        "harm_correction": False,
        "approval_id": None,
        "approver_ref": None,
        "approval_reason": None,
        "artifact": None,
        "instruction": None,
        "card_base": "active",
        "card_protect": "impact_estimated",
        "audience_status": "unserved",
        "snapshots": [
            {
                "snapshot_id": _SNAP_1,
                "harm_correction": False,
                "recipient_count": 4,
                "inclusion_traces": [],
                "criteria_version": "criteria/v1",
                "graph_release_ref": _RELEASE,
                "seeds": ["asset-opener-aspen-w"],
            }
        ],
        "operators": {
            "dean-rivera": True,
            "ops-lead": True,
            "r-okafor": True,
            "walk-oncall": True,
            "shield-officer": True,
            "shield-backup": True,
        },
        "operator_roles": [
            ("dean-rivera", "approver", None),
            ("ops-lead", "approver", "zone-north"),
            ("ops-lead", "approver", "bldg-aspen"),
            ("ops-lead", "approver", "bldg-cedar"),
            ("ops-lead", "approver", "floor-aspen-2"),
            ("r-okafor", "on_call", None),
            ("shield-officer", "shield_officer", None),
            ("shield-backup", "shield_backup", None),
        ],
        # Spatial containment edges matching migration 0032
        "graph_edges": [
            (_RELEASE, "contains", "campus-meridian", "zone-north"),
            (_RELEASE, "contains", "zone-north", "bldg-aspen"),
            (_RELEASE, "contains", "zone-north", "bldg-cedar"),
            (_RELEASE, "contains", "bldg-aspen", "floor-aspen-2"),
            (_RELEASE, "part_of", "entr-aspen-west", "bldg-aspen"),
            (_RELEASE, "located_in", "asset-opener-aspen-w", "entr-aspen-west"),
            (_RELEASE, "contains", "campus-meridian", "zone-south"),
            (_RELEASE, "contains", "zone-south", "bldg-elm"),
            (_RELEASE, "located_in", "asset-opener-elm-e", "bldg-elm"),
        ],
        "inserted_approvals": [],
        "staged_events": [],
        "sql_log": [],
        "isolation": "read committed",
        "on_lock_notice_parent": None,
        "on_lock_operators": None,
    }
    state.update(overrides)
    return state


def _render_from_state(state: dict) -> str:
    instr = state.get("instruction")
    fill = f"{instr} " if instr else ""
    return (
        f"Campus notice about Aspen west door opener. This is degrading "
        f"someone's day, and it will get worse if it waits. {fill}"
        f"Open the link in this message for what is known. — "
        f"Meridian Ridge University (synthetic)"
    )


def _walk_ancestors(edges, release_id: str, seed: str, max_depth: int = 8) -> set[str]:
    visited: set[str] = {seed}
    frontier: list[tuple[str, int]] = [(seed, 0)]
    while frontier:
        node, depth = frontier.pop(0)
        if depth >= max_depth:
            continue
        for rel, etype, src, dst in edges:
            if rel != release_id:
                continue
            nxt = None
            if etype == "contains" and dst == node:
                nxt = src
            elif etype in ("part_of", "located_in") and src == node:
                nxt = dst
            if nxt is not None and nxt not in visited:
                visited.add(nxt)
                frontier.append((nxt, depth + 1))
    return visited


class _FakeCursor:
    def __init__(self, state: dict):
        self._s = state
        self._rows: list[tuple] = []
        self.description: list[SimpleNamespace] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def _latest_snapshot(self, harm_correction: bool) -> dict | None:
        matches = [
            sn for sn in self._s["snapshots"]
            if sn["harm_correction"] == harm_correction
        ]
        return matches[-1] if matches else None

    def _snapshot_by_id(self, sid: str) -> dict | None:
        for sn in self._s["snapshots"]:
            if sn["snapshot_id"] == sid:
                return sn
        return None

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        self._s["sql_log"].append(q)
        self._rows = []
        self.description = []
        self.rowcount = 0
        s = self._s

        if q == "SELECT spine.current_tenant()":
            self._rows = [(s["tenant_id"],)]
        elif q.startswith("SELECT set_config('app.tenant_id'"):
            self._rows = [(s["tenant_id"],)]
        elif q == "SET TRANSACTION READ ONLY":
            pass
        elif q == "SHOW transaction_isolation":
            self._rows = [(s.get("isolation", "read committed"),)]
        elif q == "LOCK TABLE spine.operator_roles IN SHARE MODE":
            pass
        elif "FROM (SELECT r.handle FROM spine.operator_roles r" in q and "shield_officer" in q:
            handle = params["h"]
            is_shield = any(
                h == handle and role in ("shield_officer", "shield_backup")
                for h, role, _z in s["operator_roles"]
            )
            self._rows = [(is_shield,)]
        elif q.startswith("SELECT o.active FROM spine.operators o"):
            if "FOR SHARE" in q:
                hook = s.get("on_lock_operators")
                if hook is not None:
                    s["on_lock_operators"] = None
                    hook(s)
            handle = params["h"] if isinstance(params, dict) else params[1]
            if handle in s["operators"]:
                self._rows = [(s["operators"][handle],)]
            else:
                self._rows = []
        elif q.startswith("SELECT EXISTS (") and "FROM spine.operator_roles r JOIN spine.operators o" in q:
            if isinstance(params, dict):
                handle = params["h"]
                role_want = params.get("r", "approver")
                zone_want = params.get("z")
                active = s["operators"].get(handle, False)
                ok = active and any(
                    h == handle and role == role_want and (z is None or z == zone_want)
                    for h, role, z in s["operator_roles"]
                )
            else:
                # Positional pre-check: (tenant, tenant, handle) or (tenant, handle)
                handle = params[-1]
                active = s["operators"].get(handle, False)
                ok = active and any(
                    h == handle and role == "approver"
                    for h, role, _z in s["operator_roles"]
                )
            self._rows = [(ok,)]
        elif q.startswith("SELECT r.zone FROM spine.operator_roles r"):
            handle = params["h"] if isinstance(params, dict) else params[1]
            self._rows = [
                (z,)
                for h, role, z in s["operator_roles"]
                if h == handle and role == "approver"
            ]
        elif q.startswith("SELECT card_id::text, harm_correction, seeds FROM spine.impact_snapshots"):
            snap = self._snapshot_by_id(params[1])
            if snap is not None:
                self._rows = [(s["card_id"], snap["harm_correction"], snap.get("seeds"))]
        elif q.startswith("WITH RECURSIVE seed_rows AS ("):
            sid = params["sid"]
            zones = set(params["zones"])
            snap = self._snapshot_by_id(sid)
            seeds = list(snap.get("seeds") or []) if snap else []
            rel = snap["graph_release_ref"] if snap else _RELEASE
            non_null_seeds = {seed for seed in seeds if seed is not None}
            null_count = sum(1 for seed in seeds if seed is None)
            covered = {
                seed for seed in non_null_seeds
                if _walk_ancestors(s["graph_edges"], rel, seed) & zones
            }
            if "FILTER (WHERE seed_node IS NULL)" in q:
                self._rows = [(len(non_null_seeds), len(covered), null_count)]
            else:
                self._rows = [(len(non_null_seeds), len(covered))]
        elif q.startswith("SELECT 1 FROM spine.notices"):
            nid = params[1]
            if s["notice_exists"] and nid == s["notice_id"]:
                self._rows = [(1,)]
        elif q.startswith("SELECT n.notice_id, n.state, n.owner_ref"):
            cols = [
                "notice_id", "state", "owner_ref", "urgency",
                "harm_correction", "expiry", "correction_event_id",
                "instruction", "approval_id", "approver_ref", "reason",
                "approved_at", "artifact", "corrected_literal",
                "corrected_at", "card_base", "card_protect",
                "audience_status", "verified_harm_correction",
                "aggregate_cap_hold_raw", "outbox_state",
            ]
            self.description = [SimpleNamespace(name=c) for c in cols]
            if s["notice_exists"]:
                self._rows = [(
                    s["notice_id"], s["state"], "seat-doors-access", "elevated",
                    s["harm_correction"], None, None, s["instruction"],
                    s["approval_id"], s["approver_ref"], s["approval_reason"],
                    _APPROVED_AT if s["approver_ref"] is not None else None,
                    s["artifact"], None, None,
                    s["card_base"], s["card_protect"], s["audience_status"],
                    False, None, None,
                )]
        elif q.startswith("SELECT d.notice_id, d.channel, d.state"):
            self.description = [
                SimpleNamespace(name=c)
                for c in ("notice_id", "channel", "state", "detail", "n")
            ]
            self._rows = []
        elif q.startswith("SELECT card_id, audience_idx, state, harm_correction, approval_id FROM spine.notices"):
            if s["notice_exists"] and params[1] == s["notice_id"]:
                self._rows = [(
                    s["card_id"], 0, s["state"], s["harm_correction"],
                    s["approval_id"],
                )]
        elif q.startswith("SELECT card_id, audience_idx, harm_correction FROM spine.notices"):
            if s["notice_exists"] and params[1] == s["notice_id"]:
                self._rows = [(
                    s["card_id"], 0, s["harm_correction"],
                )]
        elif q.startswith("SELECT card_id, audience_idx, harm_correction, state, approval_id FROM spine.notices"):
            hook = s.get("on_lock_notice_parent")
            if hook is not None:
                s["on_lock_notice_parent"] = None
                hook(s)
            if s["notice_exists"] and params[1] == s["notice_id"]:
                self._rows = [(
                    s["card_id"], 0, s["harm_correction"], s["state"],
                    s["approval_id"],
                )]
        elif q.startswith("SELECT base, protect FROM spine.cards"):
            self._rows = [(s["card_base"], s["card_protect"])]
        elif q.startswith("SELECT base, resolve, protect, overlay, prior_terminal, stale_pending FROM spine.cards"):
            self._rows = [(s["card_base"], "owner_assigned", s["card_protect"], "none", None, False)]
        elif q.startswith("SELECT audience_idx, status FROM spine.audiences"):
            self._rows = []
        elif q.startswith("SELECT state, audience_idx FROM spine.notices"):
            self._rows = []
        elif "FROM spine.escalation_tasks" in q:
            self._rows = [(False,)]
        elif q.startswith("SELECT status FROM spine.audiences"):
            self._rows = [(s["audience_status"],)]
        elif q.startswith("SELECT COALESCE((SELECT (p.value->>'frozen')"):
            self._rows = [(False, False)]
        elif q.startswith("SELECT snapshot_id, recipient_count FROM spine.impact_snapshots"):
            hc = params[2]
            snap = self._latest_snapshot(hc)
            if snap is not None:
                self._rows = [(snap["snapshot_id"], snap["recipient_count"])]
        elif q.startswith("SELECT recipient_count, inclusion_traces, criteria_version FROM spine.impact_snapshots"):
            snap = self._snapshot_by_id(params[1])
            if snap is not None:
                self._rows = [(
                    snap["recipient_count"],
                    snap["inclusion_traces"],
                    snap["criteria_version"],
                )]
        elif q.startswith("SELECT template_release, template_id, template_slots, instruction FROM spine.notices"):
            if s["notice_exists"] and params[1] == s["notice_id"]:
                self._rows = [(
                    "notice-templates/v2",
                    "ordinary.elevated",
                    {"campus": "Meridian Ridge University (synthetic)",
                     "place": "Aspen west door opener"},
                    s["instruction"],
                )]
        elif q.startswith("SELECT criteria_version, graph_release_ref, memberships_digest, threshold_versions::text FROM spine.impact_snapshots"):
            snap = self._snapshot_by_id(params[1])
            rel = snap["graph_release_ref"] if snap else _RELEASE
            self._rows = [("criteria/v1", rel, b"\x00" * 32, "{}")]
        elif q.startswith("INSERT INTO spine.approvals"):
            s["inserted_approvals"].append({
                "approver_ref": params[2],
                "reason": params[3],
                "rendering_hash": bytes(params[4]),
                "artifact": params[5],
            })
            self._rows = [(_APPR_NEW,)]
            self.rowcount = 1
        elif q.startswith("UPDATE spine.notices SET state = 'approved'"):
            if s["state"] in ("draft", "pending_approval") and s["approval_id"] is None:
                s["state"] = "approved"
                s["approval_id"] = params[0]
                self.rowcount = 1
                self._rows = [(s["notice_id"],)]
        elif q.startswith("UPDATE spine.notices SET state = %s WHERE tenant_id = %s AND notice_id = %s AND state = ANY(%s)"):
            to_state, _tid, nid, from_states = params[0], params[1], params[2], params[3]
            if s["notice_exists"] and nid == s["notice_id"] and s["state"] in from_states:
                s["state"] = to_state
                self.rowcount = 1
                self._rows = [(s["notice_id"], s["card_id"], s["approval_id"], None)]
        elif q.startswith("SELECT state, expiry FROM spine.notices WHERE tenant_id = %s AND notice_id = %s"):
            if s["notice_exists"] and params[1] == s["notice_id"]:
                self._rows = [(s["state"], None)]
        elif q.startswith("SELECT count(*) FROM spine.delivery_projections WHERE tenant_id = %s AND notice_id = %s"):
            self._rows = [(0,)]
        elif q.startswith("INSERT INTO spine.event_staging"):
            s["staged_events"].append(params)
            self.rowcount = 1
        elif q.startswith("SELECT 1 FROM spine.events WHERE tenant_id = %s AND event_id = %s AND card_id = %s AND literal = 'correction.issued'"):
            self._rows = [(1,)]
        elif q.startswith("INSERT INTO spine.harm_risk_episodes"):
            self.rowcount = 1  # the clock of an urgent approval (`waiting_alarm.watch`)
        else:
            raise AssertionError(f"unexpected SQL in fake cursor: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeConn:
    def __init__(self, state: dict):
        self.state = state
        self.closed = False
        self.broken = False
        self.autocommit = True
        self.info = SimpleNamespace(transaction_status=pq.TransactionStatus.IDLE)

    def cursor(self):
        cur = _FakeCursor(self.state)
        cur.connection = self
        return cur

    @contextlib.contextmanager
    def transaction(self):
        prev = self.info.transaction_status
        self.info.transaction_status = pq.TransactionStatus.INTRANS
        try:
            yield
        finally:
            self.info.transaction_status = prev

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False


class NoticeApproval493And636Test(unittest.TestCase):
    """Fail-first zero-DB tests covering #493 (DD-033) and #636."""

    def _call_read(self, state: dict) -> CardNotice:
        conn = _FakeConn(state)
        render = lambda _c, *, tenant_id, notice_id: _render_from_state(state)
        with (
            mock.patch("packages.spine.console.notice_read.render_body", side_effect=render),
            mock.patch("packages.spine.notify.compose.render_body", side_effect=render),
        ):
            out = read_notices(conn, tenant_id=_T1, card_id=_CARD)
        self.assertEqual(len(out.notices), 1)
        return out.notices[0]

    def _post_approve(
        self,
        state: dict,
        *,
        handle: str = "dean-rivera",
        notice_id: str = _NOTICE,
        payload: dict | None = None,
    ):
        operator = _witnessed(handle)
        render = lambda _c, *, tenant_id, notice_id: _render_from_state(state)

        def _fake_conn():
            return _FakeConn(state)

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": _T1}),
            mock.patch.object(console_api, "_conn", side_effect=_fake_conn),
            mock.patch.object(console_api, "_shield_conn", side_effect=_fake_conn),
            mock.patch("packages.spine.notify.compose.render_body", side_effect=render),
            mock.patch("packages.spine.console.notice_read.render_body", side_effect=render),
            mock.patch.dict(
                app_mod.app.dependency_overrides,
                {require_operator: lambda: operator},
            ),
        ):
            with TestClient(app_mod.app) as client:
                return client.post(
                    f"/api/console/notices/{notice_id}/approve",
                    json=payload if payload is not None else {"reason": "reviewed and approved"},
                )

    # ── #493 (DD-033): Digest served on read & enforced on approve ─────────

    def test_493_read_notices_serves_rendering_hash_matching_artifact_hash(self):
        state = _default_state()
        shown = self._call_read(state)
        self.assertTrue(shown.approvable)
        self.assertIsInstance(shown.rendering_hash, str)
        self.assertEqual(len(shown.rendering_hash), 64)
        self.assertEqual(shown.rendering_hash, shown.rendering_hash.lower())

        # Must equal compose.artifact_hash(compose.rendering_artifact(...)).hex()
        render = lambda _c, *, tenant_id, notice_id: _render_from_state(state)
        with mock.patch("packages.spine.notify.compose.render_body", side_effect=render):
            art = compose.rendering_artifact(
                _FakeConn(state),
                tenant_id=_T1,
                snapshot_id=_SNAP_1,
                notice_id=_NOTICE,
            )
        self.assertEqual(shown.rendering_hash, compose.artifact_hash(art).hex())

    def test_493_read_notices_returns_none_rendering_hash_on_signed_notice(self):
        state = _default_state(
            state="approved",
            approval_id=_APPR_NEW,
            approver_ref="dean-rivera",
            approval_reason="signed",
            artifact={"rendered_body": _render_from_state(_default_state())},
        )
        shown = self._call_read(state)
        self.assertFalse(shown.approvable)
        self.assertIsNone(shown.rendering_hash)

    def test_493_missing_rendering_hash_is_refused_409_and_writes_nothing(self):
        state = _default_state()
        r = self._post_approve(
            state,
            handle="dean-rivera",
            payload={"reason": "approving without digest"},
        )
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(state["state"], "draft")
        self.assertEqual(state["inserted_approvals"], [])
        self.assertEqual(state["staged_events"], [])

    def test_493_malformed_rendering_hash_is_refused_409_and_writes_nothing(self):
        for bad in ("", "   ", "not-a-digest", "a" * 63, "a" * 65, "A" * 64, "g" * 64):
            with self.subTest(bad=bad):
                state = _default_state()
                r = self._post_approve(
                    state,
                    handle="dean-rivera",
                    payload={"reason": "reviewed", "rendering_hash": bad},
                )
                self.assertEqual(r.status_code, 409, r.text)
                self.assertEqual(state["state"], "draft")
                self.assertEqual(state["inserted_approvals"], [])
                self.assertEqual(state["staged_events"], [])

    def test_493_changed_instruction_invalidates_earlier_digest_and_fresh_digest_approves(self):
        state = _default_state()
        reviewed_before = self._call_read(state)
        old_digest = reviewed_before.rendering_hash
        self.assertIsNotNone(old_digest)

        # Dispatcher changes instruction line after approver reviewed the draft.
        state["instruction"] = "Use the east entrance until the opener is fixed."
        reviewed_after = self._call_read(state)
        new_digest = reviewed_after.rendering_hash
        self.assertIsNotNone(new_digest)
        self.assertNotEqual(old_digest, new_digest)

        # Approving with stale digest is refused 409; nothing written.
        stale_resp = self._post_approve(
            state,
            handle="dean-rivera",
            payload={"reason": "reviewed and approved", "rendering_hash": old_digest},
        )
        self.assertEqual(stale_resp.status_code, 409, stale_resp.text)
        self.assertEqual(state["state"], "draft")
        self.assertEqual(state["inserted_approvals"], [])
        self.assertEqual(state["staged_events"], [])

        # Approving with the refreshed digest succeeds 200 and seals the exact digest.
        fresh_resp = self._post_approve(
            state,
            handle="dean-rivera",
            payload={"reason": "reviewed updated words", "rendering_hash": new_digest},
        )
        self.assertEqual(fresh_resp.status_code, 200, fresh_resp.text)
        self.assertEqual(fresh_resp.json()["approved_by"], "dean-rivera")
        self.assertEqual(state["state"], "approved")
        self.assertEqual(len(state["inserted_approvals"]), 1)
        self.assertEqual(
            state["inserted_approvals"][0]["rendering_hash"].hex(),
            new_digest,
        )
        self.assertEqual(len(state["staged_events"]), 1)

    def test_493_changed_snapshot_audience_invalidates_earlier_digest(self):
        state = _default_state()
        old_digest = self._call_read(state).rendering_hash

        # A newer lineage assessment changes recipient count before signature.
        state["snapshots"].append({
            "snapshot_id": _SNAP_2,
            "harm_correction": False,
            "recipient_count": 12,
            "inclusion_traces": [],
            "criteria_version": "criteria/v1",
            "graph_release_ref": _RELEASE,
            "seeds": ["asset-opener-aspen-w"],
        })
        resp = self._post_approve(
            state,
            handle="dean-rivera",
            payload={"reason": "reviewed old count", "rendering_hash": old_digest},
        )
        self.assertEqual(resp.status_code, 409, resp.text)
        self.assertEqual(state["state"], "draft")
        self.assertEqual(state["inserted_approvals"], [])

    def test_493_concurrent_instruction_change_before_lock_refuses_under_lock(self):
        """DD-033: artifact recomputation happens UNDER lock_notice_parent so a
        concurrent edit landing after preflight cannot slip past the check."""
        state = _default_state()
        old_digest = self._call_read(state).rendering_hash

        def _race_instruction(st):
            st["instruction"] = "Concurrent edit landed right before lock."

        state["on_lock_notice_parent"] = _race_instruction
        resp = self._post_approve(
            state,
            handle="dean-rivera",
            payload={"reason": "racing approval", "rendering_hash": old_digest},
        )
        self.assertEqual(resp.status_code, 409, resp.text)
        self.assertEqual(state["state"], "draft")
        self.assertEqual(state["inserted_approvals"], [])
        self.assertEqual(state["staged_events"], [])

    # ── #636: Seat approval authority, Ruling 140 shield exclusion, zones ──

    def test_636_assignee_without_approver_role_is_refused_403_even_with_valid_digest(self):
        state = _default_state()
        digest = self._call_read(state).rendering_hash
        resp = self._post_approve(
            state,
            handle="r-okafor",
            payload={
                "reason": "approving from the assignee's seat",
                "rendering_hash": digest,
            },
        )
        self.assertEqual(resp.status_code, 403, resp.text)
        self.assertEqual(state["state"], "draft")
        self.assertEqual(state["inserted_approvals"], [])
        self.assertEqual(state["staged_events"], [])

    def test_636_seat_with_no_roles_is_refused_403_even_on_absent_notice(self):
        """Non-approvers must get 403 before notice lookup (no 404 oracle)."""
        state = _default_state()
        resp = self._post_approve(
            state,
            handle="walk-oncall",
            notice_id=_ABSENT,
            payload={"reason": "probing notice existence"},
        )
        self.assertEqual(resp.status_code, 403, resp.text)
        self.assertFalse(
            any("FROM spine.notices" in q for q in state["sql_log"]),
            f"non-approver reached spine.notices lookup: {state['sql_log']}",
        )

    def test_636_shield_seats_are_refused_403_even_with_approver_grant(self):
        """Ruling 140: shield_officer and shield_backup stand outside the
        approval chain, even if an approver row were also present."""
        for handle in ("shield-officer", "shield-backup"):
            with self.subTest(handle=handle):
                state = _default_state()
                digest = self._call_read(state).rendering_hash
                state["operator_roles"].append((handle, "approver", None))
                resp = self._post_approve(
                    state,
                    handle=handle,
                    payload={"reason": "shield attempt", "rendering_hash": digest},
                )
                self.assertEqual(resp.status_code, 403, resp.text)
                self.assertEqual(resp.json()["detail"]["code"], "shield_seat")
                self.assertEqual(state["state"], "draft")
                self.assertEqual(state["inserted_approvals"], [])

    def test_636_zoned_approver_approves_covered_zone_via_graph_containment(self):
        state = _default_state()
        digest = self._call_read(state).rendering_hash
        resp = self._post_approve(
            state,
            handle="ops-lead",
            payload={"reason": "Aspen west opener confirmed", "rendering_hash": digest},
        )
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(resp.json()["approved_by"], "ops-lead")
        self.assertEqual(state["state"], "approved")
        self.assertEqual(len(state["inserted_approvals"]), 1)

    def test_636_zoned_approver_is_refused_403_outside_granted_zone(self):
        state = _default_state()
        state["snapshots"][0]["seeds"] = ["asset-opener-elm-e"]
        digest = self._call_read(state).rendering_hash
        resp = self._post_approve(
            state,
            handle="ops-lead",
            payload={"reason": "wrong zone attempt", "rendering_hash": digest},
        )
        self.assertEqual(resp.status_code, 403, resp.text)
        self.assertEqual(state["state"], "draft")
        self.assertEqual(state["inserted_approvals"], [])
        self.assertEqual(state["staged_events"], [])

    def test_636_zoned_approver_is_refused_403_on_partially_covered_multiseed_notice(self):
        state = _default_state()
        state["snapshots"][0]["seeds"] = [
            "asset-opener-aspen-w",  # in bldg-aspen (covered)
            "asset-opener-elm-e",    # in bldg-elm (NOT covered)
        ]
        digest = self._call_read(state).rendering_hash
        resp = self._post_approve(
            state,
            handle="ops-lead",
            payload={"reason": "partial zone coverage", "rendering_hash": digest},
        )
        self.assertEqual(resp.status_code, 403, resp.text)
        self.assertEqual(state["state"], "draft")
        self.assertEqual(state["inserted_approvals"], [])

    def test_636_zoned_approver_is_refused_403_on_unzoned_notice_while_campus_wide_passes(self):
        state = _default_state()
        state["snapshots"][0]["seeds"] = []
        digest = self._call_read(state).rendering_hash

        refused = self._post_approve(
            state,
            handle="ops-lead",
            payload={"reason": "zoned seat on unzoned draft", "rendering_hash": digest},
        )
        self.assertEqual(refused.status_code, 403, refused.text)
        self.assertEqual(state["state"], "draft")

        ok = self._post_approve(
            state,
            handle="dean-rivera",
            payload={"reason": "campus-wide seat on unzoned draft", "rendering_hash": digest},
        )
        self.assertEqual(ok.status_code, 200, ok.text)
        self.assertEqual(state["state"], "approved")

    def test_636_concurrent_role_revocation_and_deactivation_caught_under_lock(self):
        # 1. Role revoked right before locked operator check inside record_approval.
        state = _default_state()
        digest = self._call_read(state).rendering_hash

        def _revoke(st):
            st["operator_roles"] = [
                row for row in st["operator_roles"] if row[0] != "dean-rivera"
            ]

        state["on_lock_operators"] = _revoke
        r1 = self._post_approve(
            state,
            handle="dean-rivera",
            payload={"reason": "race revocation", "rendering_hash": digest},
        )
        self.assertEqual(r1.status_code, 403, r1.text)
        self.assertEqual(state["state"], "draft")
        self.assertEqual(state["inserted_approvals"], [])

        # 2. Operator deactivated right before locked operator check.
        state2 = _default_state()
        digest2 = self._call_read(state2).rendering_hash

        def _deactivate(st):
            st["operators"]["dean-rivera"] = False

        state2["on_lock_operators"] = _deactivate
        r2 = self._post_approve(
            state2,
            handle="dean-rivera",
            payload={"reason": "race deactivation", "rendering_hash": digest2},
        )
        self.assertEqual(r2.status_code, 403, r2.text)
        self.assertEqual(state2["state"], "draft")
        self.assertEqual(state2["inserted_approvals"], [])

    def test_636_canonical_lock_order_operators_before_roles_before_cards_before_notices(self):
        state = _default_state()
        digest = self._call_read(state).rendering_hash
        state["sql_log"].clear()
        resp = self._post_approve(
            state,
            handle="dean-rivera",
            payload={"reason": "verify lock order", "rendering_hash": digest},
        )
        self.assertEqual(resp.status_code, 200, resp.text)
        log = state["sql_log"]
        i_op = next(i for i, q in enumerate(log) if "FROM spine.operators o" in q and "FOR SHARE" in q)
        i_roles = next(i for i, q in enumerate(log) if q == "LOCK TABLE spine.operator_roles IN SHARE MODE")
        i_cards = next(i for i, q in enumerate(log) if "FROM spine.cards" in q and "FOR NO KEY UPDATE" in q)
        i_notices = next(i for i, q in enumerate(log) if "FROM spine.notices" in q and "FOR NO KEY UPDATE" in q)
        self.assertLess(i_op, i_roles)
        self.assertLess(i_roles, i_cards)
        self.assertLess(i_cards, i_notices)

    def test_636_out_of_zone_approver_refused_403_even_on_already_approved_notice(self):
        """An out-of-zone approver must receive HTTP 403 (not 409) even when
        the notice outside their zone is already approved, closing cross-zone
        state oracles."""
        state = _default_state(
            state="approved",
            approval_id=_APPR_NEW,
            approver_ref="dean-rivera",
            approval_reason="approved earlier",
            artifact={"recipient_count": 4, "rendered_body": "Signed body."},
            snapshots=[
                {
                    "snapshot_id": _SNAP_1,
                    "harm_correction": False,
                    "recipient_count": 4,
                    "inclusion_traces": [],
                    "criteria_version": "criteria/v1",
                    "graph_release_ref": _RELEASE,
                    "seeds": ["asset-opener-elm-e"],
                }
            ],
        )
        r = self._post_approve(
            state,
            handle="ops-lead",
            payload={"reason": "probing south zone state"},
        )
        self.assertEqual(r.status_code, 403, r.text)
        self.assertEqual(state["inserted_approvals"], [])

    def test_structural_invariants_preserved_on_console_approve_notice(self):
        sig = inspect.signature(console_api.console_approve_notice)
        self.assertIs(sig.parameters["operator"].default.dependency, require_operator)
        self.assertEqual([p for p in sig.parameters if "approver" in p], [])
        self.assertEqual(console_api.ApproveIn.model_config.get("extra"), "forbid")
        # Authorized approver hitting absent notice still gets flat 404.
        state = _default_state()
        r = self._post_approve(
            state,
            handle="dean-rivera",
            notice_id=_ABSENT,
            payload={"reason": "absent notice"},
        )
        self.assertEqual(r.status_code, 404, r.text)
        # Extra field (`approver_ref`) is refused 422 before DB.
        r_extra = self._post_approve(
            state,
            handle="dean-rivera",
            payload={"reason": "legit reason", "approver_ref": "dean-rivera"},
        )
        self.assertEqual(r_extra.status_code, 422, r_extra.text)
        # Blank/whitespace reason is refused 422 before DB.
        r_blank = self._post_approve(
            state,
            handle="dean-rivera",
            payload={"reason": "   "},
        )
        self.assertEqual(r_blank.status_code, 422, r_blank.text)
        # Already-approved notice still refuses 409 with its real state reason
        # for an authorized approver even when rendering_hash is omitted.
        approved_state = _default_state(
            state="approved",
            approval_id=_APPR_NEW,
            approver_ref="dean-rivera",
            approval_reason="already signed",
            artifact={"recipient_count": 4, "rendered_body": "Signed body."},
        )
        r_already = self._post_approve(
            approved_state,
            handle="dean-rivera",
            payload={"reason": "second try"},
        )
        self.assertEqual(r_already.status_code, 409, r_already.text)
        self.assertIn("approved", r_already.json()["detail"])

    def test_p1_zoned_direct_approval_recomputes_artifact_when_locked_snapshot_advances(self):
        """[P1]: Direct callers passing require_approver_role=True without a
        digest check (check_digest=False) must still recompute artifact and
        rendering_hash whenever NEWEST_SNAPSHOT advances between preflight and
        lock_notice_parent, so artifact['snapshot_id'] and rendering_hash match
        the locked snapshot_digest."""
        import json

        state = _default_state()

        def _advance_snapshot(st):
            st["snapshots"].append({
                "snapshot_id": _SNAP_2,
                "harm_correction": False,
                "recipient_count": 9,
                "inclusion_traces": [],
                "criteria_version": "criteria/v1",
                "graph_release_ref": _RELEASE,
                "seeds": ["asset-opener-aspen-w"],
            })

        state["on_lock_notice_parent"] = _advance_snapshot
        conn = _FakeConn(state)
        with mock.patch("packages.spine.notify.compose.render_body",
                        side_effect=lambda _c, **kw: _render_from_state(state)):
            aid = compose.record_approval(
                conn,
                tenant_id=_T1,
                notice_id=_NOTICE,
                approver_ref="ops-lead",
                reason="direct zoned approval across concurrent reassessment",
                require_expected_rendering_hash=False,
            )
        self.assertEqual(aid, _APPR_NEW)
        self.assertEqual(len(state["inserted_approvals"]), 1)
        sealed = state["inserted_approvals"][0]
        sealed_artifact = json.loads(sealed["artifact"])
        self.assertEqual(sealed_artifact["snapshot_id"], _SNAP_2)
        self.assertEqual(sealed_artifact["recipient_count"], 9)
        self.assertEqual(sealed["rendering_hash"], compose.artifact_hash(sealed_artifact))

    def test_p2_null_seed_element_fails_closed_for_zoned_approver(self):
        """[P2-2]: A NULL element inside spine.impact_snapshots.seeds alongside
        a covered seed must fail closed (403) for a zone-scoped approver, while
        a campus-wide approver still succeeds."""
        state = _default_state(
            snapshots=[
                {
                    "snapshot_id": _SNAP_1,
                    "harm_correction": False,
                    "recipient_count": 4,
                    "inclusion_traces": [],
                    "criteria_version": "criteria/v1",
                    "graph_release_ref": _RELEASE,
                    "seeds": ["asset-opener-aspen-w", None],
                }
            ],
        )
        digest = self._call_read(state).rendering_hash
        r_zoned = self._post_approve(
            state,
            handle="ops-lead",
            payload={"reason": "attempting with null seed element",
                     "rendering_hash": digest},
        )
        self.assertEqual(r_zoned.status_code, 403, r_zoned.text)
        self.assertEqual(state["inserted_approvals"], [])
        # Control: campus-wide approver still approves.
        r_wide = self._post_approve(
            state,
            handle="dean-rivera",
            payload={"reason": "campus-wide approval",
                     "rendering_hash": digest},
        )
        self.assertEqual(r_wide.status_code, 200, r_wide.text)

    # ── Round 2 cures: Findings 1, 2, 3, 4 (red-first) ───────────────────

    def _post_reject(
        self,
        state: dict,
        *,
        handle: str = "dean-rivera",
        notice_id: str = _NOTICE,
        payload: dict | None = None,
    ):
        operator = _witnessed(handle)

        def _fake_conn():
            return _FakeConn(state)

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": _T1}),
            mock.patch.object(console_api, "_conn", side_effect=_fake_conn),
            mock.patch.object(console_api, "_shield_conn", side_effect=_fake_conn),
            mock.patch.object(lifecycle, "complete_protect", return_value=False),
            mock.patch.dict(
                app_mod.app.dependency_overrides,
                {require_operator: lambda: operator},
            ),
        ):
            with TestClient(app_mod.app) as client:
                return client.post(
                    f"/api/console/notices/{notice_id}/reject",
                    json=payload if payload is not None else {"reason": "declined by approver"},
                )

    def _get_notices_http(self, state: dict, *, handle: str = "dean-rivera"):
        operator = _witnessed(handle)
        render = lambda _c, *, tenant_id, notice_id: _render_from_state(state)

        def _fake_conn():
            return _FakeConn(state)

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": _T1}),
            mock.patch.object(console_api, "_conn", side_effect=_fake_conn),
            mock.patch.object(console_api, "_shield_conn", side_effect=_fake_conn),
            mock.patch("packages.spine.notify.compose.render_body", side_effect=render),
            mock.patch("packages.spine.console.notice_read.render_body", side_effect=render),
            mock.patch.dict(
                app_mod.app.dependency_overrides,
                {require_operator: lambda: operator},
            ),
        ):
            with TestClient(app_mod.app) as client:
                return client.get(f"/api/console/cards/{_CARD}/notices")

    def test_f1_reject_route_and_store_enforce_636_and_canonical_lock_order(self):
        # 1. Non-approver seat refused 403 even on absent notice (no 404 oracle).
        state_absent = _default_state()
        r_probe = self._post_reject(
            state_absent, handle="r-okafor", notice_id=_ABSENT,
        )
        self.assertEqual(r_probe.status_code, 403, r_probe.text)
        self.assertFalse(
            any("FROM spine.notices" in q for q in state_absent["sql_log"]),
            f"non-approver reached spine.notices on /reject: {state_absent['sql_log']}",
        )

        # 2. Shield seat refused 403 with shield_seat code even with approver grant.
        state_shield = _default_state()
        state_shield["operator_roles"].append(("shield-officer", "approver", None))
        r_shield = self._post_reject(state_shield, handle="shield-officer")
        self.assertEqual(r_shield.status_code, 403, r_shield.text)
        self.assertEqual(r_shield.json()["detail"]["code"], "shield_seat")
        self.assertEqual(state_shield["state"], "draft")

        # 3. Zoned approver outside zone refused 403; covered zone allowed 200.
        state_out = _default_state()
        state_out["snapshots"][0]["seeds"] = ["asset-opener-elm-e"]
        r_out = self._post_reject(state_out, handle="ops-lead")
        self.assertEqual(r_out.status_code, 403, r_out.text)
        self.assertEqual(state_out["state"], "draft")
        self.assertEqual(state_out["staged_events"], [])

        state_in = _default_state()
        r_in = self._post_reject(state_in, handle="ops-lead")
        self.assertEqual(r_in.status_code, 200, r_in.text)
        self.assertEqual(state_in["state"], "rejected")
        log = state_in["sql_log"]
        i_op = next(i for i, q in enumerate(log) if "FROM spine.operators o" in q and "FOR SHARE" in q)
        i_roles = next(i for i, q in enumerate(log) if q == "LOCK TABLE spine.operator_roles IN SHARE MODE")
        i_cards = next(i for i, q in enumerate(log) if "FROM spine.cards" in q and "FOR NO KEY UPDATE" in q)
        i_notices = next(i for i, q in enumerate(log) if "FROM spine.notices" in q and "FOR NO KEY UPDATE" in q)
        self.assertLess(i_op, i_roles)
        self.assertLess(i_roles, i_cards)
        self.assertLess(i_cards, i_notices)

        # 4. Direct store reject_notice refuses non-approver and writes nothing;
        #    withdraw_notice stays allowed for non-approver seats.
        state_direct = _default_state()
        with self.assertRaises(compose.ApproverAuthorityError):
            lifecycle.reject_notice(
                _FakeConn(state_direct),
                tenant_id=_T1,
                notice_id=_NOTICE,
                actor_ref="r-okafor",
                reason="direct non-approver reject",
            )
        self.assertEqual(state_direct["state"], "draft")
        with mock.patch.object(lifecycle, "complete_protect", return_value=False):
            withdrawn = lifecycle.withdraw_notice(
                _FakeConn(state_direct),
                tenant_id=_T1,
                notice_id=_NOTICE,
                actor_ref="r-okafor",
                reason="drafter withdraws own draft",
            )
        self.assertEqual(withdrawn["state"], "withdrawn")

    def test_f2_record_approval_enforces_636_unconditionally_with_no_bypass_flag(self):
        sig = inspect.signature(compose.record_approval)
        self.assertNotIn("require_approver_role", sig.parameters)

        state = _default_state()
        render = lambda _c, *, tenant_id, notice_id: _render_from_state(state)
        with (
            mock.patch("packages.spine.notify.compose.render_body", side_effect=render),
            self.assertRaises(compose.ApproverAuthorityError),
        ):
            compose.record_approval(
                _FakeConn(state),
                tenant_id=_T1,
                notice_id=_NOTICE,
                approver_ref="r-okafor",
                reason="direct store bypass attempt",
            )
        self.assertEqual(state["inserted_approvals"], [])
        self.assertEqual(state["state"], "draft")

    def test_f2_confession_locks_approver_before_card_and_route_maps_403(self):
        # 1. Direct compose_and_approve_confession enforces approver authority
        #    BEFORE touching spine.cards.
        state = _default_state()
        with self.assertRaises(compose.ApproverAuthorityError):
            confession.compose_and_approve_confession(
                _FakeConn(state),
                tenant_id=_T1,
                card_id=_CARD,
                confession_snapshot_id=_SNAP_1,
                approver_ref="r-okafor",
                reason="harm correction",
                authorizer={"operator_id": _ABSENT, "handle": "ops-lead"},
                expiry=datetime(2099, 1, 1, tzinfo=timezone.utc),
            )
        self.assertFalse(
            any("FROM spine.cards" in q for q in state["sql_log"]),
            f"confession locked spine.cards before checking approver: {state['sql_log']}",
        )

        # 2. HTTP /cards/{id}/confessions maps ApproverAuthorityError and
        #    ShieldSeatRefused to HTTP 403 (never 409 or 500).
        for exc, expect_code in (
            (compose.ApproverAuthorityError(compose.APPROVER_AUTHORITY_MESSAGE), None),
            (roles_mod.ShieldSeatRefused(), "shield_seat"),
        ):
            with self.subTest(exc=type(exc).__name__):
                st = _default_state()
                operator = _witnessed("ops-lead")
                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": _T1}),
                    mock.patch.object(console_api, "_conn", side_effect=lambda: _FakeConn(st)),
                    mock.patch.object(console_api, "_shield_conn", side_effect=lambda: _FakeConn(st)),
                    mock.patch.object(console_api, "authorize_confession_send_record", side_effect=exc),
                    mock.patch.dict(
                        app_mod.app.dependency_overrides,
                        {require_operator: lambda: operator},
                    ),
                ):
                    with TestClient(app_mod.app) as client:
                        resp = client.post(
                            f"/api/console/cards/{_CARD}/confessions",
                            json={
                                "correction_event_id": _NOTICE,
                                "expiry": "2099-01-01T00:00:00Z",
                            },
                        )
                self.assertEqual(resp.status_code, 403, resp.text)
                if expect_code is not None:
                    self.assertEqual(resp.json()["detail"]["code"], expect_code)

    def test_f3_locked_approver_enforcement_refuses_non_read_committed_isolation(self):
        for iso in ("repeatable read", "serializable"):
            with self.subTest(iso=iso):
                state = _default_state(isolation=iso)
                render = lambda _c, *, tenant_id, notice_id: _render_from_state(state)
                with (
                    mock.patch("packages.spine.notify.compose.render_body", side_effect=render),
                    self.assertRaisesRegex(ValueError, "READ COMMITTED"),
                ):
                    compose.record_approval(
                        _FakeConn(state),
                        tenant_id=_T1,
                        notice_id=_NOTICE,
                        approver_ref="dean-rivera",
                        reason="stale snapshot isolation",
                    )
                self.assertEqual(state["inserted_approvals"], [])
                self.assertFalse(
                    any("FOR SHARE" in q for q in state["sql_log"]),
                    f"locked operators under {iso}: {state['sql_log']}",
                )

                state_rej = _default_state(isolation=iso)
                with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                    lifecycle.reject_notice(
                        _FakeConn(state_rej),
                        tenant_id=_T1,
                        notice_id=_NOTICE,
                        actor_ref="dean-rivera",
                        reason="stale snapshot reject",
                    )
                self.assertEqual(state_rej["state"], "draft")
                self.assertFalse(
                    any("FOR SHARE" in q for q in state_rej["sql_log"]),
                    f"reject locked operators under {iso}: {state_rej['sql_log']}",
                )

    def test_f4_read_notices_and_http_route_align_approvability_with_seat_authority(self):
        # 1. Non-approver seat on GET /cards/{id}/notices gets words, but
        #    approvable=False, unapprovable_reason='no_approval_authority',
        #    rendering_hash=None, and approvable_detail=APPROVER_AUTHORITY_MESSAGE.
        state_non = _default_state()
        r_non = self._get_notices_http(state_non, handle="r-okafor")
        self.assertEqual(r_non.status_code, 200, r_non.text)
        n_non = r_non.json()["notices"][0]
        self.assertIsNotNone(n_non["words"]["body"])
        self.assertFalse(n_non["approvable"])
        self.assertEqual(n_non["unapprovable_reason"], "no_approval_authority")
        self.assertIsNone(n_non["rendering_hash"])
        self.assertEqual(n_non["approvable_detail"], compose.APPROVER_AUTHORITY_MESSAGE)

        # 2. Out-of-zone approver gets no_approval_authority; covered-zone
        #    approver gets approvable=True + rendering_hash + approvable_detail=None.
        state_out = _default_state()
        state_out["snapshots"][0]["seeds"] = ["asset-opener-elm-e"]
        r_out = self._get_notices_http(state_out, handle="ops-lead")
        self.assertEqual(r_out.status_code, 200, r_out.text)
        n_out = r_out.json()["notices"][0]
        self.assertFalse(n_out["approvable"])
        self.assertEqual(n_out["unapprovable_reason"], "no_approval_authority")
        self.assertIsNone(n_out["rendering_hash"])
        self.assertEqual(n_out["approvable_detail"], compose.APPROVER_AUTHORITY_MESSAGE)

        state_in = _default_state()
        r_in = self._get_notices_http(state_in, handle="ops-lead")
        self.assertEqual(r_in.status_code, 200, r_in.text)
        n_in = r_in.json()["notices"][0]
        self.assertTrue(n_in["approvable"])
        self.assertIsNone(n_in["unapprovable_reason"])
        self.assertIsNotNone(n_in["rendering_hash"])
        self.assertIsNone(n_in["approvable_detail"])

        # 3. Direct read_notices(..., operator_ref=None) stays backward-compatible.
        direct = self._call_read(_default_state())
        self.assertTrue(direct.approvable)
        self.assertIsNotNone(direct.rendering_hash)
        self.assertIsNone(direct.approvable_detail)


class _Round3Cursor:
    """Zero-DB relational cursor for Round 3 confession pre-check, seedless
    confession-chain zone resolution, and per-notice `read_notices` tests."""

    def __init__(self, state: dict):
        self._s = state
        self._rows: list[tuple] = []
        self.description: list[SimpleNamespace] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def _find_snap(self, sid: str) -> dict | None:
        for sn in self._s["snapshots"]:
            if sn["snapshot_id"] == sid:
                return sn
        return None

    def _find_notice(self, nid: str) -> dict | None:
        for n in self._s["notices"]:
            if n["notice_id"] == nid:
                return n
        return None

    def _find_approval(self, aid: str | None) -> dict | None:
        if aid is None:
            return None
        for a in self._s["approvals"]:
            if a["approval_id"] == aid:
                return a
        return None

    def _find_event(self, eid: str) -> dict | None:
        for e in self._s["events"]:
            if e["event_id"] == eid:
                return e
        return None

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        self._s["sql_log"].append(q)
        self._rows = []
        self.description = []
        self.rowcount = 0
        s = self._s

        if q == "SELECT spine.current_tenant()":
            self._rows = [(s["tenant_id"],)]
        elif q in ("SET TRANSACTION READ ONLY", "LOCK TABLE spine.operator_roles IN SHARE MODE"):
            pass
        elif q == "SHOW transaction_isolation":
            self._rows = [("read committed",)]
        elif q.startswith("SELECT pg_advisory_lock(") or q.startswith("SELECT pg_advisory_unlock("):
            self._rows = [(True,)]
        elif q.startswith("SELECT COALESCE((SELECT (p.value->>'frozen')"):
            self._rows = [(False, False)]
        elif "FROM (SELECT r.handle FROM spine.operator_roles r" in q and "shield_officer" in q:
            handle = params["h"]
            is_shield = any(
                h == handle and role in ("shield_officer", "shield_backup")
                for h, role, _z in s["operator_roles"]
            )
            self._rows = [(is_shield,)]
        elif q.startswith("SELECT o.active FROM spine.operators o"):
            handle = params["h"] if isinstance(params, dict) else params[1]
            if handle in s["operators"]:
                self._rows = [(s["operators"][handle],)]
        elif q.startswith("SELECT r.zone FROM spine.operator_roles r"):
            handle = params["h"] if isinstance(params, dict) else params[1]
            self._rows = [
                (z,)
                for h, role, z in s["operator_roles"]
                if h == handle and role == "approver"
            ]
        elif q.startswith("SELECT card_id::text, harm_correction, seeds FROM spine.impact_snapshots"):
            snap = self._find_snap(params[1])
            if snap is not None and snap.get("card_id", s["card_id"]) == s["card_id"]:
                self._rows = [(snap.get("card_id", s["card_id"]), snap["harm_correction"], snap["seeds"])]
        elif q.startswith("WITH RECURSIVE seed_rows AS ("):
            sid = params["sid"]
            zones = set(params["zones"])
            snap = self._find_snap(sid)
            seeds = list(snap.get("seeds") or []) if snap else []
            rel = snap["graph_release_ref"] if snap else _RELEASE
            non_null_seeds = {seed for seed in seeds if seed is not None}
            null_count = sum(1 for seed in seeds if seed is None)
            covered = {
                seed for seed in non_null_seeds
                if _walk_ancestors(s["graph_edges"], rel, seed) & zones
            }
            self._rows = [(len(non_null_seeds), len(covered), null_count)]
        elif q.startswith("SELECT s.snapshot_id::text, s.harm_correction, s.seeds, n.correction_event_id::text FROM spine.notices n JOIN spine.approvals a"):
            _tid, cid, nid = params[0], params[1], params[2]
            n = self._find_notice(nid)
            if n is not None and n.get("card_id", s["card_id"]) == cid:
                appr = self._find_approval(n.get("approval_id"))
                if appr is not None:
                    raw_sid = (appr.get("artifact") or {}).get("snapshot_id")
                    snap = self._find_snap(raw_sid.strip()) if isinstance(raw_sid, str) else None
                    if snap is not None and snap.get("card_id", s["card_id"]) == cid:
                        self._rows = [(
                            snap["snapshot_id"],
                            snap["harm_correction"],
                            snap["seeds"],
                            n.get("correction_event_id"),
                        )]
        elif q.startswith("SELECT DISTINCT s.snapshot_id::text, s.seeds FROM spine.notices n JOIN spine.approvals a") or q.startswith("SELECT DISTINCT s.snapshot_id::text FROM spine.notices n JOIN spine.approvals a"):
            _tid, cid = params[0], params[1]
            want_seeds_col = "s.seeds" in q.split("FROM")[0]
            require_non_null = "s.seeds IS NOT NULL" in q
            seen = set()
            for n in s["notices"]:
                if n.get("card_id", s["card_id"]) != cid or n.get("harm_correction"):
                    continue
                appr = self._find_approval(n.get("approval_id"))
                if appr is None:
                    continue
                raw_sid = (appr.get("artifact") or {}).get("snapshot_id")
                snap = self._find_snap(raw_sid.strip()) if isinstance(raw_sid, str) else None
                if snap is None or snap.get("card_id", s["card_id"]) != cid:
                    continue
                if require_non_null and snap["seeds"] is None:
                    continue
                key = snap["snapshot_id"]
                if key not in seen:
                    seen.add(key)
                    self._rows.append((key, snap["seeds"]) if want_seeds_col else (key,))
        elif q.startswith("SELECT correction_event_id::text FROM spine.notices WHERE tenant_id = %s AND card_id = %s AND notice_id = %s"):
            _tid, cid, nid = params[0], params[1], params[2]
            n = self._find_notice(nid)
            if n is not None and n.get("card_id", s["card_id"]) == cid:
                self._rows = [(n.get("correction_event_id"),)]
        elif q.startswith("SELECT payload->>'corrects_notice_id' FROM spine.events WHERE tenant_id = %s AND card_id = %s AND event_id = %s AND literal = 'correction.issued'"):
            _tid, cid, eid = params[0], params[1], params[2]
            ev = self._find_event(eid)
            if ev is not None and ev["card_id"] == cid and ev["literal"] == "correction.issued":
                self._rows = [(ev["payload"].get("corrects_notice_id"),)]
        elif q.startswith("SELECT literal, actor_type, actor_ref, payload, card_id FROM spine.events"):
            ev = self._find_event(params[1])
            if ev is not None:
                self._rows = [(ev["literal"], ev["actor_type"], ev["actor_ref"], ev["payload"], ev["card_id"])]
        elif q.startswith("SELECT n.notice_id, n.state, EXISTS ("):
            self._rows = []
        elif q.startswith("SELECT base, protect FROM spine.cards"):
            self._rows = [(s["card_base"], s["card_protect"])]
        elif q.startswith("SELECT base, resolve, protect, overlay, prior_terminal, stale_pending FROM spine.cards"):
            self._rows = [(s["card_base"], "owner_assigned", s["card_protect"], "none", None, False)]
        elif q.startswith("SELECT audience_idx, status FROM spine.audiences"):
            self._rows = []
        elif q.startswith("SELECT state, audience_idx FROM spine.notices"):
            self._rows = []
        elif "FROM spine.escalation_tasks" in q:
            self._rows = [(False,)]
        elif q.startswith("SELECT status FROM spine.audiences"):
            self._rows = [(s.get("audience_status", "unserved"),)]
        elif q.startswith("SELECT card_id, audience_idx, state, harm_correction, approval_id FROM spine.notices"):
            n = self._find_notice(params[1])
            if n is not None:
                self._rows = [(n.get("card_id", s["card_id"]), n.get("audience_idx", 1), n["state"], n["harm_correction"], n.get("approval_id"))]
        elif q.startswith("SELECT card_id, audience_idx, harm_correction FROM spine.notices"):
            n = self._find_notice(params[1])
            if n is not None:
                self._rows = [(n.get("card_id", s["card_id"]), n.get("audience_idx", 1), n["harm_correction"])]
        elif q.startswith("SELECT card_id, audience_idx, harm_correction, state, approval_id FROM spine.notices"):
            n = self._find_notice(params[1])
            if n is not None:
                self._rows = [(n.get("card_id", s["card_id"]), n.get("audience_idx", 1), n["harm_correction"], n["state"], n.get("approval_id"))]
        elif q.startswith("SELECT snapshot_id, recipient_count FROM spine.impact_snapshots"):
            hc = params[2]
            matches = [sn for sn in s["snapshots"] if sn["harm_correction"] == hc]
            if matches:
                sn = matches[-1]
                self._rows = [(sn["snapshot_id"], sn["recipient_count"])]
        elif q.startswith("SELECT recipient_count, inclusion_traces, criteria_version FROM spine.impact_snapshots"):
            sn = self._find_snap(params[1])
            if sn is not None:
                self._rows = [(sn["recipient_count"], sn.get("inclusion_traces", []), sn.get("criteria_version", "criteria/v1"))]
        elif q.startswith("SELECT template_release, template_id, template_slots, instruction FROM spine.notices"):
            n = self._find_notice(params[1])
            if n is not None:
                self._rows = [(
                    "notice-templates/v2",
                    "harm_correction.urgent" if n["harm_correction"] else "ordinary.elevated",
                    {"campus": "Meridian Ridge University (synthetic)", "place": "Aspen Hall"},
                    n.get("instruction"),
                )]
        elif q.startswith("SELECT criteria_version, graph_release_ref, memberships_digest, threshold_versions::text FROM spine.impact_snapshots"):
            sn = self._find_snap(params[1])
            rel = sn["graph_release_ref"] if sn else _RELEASE
            self._rows = [("criteria/v1", rel, b"\x00" * 32, "{}")]
        elif q.startswith("INSERT INTO spine.approvals"):
            s["inserted_approvals"].append({"approver_ref": params[2], "reason": params[3]})
            self._rows = [(_APPR_NEW,)]
            self.rowcount = 1
        elif q.startswith("UPDATE spine.notices SET state = 'approved'"):
            nid = params[2]
            n = self._find_notice(nid)
            if n is not None and n["state"] in ("draft", "pending_approval") and n.get("approval_id") is None:
                n["state"] = "approved"
                n["approval_id"] = params[0]
                self.rowcount = 1
                self._rows = [(nid,)]
        elif q.startswith("UPDATE spine.notices SET state = %s WHERE tenant_id = %s AND notice_id = %s AND state = ANY(%s)"):
            to_state, _tid, nid, from_states = params[0], params[1], params[2], params[3]
            n = self._find_notice(nid)
            if n is not None and n["state"] in from_states:
                n["state"] = to_state
                self.rowcount = 1
                self._rows = [(nid, n.get("card_id", s["card_id"]), n.get("approval_id"), None)]
        elif q.startswith("SELECT count(*) FROM spine.delivery_projections"):
            self._rows = [(0,)]
        elif q.startswith("INSERT INTO spine.event_staging"):
            s["staged_events"].append(params)
            self.rowcount = 1
        elif q.startswith("SELECT n.notice_id, n.state, n.owner_ref"):
            cols = [
                "notice_id", "state", "owner_ref", "urgency",
                "harm_correction", "expiry", "correction_event_id",
                "instruction", "approval_id", "approver_ref", "reason",
                "approved_at", "artifact", "corrected_literal",
                "corrected_at", "card_base", "card_protect",
                "audience_status", "verified_harm_correction",
                "aggregate_cap_hold_raw", "outbox_state",
            ]
            self.description = [SimpleNamespace(name=c) for c in cols]
            for n in s["notices"]:
                appr = self._find_approval(n.get("approval_id"))
                self._rows.append((
                    n["notice_id"], n["state"], "ops-lead", "urgent",
                    n["harm_correction"], None, n.get("correction_event_id"),
                    n.get("instruction"), n.get("approval_id"),
                    appr["approver_ref"] if appr else None,
                    appr.get("reason") if appr else None,
                    _APPROVED_AT if appr else None,
                    appr.get("artifact") if appr else None,
                    "correction.issued" if n.get("correction_event_id") else None,
                    _APPROVED_AT if n.get("correction_event_id") else None,
                    s["card_base"], s["card_protect"], s.get("audience_status", "unserved"),
                    False, None, None,
                ))
        elif q.startswith("SELECT d.notice_id, d.channel, d.state"):
            self.description = [
                SimpleNamespace(name=c)
                for c in ("notice_id", "channel", "state", "detail", "n")
            ]
            self._rows = []
        elif q.startswith("INSERT INTO spine.harm_risk_episodes"):
            self.rowcount = 1  # the clock of an urgent approval (`waiting_alarm.watch`)
        else:
            raise AssertionError(f"unexpected SQL in _Round3Cursor: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _Round3Conn:
    def __init__(self, state: dict):
        self.state = state
        self.closed = False
        self.broken = False
        self.autocommit = True
        self.info = SimpleNamespace(transaction_status=pq.TransactionStatus.IDLE)

    def cursor(self):
        cur = _Round3Cursor(self.state)
        cur.connection = self
        return cur

    @contextlib.contextmanager
    def transaction(self):
        prev = self.info.transaction_status
        self.info.transaction_status = pq.TransactionStatus.INTRANS
        try:
            yield
        finally:
            self.info.transaction_status = prev


class Round3ConfessionAndZonedReadTests(unittest.TestCase):
    """Zero-DB red-first tests for PR #3824 Round 3 cures:
      - P1-1: pre-mint approver/shield/zone check in `_authorize_under_the_lease_record`
        so unauthorized, shield, or wrong-zone confessions mint 0 orphan snapshots.
      - P1-2: seedless (`seeds IS NULL`) confession snapshots resolve zone coverage
        through their corrected notice lineage (1-hop, 2-hop, cycle/depth/seedless
        fail-closed, direct fallback) across `record_approval`,
        `compose_and_approve_confession`, `reject_notice`, and `read_notices`.
    """

    N_NORTH = "11111111-0000-4000-8000-000000000001"
    N_SOUTH = "11111111-0000-4000-8000-000000000002"
    N_CONF_1 = "11111111-0000-4000-8000-000000000003"
    N_CONF_2 = "11111111-0000-4000-8000-000000000004"
    N_CONF_SOUTH = "11111111-0000-4000-8000-000000000005"
    N_SEEDLESS_SRC = "11111111-0000-4000-8000-000000000006"

    S_NORTH = "22222222-0000-4000-8000-000000000001"
    S_SOUTH = "22222222-0000-4000-8000-000000000002"
    S_CONF_1 = "22222222-0000-4000-8000-000000000003"
    S_CONF_2 = "22222222-0000-4000-8000-000000000004"
    S_SEEDLESS_ORD = "22222222-0000-4000-8000-000000000006"

    A_NORTH = "33333333-0000-4000-8000-000000000001"
    A_SOUTH = "33333333-0000-4000-8000-000000000002"
    A_CONF_1 = "33333333-0000-4000-8000-000000000003"
    A_SEEDLESS_SRC = "33333333-0000-4000-8000-000000000006"

    EV_CORR_NORTH = "44444444-0000-4000-8000-000000000001"
    EV_CORR_CONF1 = "44444444-0000-4000-8000-000000000002"
    EV_CORR_SOUTH = "44444444-0000-4000-8000-000000000003"
    EV_CORR_SEEDLESS = "44444444-0000-4000-8000-000000000004"

    def _base_state(self, **overrides) -> dict:
        st = {
            "tenant_id": _T1,
            "card_id": _CARD,
            "card_base": "active",
            "card_protect": "guiding",
            "audience_status": "unserved",
            "operators": {
                "dean-rivera": True,
                "ops-lead": True,
                "south-approver": True,
                "r-okafor": True,
                "shield-officer": True,
            },
            "operator_roles": [
                ("dean-rivera", "approver", None),
                ("ops-lead", "approver", "zone-north"),
                ("south-approver", "approver", "zone-south"),
                ("r-okafor", "on_call", None),
                ("shield-officer", "shield_officer", None),
            ],
            "graph_edges": [
                (_RELEASE, "contains", "campus-meridian", "zone-north"),
                (_RELEASE, "contains", "zone-north", "bldg-aspen"),
                (_RELEASE, "located_in", "asset-opener-aspen-w", "bldg-aspen"),
                (_RELEASE, "contains", "campus-meridian", "zone-south"),
                (_RELEASE, "contains", "zone-south", "bldg-elm"),
                (_RELEASE, "located_in", "asset-opener-elm-e", "bldg-elm"),
            ],
            "snapshots": [
                {
                    "snapshot_id": self.S_NORTH,
                    "harm_correction": False,
                    "recipient_count": 3,
                    "graph_release_ref": _RELEASE,
                    "seeds": ["asset-opener-aspen-w"],
                },
                {
                    "snapshot_id": self.S_SOUTH,
                    "harm_correction": False,
                    "recipient_count": 3,
                    "graph_release_ref": _RELEASE,
                    "seeds": ["asset-opener-elm-e"],
                },
                {
                    "snapshot_id": self.S_CONF_1,
                    "harm_correction": True,
                    "recipient_count": 1,
                    "graph_release_ref": _RELEASE,
                    "seeds": None,
                },
                {
                    "snapshot_id": self.S_CONF_2,
                    "harm_correction": True,
                    "recipient_count": 1,
                    "graph_release_ref": _RELEASE,
                    "seeds": None,
                },
                {
                    "snapshot_id": self.S_SEEDLESS_ORD,
                    "harm_correction": False,
                    "recipient_count": 2,
                    "graph_release_ref": _RELEASE,
                    "seeds": None,
                },
            ],
            "approvals": [
                {
                    "approval_id": self.A_NORTH,
                    "approver_ref": "ops-lead",
                    "reason": "Aspen notice",
                    "artifact": {"snapshot_id": self.S_NORTH, "rendered_body": "Aspen body."},
                },
                {
                    "approval_id": self.A_SOUTH,
                    "approver_ref": "south-approver",
                    "reason": "Elm notice",
                    "artifact": {"snapshot_id": self.S_SOUTH, "rendered_body": "Elm body."},
                },
                {
                    "approval_id": self.A_CONF_1,
                    "approver_ref": "ops-lead",
                    "reason": "First confession",
                    "artifact": {"snapshot_id": self.S_CONF_1, "rendered_body": "Confession 1."},
                },
                {
                    "approval_id": self.A_SEEDLESS_SRC,
                    "approver_ref": "dean-rivera",
                    "reason": "Pre-0139 notice",
                    "artifact": {"snapshot_id": self.S_SEEDLESS_ORD, "rendered_body": "Legacy body."},
                },
            ],
            "notices": [
                {
                    "notice_id": self.N_NORTH,
                    "state": "notice_active",
                    "harm_correction": False,
                    "approval_id": self.A_NORTH,
                    "correction_event_id": None,
                },
                {
                    "notice_id": self.N_SOUTH,
                    "state": "notice_active",
                    "harm_correction": False,
                    "approval_id": self.A_SOUTH,
                    "correction_event_id": None,
                },
                {
                    "notice_id": self.N_CONF_1,
                    "state": "notice_active",
                    "harm_correction": True,
                    "approval_id": self.A_CONF_1,
                    "correction_event_id": self.EV_CORR_NORTH,
                },
                {
                    "notice_id": self.N_SEEDLESS_SRC,
                    "state": "notice_active",
                    "harm_correction": False,
                    "approval_id": self.A_SEEDLESS_SRC,
                    "correction_event_id": None,
                },
            ],
            "events": [
                {
                    "event_id": self.EV_CORR_NORTH,
                    "card_id": _CARD,
                    "literal": "correction.issued",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "payload": {
                        "harmed_recipients": ["resident-1@example.edu"],
                        "corrects_notice_id": self.N_NORTH,
                        "reason": "Aspen exit direction was wrong",
                    },
                },
                {
                    "event_id": self.EV_CORR_CONF1,
                    "card_id": _CARD,
                    "literal": "correction.issued",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "payload": {
                        "harmed_recipients": ["resident-1@example.edu"],
                        "corrects_notice_id": self.N_CONF_1,
                        "reason": "First confession missed the east ramp",
                    },
                },
                {
                    "event_id": self.EV_CORR_SOUTH,
                    "card_id": _CARD,
                    "literal": "correction.issued",
                    "actor_type": "human",
                    "actor_ref": "south-approver",
                    "payload": {
                        "harmed_recipients": ["resident-2@example.edu"],
                        "corrects_notice_id": self.N_SOUTH,
                        "reason": "Elm exit direction was wrong",
                    },
                },
                {
                    "event_id": self.EV_CORR_SEEDLESS,
                    "card_id": _CARD,
                    "literal": "correction.issued",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "payload": {
                        "harmed_recipients": ["resident-1@example.edu"],
                        "corrects_notice_id": self.N_SEEDLESS_SRC,
                        "reason": "Pre-0139 correction",
                    },
                },
            ],
            "inserted_approvals": [],
            "staged_events": [],
            "sql_log": [],
        }
        st.update(overrides)
        return st

    def test_p1_1_authorize_confession_refuses_unauthorized_shield_wrong_zone_before_mint(self):
        """[P1-1]: _authorize_under_the_lease_record must check actor_ref
        authority & zone BEFORE calling mint_correction_audience so refused
        attempts mint ZERO orphan impact_snapshots / impact.assessed rows."""
        expiry = datetime(2099, 1, 1, tzinfo=timezone.utc)
        authorizer = {"operator_id": _ABSENT, "handle": "ops-lead"}

        # 1. Unauthorized actor (no approver role), 2. Shield seat (even with
        # approver grant), 3. Wrong-zone approver (zone-south on zone-north notice).
        cases = [
            ("r-okafor", compose.ApproverAuthorityError, False),
            ("shield-officer", roles_mod.ShieldSeatRefused, True),
            ("south-approver", compose.ApproverAuthorityError, False),
        ]
        for actor, expected_exc, add_approver_grant in cases:
            with self.subTest(actor=actor):
                st = self._base_state()
                if add_approver_grant:
                    st["operator_roles"].append((actor, "approver", None))
                st["events"][0]["actor_ref"] = actor
                with mock.patch.object(
                    confession,
                    "mint_correction_audience",
                    side_effect=AssertionError("mint_correction_audience must not run on refusal"),
                ) as spy_mint:
                    with self.assertRaises(expected_exc):
                        confession._authorize_under_the_lease_record(
                            _Round3Conn(st),
                            tenant_id=_T1,
                            card_id=_CARD,
                            correction_event_id=self.EV_CORR_NORTH,
                            expiry=expiry,
                            urgency="urgent",
                            authorizer=authorizer,
                        )
                    spy_mint.assert_not_called()

        # 4. Control: authorized zone-north approver passes pre-check and reaches mint.
        class _ReachedMint(RuntimeError):
            pass

        st_ok = self._base_state()
        with mock.patch.object(
            confession,
            "mint_correction_audience",
            side_effect=_ReachedMint(),
        ) as spy_ok:
            with self.assertRaises(_ReachedMint):
                confession._authorize_under_the_lease_record(
                    _Round3Conn(st_ok),
                    tenant_id=_T1,
                    card_id=_CARD,
                    correction_event_id=self.EV_CORR_NORTH,
                    expiry=expiry,
                    urgency="urgent",
                    authorizer=authorizer,
                )
            spy_ok.assert_called_once()

    def test_p1_2_approver_zones_cover_snapshot_resolves_seedless_confession_chains(self):
        """[P1-2]: seedless harm_correction snapshots resolve zone coverage via
        their corrected notice chain (1-hop, 2-hop, cycle, depth>8, seedless
        source, malformed corrects_notice_id, and direct store fallback)."""
        st = self._base_state()
        cur = _Round3Conn(st).cursor()

        # 1-hop via correction_event_id: north passes, south fails.
        self.assertTrue(compose._approver_zones_cover_snapshot(
            cur, tenant_id=_T1, snapshot_id=self.S_CONF_1,
            zones={"zone-north"}, correction_event_id=self.EV_CORR_NORTH,
        ))
        self.assertFalse(compose._approver_zones_cover_snapshot(
            cur, tenant_id=_T1, snapshot_id=self.S_CONF_1,
            zones={"zone-south"}, correction_event_id=self.EV_CORR_NORTH,
        ))

        # 2-hop chained confession (conf2 -> conf1 -> N_NORTH): north passes, south fails.
        self.assertTrue(compose._approver_zones_cover_snapshot(
            cur, tenant_id=_T1, snapshot_id=self.S_CONF_2,
            zones={"zone-north"}, correction_event_id=self.EV_CORR_CONF1,
        ))
        self.assertFalse(compose._approver_zones_cover_snapshot(
            cur, tenant_id=_T1, snapshot_id=self.S_CONF_2,
            zones={"zone-south"}, correction_event_id=self.EV_CORR_CONF1,
        ))

        # Seedless pre-0139 source fails closed (both directly and when corrected).
        self.assertFalse(compose._approver_zones_cover_snapshot(
            cur, tenant_id=_T1, snapshot_id=self.S_SEEDLESS_ORD,
            zones={"zone-north"},
        ))
        self.assertFalse(compose._approver_zones_cover_snapshot(
            cur, tenant_id=_T1, snapshot_id=self.S_CONF_1,
            zones={"zone-north"}, correction_event_id=self.EV_CORR_SEEDLESS,
        ))

        # Cycle guard: N_A <-> N_B fails closed without infinite recursion.
        n_a = "55555555-0000-4000-8000-000000000001"
        n_b = "55555555-0000-4000-8000-000000000002"
        ev_a = "66666666-0000-4000-8000-000000000001"
        ev_b = "66666666-0000-4000-8000-000000000002"
        st_cyc = self._base_state()
        st_cyc["notices"].extend([
            {"notice_id": n_a, "state": "notice_active", "harm_correction": True, "approval_id": self.A_CONF_1, "correction_event_id": ev_a},
            {"notice_id": n_b, "state": "notice_active", "harm_correction": True, "approval_id": self.A_CONF_1, "correction_event_id": ev_b},
        ])
        st_cyc["events"].extend([
            {"event_id": ev_a, "card_id": _CARD, "literal": "correction.issued", "actor_type": "human", "actor_ref": "ops-lead", "payload": {"corrects_notice_id": n_b}},
            {"event_id": ev_b, "card_id": _CARD, "literal": "correction.issued", "actor_type": "human", "actor_ref": "ops-lead", "payload": {"corrects_notice_id": n_a}},
        ])
        self.assertFalse(compose._approver_zones_cover_corrected_notice(
            _Round3Conn(st_cyc).cursor(),
            tenant_id=_T1, card_id=_CARD, corrected_notice_id=n_a, zones={"zone-north"},
        ))

        # Depth limit > 8 fails closed.
        st_deep = self._base_state()
        prev_nid = self.N_NORTH
        for i in range(1, 10):
            nid_i = f"77777777-0000-4000-8000-0000000000{i:02d}"
            ev_i = f"88888888-0000-4000-8000-0000000000{i:02d}"
            st_deep["notices"].append({
                "notice_id": nid_i, "state": "notice_active",
                "harm_correction": True, "approval_id": self.A_CONF_1,
                "correction_event_id": ev_i,
            })
            st_deep["events"].append({
                "event_id": ev_i, "card_id": _CARD, "literal": "correction.issued",
                "actor_type": "human", "actor_ref": "ops-lead",
                "payload": {"corrects_notice_id": prev_nid},
            })
            prev_nid = nid_i
        self.assertFalse(compose._approver_zones_cover_corrected_notice(
            _Round3Conn(st_deep).cursor(),
            tenant_id=_T1, card_id=_CARD, corrected_notice_id=prev_nid, zones={"zone-north"},
        ))

        # Malformed corrects_notice_id fails closed.
        st_bad = self._base_state()
        st_bad["events"][0]["payload"]["corrects_notice_id"] = "not-a-uuid"
        self.assertFalse(compose._approver_zones_cover_snapshot(
            _Round3Conn(st_bad).cursor(),
            tenant_id=_T1, snapshot_id=self.S_CONF_1,
            zones={"zone-north"}, correction_event_id=self.EV_CORR_NORTH,
        ))

        # Direct fallback (no corrected_notice_id / correction_event_id / notice_id):
        # Single-zone card -> passes for zone-north, fails for zone-south.
        st_north_only = self._base_state(
            notices=[{
                "notice_id": self.N_NORTH, "state": "notice_active",
                "harm_correction": False, "approval_id": self.A_NORTH,
                "correction_event_id": None,
            }],
        )
        self.assertTrue(compose._approver_zones_cover_snapshot(
            _Round3Conn(st_north_only).cursor(),
            tenant_id=_T1, snapshot_id=self.S_CONF_1, zones={"zone-north"},
        ))
        self.assertFalse(compose._approver_zones_cover_snapshot(
            _Round3Conn(st_north_only).cursor(),
            tenant_id=_T1, snapshot_id=self.S_CONF_1, zones={"zone-south"},
        ))
        # Multi-zone card -> zone-north alone fails closed; both zones together pass.
        st_multi = self._base_state(
            notices=[
                {"notice_id": self.N_NORTH, "state": "notice_active", "harm_correction": False, "approval_id": self.A_NORTH, "correction_event_id": None},
                {"notice_id": self.N_SOUTH, "state": "notice_active", "harm_correction": False, "approval_id": self.A_SOUTH, "correction_event_id": None},
            ],
        )
        self.assertFalse(compose._approver_zones_cover_snapshot(
            _Round3Conn(st_multi).cursor(),
            tenant_id=_T1, snapshot_id=self.S_CONF_1, zones={"zone-north"},
        ))
        self.assertTrue(compose._approver_zones_cover_snapshot(
            _Round3Conn(st_multi).cursor(),
            tenant_id=_T1, snapshot_id=self.S_CONF_1, zones={"zone-north", "zone-south"},
        ))

    def test_p1_2_record_approval_compose_confession_reject_and_read_notices_wire_zoned_confessions(self):
        """[P1-2]: End-to-end wiring on harm_correction=True drafts (seeds=None)
        through record_approval, compose_and_approve_confession, reject_notice,
        and per-notice read_notices."""
        expiry = datetime(2099, 1, 1, tzinfo=timezone.utc)
        authorizer = {"operator_id": _ABSENT, "handle": "ops-lead"}
        render = lambda _c, *, tenant_id, notice_id: "Campus correction notice."

        def _draft_state():
            st = self._base_state()
            st["notices"].extend([
                {
                    "notice_id": self.N_CONF_2,
                    "state": "draft",
                    "harm_correction": True,
                    "approval_id": None,
                    "correction_event_id": self.EV_CORR_NORTH,
                },
                {
                    "notice_id": self.N_CONF_SOUTH,
                    "state": "draft",
                    "harm_correction": True,
                    "approval_id": None,
                    "correction_event_id": self.EV_CORR_SOUTH,
                },
            ])
            return st

        # 1. read_notices computes per-notice authority for zoned approvers on
        #    harm_correction drafts: ops-lead sees harm_correction (refusable,
        #    approvable_detail=None) on north confession and no_approval_authority
        #    on south confession; south-approver sees the exact mirror.
        st_read = _draft_state()
        with (
            mock.patch("packages.spine.console.notice_read.render_body", side_effect=render),
            mock.patch("packages.spine.notify.compose.render_body", side_effect=render),
        ):
            north_view = {
                n.notice_id: n
                for n in read_notices(_Round3Conn(st_read), tenant_id=_T1, card_id=_CARD, operator_ref="ops-lead").notices
            }
            south_view = {
                n.notice_id: n
                for n in read_notices(_Round3Conn(st_read), tenant_id=_T1, card_id=_CARD, operator_ref="south-approver").notices
            }
        self.assertEqual(north_view[self.N_CONF_2].unapprovable_reason, "harm_correction")
        self.assertIsNone(north_view[self.N_CONF_2].approvable_detail)
        self.assertEqual(north_view[self.N_CONF_SOUTH].unapprovable_reason, "no_approval_authority")
        self.assertEqual(north_view[self.N_CONF_SOUTH].approvable_detail, compose.APPROVER_AUTHORITY_MESSAGE)

        self.assertEqual(south_view[self.N_CONF_SOUTH].unapprovable_reason, "harm_correction")
        self.assertIsNone(south_view[self.N_CONF_SOUTH].approvable_detail)
        self.assertEqual(south_view[self.N_CONF_2].unapprovable_reason, "no_approval_authority")
        self.assertEqual(south_view[self.N_CONF_2].approvable_detail, compose.APPROVER_AUTHORITY_MESSAGE)

        # 2. reject_notice: ops-lead succeeds on north confession; south-approver refused.
        st_rej = _draft_state()
        with self.assertRaises(compose.ApproverAuthorityError):
            lifecycle.reject_notice(
                _Round3Conn(st_rej), tenant_id=_T1, notice_id=self.N_CONF_2,
                actor_ref="south-approver", reason="wrong zone reject",
            )
        with mock.patch.object(lifecycle, "complete_protect", return_value=False):
            rejected = lifecycle.reject_notice(
                _Round3Conn(st_rej), tenant_id=_T1, notice_id=self.N_CONF_2,
                actor_ref="ops-lead", reason="zone-north approver rejects draft",
            )
        self.assertEqual(rejected["state"], "rejected")

        # 3. record_approval: south-approver refused; ops-lead approves north confession.
        st_appr = _draft_state()
        with mock.patch("packages.spine.notify.compose.render_body", side_effect=render):
            with self.assertRaises(compose.ApproverAuthorityError):
                compose.record_approval(
                    _Round3Conn(st_appr), tenant_id=_T1, notice_id=self.N_CONF_2,
                    approver_ref="south-approver", reason="wrong zone approve",
                    authorized_by=authorizer, expiry=expiry,
                )
            aid = compose.record_approval(
                _Round3Conn(st_appr), tenant_id=_T1, notice_id=self.N_CONF_2,
                approver_ref="ops-lead", reason="zone-north approver approves confession",
                authorized_by=authorizer, expiry=expiry,
            )
        self.assertEqual(aid, _APPR_NEW)

        # 4. compose_and_approve_confession passes correction_event_id to zone check:
        #    south-approver refused before card lock; ops-lead passes zone guard.
        st_c1b_bad = _draft_state()
        with self.assertRaises(compose.ApproverAuthorityError):
            confession.compose_and_approve_confession(
                _Round3Conn(st_c1b_bad), tenant_id=_T1, card_id=_CARD,
                confession_snapshot_id=self.S_CONF_1, approver_ref="south-approver",
                reason="wrong zone confession", authorizer=authorizer, expiry=expiry,
                correction_event_id=self.EV_CORR_NORTH,
            )
        self.assertFalse(any("FROM spine.cards" in q for q in st_c1b_bad["sql_log"]))

        st_c1b_ok = _draft_state()
        st_c1b_ok["card_base"] = "resolved"
        with self.assertRaises(ValueError):
            confession.compose_and_approve_confession(
                _Round3Conn(st_c1b_ok), tenant_id=_T1, card_id=_CARD,
                confession_snapshot_id=self.S_CONF_1, approver_ref="ops-lead",
                reason="north confession", authorizer=authorizer, expiry=expiry,
                correction_event_id=self.EV_CORR_NORTH,
            )
        self.assertTrue(
            any("FROM spine.cards" in q for q in st_c1b_ok["sql_log"]),
            "ops-lead should have passed the zone check and reached spine.cards",
        )


if __name__ == "__main__":
    unittest.main()
