"""Issue #2581 zero-DB contract witness — waiting intake_overflow alarms &
inter-tx TOCTOU into notice drafting (`assess_and_draft` / `compose_notice`).

Two coupled root causes for the Floor-1 / Q-38 deterministic intake distress
floor bypass:
  1. Waiting `intake_overflow` alarm blindspot:
     During a `member_web` flood, `appeal.submit_appeal()` queues an anchored
     emergency alarm (`priority = 'tripwire_lexicon'`, `drained_at IS NULL`,
     `payload ? 'appeal'`, `payload->'appeal'->>'report_id'`) in
     `spine.intake_overflow` without setting `spine.cards.overlay` or
     `spine.reports.intake_priority` until drained. Both `_intake_distress_engaged`
     (unified in `route/apply.py` and shared by `understand/pipeline.py` and
     `worker.py`) and `route_card()` must inspect waiting tripwire alarms via
     `alarm_waits_for()` / `_an_alarm_waits()` (failing tight to `True` when
     the web door's channel lock is busy under `lock=True`).
  2. Unlocked inter-tx TOCTOU into notice drafting (`assess_and_draft` /
     `compose_notice`):
     `worker._understand()` and `worker._route_ratified()` read
     `_card_intake_distress()` unlocked, then run `assess_and_draft()` (which
     runs unlocked `_assess()`, seats slot 0, then calls `compose_notice()` in
     a separate transaction). Both `assess_and_draft()` (under its existing
     `FOR NO KEY UPDATE` on `spine.cards`) and `compose_notice()` (under
     `FOR SHARE` on `spine.cards` + `_an_alarm_waits()` before
     `select_and_fill()` and `INSERT INTO spine.notices`) must enforce the
     deterministic distress floor (`urgency = 'critical'`,
     `safety_adjacent = True`) for ordinary notices while preserving the
     `harm_correction=True` confession contract (`URGENCY_FLOOR`).

Kill table — failure modes refused by this witness:
  1. `pipeline.run_pipeline()` / `walk.understand_and_route()` ignore a waiting
     anchored `tripwire_lexicon` alarm in `spine.intake_overflow` (or a busy
     web door during `_seal_pipeline`), omitting `clarify_responder_only` or
     returning non-critical `urgency` / `safety_adjacent=False`.
  2. `route/apply.py::route_card()` ignores a waiting `intake_overflow` alarm
     or busy web door under `FOR UPDATE`, resolving non-critical urgency or
     omitting `intake_distress=True` / `on_distress()`.
  3. `worker._card_intake_distress()`, `_understand()`, and `_route_ratified()`
     miss waiting `intake_overflow` alarms.
  4. Direct `compose_notice(..., urgency='routine'|None|'elevated'|'urgent',
     safety_adjacent=False)` on a distressed card (live overlay,
     `tripwire_lexicon` report, waiting `intake_overflow` alarm, or busy web
     door) persists a routine/non-safety-adjacent notice or selects a
     non-critical template before flooring.
  5. `assess_and_draft(..., urgency='routine', safety_adjacent=False)` allows
     a concurrent overlay engagement or waiting overflow alarm arriving DURING
     `_assess()` or BETWEEN slot-0 seating and `compose_notice()` to persist a
     routine / `safety_adjacent=False` notice.
  6. `compose_notice(..., harm_correction=True, urgency='urgent')` is falsely
     mutated to `'critical'` on a distressed card, or `URGENCY_FLOOR` regresses.
  7. Negative controls: calm overflow rows (`priority='normal'`), drained rows,
     un-anchored rows, other cards, and other tenants falsely trigger distress;
     or `route/apply.py` imports `understand` (§5.2 violation).

Fictional data only (`example.edu`). No database (`db_util` never imported).
"""
from __future__ import annotations

import ast
from contextlib import ExitStack, contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
import json
import pathlib
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import walk  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.notify import compose as notify_compose  # noqa: E402
from packages.spine.notify import draft as notify_draft  # noqa: E402
from packages.spine.notify.templates import Selection  # noqa: E402
from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-000000000001"
TENANT_B = "00000000-0000-4000-8000-000000000002"
TENANT_HEX = "00000000-0000-4000-8000-00000000a1b2"
CARD_1 = "00000000-0000-4000-8000-000000000101"
CARD_2 = "00000000-0000-4000-8000-000000000102"
REPORT_1 = "00000000-0000-4000-8000-000000000201"
REPORT_2 = "00000000-0000-4000-8000-000000000202"
NOTICE_1 = "00000000-0000-4000-8000-000000000301"
SNAPSHOT_1 = "00000000-0000-4000-8000-000000000401"
FIXED_NOW = datetime(2026, 9, 16, 14, 0, tzinfo=timezone.utc)


def _norm_sql(sql: str) -> str:
    return " ".join(sql.split())


def _canon_uuid(value: str) -> str:
    from uuid import UUID
    try:
        return str(UUID(str(value)))
    except (ValueError, AttributeError, TypeError):
        return str(value)


