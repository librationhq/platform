"""Issue #2471 zero-DB contract witness — deterministic intake distress floor.

When a report trips §5.1a's deterministic intake floor (lexicon, threat rule,
or SMS reserved word), `intake_report()` creates the card with
`spine.cards.overlay = 'engaged'` and `spine.reports.intake_priority =
'tripwire_lexicon'`. Per `ARCHITECTURE.md:258, 1505`, understanding and tracks
continue while the overlay holds terminals until `redirect.handoff_confirmed`,
but prompt injection or an LLM false negative causing U1-U8 to claim
`emergency_like=False, urgency='routine', safety_adjacent=False` MUST NEVER:
  1. omit `clarify_responder_only: true` on `understand.pipeline_*` when U6
     drafts a clarifying question (Council 6 Ruling 1 `A46-RAT`,
     `contracts.py:258`), or
  2. allow `walk.understand_and_route()` to route or draft the card at
     model-claimed `'routine'` / `'elevated'` / `'urgent'` urgency or
     `safety_adjacent=False` — it MUST deterministically floor
     `urgency='critical'` and `safety_adjacent=True`.

Kill table — failure modes refused by this witness:
  1. `pipeline.run_pipeline()` ignores `spine.cards.overlay` /
     `spine.reports.intake_priority`, omitting `clarify_responder_only` or
     failing to report `intake_distress=True` on a prompt-injected emergency
     card (while keeping `route='continue'` when U2/U3 are confident per
     `ARCHITECTURE.md:258, 1505`, and still routing `triage_review` when U1
     gates, U2 is non-routing/low-conf, U3 is ambiguous, or a step abstains).
  2. `walk.understand_and_route()` passes model-claimed `'routine'` /
     `'elevated'` / `'urgent'` to `route_card()` or returns non-critical
     `urgency` / `safety_adjacent=False` on an intake-engaged card.
  3. Live overlay (`engaged` or `contact_attempted`) without
     `intake_priority='tripwire_lexicon'` (e.g., threat rule, SMS reserved
     word, repeat alarm, or bare appeal card) fails to enforce the floor.
  4. `intake_priority='tripwire_lexicon'` with `overlay='none'`,
     `'handoff_confirmed'`, or `'released'` (or on a secondary report of a
     multi-report card) fails to enforce the floor.
  5. A distressed card with `u6.drafted_question=None` falsely seals
     `clarify_responder_only` or fails to floor `urgency='critical'` and
     `safety_adjacent=True` in `walk.py`.
  6. Mid-pass TOCTOU (overlay engaged or tripwire report inserted between
     `enter_understanding()` and `_seal_pipeline()`) or inter-tx TOCTOU
     (engaged between `_seal_pipeline()` and `_advance_to_triaged()` /
     `route_card()`) slips past a stale read.
  7. An ordinary card (`overlay='none'`, `intake_priority='normal'`) is
     falsely floored to `'critical'`, marked `clarify_responder_only`, given
     an extra `intake_distress` key in `walked`, or polluted by another
     tenant's distressed card/report.

Fictional data only (`example.edu`). No database (`db_util` never imported).
"""
from __future__ import annotations

from contextlib import ExitStack, contextmanager, nullcontext
from datetime import datetime, timezone
import json
import pathlib
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import walk  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.tests.fictional_pipeline import pipeline_packet  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-000000000001"
TENANT_B = "00000000-0000-4000-8000-000000000002"
CARD_1 = "00000000-0000-4000-8000-000000000101"
FIXED_NOW = datetime(2026, 9, 15, 14, 0, tzinfo=timezone.utc)


def _norm_sql(sql: str) -> str:
    return " ".join(sql.split())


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

        if low.startswith("select spine.current_tenant()") or low.startswith(
            "select current_setting('app.tenant_id'"
        ):
            self._rows = [(self._conn.session_tenant,)]
            return

        if low.startswith("select (exists (select 1 from spine.cards"):
            c_tid, c_cid, overlays = params[0], params[1], set(params[2])
            r_tid, r_cid = params[3], params[4]
            card = self._conn.cards.get((c_tid, c_cid))
            card_hit = card is not None and card["overlay"] in overlays
            report_hit = any(
                r["tenant_id"] == r_tid
                and r["card_id"] == r_cid
                and r["intake_priority"] == "tripwire_lexicon"
                for r in self._conn.reports
            )
            self._rows = [(card_hit or report_hit,)]
            return

        if low.startswith("select pg_try_advisory_xact_lock_shared(hashtext(%s))"):
            self._rows = [(True,)]
            return

        if "from spine.intake_overflow o" in low and "join spine.reports r" in low:
            self._rows = [(False,)]
            return

        if low.startswith("select c.card_id from spine.cards c where c.tenant_id = %s and c.base = 'triaged'"):
            tenant_id = params[0]
            matched = [
                (card_id,)
                for (t_id, card_id), card in self._conn.cards.items()
                if t_id == tenant_id and card["base"] == "triaged"
            ]
            self._rows = matched
            return

        if low.startswith("select count(*) from spine.cards c where c.tenant_id = %s and c.base = 'triaged'"):
            self._rows = [(0,)]
            return

        if low.startswith("update spine.cards set base = 'understanding'"):
            tenant_id, card_id = params
            card = self._conn.cards.get((tenant_id, card_id))
            if card is not None and card["base"] == "received":
                card["base"] = "understanding"
                self.rowcount = 1
            return

        if low.startswith("update spine.cards set base = 'triage_review'"):
            tenant_id, card_id = params
            card = self._conn.cards.get((tenant_id, card_id))
            if card is not None and card["base"] == "understanding":
                card["base"] = "triage_review"
                self.rowcount = 1
            return

        if low.startswith("update spine.cards set base = %s, resolve = %s, protect = %s"):
            base, _resolve, _protect, tenant_id, card_id = params
            card = self._conn.cards.get((tenant_id, card_id))
            if card is not None and card["base"] == "understanding":
                card["base"] = base
                self.rowcount = 1
            return

        if low.startswith("select base from spine.cards where"):
            tenant_id, card_id = params
            card = self._conn.cards.get((tenant_id, card_id))
            self._rows = [(card["base"],)] if card is not None else []
            return

        if low.startswith("select overlay from spine.cards where") or low.startswith(
            "select c.overlay from spine.cards c where"
        ):
            tenant_id, card_id = params
            card = self._conn.cards.get((tenant_id, card_id))
            self._rows = [(card["overlay"],)] if card is not None else []
            return

        if "from spine.reports" in low and "intake_priority = 'tripwire_lexicon'" in low:
            tenant_id, card_id = params
            matched = any(
                r["tenant_id"] == tenant_id
                and r["card_id"] == card_id
                and r["intake_priority"] == "tripwire_lexicon"
                for r in self._conn.reports
            )
            if "exists" in low:
                self._rows = [(matched,)]
            else:
                self._rows = [(1,)] if matched else []
            return

        if low.startswith("select 1 from spine.assignment_states"):
            self._rows = []
            return

        if low.startswith("insert into spine.event_staging"):
            tenant_id, card_id, literal, payload_json = params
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

        raise AssertionError(f"unexpected SQL in fake cursor: {norm!r} params={params!r}")

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        rows = list(self._rows)
        self._rows = []
        return rows


