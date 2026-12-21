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


if __name__ == "__main__":
    unittest.main()