class _FakeCursor:
    def __init__(self, conn: "_FakeConn"):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount: int = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=()):
        norm = _norm_sql(sql)
        low = norm.lower()
        self._conn.executed.append((norm, tuple(params)))
        self._rows = []
        self.rowcount = 0

        if low == "show transaction_isolation":
            self._rows = [("read committed",)]
            return

        if low.startswith("select spine.current_tenant()") or low.startswith(
            "select current_setting('app.tenant_id'"
        ):
            self._rows = [(self._conn.session_tenant,)]
            return

        if low.startswith("select (exists (select 1 from spine.cards"):
            # Combined single-statement unlocked distress check (#2581 P2):
            # (tenant_id, card_id, overlays, tenant_id, card_id, [tenant_id, card_id])
            c_tid, c_cid, overlays = _canon_uuid(params[0]), params[1], set(params[2])
            r_tid, r_cid = _canon_uuid(params[3]), params[4]
            card = self._conn.cards.get((c_tid, c_cid))
            card_hit = card is not None and card["overlay"] in overlays
            report_hit = any(
                _canon_uuid(r["tenant_id"]) == r_tid
                and r["card_id"] == r_cid
                and r["intake_priority"] == "tripwire_lexicon"
                for r in self._conn.reports
            )
            overflow_hit = False
            if len(params) == 7:
                o_tid, o_cid = _canon_uuid(params[5]), params[6]
                report_ids_for_card = {
                    r["report_id"]
                    for r in self._conn.reports
                    if _canon_uuid(r["tenant_id"]) == o_tid and r["card_id"] == o_cid
                }
                overflow_hit = any(
                    _canon_uuid(o["tenant_id"]) == o_tid
                    and o.get("drained_at") is None
                    and o.get("priority") == "tripwire_lexicon"
                    and isinstance(o.get("payload"), dict)
                    and "appeal" in o["payload"]
                    and isinstance(o["payload"].get("appeal"), dict)
                    and o["payload"]["appeal"].get("report_id") in report_ids_for_card
                    for o in self._conn.overflow
                )
            self._rows = [(card_hit or report_hit or overflow_hit,)]
            return

        if low.startswith("select pg_try_advisory_xact_lock_shared(hashtext(%s))"):
            lock_key = params[0]
            busy = self._conn.door_busy or (lock_key in self._conn.locked_door_keys)
            self._rows = [(not busy,)]
            return

        if "from spine.intake_overflow o" in low and "join spine.reports r" in low:
            tenant_id, card_id = _canon_uuid(params[0]), params[1]
            report_ids_for_card = {
                r["report_id"]
                for r in self._conn.reports
                if _canon_uuid(r["tenant_id"]) == tenant_id and r["card_id"] == card_id
            }
            matched = any(
                _canon_uuid(o["tenant_id"]) == tenant_id
                and o.get("drained_at") is None
                and o.get("priority") == "tripwire_lexicon"
                and isinstance(o.get("payload"), dict)
                and "appeal" in o["payload"]
                and isinstance(o["payload"].get("appeal"), dict)
                and o["payload"]["appeal"].get("report_id") in report_ids_for_card
                for o in self._conn.overflow
            )
            self._rows = [(matched,)]
            return

        if low.startswith("select c.card_id from spine.cards c where c.tenant_id = %s and c.base = 'triaged'"):
            tenant_id = params[0]
            self._rows = [
                (card_id,)
                for (t_id, card_id), card in self._conn.cards.items()
                if t_id == tenant_id and card["base"] == "triaged"
            ]
            return

        if low.startswith("select count(*) from spine.cards c where c.tenant_id = %s and c.base = 'triaged'"):
            self._rows = [(0,)]
            return

        if low.startswith("update spine.cards set base = 'understanding'"):
            tenant_id, card_id = _canon_uuid(params[0]), params[1]
            card = self._conn.cards.get((tenant_id, card_id))
            if card is not None and card["base"] == "received":
                card["base"] = "understanding"
                self.rowcount = 1
            return

        if low.startswith("update spine.cards set base = 'triage_review'"):
            tenant_id, card_id = _canon_uuid(params[0]), params[1]
            card = self._conn.cards.get((tenant_id, card_id))
            if card is not None and card["base"] == "understanding":
                card["base"] = "triage_review"
                self.rowcount = 1
            return

        if low.startswith("update spine.cards set base = %s, resolve = %s, protect = %s"):
            base, _resolve, _protect, tenant_id, card_id = params
            tenant_id = _canon_uuid(tenant_id)
            card = self._conn.cards.get((tenant_id, card_id))
            if card is not None and card["base"] == "understanding":
                card["base"] = base
                self.rowcount = 1
            return

        if low.startswith("update spine.cards set protect = %s"):
            protect, tenant_id, card_id, expect_base, expect_protect = params
            tenant_id = _canon_uuid(tenant_id)
            card = self._conn.cards.get((tenant_id, card_id))
            if (
                card is not None
                and card["base"] == expect_base
                and card.get("protect", "impact_assessing") == expect_protect
            ):
                card["protect"] = protect
                self.rowcount = 1
            return

        if low.startswith("select base, protect from spine.cards where"):
            tenant_id, card_id = _canon_uuid(params[0]), params[1]
            card = self._conn.cards.get((tenant_id, card_id))
            if card is not None:
                self._rows = [(card["base"], card.get("protect", "impact_assessing"))]
            return

        if low.startswith("select base from spine.cards where"):
            tenant_id, card_id = _canon_uuid(params[0]), params[1]
            card = self._conn.cards.get((tenant_id, card_id))
            self._rows = [(card["base"],)] if card is not None else []
            return

        if low.startswith("select overlay from spine.cards where") or low.startswith(
            "select c.overlay from spine.cards c where"
        ):
            tenant_id, card_id = _canon_uuid(params[0]), params[1]
            card = self._conn.cards.get((tenant_id, card_id))
            self._rows = [(card["overlay"],)] if card is not None else []
            return

        if low.startswith("select intake_priority from spine.reports") and "for share" in low:
            tenant_id, card_id = _canon_uuid(params[0]), params[1]
            self._rows = [
                (r["intake_priority"],)
                for r in sorted(self._conn.reports, key=lambda x: x["report_id"])
                if _canon_uuid(r["tenant_id"]) == tenant_id and r["card_id"] == card_id
            ]
            return

        if "from spine.reports" in low and "intake_priority = 'tripwire_lexicon'" in low:
            tenant_id, card_id = _canon_uuid(params[0]), params[1]
            matched = any(
                _canon_uuid(r["tenant_id"]) == tenant_id
                and r["card_id"] == card_id
                and r["intake_priority"] == "tripwire_lexicon"
                for r in self._conn.reports
            )
            self._rows = [(1,)] if matched else []
            return

        if low.startswith("select status from spine.audiences where"):
            tenant_id, card_id = _canon_uuid(params[0]), params[1]
            slot = self._conn.audiences.get((tenant_id, card_id, 0))
            self._rows = [(slot,)] if slot is not None else []
            return

        if low.startswith("insert into spine.audiences"):
            tenant_id, card_id = _canon_uuid(params[0]), params[1]
            self._conn.audiences.setdefault((tenant_id, card_id, 0), "unserved")
            self.rowcount = 1
            return

        if low.startswith("select 1 from spine.impact_snapshots where"):
            tenant_id, card_id, harm_correction = _canon_uuid(params[0]), params[1], params[2]
            matched = any(
                _canon_uuid(s["tenant_id"]) == tenant_id
                and s["card_id"] == card_id
                and bool(s["harm_correction"]) == bool(harm_correction)
                for s in self._conn.snapshots
            )
            self._rows = [(1,)] if matched else []
            return

        if low.startswith("insert into spine.notices"):
            (
                tenant_id,
                card_id,
                audience_idx,
                owner_ref,
                urgency,
                safety_adjacent,
                harm_correction,
                template_release,
                template_id,
                template_slots,
            ) = params
            notice_id = NOTICE_1
            self._conn.notices.append(
                {
                    "notice_id": notice_id,
                    "tenant_id": tenant_id,
                    "card_id": card_id,
                    "audience_idx": audience_idx,
                    "owner_ref": owner_ref,
                    "urgency": urgency,
                    "safety_adjacent": safety_adjacent,
                    "harm_correction": harm_correction,
                    "template_release": template_release,
                    "template_id": template_id,
                    "template_slots": json.loads(template_slots),
                }
            )
            self._rows = [(notice_id,)]
            self.rowcount = 1
            return

        if low.startswith("insert into spine.event_staging"):
            if len(params) == 4:
                tenant_id, card_id, literal, payload_json = params
            else:
                tenant_id, card_id, payload_json = params
                literal = "notice.drafted"
            self._conn.staged.append(
                {
                    "tenant_id": tenant_id,
                    "card_id": card_id,
                    "literal": literal,
                    "payload": json.loads(payload_json),
                }
            )
            self.rowcount = 1
            return

        if low == "select 1 from spine.cards where tenant_id = %s and card_id = %s for no key update":
            tenant_id, card_id = _canon_uuid(params[0]), params[1]
            card = self._conn.cards.get((tenant_id, card_id))
            self._rows = [(1,)] if card is not None else []
            self.rowcount = len(self._rows)
            return

        raise AssertionError(f"unexpected SQL in fake cursor: {norm!r} params={params!r}")

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        rows = list(self._rows)
        self._rows = []
        return rows