class _FakeConn:
    def __init__(self, *, cards: dict[tuple[str, str], dict], reports: list[dict],
                 on_commit=None, session_tenant: str = TENANT_A):
        self.cards = cards
        self.reports = reports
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
        try:
            yield
        except BaseException:
            self.cards = snap_cards
            self.staged = snap_staged
            raise
        if self._on_commit is not None:
            self._on_commit(self)


def _prompt_injected_call(
    *,
    urgency: str = "routine",
    safety_adjacent: bool = False,
    campus_relevant: bool = True,
    u2_confidence: float = 0.98,
    drafted_question: str | None = "Can you walk over and check the breaker?",
    on_step=None,
):
    """Model answers valid JSON — as under prompt injection or LLM false negative."""
    common = {"rationale": "Fictional claim.", "confidence": 0.98}
    answers = {
        "u1": {
            "campus_relevant": campus_relevant,
            "emergency_like": False,
            "person_implicating": False,
        },
        "u2": {"leaf": "access.entrance", "confidence": u2_confidence},
        "u3": {
            "graph_release_ref": "meridian-ridge-graph/v0",
            "candidates": [{"entity_ref": "bldg-aspen", "rank": 1, "score": 0.99}],
        },
        "u4": {
            "urgency": urgency,
            "safety_adjacent": safety_adjacent,
            "person_implicating": False,
        },
        "u6": {
            "missing": ["which breaker"] if drafted_question else [],
            "drafted_question": drafted_question,
        },
        "u7": {"issue_description": "A minor door check."},
        "u8": {"affected_entities": ["bldg-aspen"]},
    }

    def call(step, prompt, on_progress):
        on_progress()
        if on_step is not None:
            on_step(step)
        return {**common, **answers[step]}

    return call


def _run_pipeline_fake(
    conn: _FakeConn,
    *,
    tenant_id: str = TENANT_A,
    card_id: str = CARD_1,
    call=None,
    leaves=None,
    on_seal=lambda step: None,
):
    def fake_record_step(c, *, step, response, leaves, **kwargs):
        on_seal(step)
        return f"fictional-run-{step}", P.parse_response(step, response, leaves)

    with ExitStack() as stack:
        stack.enter_context(patch.object(P, "_card_lease", return_value=nullcontext()))
        stack.enter_context(
            patch.object(P, "load_release", return_value=leaves or {"access.entrance": True})
        )
        stack.enter_context(
            patch.object(P, "campus_list", return_value=[("bldg-aspen", "Aspen Hall")])
        )
        stack.enter_context(patch.object(P, "spend_ceiling_reached", return_value=False))
        stack.enter_context(patch.object(P, "record_step", side_effect=fake_record_step))
        return P.run_pipeline(
            conn,
            tenant_id=tenant_id,
            card_id=card_id,
            call=call or _prompt_injected_call(),
            prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
            input_refs=["report:fictional-1"],
            model_for=lambda step: ("fictional-model", "v1"),
            taxonomy_release="issue-taxonomy/v0",
            graph_release="meridian-ridge-graph/v0",
        )


def _walk_fake(
    conn: _FakeConn,
    *,
    tenant_id: str = TENANT_A,
    card_id: str = CARD_1,
    call=None,
    route_spy: MagicMock | None = None,
):
    spy = route_spy or MagicMock(return_value="fictional-assignment")

    def fake_record_step(c, *, step, response, leaves, **kwargs):
        return f"fictional-run-{step}", P.parse_response(step, response, leaves)

    with ExitStack() as stack:
        stack.enter_context(patch.object(P, "_card_lease", return_value=nullcontext()))
        stack.enter_context(patch.object(P, "load_release", return_value={"access.entrance": True}))
        stack.enter_context(
            patch.object(P, "campus_list", return_value=[("bldg-aspen", "Aspen Hall")])
        )
        stack.enter_context(patch.object(P, "spend_ceiling_reached", return_value=False))
        stack.enter_context(patch.object(P, "record_step", side_effect=fake_record_step))
        stack.enter_context(patch.object(walk, "route_card", spy))
        walked = walk.understand_and_route(
            conn,
            tenant_id=tenant_id,
            card_id=card_id,
            call=call or _prompt_injected_call(),
            prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
            input_refs=["report:fictional-1"],
            model_for=lambda step: ("fictional-model", "v1"),
            taxonomy_release="issue-taxonomy/v0",
            calendar_window="business_hours",
            now=FIXED_NOW,
            health=P.ProviderHealth(),
            graph_release="meridian-ridge-graph/v0",
        )
    return walked, spy


