"""Issue #2471 zero-DB contract witness — deterministic intake distress precedence.

When a report trips §5.1a's deterministic intake floor (lexicon, threat rule,
or SMS reserved word), `intake_report()` creates the card with
`spine.cards.overlay = 'engaged'` and `spine.reports.intake_priority =
'tripwire_lexicon'`. Prompt injection or an LLM false negative causing U1-U8
to claim `emergency_like=False, urgency='routine'` MUST NEVER:
  1. omit `clarify_responder_only: true` when U6 drafts a clarifying question
     (Council 6 Ruling 1 `A46-RAT`, `contracts.py:258`), or
  2. return `route='continue'` / `needs_operator=False` and let
     `walk.understand_and_route()` auto-assign the live emergency card via
     `route_card()` at model-claimed `routine` urgency.

Kill table — failure modes refused by this witness:
  1. `pipeline.run_pipeline()` ignores `spine.cards.overlay` and
     `spine.reports.intake_priority`, returning `route='continue'` and omitting
     `clarify_responder_only` on a prompt-injected emergency card.
  2. `walk.understand_and_route()` auto-advances and calls `route_card()` on
     an intake-engaged emergency card.
  3. Live overlay (`engaged` or `contact_attempted`) without
     `intake_priority='tripwire_lexicon'` (e.g., threat rule, SMS reserved
     word, repeat alarm, or bare appeal card) fails to enforce distress
     precedence.
  4. `intake_priority='tripwire_lexicon'` with `overlay='none'`,
     `'handoff_confirmed'`, or `'released'` (or on a secondary report of a
     multi-report card) fails to enforce distress precedence.
  5. A card with no drafted U6 question falsely seals `clarify_responder_only`
     or fails to require `triage_review`.
  6. A concurrent mid-pass overlay engagement or tripwire report arriving
     between `enter_understanding()` and `_seal_pipeline()` slips past a
     stale start-of-pass read (TOCTOU).
  7. An ordinary card (`overlay='none'`, `intake_priority='normal'`) is
     falsely forced into `triage_review` or marked `clarify_responder_only`,
     or polluted by another tenant's distressed card/report.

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
    def __init__(self, *, cards: dict[tuple[str, str], dict], reports: list[dict]):
        self.cards = cards
        self.reports = reports
        self.staged: list[dict] = []
        self.executed: list[tuple[str, tuple]] = []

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


def _prompt_injected_routine_call(*, drafted_question: str | None = "Can you walk over and check the breaker?",
                                  on_step=None):
    """Model answers valid, confident, routine JSON — as under prompt injection
    or an LLM false negative on a live emergency report."""
    common = {"rationale": "Fictional routine claim.", "confidence": 0.98}
    answers = {
        "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
        "u2": {"leaf": "access.entrance"},
        "u3": {
            "graph_release_ref": "meridian-ridge-graph/v0",
            "candidates": [{"entity_ref": "bldg-aspen", "rank": 1, "score": 0.99}],
        },
        "u4": {"urgency": "routine", "safety_adjacent": False, "person_implicating": False},
        "u6": {"missing": ["which breaker"] if drafted_question else [], "drafted_question": drafted_question},
        "u7": {"issue_description": "A minor door check."},
        "u8": {"affected_entities": ["bldg-aspen"]},
    }

    def call(step, prompt, on_progress):
        on_progress()
        if on_step is not None:
            on_step(step)
        return {**common, **answers[step]}

    return call


def _run_with_fake_db(conn: _FakeConn, *, tenant_id: str = TENANT_A, card_id: str = CARD_1,
                      drafted_question: str | None = "Can you walk over and check the breaker?",
                      on_step=None):
    def fake_record_step(c, *, step, response, leaves, **kwargs):
        return f"fictional-run-{step}", P.parse_response(step, response, leaves)

    with ExitStack() as stack:
        stack.enter_context(patch.object(P, "_card_lease", return_value=nullcontext()))
        stack.enter_context(patch.object(P, "load_release", return_value={"access.entrance": True}))
        stack.enter_context(patch.object(P, "campus_list", return_value=[("bldg-aspen", "Aspen Hall")]))
        stack.enter_context(patch.object(P, "spend_ceiling_reached", return_value=False))
        stack.enter_context(patch.object(P, "record_step", side_effect=fake_record_step))
        return P.run_pipeline(
            conn,
            tenant_id=tenant_id,
            card_id=card_id,
            call=_prompt_injected_routine_call(drafted_question=drafted_question, on_step=on_step),
            prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
            input_refs=["report:fictional-1"],
            model_for=lambda step: ("fictional-model", "v1"),
            taxonomy_release="issue-taxonomy/v0",
            graph_release="meridian-ridge-graph/v0",
        )


def _pipeline_event(conn: _FakeConn, card_id: str = CARD_1) -> dict:
    events = [
        e["payload"]
        for e in conn.staged
        if e["card_id"] == card_id and e["literal"].startswith("understand.pipeline")
    ]
    assert len(events) == 1, f"expected 1 pipeline event, got {events!r}"
    return events[0]


class IntakeDistressPrecedenceContract(unittest.TestCase):
    """Kill-table witness for issue #2471 across pipeline.run_pipeline and walk.understand_and_route."""

    def test_prompt_injected_engaged_tripwire_card_enforces_triage_and_responder_only(self):
        conn = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "engaged"}},
            reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
        )
        out = _run_with_fake_db(conn)
        payload = _pipeline_event(conn)

        self.assertEqual(out["route"], "triage_review")
        self.assertEqual(conn.cards[(TENANT_A, CARD_1)]["base"], "triage_review")
        self.assertTrue(payload["needs_operator"])
        self.assertIs(payload.get("clarify_responder_only"), True)
        self.assertEqual(
            out["claims"]["u6"].drafted_question,
            "Can you walk over and check the breaker?",
            "Council 6 Ruling 1 preserves the responder question whole",
        )

    def test_walk_understand_and_route_never_auto_assigns_intake_engaged_card(self):
        conn = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "engaged"}},
            reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
        )
        route_spy = MagicMock(side_effect=AssertionError("route_card must never run on an engaged card"))

        def fake_record_step(c, *, step, response, leaves, **kwargs):
            return f"fictional-run-{step}", P.parse_response(step, response, leaves)

        with ExitStack() as stack:
            stack.enter_context(patch.object(P, "_card_lease", return_value=nullcontext()))
            stack.enter_context(patch.object(P, "load_release", return_value={"access.entrance": True}))
            stack.enter_context(patch.object(P, "campus_list", return_value=[("bldg-aspen", "Aspen Hall")]))
            stack.enter_context(patch.object(P, "spend_ceiling_reached", return_value=False))
            stack.enter_context(patch.object(P, "record_step", side_effect=fake_record_step))
            stack.enter_context(patch.object(walk, "route_card", route_spy))
            walked = walk.understand_and_route(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_1,
                call=_prompt_injected_routine_call(),
                prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
                input_refs=["report:fictional-1"],
                model_for=lambda step: ("fictional-model", "v1"),
                taxonomy_release="issue-taxonomy/v0",
                calendar_window="business_hours",
                now=FIXED_NOW,
                health=P.ProviderHealth(),
                graph_release="meridian-ridge-graph/v0",
            )

        route_spy.assert_not_called()
        self.assertEqual(walked["route"], "triage_review")
        self.assertIsNone(walked["outcome"])
        self.assertEqual(conn.cards[(TENANT_A, CARD_1)]["base"], "triage_review")
        payload = _pipeline_event(conn)
        self.assertTrue(payload["needs_operator"])
        self.assertIs(payload.get("clarify_responder_only"), True)

    def test_live_overlays_engage_regardless_of_intake_priority_or_report_absence(self):
        priorities = (None, "normal", "lep_low_confidence", "standard", "threat_rule", "reserved_word")
        for overlay in ("engaged", "contact_attempted"):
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
                    out = _run_with_fake_db(conn)
                    payload = _pipeline_event(conn)
                    self.assertEqual(out["route"], "triage_review")
                    self.assertEqual(conn.cards[(TENANT_A, CARD_1)]["base"], "triage_review")
                    self.assertTrue(payload["needs_operator"])
                    self.assertIs(payload.get("clarify_responder_only"), True)

    def test_tripwire_lexicon_engages_even_when_overlay_is_none_or_released(self):
        for overlay in ("none", "handoff_confirmed", "released"):
            with self.subTest(overlay=overlay, multi_report=False):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": overlay}},
                    reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
                )
                out = _run_with_fake_db(conn)
                payload = _pipeline_event(conn)
                self.assertEqual(out["route"], "triage_review")
                self.assertEqual(conn.cards[(TENANT_A, CARD_1)]["base"], "triage_review")
                self.assertTrue(payload["needs_operator"])
                self.assertIs(payload.get("clarify_responder_only"), True)

        with self.subTest(overlay="none", multi_report=True):
            conn = _FakeConn(
                cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "none"}},
                reports=[
                    {"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "normal"},
                    {"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"},
                ],
            )
            out = _run_with_fake_db(conn)
            payload = _pipeline_event(conn)
            self.assertEqual(out["route"], "triage_review")
            self.assertTrue(payload["needs_operator"])
            self.assertIs(payload.get("clarify_responder_only"), True)

    def test_no_drafted_question_omits_clarify_responder_only_but_still_requires_triage(self):
        conn = _FakeConn(
            cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "engaged"}},
            reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "tripwire_lexicon"}],
        )
        out = _run_with_fake_db(conn, drafted_question=None)
        payload = _pipeline_event(conn)
        self.assertEqual(out["route"], "triage_review")
        self.assertEqual(conn.cards[(TENANT_A, CARD_1)]["base"], "triage_review")
        self.assertTrue(payload["needs_operator"])
        self.assertNotIn("clarify_responder_only", payload)

    def test_mid_pass_overlay_or_tripwire_engagement_caught_at_seal_atomically(self):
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

                out = _run_with_fake_db(conn, on_step=mutate_mid_pass)
                payload = _pipeline_event(conn)
                self.assertEqual(out["route"], "triage_review")
                self.assertEqual(conn.cards[(TENANT_A, CARD_1)]["base"], "triage_review")
                self.assertTrue(payload["needs_operator"])
                self.assertIs(payload.get("clarify_responder_only"), True)

    def test_negative_control_normal_non_emergency_card_continues_and_omits_responder_only(self):
        for overlay, priority in (
            ("none", "normal"),
            ("none", "standard"),
            ("none", "lep_low_confidence"),
            ("handoff_confirmed", "normal"),
        ):
            with self.subTest(overlay=overlay, intake_priority=priority):
                conn = _FakeConn(
                    cards={(TENANT_A, CARD_1): {"base": "received", "overlay": overlay}},
                    reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": priority}],
                )
                out = _run_with_fake_db(conn)
                payload = _pipeline_event(conn)
                self.assertEqual(out["route"], "continue")
                self.assertEqual(conn.cards[(TENANT_A, CARD_1)]["base"], "understanding")
                self.assertFalse(payload["needs_operator"])
                self.assertNotIn("clarify_responder_only", payload)

        with self.subTest(through_walk=True):
            conn = _FakeConn(
                cards={(TENANT_A, CARD_1): {"base": "received", "overlay": "none"}},
                reports=[{"tenant_id": TENANT_A, "card_id": CARD_1, "intake_priority": "normal"}],
            )
            route_spy = MagicMock(return_value="fictional-assignment")

            def fake_record_step(c, *, step, response, leaves, **kwargs):
                return f"fictional-run-{step}", P.parse_response(step, response, leaves)

            with ExitStack() as stack:
                stack.enter_context(patch.object(P, "_card_lease", return_value=nullcontext()))
                stack.enter_context(patch.object(P, "load_release", return_value={"access.entrance": True}))
                stack.enter_context(patch.object(P, "campus_list", return_value=[("bldg-aspen", "Aspen Hall")]))
                stack.enter_context(patch.object(P, "spend_ceiling_reached", return_value=False))
                stack.enter_context(patch.object(P, "record_step", side_effect=fake_record_step))
                stack.enter_context(patch.object(walk, "route_card", route_spy))
                walked = walk.understand_and_route(
                    conn,
                    tenant_id=TENANT_A,
                    card_id=CARD_1,
                    call=_prompt_injected_routine_call(),
                    prompts={step: "Fictional report text." for step in C.CLAIM_TYPES},
                    input_refs=["report:fictional-1"],
                    model_for=lambda step: ("fictional-model", "v1"),
                    taxonomy_release="issue-taxonomy/v0",
                    calendar_window="business_hours",
                    now=FIXED_NOW,
                    health=P.ProviderHealth(),
                    graph_release="meridian-ridge-graph/v0",
                )

            route_spy.assert_called_once()
            self.assertEqual(walked["route"], "continue")
            self.assertEqual(walked["outcome"], "fictional-assignment")
            self.assertEqual(conn.cards[(TENANT_A, CARD_1)]["base"], "triaged")
            payload = _pipeline_event(conn)
            self.assertFalse(payload["needs_operator"])
            self.assertNotIn("clarify_responder_only", payload)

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
        out = _run_with_fake_db(conn, tenant_id=TENANT_A, card_id=CARD_1)
        payload = _pipeline_event(conn, card_id=CARD_1)
        self.assertEqual(out["route"], "continue")
        self.assertFalse(payload["needs_operator"])
        self.assertNotIn("clarify_responder_only", payload)
        self.assertEqual(conn.cards[(TENANT_B, CARD_1)]["base"], "received")
        # Verify every query against cards/reports explicitly scoped tenant_id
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


if __name__ == "__main__":
    unittest.main()