class _FakeConn:
    def __init__(
        self,
        *,
        cards: dict[tuple[str, str], dict],
        reports: list[dict],
        overflow: list[dict] | None = None,
        snapshots: list[dict] | None = None,
        audiences: dict[tuple[str, str, int], str] | None = None,
        door_busy: bool = False,
        locked_door_keys: set[str] | None = None,
        on_commit=None,
        session_tenant: str = TENANT_A,
    ):
        self.cards = cards
        self.reports = reports
        self.overflow = list(overflow or [])
        self.snapshots = list(snapshots or [])
        self.audiences = dict(audiences or {})
        self.door_busy = door_busy
        self.locked_door_keys = set(locked_door_keys or ())
        self.notices: list[dict] = []
        self.staged: list[dict] = []
        self.executed: list[tuple[str, tuple]] = []
        self._on_commit = on_commit
        self.session_tenant = session_tenant

    def cursor(self):
        return _FakeCursor(self)

    @contextmanager
    def transaction(self):
        snap_cards = {k: dict(v) for k, v in self.cards.items()}
        snap_staged = list(self.staged)
        snap_notices = list(self.notices)
        snap_audiences = dict(self.audiences)
        try:
            yield
        except BaseException:
            self.cards = snap_cards
            self.staged = snap_staged
            self.notices = snap_notices
            self.audiences = snap_audiences
            raise
        if self._on_commit is not None:
            self._on_commit(self)


def _overflow_alarm(
    *,
    tenant_id: str = TENANT_A,
    report_id: str = REPORT_1,
    priority: str = "tripwire_lexicon",
    drained_at=None,
    anchored: bool = True,
) -> dict:
    payload: dict = {"source_channel": "member_web", "content_text": "Thick smoke in stairwell."}
    if anchored:
        payload["appeal"] = {"where": None, "when": None, "report_id": report_id}
    return {
        "tenant_id": tenant_id,
        "priority": priority,
        "drained_at": drained_at,
        "payload": payload,
    }


def _routine_call(*, on_step=None):
    common = {"rationale": "Fictional routine claim.", "confidence": 0.98}
    answers = {
        "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
        "u2": {"leaf": "access.entrance", "confidence": 0.98},
        "u3": {
            "graph_release_ref": "meridian-ridge-graph/v0",
            "candidates": [{"entity_ref": "bldg-aspen", "rank": 1, "score": 0.99}],
        },
        "u4": {"urgency": "routine", "safety_adjacent": False, "person_implicating": False},
        "u6": {
            "missing": ["which door"],
            "drafted_question": "Can you walk over and check the latch?",
        },
        "u7": {"issue_description": "A minor door latch check."},
        "u8": {"affected_entities": ["bldg-aspen"]},
    }

    def call(step, prompt, on_progress):
        on_progress()
        if on_step is not None:
            on_step(step)
        return {**common, **answers[step]}

    return call


def _fake_assignment() -> Assignment:
    return Assignment(
        owner_ref="seat-aspen-ops",
        backups=(),
        accepted_sla=timedelta(minutes=15),
        ack_deadline=FIXED_NOW + timedelta(minutes=5),
        rule_path=(("bldg-aspen", "routed_to", "seat-aspen-ops"),),
        release_id="meridian-ridge-graph/v0",
        reached=("bldg-aspen",),
        unknown_entities=(),
    )


def _fake_select_and_fill(conn, *, tenant_id, entities, urgency, harm_correction):
    kind = "correction" if harm_correction else "ordinary"
    band = urgency if urgency is not None else "unclassified"
    return Selection(
        release_id="notice-templates/v2",
        template_id=f"{kind}.{band}",
        slots={"place": "Aspen Hall"} if not harm_correction else {"campus": "Meridian Ridge"},
    )