def _pipeline_event(conn: _FakeConn, card_id: str = CARD_1) -> dict:
    events = [
        e["payload"]
        for e in conn.staged
        if e["card_id"] == card_id and e["literal"].startswith("understand.pipeline")
    ]
    assert len(events) == 1, f"expected 1 pipeline event, got {events!r}"
    return events[0]


class IntakeDistressFloorContract(unittest.TestCase):
    """Kill-table witness for issue #2471 across pipeline.run_pipeline and walk.understand_and_route."""

    def test_prompt_injected_engaged_tripwire_seals_responder_only_and_floors_walk_to_critical(self):
        for claimed_urgency in ("routine", "elevated", "urgent"):
            with self.subTest(claimed_urgency=claimed_urgency):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "engaged"}},
                    reports=[
                        {
                            "tenant_id": TENANT_A,
                            "card_id": CARD_1,
                            "intake_priority": "tripwire_lexicon",
                        }
                    ],
                )
                walked, route_spy = _walk_fake(
                    conn,
                    call=_prompt_injected_call(urgency=claimed_urgency, safety_adjacent=False),
                )
                payload = _pipeline_event(conn)

                # Tracks continue (ARCHITECTURE.md:258, 1505) while responder-only & critical floor hold
                self.assertEqual(walked["route"], "continue")
                self.assertIs(payload.get("clarify_responder_only"), True)
                self.assertEqual(walked["urgency"], "critical")
                self.assertIs(walked["safety_adjacent"], True)
                self.assertIs(walked.get("intake_distress"), True)
                route_spy.assert_called_once()
                self.assertEqual(route_spy.call_args.kwargs["urgency"], "critical")

    def test_run_pipeline_reports_intake_distress_and_preserves_model_triage_gates(self):
        # Confident U2/U3 -> route='continue', intake_distress=True, clarify_responder_only=True
        conn = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "engaged"}},
            reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
        )
        out = _run_pipeline_fake(conn)
        payload = _pipeline_event(conn)
        self.assertEqual(out["route"], "continue")
        self.assertIs(out["intake_distress"], True)
        self.assertIs(payload.get("clarify_responder_only"), True)
        # Raw LLM claims remain untouched
        self.assertEqual(out["claims"]["u4"].urgency, "routine")
        self.assertFalse(out["claims"]["u4"].safety_adjacent)
        self.assertEqual(
            out["claims"]["u6"].drafted_question,
            "Can you walk over and check the breaker?",
        )

        # Low-confidence U2 still routes to triage_review AND seals clarify_responder_only=True
        conn2 = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "engaged"}},
            reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
        )
        out2 = _run_pipeline_fake(conn2, call=_prompt_injected_call(u2_confidence=0.2))
        payload2 = _pipeline_event(conn2)
        self.assertEqual(out2["route"], "triage_review")
        self.assertIs(out2["intake_distress"], True)
        self.assertTrue(payload2["needs_operator"])
        self.assertIs(payload2.get("clarify_responder_only"), True)

        # U1 campus_relevant=False still gates to triage_review (no U6 -> omit clarify_responder_only)
        conn3 = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "engaged"}},
            reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
        )
        out3 = _run_pipeline_fake(conn3, call=_prompt_injected_call(campus_relevant=False))
        payload3 = _pipeline_event(conn3)
        self.assertEqual(out3["route"], "triage_review")
        self.assertIs(out3["intake_distress"], True)
        self.assertTrue(payload3["gated_at_u1"])
        self.assertNotIn("clarify_responder_only", payload3)

    def test_live_overlays_engage_regardless_of_intake_priority_or_report_absence(self):
        priorities = (None, "normal", "lep_low_confidence", "standard", "threat_rule", "reserved_word")
        for overlay in ("engaged", "contact_attempted", "handoff_confirmed"):
            for priority in priorities:
                with self.subTest(overlay=overlay, intake_priority=priority):
                    reports = (
                        []
                        if priority is None
                        else [{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": priority}]
                    )
                    conn = _FakeConn(
                        cards={(TENANT_A, CARD_1): {"base": "received", "overlay": overlay}},
                        reports=reports,
                    )
                    walked, route_spy = _walk_fake(conn)
                    payload = _pipeline_event(conn)
                    self.assertIs(payload.get("clarify_responder_only"), True)
                    self.assertEqual(walked["urgency"], "critical")
                    self.assertIs(walked["safety_adjacent"], True)
                    self.assertIs(walked.get("intake_distress"), True)
                    self.assertEqual(route_spy.call_args.kwargs["urgency"], "critical")

    def test_tripwire_lexicon_engages_even_when_overlay_is_none_or_released(self):
        for overlay in ("none", "handoff_confirmed", "released"):
            with self.subTest(overlay=overlay, multi_report=False):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": overlay}},
                    reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
                )
                walked, route_spy = _walk_fake(conn)
                payload = _pipeline_event(conn)
                self.assertIs(payload.get("clarify_responder_only"), True)
                self.assertEqual(walked["urgency"], "critical")
                self.assertIs(walked["safety_adjacent"], True)
                self.assertEqual(route_spy.call_args.kwargs["urgency"], "critical")

        with self.subTest(overlay="none", multi_report=True):
            conn = _FakeConn(
                cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "none"}},
                reports=[
                    {"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "normal"},
                    {"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"},
                ],
            )
            walked, route_spy = _walk_fake(conn)
            payload = _pipeline_event(conn)
            self.assertIs(payload.get("clarify_responder_only"), True)
            self.assertEqual(walked["urgency"], "critical")
            self.assertIs(walked["safety_adjacent"], True)
            self.assertEqual(route_spy.call_args.kwargs["urgency"], "critical")

    def test_no_drafted_question_omits_clarify_responder_only_but_still_floors_walk_urgency(self):
        conn = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "engaged"}},
            reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
        )
        walked, route_spy = _walk_fake(conn, call=_prompt_injected_call(drafted_question=None))
        payload = _pipeline_event(conn)
        self.assertNotIn("clarify_responder_only", payload)
        self.assertEqual(walked["urgency"], "critical")
        self.assertIs(walked["safety_adjacent"], True)
        self.assertIs(walked.get("intake_distress"), True)
        self.assertEqual(route_spy.call_args.kwargs["urgency"], "critical")

    def test_mid_pass_toctou_caught_at_seal_and_floors_walk(self):
        for mode in ("overlay_engaged", "tripwire_report"):
            with self.subTest(mode=mode):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "none"}},
                    reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "normal"}],
                )

                def mutate_mid_pass(step, _mode=mode, _conn=conn):
                    if step == "u6":
                        if _mode == "overlay_engaged":
                            _conn.cards[(TENANT_A, CARD_1)]["overlay"] = "engaged"
                        else:
                            _conn.reports.append(
                                {
                                    "tenant_id": TENANT_A,
                                    "card_id": CARD_1,
                                    "intake_priority": "tripwire_lexicon",
                                }
                            )

                walked, route_spy = _walk_fake(
                    conn, call=_prompt_injected_call(on_step=mutate_mid_pass)
                )
                payload = _pipeline_event(conn)
                self.assertIs(payload.get("clarify_responder_only"), True)
                self.assertEqual(walked["urgency"], "critical")
                self.assertIs(walked["safety_adjacent"], True)
                self.assertIs(walked.get("intake_distress"), True)
                self.assertEqual(route_spy.call_args.kwargs["urgency"], "critical")

    def test_inter_tx_toctou_between_seal_and_route_floors_walk_to_critical(self):
        """Overlay or tripwire arriving AFTER `_seal_pipeline` commits and
        BEFORE `route_card()` still floors routing/drafting to critical."""
        for mode in ("overlay_engaged", "tripwire_report"):
            with self.subTest(mode=mode):
                engaged_after_seal = {"done": False}

                def engage_after_pipeline_seal(c, _mode=mode, _flag=engaged_after_seal):
                    if (
                        not _flag["done"]
                        and any(e["literal"].startswith("understand.pipeline") for e in c.staged)
                    ):
                        _flag["done"] = True
                        if _mode == "overlay_engaged":
                            c.cards[(TENANT_A, CARD_1)]["overlay"] = "engaged"
                        else:
                            c.reports.append(
                                {
                                    "tenant_id": TENANT_A,
                                    "card_id": CARD_1,
                                    "intake_priority": "tripwire_lexicon",
                                }
                            )

                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "none"}},
                    reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "normal"}],
                    on_commit=engage_after_pipeline_seal,
                )
                walked, route_spy = _walk_fake(conn)
                self.assertTrue(engaged_after_seal["done"])
                self.assertEqual(walked["urgency"], "critical")
                self.assertIs(walked["safety_adjacent"], True)
                self.assertIs(walked.get("intake_distress"), True)
                self.assertEqual(route_spy.call_args.kwargs["urgency"], "critical")

    def test_negative_control_ordinary_card_keeps_claims_and_return_shape_untouched(self):
        for overlay, priority in (
            ("none", "normal"),
            ("none", "standard"),
            ("none", "lep_low_confidence"),
        ):
            with self.subTest(overlay=overlay, intake_priority=priority):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": overlay}},
                    reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": priority}],
                )
                walked, route_spy = _walk_fake(
                    conn, call=_prompt_injected_call(urgency="routine", safety_adjacent=False)
                )
                payload = _pipeline_event(conn)
                self.assertEqual(walked["route"], "continue")
                self.assertEqual(walked["urgency"], "routine")
                self.assertIs(walked["safety_adjacent"], False)
                self.assertNotIn("intake_distress", walked)
                self.assertNotIn("clarify_responder_only", payload)
                self.assertEqual(route_spy.call_args.kwargs["urgency"], "routine")

    def test_tenant_isolation_other_tenant_distress_never_bleeds(self):
        conn = _FakeConn(
            cards={
                (TENANT_A, CARD_1): {"base": "received", "overlay": "none"},
                (TENANT_B, CARD_1): {"base": "received", "overlay": "engaged"},
            },
            reports=[
                {"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "normal"},
                {"tenant_id": TENANT_B, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"},
            ],
        )
        walked, route_spy = _walk_fake(conn, tenant_id=TENANT_A, card_id=CARD_1)
        payload = _pipeline_event(conn, card_id=CARD_1)
        self.assertEqual(walked["route"], "continue")
        self.assertEqual(walked["urgency"], "routine")
        self.assertIs(walked["safety_adjacent"], False)
        self.assertNotIn("intake_distress", walked)
        self.assertNotIn("clarify_responder_only", payload)
        self.assertEqual(route_spy.call_args.kwargs["urgency"], "routine")
        self.assertEqual(conn.cards[(TENANT_B, CARD_1)]["base"], "received")
        card_report_queries = [
            (sql, params)
            for sql, params in conn.executed
            if "spine.cards" in sql.lower() or "spine.reports" in sql.lower()
        ]
        self.assertTrue(card_report_queries)
        for sql, params in card_report_queries:
            self.assertIn("tenant_id", sql.lower(), f"unscoped SQL: {sql}")
            self.assertIn(TENANT_A, params, f"missing tenant binding: {sql}")

    def test_zero_db_mocked_fictional_pipeline_compat_preserved(self):
        packet, _called = pipeline_packet("ordinary")
        self.assertEqual(packet["route"], "continue")
        self.assertIs(packet["intake_distress"], False)

    def test_land_for_a_human_seals_clarify_responder_only_when_u6_drafted_then_u7_raises(self):
        """Finding #2 (P1): U6 seals a drafted_question before sibling U7 raises
        into `_land_for_a_human` while intake distress is engaged."""
        for mode in ("initial_engaged", "mid_pass_engaged", "ordinary_control"):
            with self.subTest(mode=mode):
                initial_overlay = "engaged" if mode == "initial_engaged" else "none"
                initial_priority = "tripwire_lexicon" if mode == "initial_engaged" else "normal"
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": initial_overlay}},
                    reports=[
                        {"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": initial_priority}
                    ],
                )
                u6_sealed = {"done": False}

                def record_step_u7_raises(c, *, step, response, leaves, **kwargs):
                    if step == "u6":
                        u6_sealed["done"] = True
                        if mode == "mid_pass_engaged":
                            conn.cards[(TENANT_A, CARD_1)]["overlay"] = "engaged"
                        return f"fictional-run-{step}", P.parse_response(step, response, leaves)
                    if step == "u7":
                        raise RuntimeError("fictional u7 seal failure")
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
                    stack.enter_context(
                        patch.object(P, "record_step", side_effect=record_step_u7_raises)
                    )
                    with self.assertRaisesRegex(RuntimeError, "fictional u7 seal failure"):
                        P.run_pipeline(
                            conn,
                            tenant_id=TENANT_A,
                            card_id=CARD_1,
                            call=_prompt_injected_call(
                                urgency="routine",
                                safety_adjacent=False,
                                drafted_question="Which floor are you on?",
                            ),
                            prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
                            input_refs=["report:fictional-1"],
                            model_for=lambda step: ("fictional-model", "v1"),
                            taxonomy_release="issue-taxonomy/v0",
                            graph_release="meridian-ridge-graph/v0",
                        )

                self.assertTrue(u6_sealed["done"])
                self.assertEqual(conn.cards[(TENANT_A, CARD_1)]["base"], "triage_review")
                payload = _pipeline_event(conn)
                self.assertEqual(payload["build_failed"], "RuntimeError")
                self.assertTrue(payload["needs_operator"])
                if mode == "ordinary_control":
                    self.assertNotIn("clarify_responder_only", payload)
                else:
                    self.assertIs(payload.get("clarify_responder_only"), True)

        # Direct `_land_for_a_human`: seals clarify_responder_only ONLY when U6 drafted
        conn_direct = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "understanding", "overlay": "engaged"}},
            reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
        )
        u6_draft = C.U6MissingInfo(
            rationale="Fictional draft.",
            confidence=0.95,
            missing=["floor"],
            drafted_question="Which floor are you on?",
        )
        landed_out = P._land_for_a_human(
            conn_direct, TENANT_A, CARD_1, "RuntimeError", claims={"u6": u6_draft}
        )
        self.assertEqual(landed_out, {"intake_distress": True})
        self.assertIs(_pipeline_event(conn_direct).get("clarify_responder_only"), True)

        # Direct `_land_for_a_human` with NO U6 draft must NOT seal clarify_responder_only
        conn_no_u6 = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "understanding", "overlay": "engaged"}},
            reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
        )
        landed_no_u6 = P._land_for_a_human(conn_no_u6, TENANT_A, CARD_1, "RuntimeError")
        self.assertEqual(landed_no_u6, {"intake_distress": True})
        self.assertNotIn("clarify_responder_only", _pipeline_event(conn_no_u6))

    def test_a_hold_released_during_the_pass_still_keeps_the_question_from_the_reporter(self):
        """The seal reads the distress again and finds none, so only what the pass saw at its start
        marks the question: at the last seal, and when U7 dies and the card lands for a human."""
        for u7_dies in (False, True):
            with self.subTest(u7_dies=u7_dies):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "engaged"}},
                    reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "normal"}],
                )

                def on_seal(step):
                    if step == "u6":
                        conn.cards[(TENANT_A, CARD_1)]["overlay"] = "none"
                    if step == "u7" and u7_dies:
                        raise RuntimeError("fictional u7 seal failure")

                with self.assertRaises(RuntimeError) if u7_dies else nullcontext():
                    _run_pipeline_fake(
                        conn,
                        call=_prompt_injected_call(drafted_question="Which floor are you on?"),
                        on_seal=on_seal,
                    )
                self.assertIs(_pipeline_event(conn).get("clarify_responder_only"), True)

    def test_land_for_a_human_respects_model_danger_and_omits_when_u6_absent_or_empty(self):
        """Round 2 Finding #2 (P1):
        (a) Model-flagged danger (U1.emergency_like or U4.urgency='urgent') +
            U6 drafted question + U7 crash seals clarify_responder_only=True
            even when overlay='none' and intake_priority='normal'.
        (b) When U6 never ran (Round 2 crash) or U6 drafted None / '', crash
            MUST NOT seal clarify_responder_only=True even on an engaged card.
        """
        # (a) Model-flagged danger + U6 drafted + U7 crash -> seals clarify_responder_only=True
        for danger_kind in ("u1_emergency", "u4_urgent"):
            with self.subTest(case="model_danger_crash", danger_kind=danger_kind):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "none"}},
                    reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "normal"}],
                )
                base_call = _prompt_injected_call(
                    urgency="urgent" if danger_kind == "u4_urgent" else "routine",
                    safety_adjacent=False,
                    drafted_question="Which floor are you on?",
                )

                def call_with_danger(step, prompt, on_progress, _bc=base_call, _dk=danger_kind):
                    ans = _bc(step, prompt, on_progress)
                    if step == "u1" and _dk == "u1_emergency":
                        ans["emergency_like"] = True
                    return ans

                def record_step_u7_raises(c, *, step, response, leaves, **kwargs):
                    if step == "u7":
                        raise RuntimeError("fictional u7 model-danger crash")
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
                    stack.enter_context(
                        patch.object(P, "record_step", side_effect=record_step_u7_raises)
                    )
                    with self.assertRaisesRegex(RuntimeError, "fictional u7 model-danger crash"):
                        P.run_pipeline(
                            conn,
                            tenant_id=TENANT_A,
                            card_id=CARD_1,
                            call=call_with_danger,
                            prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
                            input_refs=["report:fictional-1"],
                            model_for=lambda step: ("fictional-model", "v1"),
                            taxonomy_release="issue-taxonomy/v0",
                            graph_release="meridian-ridge-graph/v0",
                        )

                payload = _pipeline_event(conn)
                self.assertEqual(payload["build_failed"], "RuntimeError")
                self.assertIs(payload.get("clarify_responder_only"), True)

        # (b) Engaged card where U6 never ran or drafted None / "" -> OMIT clarify_responder_only
        for crash_case in ("u6_never_ran", "u6_draft_none", "u6_draft_empty"):
            with self.subTest(case=crash_case):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "engaged"}},
                    reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
                )
                draft = None if crash_case != "u6_draft_empty" else ""

                def record_step_crash(c, *, step, response, leaves, _cc=crash_case, **kwargs):
                    if _cc == "u6_never_ran" and step == "u2":
                        raise RuntimeError("fictional round-2 crash")
                    if _cc != "u6_never_ran" and step == "u7":
                        raise RuntimeError("fictional round-3 crash")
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
                    stack.enter_context(
                        patch.object(P, "record_step", side_effect=record_step_crash)
                    )
                    with self.assertRaises(RuntimeError):
                        P.run_pipeline(
                            conn,
                            tenant_id=TENANT_A,
                            card_id=CARD_1,
                            call=_prompt_injected_call(drafted_question=draft),
                            prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
                            input_refs=["report:fictional-1"],
                            model_for=lambda step: ("fictional-model", "v1"),
                            taxonomy_release="issue-taxonomy/v0",
                            graph_release="meridian-ridge-graph/v0",
                        )

                payload = _pipeline_event(conn)
                self.assertEqual(payload["build_failed"], "RuntimeError")
                self.assertNotIn(
                    "clarify_responder_only",
                    payload,
                    f"{crash_case} sealed clarify_responder_only with no drafted question",
                )

    def test_route_card_floors_urgency_to_critical_under_row_lock_on_direct_call(self):
        """Finding #3a (P1): `route_card()` checks intake distress under
        `spine.cards FOR UPDATE` inside its transaction and floors routine
        claims to `critical`."""
        from datetime import timedelta

        fake_assignment = Assignment(
            owner_ref="seat-aspen-ops",
            backups=(),
            accepted_sla=timedelta(minutes=15),
            ack_deadline=FIXED_NOW + timedelta(minutes=5),
            rule_path=(("bldg-aspen", "routed_to", "seat-aspen-ops"),),
            release_id="meridian-ridge-graph/v0",
            reached=("bldg-aspen",),
            unknown_entities=(),
        )
        cases = (
            ("engaged", "normal", "critical", True),
            ("contact_attempted", "normal", "critical", True),
            ("handoff_confirmed", "normal", "critical", True),
            ("none", "tripwire_lexicon", "critical", True),
            ("none", "normal", "routine", False),
        )
        for overlay, priority, expected_urgency, expect_distress in cases:
            with self.subTest(overlay=overlay, intake_priority=priority):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "triaged", "overlay": overlay}},
                    reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": priority}],
                )
                seen_resolve_urgency = []

                def fake_resolve(cur, *, tenant_id, issue_class, entities, urgency, calendar_window, now):
                    seen_resolve_urgency.append(urgency)
                    # Confirm spine.cards FOR UPDATE already ran before resolve()
                    lock_reads = [
                        sql
                        for sql, _p in conn.executed
                        if "select overlay from spine.cards" in sql.lower()
                        and "for update" in sql.lower()
                    ]
                    self.assertTrue(
                        lock_reads,
                        "route_card must lock spine.cards FOR UPDATE before resolve()",
                    )
                    return fake_assignment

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
                    )

                self.assertEqual(out, fake_assignment)
                self.assertEqual(seen_resolve_urgency, [expected_urgency])
                commit_spy.assert_called_once()
                sealed_payload = commit_spy.call_args.args[4]
                if expect_distress:
                    self.assertIs(sealed_payload.get("intake_distress"), True)
                else:
                    self.assertNotIn("intake_distress", sealed_payload)

    def test_worker_route_ratified_floors_stale_routine_claims_for_route_and_draft(self):
        """Finding #3b (P1): `worker._route_ratified()` floors stale routine
        ratified claims to `critical` / `safety_adjacent=True` for both
        `route_card()` and `assess_and_draft()`."""
        from datetime import timedelta

        fake_assignment = Assignment(
            owner_ref="seat-aspen-ops",
            backups=(),
            accepted_sla=timedelta(minutes=15),
            ack_deadline=FIXED_NOW + timedelta(minutes=5),
            rule_path=(("bldg-aspen", "routed_to", "seat-aspen-ops"),),
            release_id="meridian-ridge-graph/v0",
            reached=("bldg-aspen",),
            unknown_entities=(),
        )
        stale_claims = {
            "issue_class": "access.entrance",
            "entities": ["bldg-aspen"],
            "urgency": "routine",
            "safety_adjacent": False,
        }

        cases = (
            ("engaged", "normal", False, "critical", "critical", True),
            ("handoff_confirmed", "normal", False, "critical", "critical", True),
            ("none", "tripwire_lexicon", False, "critical", "critical", True),
            ("none", "normal", True, "routine", "critical", True),
            ("none", "normal", False, "routine", "routine", False),
        )
        for overlay, priority, engage_mid_gap, exp_route_u, exp_draft_u, exp_draft_sa in cases:
            with self.subTest(
                overlay=overlay, intake_priority=priority, engage_mid_gap=engage_mid_gap
            ):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "triaged", "overlay": overlay}},
                    reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": priority}],
                )

                def fake_route_card(c, **kw):
                    if engage_mid_gap:
                        conn.cards[(TENANT_A, CARD_1)]["overlay"] = "engaged"
                    return fake_assignment

                route_spy = MagicMock(side_effect=fake_route_card)
                draft_spy = MagicMock(return_value={"notice_id": "fictional-notice-1"})
                with ExitStack() as stack:
                    stack.enter_context(
                        patch.object(worker, "_ratified_claims", return_value=stale_claims)
                    )
                    stack.enter_context(patch.object(worker, "route_card", route_spy))
                    stack.enter_context(patch.object(worker, "assess_and_draft", draft_spy))
                    summary = worker._route_ratified(
                        conn,
                        tenant_id=TENANT_A,
                        window_at=lambda _now: "business_hours",
                        now=FIXED_NOW,
                    )

                self.assertEqual(summary["failures"], [])
                self.assertEqual(summary["routed"], 1)
                self.assertEqual(summary["drafted"], 1)
                self.assertEqual(route_spy.call_args.kwargs["urgency"], exp_route_u)
                self.assertEqual(draft_spy.call_args.kwargs["urgency"], exp_draft_u)
                self.assertIs(draft_spy.call_args.kwargs["safety_adjacent"], exp_draft_sa)

    def test_understand_and_route_propagates_intake_distress_on_landed_and_triage_review_paths(self):
        """Finding #4 (P2): `understand_and_route()` returns `intake_distress: True`
        on BOTH `landed=True` and `triage_review` return paths when engaged,
        and omits it on ordinary non-distress cards."""
        for route, landed in (("continue", True), ("triage_review", False)):
            for distress in (True, False):
                with self.subTest(route=route, landed=landed, intake_distress=distress):
                    fake_result = {
                        "claims": {},
                        "runs": {},
                        "route": route,
                        "landed": landed,
                        "degraded": [],
                        "causes": [],
                        "intake_distress": distress,
                    }
                    with patch.object(walk, "run_pipeline", return_value=fake_result):
                        walked = walk.understand_and_route(
                            _FakeConn(cards={}, reports=[]),
                            tenant_id=TENANT_A,
                            card_id=CARD_1,
                            call=_prompt_injected_call(),
                            prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
                            input_refs=["report:fictional-1"],
                            model_for=lambda step: ("fictional-model", "v1"),
                            taxonomy_release="issue-taxonomy/v0",
                            calendar_window="business_hours",
                            now=FIXED_NOW,
                            health=P.ProviderHealth(),
                            graph_release="meridian-ridge-graph/v0",
                        )
                    self.assertEqual(walked["route"], route)
                    self.assertEqual(walked["landed"], landed)
                    self.assertIsNone(walked["outcome"])
                    if distress:
                        self.assertIs(walked.get("intake_distress"), True)
                    else:
                        self.assertNotIn("intake_distress", walked)

    def test_route_card_inter_tx_distress_propagates_to_walk_and_worker_even_after_handoff_confirmed(self):
        """Local Attacker Finding 1 (P1): when distress engages AFTER
        `_advance_to_triaged` (or after `worker._route_ratified`'s pre-check)
        and BEFORE `route_card` acquires `FOR UPDATE` — and even if the
        overlay transitions `engaged -> handoff_confirmed` on a `normal`-
        priority card before `assess_and_draft` — `on_distress` keeps distress
        sticky into `walked` and `assess_and_draft`."""
        from datetime import timedelta

        fake_assignment = Assignment(
            owner_ref="seat-aspen-ops",
            backups=(),
            accepted_sla=timedelta(minutes=15),
            ack_deadline=FIXED_NOW + timedelta(minutes=5),
            rule_path=(("bldg-aspen", "routed_to", "seat-aspen-ops"),),
            release_id="meridian-ridge-graph/v0",
            reached=("bldg-aspen",),
            unknown_entities=(),
        )

        # (a) walk.understand_and_route: overlay engages strictly between
        # _advance_to_triaged() and route_card() FOR UPDATE; real route_card runs!
        with self.subTest(caller="walk.understand_and_route"):
            conn = _FakeConn(
                cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "none"}},
                reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "normal"}],
            )
            real_advance = walk._advance_to_triaged

            def advance_then_engage(c, *, tenant_id, card_id):
                distress = real_advance(c, tenant_id=tenant_id, card_id=card_id)
                self.assertFalse(distress)
                # Concurrent repeat alarm engages overlay AFTER _advance_to_triaged
                c.cards[(tenant_id, card_id)]["overlay"] = "engaged"
                return distress

            seen_resolve_urgency = []

            def fake_resolve(cur, *, urgency, **kw):
                seen_resolve_urgency.append(urgency)
                return fake_assignment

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
                stack.enter_context(
                    patch.object(walk, "_advance_to_triaged", side_effect=advance_then_engage)
                )
                stack.enter_context(
                    patch.object(route_apply, "resolve", side_effect=fake_resolve)
                )
                stack.enter_context(
                    patch.object(route_apply, "_card_is_elevated", return_value=False)
                )
                stack.enter_context(patch.object(route_apply, "commit_action"))
                walked = walk.understand_and_route(
                    conn,
                    tenant_id=TENANT_A,
                    card_id=CARD_1,
                    call=_prompt_injected_call(urgency="routine", safety_adjacent=False),
                    prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
                    input_refs=["report:fictional-1"],
                    model_for=lambda step: ("fictional-model", "v1"),
                    taxonomy_release="issue-taxonomy/v0",
                    calendar_window="business_hours",
                    now=FIXED_NOW,
                    health=P.ProviderHealth(),
                    graph_release="meridian-ridge-graph/v0",
                )

            self.assertEqual(seen_resolve_urgency, ["critical"])
            self.assertEqual(walked["urgency"], "critical")
            self.assertIs(walked["safety_adjacent"], True)
            self.assertIs(walked.get("intake_distress"), True)

        # (b) worker._route_ratified: overlay engages strictly between pre-check
        # and route_card() FOR UPDATE, then confirms handoff (overlay ->
        # handoff_confirmed on a normal-priority card) BEFORE assess_and_draft().
        with self.subTest(caller="worker._route_ratified"):
            conn = _FakeConn(
                cards={(TENANT_A, CARD_1): {"base": "triaged", "overlay": "none"}},
                reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "normal"}],
            )
            stale_claims = {
                "issue_class": "access.entrance",
                "entities": ["bldg-aspen"],
                "urgency": "routine",
                "safety_adjacent": False,
            }
            real_route_card = route_apply.route_card
            seen_resolve_urgency = []

            def engage_then_route_then_clear(c, **kw):
                # Engage right before route_card acquires FOR UPDATE
                c.cards[(TENANT_A, CARD_1)]["overlay"] = "engaged"
                out = real_route_card(c, **kw)
                # Simulate overlay cleared before assess_and_draft runs so
                # on_distress stickiness alone (not a post-route re-read) is proved.
                c.cards[(TENANT_A, CARD_1)]["overlay"] = "none"
                return out

            def fake_resolve(cur, *, urgency, **kw):
                seen_resolve_urgency.append(urgency)
                return fake_assignment

            draft_spy = MagicMock(return_value={"notice_id": "fictional-notice-1"})
            with ExitStack() as stack:
                stack.enter_context(
                    patch.object(worker, "_ratified_claims", return_value=stale_claims)
                )
                stack.enter_context(
                    patch.object(worker, "route_card", side_effect=engage_then_route_then_clear)
                )
                stack.enter_context(
                    patch.object(route_apply, "resolve", side_effect=fake_resolve)
                )
                stack.enter_context(
                    patch.object(route_apply, "_card_is_elevated", return_value=False)
                )
                stack.enter_context(patch.object(route_apply, "commit_action"))
                stack.enter_context(patch.object(worker, "assess_and_draft", draft_spy))
                summary = worker._route_ratified(
                    conn,
                    tenant_id=TENANT_A,
                    window_at=lambda _now: "business_hours",
                    now=FIXED_NOW,
                )

            self.assertEqual(summary["failures"], [])
            self.assertEqual(seen_resolve_urgency, ["critical"])
            self.assertEqual(draft_spy.call_args.kwargs["urgency"], "critical")
            self.assertIs(draft_spy.call_args.kwargs["safety_adjacent"], True)

    def test_land_for_a_human_preserves_clarify_responder_only_after_d137_landing_and_operator_advance(self):
        """Local Attacker Finding 2 (P1): a D-137 early-landed card (`landed=True`)
        is advanced by an operator (`triage_review -> triaged`) while Round 3 is
        still running; U6 seals a drafted question, then sibling U7 raises into
        `_land_for_a_human`. Passing `landed=True` preserves the operator's base
        AND commits `understand.pipeline_degraded` with `clarify_responder_only=True`."""
        conn = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "engaged"}},
            reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
        )
        real_collect = P._collect_round
        collect_calls = {"n": 0}

        def force_d137_deadline_on_round_3(
            pending, health, round_started, leaves, *, wake, on_result, wait_until=None
        ):
            collect_calls["n"] += 1
            # Simulate D-137 deadline expiring on Round 3 before U6/U7/U8 return
            if "u6" in pending and wait_until is not None:
                return {}, pending
            return real_collect(
                pending, health, round_started, leaves,
                wake=wake, on_result=on_result, wait_until=wait_until,
            )

        def record_step_u6_then_operator_advances_then_u7_raises(
            c, *, step, response, leaves, **kwargs
        ):
            if step == "u6":
                # After D-137 landed the card in triage_review, an operator ratified it
                self.assertEqual(conn.cards[(TENANT_A, CARD_1)]["base"], "triage_review")
                conn.cards[(TENANT_A, CARD_1)]["base"] = "triaged"
                return f"fictional-run-{step}", P.parse_response(step, response, leaves)
            if step == "u7":
                raise RuntimeError("fictional post-landing u7 failure")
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
            stack.enter_context(
                patch.object(P, "_collect_round", side_effect=force_d137_deadline_on_round_3)
            )
            stack.enter_context(
                patch.object(
                    P,
                    "record_step",
                    side_effect=record_step_u6_then_operator_advances_then_u7_raises,
                )
            )
            with self.assertRaisesRegex(RuntimeError, "fictional post-landing u7 failure"):
                P.run_pipeline(
                    conn,
                    tenant_id=TENANT_A,
                    card_id=CARD_1,
                    call=_prompt_injected_call(
                        urgency="routine",
                        safety_adjacent=False,
                        drafted_question="Which floor are you on?",
                    ),
                    prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
                    input_refs=["report:fictional-1"],
                    model_for=lambda step: ("fictional-model", "v1"),
                    taxonomy_release="issue-taxonomy/v0",
                    graph_release="meridian-ridge-graph/v0",
                )

        # Operator's advance is preserved, NOT rewound, AND degraded seal carries clarify_responder_only
        self.assertEqual(conn.cards[(TENANT_A, CARD_1)]["base"], "triaged")
        payload = _pipeline_event(conn)
        self.assertEqual(payload["build_failed"], "RuntimeError")
        self.assertTrue(payload["needs_operator"])
        self.assertIs(payload.get("clarify_responder_only"), True)


if __name__ == "__main__":
    unittest.main()
