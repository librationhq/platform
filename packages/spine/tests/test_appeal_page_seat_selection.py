"""Offline regression tests for issue #730 (DD-019): the page for an
unanswered contest reaches a seat that may take it over or answer it,
never only a seat she contests or a shield seat, with safe fallback on a
one-seat or all-contested campus.

No database is started here (`db_util` is not imported), so these run in
`road/check-fast`. Every test drives the public entry points
(`paging.sweep_pages`, `page_delivery.deliver_due`) with explicit clocks
and fictional campus seats/endpoints (`555-01xx`).
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import appeal, page_delivery, paging, roles  # noqa: E402
from packages.spine.escalation import APPEAL_KIND  # noqa: E402

T1 = "00000000-0000-4000-8000-000000000001"
DEAN, OPS, OKAFOR = "dean-rivera", "ops-lead", "r-okafor"
SHIELD_1, SHIELD_2 = "shield-officer", "shield-backup"
SECOND = "r4-second-look"
SOLO_SEAT = "solo-desk"
EP_PRIMARY, EP_BACKUP, EP_BACKUP_2 = "+12015550171", "+12015550172", "+12015550173"
FIXED_NOW = datetime(2026, 12, 3, 2, 0, tzinfo=timezone.utc)
APPEAL_OPENED = datetime(2026, 12, 2, 20, 0, tzinfo=timezone.utc)
AFTER_HOURS = lambda _moment: "after_hours"  # noqa: E731


class _FakeWire:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class _FakeCursor:
    def __init__(self, state):
        self.state = state
        self._rows = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql, params=None):
        s = " ".join(sql.split())
        self.state["queries"].append((s, params))
        self._rows = self.state["dispatch"](s, params)

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        rows, self._rows = list(self._rows), []
        return rows


class _FakeConn:
    """Minimal autocommit/idle connection double for `paging.sweep_pages`
    and `page_delivery.deliver_due`."""

    closed = False
    autocommit = True

    class _Info:
        transaction_status = psycopg.pq.TransactionStatus.IDLE

    info = _Info()

    def __init__(self, state):
        self.state = state

    def cursor(self):
        return _FakeCursor(self.state)

    @contextlib.contextmanager
    def transaction(self):
        yield


def _campus_state(*, default_contact=OPS, roster=None, roster_revision=1,
                  operators=None, campus_wide=None, shields=None,
                  contested=None, appeals=None, tasks=None,
                  overdue_pages=None, existing_attempts=None, pages=None,
                  deliveries=None):
    """Build an in-memory campus state that faithfully evaluates the SQL
    predicates used by `paging.sweep_pages` and `page_delivery.deliver_due`."""
    roster = dict(roster) if roster is not None else {
        "primary": (OPS, EP_PRIMARY),
    }
    operators = dict(operators) if operators is not None else {
        OPS: True, OKAFOR: True, DEAN: True,
        SHIELD_1: True, SHIELD_2: True, SECOND: True,
    }
    campus_wide = list(campus_wide) if campus_wide is not None else [
        (0, OKAFOR), (1, DEAN),
    ]
    shields = set(shields) if shields is not None else {SHIELD_1, SHIELD_2}
    contested = set(contested or ())
    appeals = list(appeals or ())
    tasks = list(tasks or ())
    overdue_pages = list(overdue_pages or ())
    existing_attempts = list(existing_attempts or ())
    pages = list(pages or ())
    deliveries = list(deliveries or ())

    state = {
        "queries": [],
        "pages_written": [],
        "staged": [],
        "attempts_written": [],
        "contact_sql": [],
    }

    def _eval_appeal_contact(sql, params):
        state["contact_sql"].append((sql, params))
        target = next((a for a in appeals
                       if str(a["appeal_id"]) == str(params.get("appeal"))),
                      None)
        # Only honor the SQL clauses that are actually present in `sql`.
        candidates = []
        if "FROM latest_roster r WHERE r.slot = 'primary'" in sql and "primary" in roster:
            candidates.append((0, 0, roster["primary"][0]))
        if "%(default)s" in sql and params.get("default"):
            candidates.append((1, 0, params["default"]))
        if "FROM latest_roster r WHERE r.slot = 'backup'" in sql and "backup" in roster:
            candidates.append((2, 0, roster["backup"][0]))
        if "%(routed_to)s" in sql and params.get("routed_to"):
            candidates.append((3, 0, params["routed_to"]))
        elif "FROM target t WHERE t.routed_to IS NOT NULL" in sql and target and target.get("routed_to"):
            candidates.append((3, 0, target["routed_to"]))
        if "r.role IN ('on_call', 'approver')" in sql:
            for rank, handle in campus_wide:
                candidates.append((4, rank, handle))
        if "FROM spine.operators o2" in sql:
            for handle, active in operators.items():
                if active:
                    candidates.append((5, 0, handle))

        if sql.startswith("WITH target AS ("):
            anchored = bool(target and target["anchored"])
        else:
            anchored = params.get("contested") is not None
        active_contested = contested if anchored else set()
        eligible = [
            (step, rank, ref)
            for step, rank, ref in candidates
            if operators.get(ref) is True
            and ref not in active_contested
            and ref not in shields
        ]
        if not eligible:
            return []
        eligible.sort(key=lambda item: (item[0], item[1], item[2]))
        return [(eligible[0][2],)]

    def _eval_roster_eligibility(sql, params):
        state["contact_sql"].append((sql, params))
        target = next((a for a in appeals
                       if str(a["appeal_id"]) == str(params.get("appeal"))),
                      None)
        anchored = bool(target and target["anchored"]) if target is not None else True
        active_contested = contested if anchored else set()

        def _ok(slot_name):
            if slot_name not in roster:
                return False
            ref = roster[slot_name][0]
            return (operators.get(ref) is True
                    and ref not in active_contested
                    and ref not in shields)

        return [(_ok("primary"), _ok("backup"))]

    def dispatch(sql, params):
        if sql.startswith(("WITH contested AS (", "WITH target AS (")):
            if "eligible AS (" in sql:
                return _eval_roster_eligibility(sql, params)
            return _eval_appeal_contact(sql, params)
        if sql == "SELECT spine.current_tenant()":
            return [(T1,)]
        if "FROM spine.send_policy WHERE policy_key = 'oncall_page_ack'" in sql:
            return [({"minutes": 30},)]
        if "FROM spine.pages WHERE tenant_id = %s AND acked_at IS NULL AND stale_sealed_at IS NULL" in sql:
            if "contact_ref" in sql:
                return [(p["page_id"], p["subject_kind"], p["subject_id"],
                         p["card_id"], p["contact_ref"], p["ack_deadline"])
                        for p in overdue_pages]
            return [(p["page_id"], p["subject_kind"], p["subject_id"],
                     p["card_id"], p["ack_deadline"])
                    for p in overdue_pages]
        if sql.startswith("UPDATE spine.pages SET stale_sealed_at = now()"):
            return [(params[1],)]
        if "FROM spine.page_delivery_attempts a WHERE a.tenant_id = %s AND a.page_id = %s AND a.slot = 'backup'" in sql:
            pid = params[1]
            return [(1,)] if any(a["page_id"] == pid and a["slot"] == "backup"
                                 for a in existing_attempts) else []
        if "FROM spine.oncall_roster r WHERE r.tenant_id = %s AND r.slot = 'backup'" in sql:
            if "backup" not in roster:
                return []
            if "SELECT r.revision, r.seat_ref" in sql:
                return [(roster_revision, roster["backup"][0])]
            if "SELECT r.seat_ref" in sql:
                return [(roster["backup"][0],)]
            return [(1,)]
        if "SELECT contact_ref, channel FROM spine.oncall_contacts" in sql:
            return [(default_contact, "seam")]
        if "FROM spine.restore_reach_tasks" in sql:
            return []
        if "FROM spine.operator_roles" in sql and "WITH contested" not in sql:
            return [(SHIELD_1,)]
        if "FROM spine.record_requests" in sql:
            return []
        if "SELECT subject_id::text FROM spine.pages" in sql:
            return []
        if "FROM spine.escalation_tasks t" in sql:
            return [(t["task_id"], t["card_id"], t["kind"]) for t in tasks]
        if "FROM spine.appeal_clocks k" in sql:
            return [(a["appeal_id"], a["card_id"]) for a in appeals]
        if "FROM spine.staging_quarantine" in sql:
            return []
        if "FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s" in sql and "FOR SHARE" in sql:
            aid = params[1]
            match = [a for a in appeals if str(a["appeal_id"]) == str(aid)
                     and not a.get("answered")]
            if not match:
                return []
            a = match[0]
            if "created_at" in sql and not isinstance(a["created_at"], datetime):
                raise psycopg.DataError(
                    f"timestamp {a['created_at']!r} out of range for Python datetime")
            if "concerns ? 'report_id'" in sql:
                return [(a["card_id"], a["anchored"], a["created_at"],
                         a.get("routed_to"))]
            return [(1,)]
        if sql.startswith("INSERT INTO spine.pages "):
            pid = str(uuid.uuid4())
            deadline = FIXED_NOW + timedelta(minutes=params[6])
            row = {
                "page_id": pid, "tenant_id": params[0],
                "subject_kind": params[1], "subject_id": params[2],
                "card_id": params[3], "contact_ref": params[4],
                "channel": params[5], "ack_deadline": deadline,
            }
            state["pages_written"].append(row)
            pages.append(row)
            return [(pid, deadline)]
        if sql.startswith("INSERT INTO spine.event_staging "):
            state["staged"].append({
                "tenant_id": params[0], "card_id": params[1],
                "literal": params[2], "payload": json.loads(params[3]),
            })
            return []
        # ── page_delivery.deliver_due queries ─────────────────────────────
        if "FROM spine.send_policy" in sql and "global_send_freeze" in sql:
            return [(False, False)]
        if "FROM spine.tenant_send_freeze" in sql or "FROM spine.campus_send_freeze" in sql:
            return []
        if "FROM spine.page_delivery_attempts a WHERE a.tenant_id = %s AND a.state = 'submitting'" in sql:
            return []
        if "FROM spine.page_delivery_attempts a JOIN spine.pages p" in sql:
            out_resends = []
            for a in existing_attempts:
                if a.get("try_no", 1) != 1 or a.get("state") != "unknown":
                    continue
                if any(b["page_id"] == a["page_id"] and b["slot"] == a["slot"]
                       and b.get("try_no") == 2
                       for b in existing_attempts + state["attempts_written"]):
                    continue
                page = next((p for p in pages if p["page_id"] == a["page_id"]),
                            None)
                if page is None:
                    continue
                d = next((x for x in deliveries
                          if x["page_id"] == a["page_id"]), None)
                if a["slot"] == "primary":
                    ok = (d is None or d["phase"] == "backup")
                else:
                    # Only honor SQL guards actually present in `sql`.
                    bound_ok = (
                        d is not None
                        and d["phase"] in ("backup", "manual_required")
                        and ("d.roster_revision = a.roster_revision" not in sql
                             or d.get("roster_revision") == a.get("roster_revision", 1))
                    )
                    un_esc_ok = (
                        "p.subject_kind = 'appeal_unanswered'" in sql
                        and page["subject_kind"] == APPEAL_KIND
                        and d is None
                    )
                    ok = bound_ok or un_esc_ok
                if ok and a["slot"] in roster:
                    out_resends.append((
                        a["page_id"], a["slot"], a.get("roster_revision", 1),
                        a["attempt_id"], roster[a["slot"]][1]))
            return out_resends
        if "FROM spine.page_deliveries d JOIN spine.pages p" in sql:
            return []
        if "FROM spine.oncall_roster r WHERE r.tenant_id = %s AND r.slot = 'primary'" in sql:
            if "primary" not in roster:
                return []
            return [(roster_revision, roster["primary"][0], roster["primary"][1])]
        if "FROM spine.oncall_roster r WHERE r.tenant_id = %s AND r.revision = %s AND r.slot = 'backup'" in sql:
            if "backup" not in roster:
                return []
            return [(roster["backup"][0], roster["backup"][1])]
        if "FROM spine.pages p WHERE p.tenant_id = %s AND p.acked_at IS NULL" in sql and "page_delivery_attempts" in sql:
            if "p.subject_id" in sql:
                def _stale_ok(p):
                    if "(p.subject_kind <> 'appeal_unanswered' OR p.stale_sealed_at IS NULL)" in sql:
                        return (p["subject_kind"] != APPEAL_KIND
                                or p.get("stale_sealed_at") is None)
                    if "p.stale_sealed_at IS NULL" in sql:
                        return p.get("stale_sealed_at") is None
                    return True
                return [(p["page_id"], p["subject_kind"], p["subject_id"],
                         p["contact_ref"])
                        for p in pages
                        if _stale_ok(p)
                        and not any(a["page_id"] == p["page_id"]
                                    and a.get("try_no", 1) == 1
                                    for a in existing_attempts)]
            if "p.subject_kind" in sql:
                return [(p["page_id"], p["subject_kind"], p["contact_ref"])
                        for p in pages
                        if not any(a["page_id"] == p["page_id"]
                                   and a.get("try_no", 1) == 1
                                   for a in existing_attempts)]
            return [(p["page_id"],) for p in pages]
        if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
            pid = params[1]
            page = next((p for p in pages if p["page_id"] == pid), None)
            return [(None, page.get("stale_sealed_at") if page else None)]
        if "SELECT p.subject_kind, p.subject_id FROM spine.pages p" in sql:
            pid = params[1]
            page = next((p for p in pages if p["page_id"] == pid), None)
            return [(page["subject_kind"], page["subject_id"])] if page else []
        if sql.startswith("INSERT INTO spine.page_delivery_attempts "):
            attempt_id, slot, try_no, revision = params[0], params[1], params[2], params[3]
            page_id = params[9]
            page = next((p for p in pages if p["page_id"] == page_id), None)
            if page is None:
                return []
            d = next((x for x in deliveries if x["page_id"] == page_id), None)
            all_attempts = existing_attempts + state["attempts_written"]
            if any(a["page_id"] == page_id and a["slot"] == slot
                   and a.get("try_no", 1) == try_no for a in all_attempts):
                return []
            # Enforce the exact SQL admission gates present in `sql`.
            if slot == "primary":
                un_esc = d is None
                if un_esc and "p.stale_sealed_at IS NULL" in sql:
                    if page.get("stale_sealed_at") is not None:
                        un_esc = False
                if un_esc and "a.slot = 'backup'" in sql:
                    if any(a["page_id"] == page_id and a["slot"] == "backup"
                           for a in all_attempts):
                        un_esc = False
                if un_esc and "p.subject_kind <> 'appeal_unanswered'" in sql:
                    p_ok, b_ok = params[11], params[12]
                    if page["subject_kind"] == APPEAL_KIND and not (p_ok or not b_ok):
                        un_esc = False
                esc_retry = (try_no == 2 and d is not None
                             and d["phase"] == "backup")
                if not (un_esc or esc_retry):
                    return []
            elif slot == "backup":
                esc_ok = (d is not None
                          and d["phase"] in ("backup", "manual_required")
                          and d.get("roster_revision") == revision)
                un_esc_ok = (
                    "p.subject_kind = 'appeal_unanswered'" in sql
                    and page["subject_kind"] == APPEAL_KIND
                    and d is None
                )
                if un_esc_ok and "p.stale_sealed_at IS NULL" in sql:
                    if page.get("stale_sealed_at") is not None:
                        un_esc_ok = False
                if un_esc_ok and "a.slot = 'primary'" in sql:
                    if any(a["page_id"] == page_id and a["slot"] == "primary"
                           for a in all_attempts):
                        un_esc_ok = False
                if un_esc_ok:
                    if "r.seat_ref = p.contact_ref" in sql:
                        if "backup" not in roster or roster["backup"][0] != page["contact_ref"]:
                            un_esc_ok = False
                    elif "AND NOT %s AND %s" in sql:
                        p_ok, b_ok = params[-2], params[-1]
                        if not (not p_ok and b_ok):
                            un_esc_ok = False
                if not (esc_ok or un_esc_ok):
                    return []
            state["attempts_written"].append({
                "attempt_id": attempt_id, "page_id": page_id,
                "slot": slot, "try_no": try_no, "revision": revision,
            })
            return [(attempt_id,)]
        if sql.startswith("UPDATE spine.page_delivery_attempts "):
            last = state["attempts_written"][-1]
            return [(last["page_id"], last["slot"], last["try_no"],
                     "fake", last["revision"])]
        if sql.startswith("SELECT p.card_id, r.seat_ref FROM spine.pages p"):
            slot, page_id = params[1], params[4]
            page = next(p for p in pages if p["page_id"] == page_id)
            return [(page["card_id"], roster[slot][0])]
        raise AssertionError(f"unexpected SQL in offline test: {sql}")

    state["dispatch"] = dispatch
    return _FakeConn(state), state


class AppealPageSeatSelectionTest(unittest.TestCase):
    """Unanswered-contest page target selection and backup delivery (#730)."""

    def _appeal(self, *, anchored=True, routed_to=None):
        return {
            "appeal_id": str(uuid.uuid4()),
            "card_id": str(uuid.uuid4()),
            "anchored": anchored,
            "created_at": APPEAL_OPENED,
            "routed_to": routed_to,
        }

    def test_contested_primary_pages_uncontested_roster_backup_and_delivers_to_backup(self):
        a = self._appeal(anchored=True, routed_to=None)
        conn, state = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (OKAFOR, EP_BACKUP)},
            contested={OPS},
            appeals=[a],
        )
        out = paging.sweep_pages(conn, tenant_id=T1, window_at=AFTER_HOURS,
                                 now=FIXED_NOW)
        self.assertEqual(out["pages_sent"], 1)
        [page] = state["pages_written"]
        self.assertEqual(page["contact_ref"], OKAFOR,
                         "contested primary was paged instead of uncontested backup")
        [sent_seal] = [e for e in state["staged"] if e["literal"] == "page.sent"]
        self.assertEqual(sent_seal["payload"]["contact"], OKAFOR)

        # Delivery sends try 1 directly to the backup endpoint, never to the barred primary.
        wire = _FakeWire()
        judgment = page_delivery.Judgment(clock=lambda: 0.0)
        d_out = page_delivery.deliver_due(conn, tenant_id=T1, wire=wire,
                                          judgment=judgment)
        self.assertEqual(d_out["accepted"], 1)
        self.assertEqual([m[0] for m in wire.sent], [EP_BACKUP])
        self.assertEqual(state["attempts_written"][0]["slot"], "backup")

        # Stale seal for a backup-started appeal page emits none_configured (manual path).
        stale_conn, stale_state = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (OKAFOR, EP_BACKUP)},
            overdue_pages=[page],
            existing_attempts=state["attempts_written"],
        )
        s_out = paging.sweep_pages(stale_conn, tenant_id=T1,
                                   window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(s_out["stale_pages"], 1)
        [stale_seal] = [e for e in stale_state["staged"]
                        if e["literal"] == "page.stale_escalated"]
        self.assertEqual(stale_seal["payload"]["cascade"], "none_configured")

    def test_all_order_seats_contested_pages_uncontested_fifth_seat_never_shield(self):
        # Exact #730 / test_R4_2 shape: OPS (primary, no backup), OKAFOR, DEAN
        # all contested; shield seats barred; SECOND is active with no role.
        a = self._appeal(anchored=True, routed_to=None)
        conn, state = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY)},
            contested={OPS, OKAFOR, DEAN},
            appeals=[a],
        )
        out = paging.sweep_pages(conn, tenant_id=T1, window_at=AFTER_HOURS,
                                 now=FIXED_NOW)
        self.assertEqual(out["pages_sent"], 1)
        [page] = state["pages_written"]
        self.assertEqual(page["contact_ref"], SECOND)
        [sent_seal] = [e for e in state["staged"] if e["literal"] == "page.sent"]
        self.assertEqual(sent_seal["payload"]["contact"], SECOND)

        # Because SECOND has no roster endpoint, the campus pager still fires on
        # the configured roster endpoint (test_R4_1).
        wire = _FakeWire()
        d_out = page_delivery.deliver_due(
            conn, tenant_id=T1, wire=wire,
            judgment=page_delivery.Judgment(clock=lambda: 0.0))
        self.assertEqual(d_out["accepted"], 1)
        self.assertEqual([m[0] for m in wire.sent], [EP_PRIMARY])

    def test_priority_order_holder_then_campus_wide_then_other_active(self):
        # 1. Contested primary, no backup -> active uncontested holder (DEAN) wins over OKAFOR.
        a_held = self._appeal(anchored=True, routed_to=DEAN)
        conn1, state1 = _campus_state(
            default_contact=OPS, roster={"primary": (OPS, EP_PRIMARY)},
            contested={OPS}, appeals=[a_held],
        )
        paging.sweep_pages(conn1, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        self.assertEqual(state1["pages_written"][0]["contact_ref"], DEAN)

        # 2. Unheld, contested primary, no backup -> campus-wide on_call (OKAFOR) beats approver (DEAN).
        a_unheld = self._appeal(anchored=True, routed_to=None)
        conn2, state2 = _campus_state(
            default_contact=OPS, roster={"primary": (OPS, EP_PRIMARY)},
            contested={OPS}, appeals=[a_unheld],
        )
        paging.sweep_pages(conn2, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        self.assertEqual(state2["pages_written"][0]["contact_ref"], OKAFOR)

        # 3. Shield seat on primary is skipped even on an un-anchored appeal.
        a_open = self._appeal(anchored=False, routed_to=None)
        conn3, state3 = _campus_state(
            default_contact=SHIELD_1,
            roster={"primary": (SHIELD_1, EP_PRIMARY),
                    "backup": (OKAFOR, EP_BACKUP)},
            contested={OKAFOR},  # un-anchored: nothing contested at open
            appeals=[a_open],
        )
        paging.sweep_pages(conn3, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        self.assertEqual(state3["pages_written"][0]["contact_ref"], OKAFOR)

        # 4. Inactive primary is skipped in favor of active backup.
        a_inactive = self._appeal(anchored=True, routed_to=None)
        conn4, state4 = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP)},
            operators={OPS: False, DEAN: True, OKAFOR: True,
                       SHIELD_1: True, SHIELD_2: True},
            appeals=[a_inactive],
        )
        paging.sweep_pages(conn4, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        self.assertEqual(state4["pages_written"][0]["contact_ref"], DEAN)

    def test_one_seat_and_all_contested_campus_falls_back_to_oncall_contact(self):
        # 1-seat campus: the sole operator is contested -> fallback to oncall contact, never silent.
        a_solo = self._appeal(anchored=True, routed_to=None)
        conn_solo, state_solo = _campus_state(
            default_contact=SOLO_SEAT,
            roster={"primary": (SOLO_SEAT, EP_PRIMARY)},
            operators={SOLO_SEAT: True},
            campus_wide=[],
            shields=set(),
            contested={SOLO_SEAT},
            appeals=[a_solo],
        )
        out_solo = paging.sweep_pages(conn_solo, tenant_id=T1,
                                      window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(out_solo["pages_sent"], 1)
        self.assertEqual(state_solo["pages_written"][0]["contact_ref"],
                         SOLO_SEAT)

        # Multi-seat campus where every non-shield active seat is contested:
        # shield seats are NEVER chosen; falls back to oncall contact.
        a_all = self._appeal(anchored=True, routed_to=None)
        conn_all, state_all = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY)},
            operators={OPS: True, OKAFOR: True, DEAN: True,
                       SHIELD_1: True, SHIELD_2: True},
            contested={OPS, OKAFOR, DEAN},
            appeals=[a_all],
        )
        out_all = paging.sweep_pages(conn_all, tenant_id=T1,
                                     window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(out_all["pages_sent"], 1)
        self.assertEqual(state_all["pages_written"][0]["contact_ref"], OPS)
        self.assertNotIn(state_all["pages_written"][0]["contact_ref"],
                         {SHIELD_1, SHIELD_2})

    def test_eligible_primary_keeps_primary_delivery_and_backup_cascade(self):
        a = self._appeal(anchored=True, routed_to=OPS)
        conn, state = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP)},
            contested=set(),
            appeals=[a],
        )
        out = paging.sweep_pages(conn, tenant_id=T1, window_at=AFTER_HOURS,
                                 now=FIXED_NOW)
        self.assertEqual(out["pages_sent"], 1)
        [page] = state["pages_written"]
        self.assertEqual(page["contact_ref"], OPS)

        wire = _FakeWire()
        d_out = page_delivery.deliver_due(
            conn, tenant_id=T1, wire=wire,
            judgment=page_delivery.Judgment(clock=lambda: 0.0))
        self.assertEqual(d_out["accepted"], 1)
        self.assertEqual([m[0] for m in wire.sent], [EP_PRIMARY])
        self.assertEqual(state["attempts_written"][0]["slot"], "primary")

        # Stale seal for a primary-addressed appeal page still cascades to backup.
        stale_conn, stale_state = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP)},
            overdue_pages=[page],
            existing_attempts=state["attempts_written"],
        )
        paging.sweep_pages(stale_conn, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        [stale_seal] = [e for e in stale_state["staged"]
                        if e["literal"] == "page.stale_escalated"]
        self.assertEqual(stale_seal["payload"]["cascade"], "backup")

    def test_stale_cascade_is_none_configured_after_backup_attempt_even_if_roster_rotated(self):
        page_id = str(uuid.uuid4())
        page = {
            "page_id": page_id, "subject_kind": APPEAL_KIND,
            "subject_id": str(uuid.uuid4()), "card_id": str(uuid.uuid4()),
            "contact_ref": OKAFOR, "ack_deadline": FIXED_NOW - timedelta(minutes=1),
        }
        # Roster rotated to DEAN as new backup, but OKAFOR already had a backup attempt.
        conn, state = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP)},
            overdue_pages=[page],
            existing_attempts=[{"page_id": page_id, "slot": "backup"}],
        )
        paging.sweep_pages(conn, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        [stale_seal] = [e for e in state["staged"]
                        if e["literal"] == "page.stale_escalated"]
        self.assertEqual(stale_seal["payload"]["cascade"], "none_configured")

    def test_non_appeal_pages_stay_on_primary_and_cascade_to_backup(self):
        task = {"task_id": str(uuid.uuid4()), "card_id": str(uuid.uuid4()),
                "kind": "notice_draft"}
        conn, state = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (OKAFOR, EP_BACKUP)},
            contested={OPS},
            tasks=[task],
        )
        out = paging.sweep_pages(conn, tenant_id=T1, window_at=AFTER_HOURS,
                                 now=FIXED_NOW)
        self.assertEqual(out["pages_sent"], 1)
        self.assertEqual(state["pages_written"][0]["contact_ref"], OPS)
        self.assertEqual(state["contact_sql"], [])
        self.assertEqual(
            page_delivery._first_try_slot(
                subject_kind="escalation_task", contact_ref=OKAFOR,
                primary_seat=OPS, primary_endpoint=EP_PRIMARY,
                backup=(OKAFOR, EP_BACKUP)),
            ("primary", EP_PRIMARY),
        )

    def test_shared_contest_and_role_law_is_reused_not_copied(self):
        a = self._appeal(anchored=True, routed_to=None)
        conn, state = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY)},
            contested={OPS},
            appeals=[a],
        )
        paging.sweep_pages(conn, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        self.assertEqual(len(state["contact_sql"]), 1)
        sql, params = state["contact_sql"][0]
        expected_contested = " ".join(
            appeal._contested_sql("CASE WHEN t.anchored THEN t.card_id END",
                                  "t.created_at",
                                  appeal._opened_seq_sql("t.appeal_id::text")).split())
        self.assertIn(expected_contested, sql)
        self.assertIn(" ".join(roles.CAMPUS_WIDE_SEATS.split()), sql)
        self.assertIn(" ".join(roles.SHIELD_SEATS.split()), sql)
        self.assertEqual(params["non_contested"], appeal._NON_CONTESTED_ACTS)
        for read_act in appeal.READ_ACCESS_ACTS:
            self.assertIn(read_act, params["non_contested"])

    def test_opposite_slot_attempt_blocks_concurrent_un_escalated_insert_in_both_directions(self):
        # Direction 1: Worker 1 already committed try_no=1 on slot='backup' for an
        # un-escalated appeal_unanswered page; racing Worker 2 trying slot='primary'
        # (e.g., after a roster rotation) must acquire FOR UPDATE on spine.pages first
        # and then be blocked by the opposite-slot NOT EXISTS guard (0 sends).
        a_race = self._appeal(anchored=True, routed_to=None)
        page_id = str(uuid.uuid4())
        page = {
            "page_id": page_id, "subject_kind": APPEAL_KIND,
            "subject_id": a_race["appeal_id"], "card_id": a_race["card_id"],
            "contact_ref": OKAFOR, "ack_deadline": FIXED_NOW + timedelta(minutes=30),
        }
        conn1, state1 = _campus_state(
            default_contact=OPS,
            roster={"primary": (DEAN, EP_PRIMARY),
                    "backup": (OKAFOR, EP_BACKUP)},
            roster_revision=2,
            contested={OPS},
            appeals=[a_race],
            pages=[page],
            existing_attempts=[{
                "attempt_id": str(uuid.uuid4()), "page_id": page_id,
                "slot": "backup", "try_no": 1, "state": "accepted",
                "roster_revision": 1,
            }],
        )
        wire1 = _FakeWire()
        out1 = page_delivery._counts()
        page_delivery._attempt(
            conn1, out1, tenant_id=T1, wire=wire1, wire_name="fake",
            page_id=page_id, slot="primary", try_no=1, revision=2,
            client_ref=uuid.uuid4(), endpoint=EP_PRIMARY,
            judgment=page_delivery.Judgment(clock=lambda: 0.0),
        )
        self.assertEqual(wire1.sent, [],
                         "racing primary try sent SMS despite existing backup attempt")
        self.assertEqual(state1["attempts_written"], [])
        q1 = [sql for sql, _ in state1["queries"]]
        lock_idx = next(i for i, s in enumerate(q1)
                        if "FROM spine.pages" in s and "FOR UPDATE" in s)
        ins_idx = next(i for i, s in enumerate(q1)
                       if s.startswith("INSERT INTO spine.page_delivery_attempts "))
        self.assertLess(lock_idx, ins_idx,
                        "page row FOR UPDATE lock must precede attempt INSERT")
        self.assertIn("a.slot = 'backup'", q1[ins_idx])
        self.assertIn("a.slot = 'primary'", q1[ins_idx])

        # Direction 2: Worker 1 already committed try_no=1 on slot='primary';
        # racing Worker 2 trying slot='backup' on the same un-escalated appeal page
        # (with primary=OPS contested and backup=OKAFOR eligible so ONLY the
        # opposite-slot guard blocks it) must be blocked (0 sends).
        conn2, state2 = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (OKAFOR, EP_BACKUP)},
            contested={OPS},
            appeals=[a_race],
            pages=[page],
            existing_attempts=[{
                "attempt_id": str(uuid.uuid4()), "page_id": page_id,
                "slot": "primary", "try_no": 1, "state": "accepted",
                "roster_revision": 1,
            }],
        )
        wire2 = _FakeWire()
        out2 = page_delivery._counts()
        page_delivery._attempt(
            conn2, out2, tenant_id=T1, wire=wire2, wire_name="fake",
            page_id=page_id, slot="backup", try_no=1, revision=1,
            client_ref=uuid.uuid4(), endpoint=EP_BACKUP,
            judgment=page_delivery.Judgment(clock=lambda: 0.0),
        )
        self.assertEqual(wire2.sent, [],
                         "racing backup try sent SMS despite existing primary attempt")
        self.assertEqual(state2["attempts_written"], [])

    def test_step6_backup_unknown_resend_admits_un_escalated_appeal_and_guards_roster_revision(self):
        a_step6 = self._appeal(anchored=True, routed_to=None)
        page_id = str(uuid.uuid4())
        first_attempt = uuid.uuid4()
        page = {
            "page_id": page_id, "subject_kind": APPEAL_KIND,
            "subject_id": a_step6["appeal_id"], "card_id": a_step6["card_id"],
            "contact_ref": OKAFOR, "ack_deadline": FIXED_NOW + timedelta(minutes=30),
        }
        unknown_backup_try1 = {
            "attempt_id": first_attempt, "page_id": page_id,
            "slot": "backup", "try_no": 1, "state": "unknown",
            "roster_revision": 1,
        }

        # 1. Un-escalated backup-started appeal page with unknown try 1 ->
        #    step 6 resends try 2 to backup with client_ref = first_attempt.
        conn1, state1 = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (OKAFOR, EP_BACKUP)},
            contested={OPS},
            appeals=[a_step6],
            pages=[page],
            existing_attempts=[unknown_backup_try1],
            deliveries=[],
        )
        wire1 = _FakeWire()
        out1 = page_delivery.deliver_due(
            conn1, tenant_id=T1, wire=wire1,
            judgment=page_delivery.Judgment(clock=lambda: 0.0))
        self.assertEqual(out1["accepted"], 1)
        self.assertEqual([(m[0], m[2]) for m in wire1.sent],
                         [(EP_BACKUP, str(first_attempt))])
        self.assertEqual(
            (state1["attempts_written"][0]["slot"],
             state1["attempts_written"][0]["try_no"]),
            ("backup", 2))

        # 2. Direct-to-manual escalation (roster_revision=None) after a
        #    backup-started appeal page -> d.roster_revision = a.roster_revision
        #    prevents opening the wire for a stale resend.
        conn2, state2 = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (OKAFOR, EP_BACKUP)},
            pages=[page],
            existing_attempts=[unknown_backup_try1],
            deliveries=[{"page_id": page_id, "phase": "manual_required",
                         "roster_revision": None}],
        )
        wire2 = _FakeWire()
        out2 = page_delivery.deliver_due(
            conn2, tenant_id=T1, wire=wire2,
            judgment=page_delivery.Judgment(clock=lambda: 0.0))
        self.assertEqual(out2["sent"], 0)
        self.assertEqual(wire2.sent, [])
        self.assertEqual(state2["attempts_written"], [])

        # 3. Normal PG-2 expired backup phase (manual_required with matching
        #    bound roster_revision=1) -> step 6 STILL permits the bound backup retry.
        conn3, state3 = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (OKAFOR, EP_BACKUP)},
            pages=[page],
            existing_attempts=[unknown_backup_try1],
            deliveries=[{"page_id": page_id, "phase": "manual_required",
                         "roster_revision": 1}],
        )
        wire3 = _FakeWire()
        out3 = page_delivery.deliver_due(
            conn3, tenant_id=T1, wire=wire3,
            judgment=page_delivery.Judgment(clock=lambda: 0.0))
        self.assertEqual(out3["accepted"], 1)
        self.assertEqual([(m[0], m[2]) for m in wire3.sent],
                         [(EP_BACKUP, str(first_attempt))])

    def test_appeal_with_unrepresentable_created_at_never_loads_timestamp_into_python(self):
        # Reproduces `test_appeal_clock.ReadersStandEachAppealAlone`:
        # `spine.appeals.created_at` has no schema bound (0004), so the app
        # role can store BC or `-infinity` instants that psycopg cannot decode
        # into a Python `datetime`. Keeping `a.created_at` inside SQL ensures
        # neither those rows nor an ordinary appeal queued behind them fails.
        ancient = {
            "appeal_id": str(uuid.uuid4()), "card_id": str(uuid.uuid4()),
            "anchored": False, "created_at": "0044-03-15 00:00:00+00 BC",
            "routed_to": None,
        }
        endless = {
            "appeal_id": str(uuid.uuid4()), "card_id": str(uuid.uuid4()),
            "anchored": False, "created_at": "-infinity",
            "routed_to": None,
        }
        honest = self._appeal(anchored=True, routed_to=None)
        conn, state = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (OKAFOR, EP_BACKUP)},
            contested={OPS},
            appeals=[ancient, endless, honest],
        )
        out = paging.sweep_pages(conn, tenant_id=T1, window_at=AFTER_HOURS,
                                 now=FIXED_NOW)
        self.assertEqual(out["pages_sent"], 3)
        by_appeal = {p["subject_id"]: p["contact_ref"]
                     for p in state["pages_written"]}
        # Un-anchored ancient/endless appeals: primary is active & non-shield.
        self.assertEqual(by_appeal[ancient["appeal_id"]], OPS)
        self.assertEqual(by_appeal[endless["appeal_id"]], OPS)
        # Anchored honest appeal with contested primary: pages backup.
        self.assertEqual(by_appeal[honest["appeal_id"]], OKAFOR)
        # Confirm no `FOR SHARE` read selected `created_at` into Python.
        for_share = [sql for sql, _ in state["queries"]
                     if "FROM spine.appeals" in sql and "FOR SHARE" in sql]
        self.assertEqual(len(for_share), 3)
        for sql in for_share:
            self.assertNotIn("created_at", sql)

    def test_attempt_open_refuses_un_escalated_try1_once_stale_sealed_at_is_set(self):
        # [P0]: `_stale_arm` commits `stale_sealed_at = now()` before
        # `escalate_due` writes `spine.page_deliveries`. An in-flight worker
        # entering `_attempt_open` for an un-escalated try 1 (on EITHER backup
        # or primary) must be refused by `p.stale_sealed_at IS NULL` so it
        # never strands the escalated backup behind UNIQUE(tenant, page, slot, try_no).
        a = self._appeal(anchored=True, routed_to=None)
        page_id = str(uuid.uuid4())
        stale_page = {
            "page_id": page_id, "subject_kind": APPEAL_KIND,
            "subject_id": a["appeal_id"], "card_id": a["card_id"],
            "contact_ref": OKAFOR,
            "ack_deadline": FIXED_NOW - timedelta(minutes=1),
            "stale_sealed_at": FIXED_NOW,
        }
        # 1. Backup un-escalated try 1 refused when stale_sealed_at IS NOT NULL.
        conn_b, state_b = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (OKAFOR, EP_BACKUP)},
            contested={OPS},
            appeals=[a],
            pages=[stale_page],
        )
        wire_b = _FakeWire()
        page_delivery._attempt(
            conn_b, page_delivery._counts(), tenant_id=T1, wire=wire_b,
            wire_name="fake", page_id=page_id, slot="backup", try_no=1,
            revision=1, client_ref=uuid.uuid4(), endpoint=EP_BACKUP,
            judgment=page_delivery.Judgment(clock=lambda: 0.0),
        )
        self.assertEqual(wire_b.sent, [],
                         "backup try 1 sent after stale_sealed_at was set")
        self.assertEqual(state_b["attempts_written"], [])
        ins_b = next(s for s, _ in state_b["queries"]
                     if s.startswith("INSERT INTO spine.page_delivery_attempts "))
        self.assertIn("p.stale_sealed_at IS NULL", ins_b)

        # 2. Primary un-escalated try 1 refused when stale_sealed_at IS NOT NULL.
        conn_p, state_p = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP)},
            contested=set(),
            appeals=[a],
            pages=[{**stale_page, "contact_ref": OPS}],
        )
        wire_p = _FakeWire()
        page_delivery._attempt(
            conn_p, page_delivery._counts(), tenant_id=T1, wire=wire_p,
            wire_name="fake", page_id=page_id, slot="primary", try_no=1,
            revision=1, client_ref=uuid.uuid4(), endpoint=EP_PRIMARY,
            judgment=page_delivery.Judgment(clock=lambda: 0.0),
        )
        self.assertEqual(wire_p.sent, [],
                         "primary try 1 sent after stale_sealed_at was set")
        self.assertEqual(state_p["attempts_written"], [])

    def test_stale_cascade_refuses_contested_shield_or_inactive_roster_backup(self):
        # [P1] #1: `_cascade` must verify the latest roster backup is active,
        # non-shield, and uncontested on the appeal before sealing `backup`.
        # (a) Eligible primary paged; latest roster backup (DEAN) is contested.
        a1 = self._appeal(anchored=True, routed_to=OPS)
        p1 = {
            "page_id": str(uuid.uuid4()), "subject_kind": APPEAL_KIND,
            "subject_id": a1["appeal_id"], "card_id": a1["card_id"],
            "contact_ref": OPS, "ack_deadline": FIXED_NOW - timedelta(minutes=1),
        }
        conn1, state1 = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP)},
            contested={DEAN},
            appeals=[a1],
            overdue_pages=[p1],
        )
        paging.sweep_pages(conn1, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        [seal1] = [e for e in state1["staged"]
                   if e["literal"] == "page.stale_escalated"]
        self.assertEqual(seal1["payload"]["cascade"], "none_configured",
                         "stale appeal cascaded to contested backup DEAN")

        # (b) Both primary (OPS) and backup (DEAN) contested; 3rd seat (SECOND)
        # was paged -> must still seal none_configured, never cascading to DEAN.
        a2 = self._appeal(anchored=True, routed_to=None)
        p2 = {
            "page_id": str(uuid.uuid4()), "subject_kind": APPEAL_KIND,
            "subject_id": a2["appeal_id"], "card_id": a2["card_id"],
            "contact_ref": SECOND, "ack_deadline": FIXED_NOW - timedelta(minutes=1),
        }
        conn2, state2 = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP)},
            contested={OPS, DEAN},
            appeals=[a2],
            overdue_pages=[p2],
        )
        paging.sweep_pages(conn2, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        [seal2] = [e for e in state2["staged"]
                   if e["literal"] == "page.stale_escalated"]
        self.assertEqual(seal2["payload"]["cascade"], "none_configured")

        # (c) Shield seat on backup (even for an un-anchored appeal) -> none_configured.
        a3 = self._appeal(anchored=False, routed_to=OPS)
        p3 = {
            "page_id": str(uuid.uuid4()), "subject_kind": APPEAL_KIND,
            "subject_id": a3["appeal_id"], "card_id": a3["card_id"],
            "contact_ref": OPS, "ack_deadline": FIXED_NOW - timedelta(minutes=1),
        }
        conn3, state3 = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (SHIELD_1, EP_BACKUP)},
            contested=set(),
            appeals=[a3],
            overdue_pages=[p3],
        )
        paging.sweep_pages(conn3, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        [seal3] = [e for e in state3["staged"]
                   if e["literal"] == "page.stale_escalated"]
        self.assertEqual(seal3["payload"]["cascade"], "none_configured")

        # (d) Inactive operator on backup -> none_configured.
        conn4, state4 = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP)},
            operators={OPS: True, DEAN: False, OKAFOR: True,
                       SHIELD_1: True, SHIELD_2: True},
            contested=set(),
            appeals=[a1],
            overdue_pages=[p1],
        )
        paging.sweep_pages(conn4, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        [seal4] = [e for e in state4["staged"]
                   if e["literal"] == "page.stale_escalated"]
        self.assertEqual(seal4["payload"]["cascade"], "none_configured")

        # (e) Control: active, non-shield, uncontested backup -> `backup`.
        conn5, state5 = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP)},
            contested=set(),
            appeals=[a1],
            overdue_pages=[p1],
        )
        paging.sweep_pages(conn5, tenant_id=T1, window_at=AFTER_HOURS,
                           now=FIXED_NOW)
        [seal5] = [e for e in state5["staged"]
                   if e["literal"] == "page.stale_escalated"]
        self.assertEqual(seal5["payload"]["cascade"], "backup")

    def test_roster_rotation_before_try1_delivers_to_new_eligible_backup_never_barred_primary(self):
        # [P1] #2: Page written under R1 (primary=OPS contested, backup=OKAFOR
        # -> contact_ref=OKAFOR). Before try 1, roster rotates to R2
        # (primary=OPS STILL contested, backup=DEAN eligible at EP_BACKUP_2).
        # deliver_due + _attempt_open must evaluate R2 eligibility directly
        # against subject_id and deliver try 1 to DEAN (EP_BACKUP_2), never
        # waking barred OPS (EP_PRIMARY).
        a = self._appeal(anchored=True, routed_to=None)
        page_id = str(uuid.uuid4())
        page = {
            "page_id": page_id, "subject_kind": APPEAL_KIND,
            "subject_id": a["appeal_id"], "card_id": a["card_id"],
            "contact_ref": OKAFOR,
            "ack_deadline": FIXED_NOW + timedelta(minutes=30),
        }
        conn, state = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP_2)},
            roster_revision=2,
            contested={OPS},
            appeals=[a],
            pages=[page],
        )
        wire = _FakeWire()
        out = page_delivery.deliver_due(
            conn, tenant_id=T1, wire=wire,
            judgment=page_delivery.Judgment(clock=lambda: 0.0))
        self.assertEqual(out["accepted"], 1)
        self.assertEqual([m[0] for m in wire.sent], [EP_BACKUP_2],
                         "roster rotation woke barred primary instead of R2 backup")
        self.assertEqual(
            (state["attempts_written"][0]["slot"],
             state["attempts_written"][0]["revision"]),
            ("backup", 2))

        # Direct `_attempt_open` guard: a stale worker trying `slot='primary'`
        # on R2 while R2.primary is barred and R2.backup is eligible must be refused.
        conn2, state2 = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP_2)},
            roster_revision=2,
            contested={OPS},
            appeals=[a],
            pages=[page],
        )
        wire2 = _FakeWire()
        page_delivery._attempt(
            conn2, page_delivery._counts(), tenant_id=T1, wire=wire2,
            wire_name="fake", page_id=page_id, slot="primary", try_no=1,
            revision=2, client_ref=uuid.uuid4(), endpoint=EP_PRIMARY,
            judgment=page_delivery.Judgment(clock=lambda: 0.0),
        )
        self.assertEqual(wire2.sent, [],
                         "_attempt_open allowed barred primary despite eligible backup")
        self.assertEqual(state2["attempts_written"], [])

    def test_stale_non_appeal_page_still_reaches_lock_page_in_deliver_due_and_sends_nothing(self):
        # Preserves `test_page_delivery.test_w39`: a stale `escalation_task`
        # page with no `page_deliveries` yet still enters `_attempt_open` ->
        # `_lock_page` (serializing with concurrent `escalate_due`), where
        # `_attempt_open`'s `p.stale_sealed_at IS NULL` refuses the try cleanly.
        page_id = str(uuid.uuid4())
        stale_task_page = {
            "page_id": page_id, "subject_kind": "escalation_task",
            "subject_id": str(uuid.uuid4()), "card_id": str(uuid.uuid4()),
            "contact_ref": OPS,
            "ack_deadline": FIXED_NOW - timedelta(minutes=1),
            "stale_sealed_at": FIXED_NOW,
        }
        conn, state = _campus_state(
            default_contact=OPS,
            roster={"primary": (OPS, EP_PRIMARY),
                    "backup": (DEAN, EP_BACKUP)},
            pages=[stale_task_page],
        )
        wire = _FakeWire()
        out = page_delivery.deliver_due(
            conn, tenant_id=T1, wire=wire,
            judgment=page_delivery.Judgment(clock=lambda: 0.0))
        self.assertEqual(out["sent"], 0)
        self.assertEqual(wire.sent, [])
        self.assertEqual(state["attempts_written"], [])
        self.assertTrue(
            any("SELECT acked_at, stale_sealed_at FROM spine.pages" in s
                and "FOR UPDATE" in s for s, _ in state["queries"]),
            "stale escalation_task page skipped _lock_page in deliver_due")


if __name__ == "__main__":
    unittest.main()