class DistressFloor2581Contract(unittest.TestCase):
    """Kill-table witness for issue #2581 (overflow blindspot + compose TOCTOU)."""

    def test_waiting_overflow_alarm_engages_pipeline_and_walk_and_mid_pass_race(self):
        """Kill 1a: waiting anchored tripwire alarm in intake_overflow (overlay='none',
        intake_priority='normal') seals clarify_responder_only and floors walk to critical."""
        for mode in ("initial_overflow", "mid_pass_overflow", "door_busy_at_seal"):
            with self.subTest(mode=mode):
                overflow = [_overflow_alarm()] if mode == "initial_overflow" else []
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "none"}},
                    reports=[
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": "normal",
                        }
                    ],
                    overflow=overflow,
                )

                def on_step(step, _mode=mode, _conn=conn):
                    if step == "u6":
                        if _mode == "mid_pass_overflow":
                            _conn.overflow.append(_overflow_alarm())
                        elif _mode == "door_busy_at_seal":
                            _conn.door_busy = True

                route_spy = MagicMock(return_value=_fake_assignment())

                def fake_record_step(c, *, step, response, leaves, **kwargs):
                    return f"fictional-run-{step}", P.parse_response(step, response, leaves)

                with ExitStack() as stack:
                    stack.enter_context(patch.object(P, "_card_lease", return_value=nullcontext()))
                    stack.enter_context(
                        patch.object(P, "load_release", return_value={"access.entrance": True})
                    )
                    stack.enter_context(
                        patch.object(P, "campus_list", return_value=[("bldg-aspen", "Aspen Hall")])
                    )
                    stack.enter_context(patch.object(P, "spend_ceiling_reached", return_value=False))
                    stack.enter_context(patch.object(P, "record_step", side_effect=fake_record_step))
                    stack.enter_context(patch.object(walk, "route_card", route_spy))
                    walked = walk.understand_and_route(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=CARD_1,
                        call=_routine_call(on_step=on_step),
                        prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
                        input_refs=[f"report:{REPORT_1}"],
                        model_for=lambda step: ("fictional-model", "v1"),
                        taxonomy_release="issue-taxonomy/v0",
                        calendar_window="business_hours",
                        now=FIXED_NOW,
                        health=P.ProviderHealth(),
                        graph_release="meridian-ridge-graph/v0",
                    )

                pipeline_events = [
                    e["payload"]
                    for e in conn.staged
                    if e["literal"].startswith("understand.pipeline")
                ]
                self.assertEqual(len(pipeline_events), 1)
                self.assertIs(pipeline_events[0].get("clarify_responder_only"), True)
                self.assertEqual(walked["route"], "continue")
                self.assertEqual(walked["urgency"], "critical")
                self.assertIs(walked["safety_adjacent"], True)
                self.assertIs(walked.get("intake_distress"), True)
                route_spy.assert_called_once()
                self.assertEqual(route_spy.call_args.kwargs["urgency"], "critical")

    def test_route_card_honors_waiting_overflow_alarm_and_fails_tight_on_busy_door(self):
        """Kill 2: route_card() sees waiting overflow alarms AND fails tight when
        the web door advisory lock is busy, sealing intake_distress=True and
        firing on_distress()."""
        for mode in ("waiting_alarm", "door_busy"):
            with self.subTest(mode=mode):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "triaged", "overlay": "none"}},
                    reports=[
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": "normal",
                        }
                    ],
                    overflow=[_overflow_alarm()] if mode == "waiting_alarm" else [],
                    door_busy=(mode == "door_busy"),
                )
                seen_urgency = []
                distress_hook = []

                def fake_resolve(cur, *, urgency, **kw):
                    seen_urgency.append(urgency)
                    return _fake_assignment()

                commit_spy = MagicMock()
                with ExitStack() as stack:
                    stack.enter_context(patch.object(route_apply, "resolve", side_effect=fake_resolve))
                    stack.enter_context(
                        patch.object(route_apply, "_card_is_elevated", return_value=False)
                    )
                    stack.enter_context(patch.object(route_apply, "commit_action", commit_spy))
                    out = route_apply.route_card(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=CARD_1,
                        issue_class="access.entrance",
                        entities=["bldg-aspen"],
                        urgency="routine",
                        calendar_window="business_hours",
                        now=FIXED_NOW,
                        on_distress=lambda: distress_hook.append(True),
                    )

                self.assertIsInstance(out, Assignment)
                self.assertEqual(seen_urgency[-1], "critical")
                self.assertEqual(distress_hook, [True])
                commit_spy.assert_called_once()
                self.assertIs(commit_spy.call_args.args[4].get("intake_distress"), True)
                # Confirm non-blocking shared try-lock ran inside route_card()
                self.assertTrue(
                    any(
                        "pg_try_advisory_xact_lock_shared" in sql.lower()
                        for sql, _p in conn.executed
                    ),
                    "route_card must use non-blocking shared advisory try-lock",
                )

    def test_worker_card_intake_distress_and_route_ratified_see_waiting_overflow(self):
        """Kill 3: worker._card_intake_distress() and worker._route_ratified()
        honor waiting anchored tripwire alarms in spine.intake_overflow."""
        conn = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "triaged", "overlay": "none"}},
            reports=[
                {
                    "tenant_id": TENANT_A,
                    "card_id": CARD_1,
                    "report_id": REPORT_1,
                    "intake_priority": "normal",
                }
            ],
            overflow=[_overflow_alarm()],
        )
        self.assertTrue(worker._card_intake_distress(conn, TENANT_A, CARD_1))

        stale_claims = {
            "issue_class": "access.entrance",
            "entities": ["bldg-aspen"],
            "urgency": "routine",
            "safety_adjacent": False,
        }
        route_spy = MagicMock(return_value=_fake_assignment())
        draft_spy = MagicMock(return_value={"notice_id": NOTICE_1})
        with ExitStack() as stack:
            stack.enter_context(patch.object(worker, "_ratified_claims", return_value=stale_claims))
            stack.enter_context(patch.object(worker, "route_card", route_spy))
            stack.enter_context(patch.object(worker, "assess_and_draft", draft_spy))
            summary = worker._route_ratified(
                conn,
                tenant_id=TENANT_A,
                window_at=lambda _now: "business_hours",
                now=FIXED_NOW,
            )

        self.assertEqual(summary["failures"], [])
        self.assertEqual(route_spy.call_args.kwargs["urgency"], "critical")
        self.assertEqual(draft_spy.call_args.kwargs["urgency"], "critical")
        self.assertIs(draft_spy.call_args.kwargs["safety_adjacent"], True)

    def test_direct_compose_notice_floors_distress_under_for_share_before_template_select(self):
        """Kill 4: direct compose_notice() re-checks distress under FOR SHARE on
        spine.cards + _an_alarm_waits and floors urgency='critical' &
        safety_adjacent=True BEFORE select_and_fill() and INSERT."""
        distress_modes = (
            ("overlay_engaged", "engaged", "normal", [], False),
            ("overlay_contact_attempted", "contact_attempted", "normal", [], False),
            ("overlay_handoff_confirmed", "handoff_confirmed", "normal", [], False),
            ("tripwire_report", "none", "tripwire_lexicon", [], False),
            ("waiting_overflow_alarm", "none", "normal", [_overflow_alarm()], False),
            ("door_busy_fail_tight", "none", "normal", [], True),
        )
        for label, overlay, priority, overflow, busy in distress_modes:
            for caller_urgency in (None, "routine", "elevated", "urgent"):
                with self.subTest(mode=label, caller_urgency=caller_urgency):
                    conn = _FakeConn(
                        cards={(TENANT_A, CARD_1): {"base": "active", "overlay": overlay}},
                        reports=[
                            {
                                "tenant_id": TENANT_A,
                                "card_id": CARD_1,
                                "report_id": REPORT_1,
                                "intake_priority": priority,
                            }
                        ],
                        overflow=list(overflow),
                        snapshots=[
                            {
                                "tenant_id": TENANT_A,
                                "card_id": CARD_1,
                                "harm_correction": False,
                            }
                        ],
                        door_busy=busy,
                    )
                    seen_template_urgencies = []

                    def spy_select(c, *, tenant_id, entities, urgency, harm_correction):
                        seen_template_urgencies.append(urgency)
                        # Verify spine.cards was locked FOR SHARE before template selection
                        self.assertTrue(
                            any(
                                "select overlay from spine.cards" in sql.lower()
                                and "for share" in sql.lower()
                                for sql, _p in conn.executed
                            ),
                            "compose_notice must lock spine.cards FOR SHARE before select_and_fill",
                        )
                        return _fake_select_and_fill(
                            c,
                            tenant_id=tenant_id,
                            entities=entities,
                            urgency=urgency,
                            harm_correction=harm_correction,
                        )

                    with patch.object(notify_compose, "select_and_fill", side_effect=spy_select):
                        notice_id = notify_compose.compose_notice(
                            conn,
                            tenant_id=TENANT_A,
                            card_id=CARD_1,
                            audience_idx=0,
                            owner_ref="seat-aspen-ops",
                            entities=["bldg-aspen"],
                            urgency=caller_urgency,
                            safety_adjacent=False,
                        )

                    self.assertEqual(notice_id, NOTICE_1)
                    self.assertEqual(seen_template_urgencies[-1], "critical")
                    self.assertEqual(len(conn.notices), 1)
                    row = conn.notices[0]
                    self.assertEqual(row["urgency"], "critical")
                    self.assertIs(row["safety_adjacent"], True)
                    self.assertEqual(row["template_id"], "ordinary.critical")

    def test_assess_and_draft_closes_toctou_during_assess_and_before_compose(self):
        """Kill 5: concurrent overlay engagement or waiting overflow alarm arriving
        DURING _assess() OR strictly BETWEEN slot-0 seating and compose_notice()
        still persists urgency='critical', safety_adjacent=True, ordinary.critical."""
        scenarios = (
            ("overlay_during_assess", "during_assess", "overlay"),
            ("overflow_during_assess", "during_assess", "overflow"),
            ("overlay_between_seat_and_compose", "after_seat", "overlay"),
            ("overflow_between_seat_and_compose", "after_seat", "overflow"),
            ("door_busy_at_compose", "after_seat", "door_busy"),
        )
        for label, when, kind in scenarios:
            with self.subTest(scenario=label):
                mutated = {"done": False}

                def on_commit(c, _when=when, _kind=kind, _mut=mutated):
                    if _when == "after_seat" and not _mut["done"] and (TENANT_A, CARD_1, 0) in c.audiences:
                        _mut["done"] = True
                        if _kind == "overlay":
                            c.cards[(TENANT_A, CARD_1)]["overlay"] = "engaged"
                        elif _kind == "overflow":
                            c.overflow.append(_overflow_alarm())
                        elif _kind == "door_busy":
                            c.door_busy = True

                conn = _FakeConn(
                    cards={
                        (TENANT_A, CARD_1): {
                            "base": "active",
                            "protect": "impact_assessing",
                            "overlay": "none",
                        }
                    },
                    reports=[
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": "normal",
                        }
                    ],
                    snapshots=[
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_1,
                            "harm_correction": False,
                        }
                    ],
                    on_commit=on_commit,
                )

                def fake_assess(c, *, tenant_id, card_id, entities, now, **kw):
                    if when == "during_assess":
                        mutated["done"] = True
                        if kind == "overlay":
                            c.cards[(tenant_id, card_id)]["overlay"] = "engaged"
                        elif kind == "overflow":
                            c.overflow.append(_overflow_alarm(tenant_id=tenant_id))
                    return {
                        "snapshot_id": SNAPSHOT_1,
                        "audience": None,
                        "margin_expanded": False,
                        "recipient_count": 3,
                    }

                with ExitStack() as stack:
                    stack.enter_context(patch.object(notify_draft, "_assess", side_effect=fake_assess))
                    stack.enter_context(
                        patch.object(notify_compose, "select_and_fill", side_effect=_fake_select_and_fill)
                    )
                    out = notify_draft.assess_and_draft(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=CARD_1,
                        entities=["bldg-aspen"],
                        owner_ref="seat-aspen-ops",
                        now=FIXED_NOW,
                        urgency="routine",
                        safety_adjacent=False,
                    )

                self.assertTrue(mutated["done"])
                self.assertEqual(out["notice_id"], NOTICE_1)
                self.assertEqual(len(conn.notices), 1)
                row = conn.notices[0]
                self.assertEqual(row["urgency"], "critical")
                self.assertIs(row["safety_adjacent"], True)
                self.assertEqual(row["template_id"], "ordinary.critical")

    def test_harm_correction_confession_contract_preserved_on_distressed_card(self):
        """Kill 6: lawful harm_correction=True confession keeps human's 'urgent'
        urgency class on a distressed card (and URGENCY_FLOOR still refuses routine)."""
        conn = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "active", "overlay": "engaged"}},
            reports=[
                {
                    "tenant_id": TENANT_A,
                    "card_id": CARD_1,
                    "report_id": REPORT_1,
                    "intake_priority": "tripwire_lexicon",
                }
            ],
            overflow=[_overflow_alarm()],
            snapshots=[{"tenant_id": TENANT_A, "card_id": CARD_1, "harm_correction": True}],
            door_busy=True,
        )
        with patch.object(notify_compose, "select_and_fill", side_effect=_fake_select_and_fill):
            notice_id = notify_compose.compose_notice(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_1,
                audience_idx=1,
                owner_ref="dean-rivera@example.edu",
                entities=[],
                urgency="urgent",
                safety_adjacent=True,
                harm_correction=True,
            )
            with self.assertRaises(ValueError):
                notify_compose.compose_notice(
                    conn,
                    tenant_id=TENANT_A,
                    card_id=CARD_1,
                    audience_idx=1,
                    owner_ref="dean-rivera@example.edu",
                    entities=[],
                    urgency="routine",
                    safety_adjacent=True,
                    harm_correction=True,
                )

        self.assertEqual(notice_id, NOTICE_1)
        self.assertEqual(len(conn.notices), 1)
        self.assertEqual(conn.notices[0]["urgency"], "urgent")
        self.assertEqual(conn.notices[0]["template_id"], "correction.urgent")

    def test_negative_controls_non_alarm_overflow_and_other_tenant_never_false_floor(self):
        """Kill 7a: calm overflow rows, drained rows, un-anchored rows, other cards,
        and other tenants must NOT trigger false distress on ordinary cards."""
        cases = (
            ("empty_overflow", []),
            ("calm_priority_normal", [_overflow_alarm(priority="normal")]),
            ("drained_tripwire", [_overflow_alarm(drained_at=FIXED_NOW)]),
            ("unanchored_tripwire", [_overflow_alarm(anchored=False)]),
            ("other_card_report", [_overflow_alarm(report_id=REPORT_2)]),
            ("other_tenant_alarm", [_overflow_alarm(tenant_id=TENANT_B, report_id=REPORT_1)]),
        )
        for label, overflow in cases:
            with self.subTest(case=label):
                conn = _FakeConn(
                    cards={
                        (TENANT_A, CARD_1): {
                            "base": "active",
                            "protect": "impact_assessing",
                            "overlay": "none",
                        },
                        (TENANT_A, CARD_2): {"base": "active", "overlay": "none"},
                        (TENANT_B, CARD_1): {"base": "active", "overlay": "engaged"},
                    },
                    reports=[
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": "normal",
                        },
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_2,
                            "report_id": REPORT_2,
                            "intake_priority": "normal",
                        },
                        {
                            "tenant_id": TENANT_B,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": "tripwire_lexicon",
                        },
                    ],
                    overflow=overflow,
                    snapshots=[
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_1,
                            "harm_correction": False,
                        }
                    ],
                )
                self.assertFalse(worker._card_intake_distress(conn, TENANT_A, CARD_1))
                with patch.object(notify_compose, "select_and_fill", side_effect=_fake_select_and_fill):
                    notify_compose.compose_notice(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=CARD_1,
                        audience_idx=0,
                        owner_ref="seat-aspen-ops",
                        entities=["bldg-aspen"],
                        urgency="routine",
                        safety_adjacent=False,
                    )
                self.assertEqual(conn.notices[0]["urgency"], "routine")
                self.assertIs(conn.notices[0]["safety_adjacent"], False)
                self.assertEqual(conn.notices[0]["template_id"], "ordinary.routine")

    def test_single_canonical_distress_helper_and_route_never_imports_understand(self):
        """Kill 7b: route/apply.py and understand/pipeline.py share ONE helper
        without violating §5.2 ('AI never routes' — route never imports understand)."""
        self.assertIs(P._intake_distress_engaged, route_apply._intake_distress_engaged)
        tree = ast.parse(pathlib.Path(route_apply.__file__).read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.update(node.module.split("."))
        self.assertNotIn("understand", imported)

    def test_non_canonical_tenant_id_hashes_canonical_member_web_lock_key(self):
        """Attacker P1 finding: uppercase, braced `{...}`, and `urn:uuid:...`
        tenant_id spellings MUST hash the canonical lowercase `{tid}:member_web`
        advisory lock key in `_an_alarm_waits()`, failing tight when the web
        door holds the canonical lock across `compose_notice`, `assess_and_draft`,
        `route_card`, and `_seal_pipeline`."""
        self.assertNotEqual(TENANT_HEX.upper(), TENANT_HEX)
        canonical_lock = f"{TENANT_HEX}:member_web"
        spellings = (
            ("uppercase", TENANT_HEX.upper()),
            ("braced", f"{{{TENANT_HEX}}}"),
            ("hex32", TENANT_HEX.replace("-", "")),
            ("urn_uuid", f"urn:uuid:{TENANT_HEX}"),
        )

        for label, spelling in spellings:
            # (a) compose_notice
            with self.subTest(entry="compose_notice", spelling=label):
                conn = _FakeConn(
                    cards={(TENANT_HEX, CARD_1): {"base": "active", "overlay": "none"}},
                    reports=[
                        {
                            "tenant_id": TENANT_HEX,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": "normal",
                        }
                    ],
                    snapshots=[{"tenant_id": TENANT_HEX, "card_id": CARD_1, "harm_correction": False}],
                    locked_door_keys={canonical_lock},
                    session_tenant=TENANT_HEX,
                )
                with patch.object(notify_compose, "select_and_fill", side_effect=_fake_select_and_fill):
                    if label == "urn_uuid":
                        # #3231: compose_notice canonicalizes tenant_id via
                        # require_canonical_uuid and refuses non-PostgreSQL
                        # urn:uuid: spellings cleanly with ValueError.
                        with self.assertRaises(ValueError):
                            notify_compose.compose_notice(
                                conn,
                                tenant_id=spelling,
                                card_id=CARD_1,
                                audience_idx=0,
                                owner_ref="seat-aspen-ops",
                                entities=["bldg-aspen"],
                                urgency="routine",
                                safety_adjacent=False,
                            )
                        self.assertEqual(conn.notices, [])
                    else:
                        notify_compose.compose_notice(
                            conn,
                            tenant_id=spelling,
                            card_id=CARD_1,
                            audience_idx=0,
                            owner_ref="seat-aspen-ops",
                            entities=["bldg-aspen"],
                            urgency="routine",
                            safety_adjacent=False,
                        )
                        self.assertEqual(conn.notices[0]["urgency"], "critical")
                        self.assertIs(conn.notices[0]["safety_adjacent"], True)
                        self.assertEqual(conn.notices[0]["template_id"], "ordinary.critical")

            # (b) assess_and_draft
            with self.subTest(entry="assess_and_draft", spelling=label):
                conn = _FakeConn(
                    cards={
                        (TENANT_HEX, CARD_1): {
                            "base": "active",
                            "protect": "impact_assessing",
                            "overlay": "none",
                        }
                    },
                    reports=[
                        {
                            "tenant_id": TENANT_HEX,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": "normal",
                        }
                    ],
                    snapshots=[{"tenant_id": TENANT_HEX, "card_id": CARD_1, "harm_correction": False}],
                    locked_door_keys={canonical_lock},
                    session_tenant=TENANT_HEX,
                )
                fake_assess_out = {
                    "snapshot_id": SNAPSHOT_1,
                    "audience": None,
                    "margin_expanded": False,
                    "recipient_count": 2,
                }
                with ExitStack() as stack:
                    stack.enter_context(patch.object(notify_draft, "_assess", return_value=fake_assess_out))
                    stack.enter_context(
                        patch.object(notify_compose, "select_and_fill", side_effect=_fake_select_and_fill)
                    )
                    if label == "urn_uuid":
                        # #3451: tenancy._canonical / assert_session_tenant refuse
                        # non-PostgreSQL urn:uuid: spellings cleanly with ValueError.
                        with self.assertRaises(ValueError):
                            notify_draft.assess_and_draft(
                                conn,
                                tenant_id=spelling,
                                card_id=CARD_1,
                                entities=["bldg-aspen"],
                                owner_ref="seat-aspen-ops",
                                now=FIXED_NOW,
                                urgency="routine",
                                safety_adjacent=False,
                            )
                        self.assertEqual(conn.notices, [])
                    else:
                        notify_draft.assess_and_draft(
                            conn,
                            tenant_id=spelling,
                            card_id=CARD_1,
                            entities=["bldg-aspen"],
                            owner_ref="seat-aspen-ops",
                            now=FIXED_NOW,
                            urgency="routine",
                            safety_adjacent=False,
                        )
                        self.assertEqual(conn.notices[0]["urgency"], "critical")
                        self.assertIs(conn.notices[0]["safety_adjacent"], True)

            # (c) route_card
            with self.subTest(entry="route_card", spelling=label):
                conn = _FakeConn(
                    cards={(TENANT_HEX, CARD_1): {"base": "triaged", "overlay": "none"}},
                    reports=[
                        {
                            "tenant_id": TENANT_HEX,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": "normal",
                        }
                    ],
                    locked_door_keys={canonical_lock},
                    session_tenant=TENANT_HEX,
                )
                seen_urgency = []
                distress_cb = []
                commit_spy = MagicMock()
                with ExitStack() as stack:
                    stack.enter_context(
                        patch.object(
                            route_apply,
                            "resolve",
                            side_effect=lambda cur, *, urgency, **kw: (
                                seen_urgency.append(urgency) or _fake_assignment()
                            ),
                        )
                    )
                    stack.enter_context(
                        patch.object(route_apply, "_card_is_elevated", return_value=False)
                    )
                    stack.enter_context(patch.object(route_apply, "commit_action", commit_spy))
                    if label == "urn_uuid":
                        # #3451: tenancy._canonical / assert_session_tenant refuse
                        # non-PostgreSQL urn:uuid: spellings cleanly with ValueError.
                        with self.assertRaises(ValueError):
                            route_apply.route_card(
                                conn,
                                tenant_id=spelling,
                                card_id=CARD_1,
                                issue_class="access.entrance",
                                entities=["bldg-aspen"],
                                urgency="routine",
                                calendar_window="business_hours",
                                now=FIXED_NOW,
                                on_distress=lambda: distress_cb.append(True),
                            )
                        commit_spy.assert_not_called()
                    else:
                        route_apply.route_card(
                            conn,
                            tenant_id=spelling,
                            card_id=CARD_1,
                            issue_class="access.entrance",
                            entities=["bldg-aspen"],
                            urgency="routine",
                            calendar_window="business_hours",
                            now=FIXED_NOW,
                            on_distress=lambda: distress_cb.append(True),
                        )
                        self.assertEqual(seen_urgency[-1], "critical")
                        self.assertEqual(distress_cb, [True])
                        self.assertIs(commit_spy.call_args.args[4].get("intake_distress"), True)

            # (d) _seal_pipeline
            with self.subTest(entry="_seal_pipeline", spelling=label):
                conn = _FakeConn(
                    cards={(TENANT_HEX, CARD_1): {"base": "understanding", "overlay": "none"}},
                    reports=[
                        {
                            "tenant_id": TENANT_HEX,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": "normal",
                        }
                    ],
                    locked_door_keys={canonical_lock},
                    session_tenant=TENANT_HEX,
                )
                if label == "urn_uuid":
                    # #3451: tenancy._canonical refuses non-PostgreSQL urn:uuid:
                    # spellings cleanly with ValueError.
                    with self.assertRaises(ValueError):
                        P._seal_pipeline(
                            conn,
                            spelling,
                            CARD_1,
                            "understand.pipeline_completed",
                            [],
                            [],
                            gated=False,
                            route="continue",
                            clarify_responder_only=False,
                            has_drafted_question=True,
                        )
                    self.assertEqual(conn.staged, [])
                else:
                    sealed_distress = P._seal_pipeline(
                        conn,
                        spelling,
                        CARD_1,
                        "understand.pipeline_completed",
                        [],
                        [],
                        gated=False,
                        route="continue",
                        clarify_responder_only=False,
                        has_drafted_question=True,
                    )
                    self.assertIs(sealed_distress, True)
                    self.assertEqual(len(conn.staged), 1)
                    self.assertIs(conn.staged[0]["payload"].get("clarify_responder_only"), True)

    def test_route_card_runs_resolve_and_elevated_before_member_web_door_lock(self):
        """Side-Kick P1 (#842): on a calm card, `route_card()` runs `resolve()`
        and `_card_is_elevated()` BEFORE acquiring `pg_try_advisory_xact_lock_shared`
        on `member_web`; when a waiting alarm or busy door flips distress on the
        pre-commit check, it re-runs `resolve()` with `urgency='critical'` before
        committing."""
        # (a) Calm card: resolve + _card_is_elevated strictly precede member_web try-lock
        with self.subTest(case="calm_order"):
            conn = _FakeConn(
                cards={(TENANT_A, CARD_1): {"base": "triaged", "overlay": "none"}},
                reports=[
                    {
                        "tenant_id": TENANT_A,
                        "card_id": CARD_1,
                        "report_id": REPORT_1,
                        "intake_priority": "normal",
                    }
                ],
            )
            events: list[str] = []

            def spy_resolve(cur, *, urgency, **kw):
                self.assertFalse(
                    any("pg_try_advisory_xact_lock_shared" in s.lower() for s, _p in conn.executed),
                    "resolve() ran while member_web advisory lock was already acquired (#842)",
                )
                events.append(f"resolve:{urgency}")
                return _fake_assignment()

            def spy_elevated(c, tid, cid):
                self.assertFalse(
                    any("pg_try_advisory_xact_lock_shared" in s.lower() for s, _p in conn.executed),
                    "_card_is_elevated() ran while member_web advisory lock was already acquired (#842)",
                )
                events.append("elevated")
                return False

            def spy_commit(*args, **kw):
                self.assertTrue(
                    any("pg_try_advisory_xact_lock_shared" in s.lower() for s, _p in conn.executed),
                    "commit_action() must run AFTER member_web advisory try-lock",
                )
                events.append("commit")

            with ExitStack() as stack:
                stack.enter_context(patch.object(route_apply, "resolve", side_effect=spy_resolve))
                stack.enter_context(patch.object(route_apply, "_card_is_elevated", side_effect=spy_elevated))
                stack.enter_context(patch.object(route_apply, "commit_action", side_effect=spy_commit))
                route_apply.route_card(
                    conn,
                    tenant_id=TENANT_A,
                    card_id=CARD_1,
                    issue_class="access.entrance",
                    entities=["bldg-aspen"],
                    urgency="routine",
                    calendar_window="business_hours",
                    now=FIXED_NOW,
                )
            self.assertEqual(events, ["resolve:routine", "elevated", "commit"])

        # (b) Waiting alarm or busy door flips distress at pre-commit check -> re-resolves critical
        for mode in ("waiting_alarm", "door_busy"):
            with self.subTest(case=f"pre_commit_flip_{mode}"):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "triaged", "overlay": "none"}},
                    reports=[
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": "normal",
                        }
                    ],
                    overflow=[_overflow_alarm()] if mode == "waiting_alarm" else [],
                    door_busy=(mode == "door_busy"),
                )
                resolve_calls: list[tuple[str, bool]] = []
                commit_spy = MagicMock()
                distress_cb = []

                def spy_resolve(cur, *, urgency, **kw):
                    door_probed = any(
                        "pg_try_advisory_xact_lock_shared" in s.lower()
                        for s, _p in conn.executed
                    )
                    resolve_calls.append((urgency, door_probed))
                    return _fake_assignment()

                with ExitStack() as stack:
                    stack.enter_context(patch.object(route_apply, "resolve", side_effect=spy_resolve))
                    stack.enter_context(
                        patch.object(route_apply, "_card_is_elevated", return_value=False)
                    )
                    stack.enter_context(patch.object(route_apply, "commit_action", commit_spy))
                    route_apply.route_card(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=CARD_1,
                        issue_class="access.entrance",
                        entities=["bldg-aspen"],
                        urgency="routine",
                        calendar_window="business_hours",
                        now=FIXED_NOW,
                        on_distress=lambda: distress_cb.append(True),
                    )
                # First resolve ran BEFORE door lock with 'routine'; second ran AFTER with 'critical'
                self.assertEqual(resolve_calls, [("routine", False), ("critical", True)])
                self.assertEqual(distress_cb, [True])
                self.assertIs(commit_spy.call_args.args[4].get("intake_distress"), True)

    def test_compose_notice_runs_select_and_fill_before_member_web_door_lock(self):
        """Side-Kick P1 (#842): on a calm card, `compose_notice()` runs
        `select_and_fill()` BEFORE acquiring `pg_try_advisory_xact_lock_shared`
        on `member_web`; when a waiting alarm or busy door flips distress on the
        pre-insert check, it re-selects `ordinary.critical` before INSERT."""
        # (a) Calm card: select_and_fill strictly precedes member_web try-lock
        with self.subTest(case="calm_order"):
            conn = _FakeConn(
                cards={(TENANT_A, CARD_1): {"base": "active", "overlay": "none"}},
                reports=[
                    {
                        "tenant_id": TENANT_A,
                        "card_id": CARD_1,
                        "report_id": REPORT_1,
                        "intake_priority": "normal",
                    }
                ],
                snapshots=[{"tenant_id": TENANT_A, "card_id": CARD_1, "harm_correction": False}],
            )
            calls: list[tuple[str | None, bool]] = []

            def spy_select(c, *, tenant_id, entities, urgency, harm_correction):
                door_probed = any(
                    "pg_try_advisory_xact_lock_shared" in s.lower() for s, _p in conn.executed
                )
                calls.append((urgency, door_probed))
                return _fake_select_and_fill(
                    c,
                    tenant_id=tenant_id,
                    entities=entities,
                    urgency=urgency,
                    harm_correction=harm_correction,
                )

            with patch.object(notify_compose, "select_and_fill", side_effect=spy_select):
                notify_compose.compose_notice(
                    conn,
                    tenant_id=TENANT_A,
                    card_id=CARD_1,
                    audience_idx=0,
                    owner_ref="seat-aspen-ops",
                    entities=["bldg-aspen"],
                    urgency="routine",
                    safety_adjacent=False,
                )
            self.assertEqual(calls, [("routine", False)])
            self.assertTrue(
                any("pg_try_advisory_xact_lock_shared" in s.lower() for s, _p in conn.executed)
            )
            self.assertEqual(conn.notices[0]["urgency"], "routine")
            self.assertIs(conn.notices[0]["safety_adjacent"], False)

        # (b) Waiting alarm or busy door flips distress at pre-insert check -> re-selects critical
        for mode in ("waiting_alarm", "door_busy"):
            with self.subTest(case=f"pre_insert_flip_{mode}"):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "active", "overlay": "none"}},
                    reports=[
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": "normal",
                        }
                    ],
                    overflow=[_overflow_alarm()] if mode == "waiting_alarm" else [],
                    snapshots=[{"tenant_id": TENANT_A, "card_id": CARD_1, "harm_correction": False}],
                    door_busy=(mode == "door_busy"),
                )
                calls: list[tuple[str | None, bool]] = []

                def spy_select(c, *, tenant_id, entities, urgency, harm_correction):
                    door_probed = any(
                        "pg_try_advisory_xact_lock_shared" in s.lower()
                        for s, _p in conn.executed
                    )
                    calls.append((urgency, door_probed))
                    return _fake_select_and_fill(
                        c,
                        tenant_id=tenant_id,
                        entities=entities,
                        urgency=urgency,
                        harm_correction=harm_correction,
                    )

                with patch.object(notify_compose, "select_and_fill", side_effect=spy_select):
                    notify_compose.compose_notice(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=CARD_1,
                        audience_idx=0,
                        owner_ref="seat-aspen-ops",
                        entities=["bldg-aspen"],
                        urgency="routine",
                        safety_adjacent=False,
                    )
                self.assertEqual(calls, [("routine", False), ("critical", True)])
                self.assertEqual(conn.notices[0]["urgency"], "critical")
                self.assertIs(conn.notices[0]["safety_adjacent"], True)
                self.assertEqual(conn.notices[0]["template_id"], "ordinary.critical")

    def test_assess_and_draft_probes_member_web_door_lock_at_most_once(self):
        """Side-Kick P1 (#842): `assess_and_draft()` MUST NOT acquire `member_web`
        SHARED back-to-back in both Tx 2 (slot seating) and Tx 3 (`compose_notice`)."""
        cases = (
            ("calm", "none", "normal", [], False, 1, "routine", False),
            ("waiting_alarm", "none", "normal", [_overflow_alarm()], False, 1, "critical", True),
            ("door_busy", "none", "normal", [], True, 1, "critical", True),
            ("overlay_engaged", "engaged", "normal", [], False, 0, "critical", True),
        )
        for label, overlay, prio, overflow, busy, max_probes, exp_u, exp_sa in cases:
            with self.subTest(case=label):
                conn = _FakeConn(
                    cards={
                        (TENANT_A, CARD_1): {
                            "base": "active",
                            "protect": "impact_assessing",
                            "overlay": overlay,
                        }
                    },
                    reports=[
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": prio,
                        }
                    ],
                    overflow=list(overflow),
                    snapshots=[{"tenant_id": TENANT_A, "card_id": CARD_1, "harm_correction": False}],
                    door_busy=busy,
                )
                fake_assess_out = {
                    "snapshot_id": SNAPSHOT_1,
                    "audience": None,
                    "margin_expanded": False,
                    "recipient_count": 2,
                }
                with ExitStack() as stack:
                    stack.enter_context(patch.object(notify_draft, "_assess", return_value=fake_assess_out))
                    stack.enter_context(
                        patch.object(notify_compose, "select_and_fill", side_effect=_fake_select_and_fill)
                    )
                    notify_draft.assess_and_draft(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=CARD_1,
                        entities=["bldg-aspen"],
                        owner_ref="seat-aspen-ops",
                        now=FIXED_NOW,
                        urgency="routine",
                        safety_adjacent=False,
                    )
                door_probes = [
                    sql
                    for sql, _p in conn.executed
                    if "pg_try_advisory_xact_lock_shared" in sql.lower()
                ]
                self.assertEqual(
                    len(door_probes),
                    max_probes,
                    f"{label}: expected exactly {max_probes} member_web probe(s), got {len(door_probes)}",
                )
                self.assertEqual(conn.notices[0]["urgency"], exp_u)
                self.assertIs(conn.notices[0]["safety_adjacent"], exp_sa)

    def test_unlocked_intake_distress_is_single_atomic_sql_statement(self):
        """Side-Kick P2: unlocked `_intake_distress_engaged(..., lock=False)`
        executes ONE single atomic SQL statement (one PostgreSQL MVCC snapshot
        across cards, reports, and intake_overflow) to prevent a 3-statement
        READ COMMITTED tear during an atomic overflow drain."""
        cases = (
            ("ordinary", "none", "normal", [], False),
            ("engaged_overlay", "engaged", "normal", [], True),
            ("tripwire_report", "none", "tripwire_lexicon", [], True),
            ("waiting_overflow", "none", "normal", [_overflow_alarm()], True),
            ("calm_overflow", "none", "normal", [_overflow_alarm(priority="normal")], False),
        )
        for label, overlay, prio, overflow, expected in cases:
            with self.subTest(case=label):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": overlay}},
                    reports=[
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_1,
                            "report_id": REPORT_1,
                            "intake_priority": prio,
                        }
                    ],
                    overflow=list(overflow),
                )
                with conn.cursor() as cur:
                    got = route_apply._intake_distress_engaged(cur, TENANT_A, CARD_1, lock=False)
                self.assertIs(got, expected)
                self.assertEqual(
                    len(conn.executed),
                    1,
                    f"{label}: unlocked distress check executed {len(conn.executed)} statements "
                    f"(multi-statement READ COMMITTED tear hazard): {conn.executed!r}",
                )
                sql_low = conn.executed[0][0].lower()
                self.assertIn("spine.cards", sql_low)
                self.assertIn("spine.reports", sql_low)
                self.assertIn("spine.intake_overflow", sql_low)


if __name__ == "__main__":
    unittest.main()
