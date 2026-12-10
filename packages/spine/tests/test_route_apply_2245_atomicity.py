"""Zero-DB contract tests for issue #2245: route/apply.py atomicity guards.

Guards two defects in `packages/spine/route/apply.py`:
  1. `_seal_word()` must raise `ValueError` whenever BOTH `literal=` and
     `rides=` are provided (never silently drop `literal` and mutate
     `spine.cards` with 0 staging rows).
  2. `commit_action()` must validate the resolved staging `payload` (must be a
     `dict`, strict JSON-serializable with `allow_nan=False`, no NUL bytes /
     lone surrogates / non-string keys, and `_actor` compliant with
     `store/fold.py` and `spine.events` constraints) BEFORE `_write()` mutates
     `spine.cards`, so nothing accepted by `commit_action()` can be permanently
     quarantined by `store.fold.fold_staging()`.

Zero-DB by design (does not import `db_util`); live PG18 + `fold_staging()`
proofs live in `test_route_apply_2245_atomicity_db.py`.
"""
from __future__ import annotations

import contextlib
import json
import unittest
from unittest import mock

from packages.spine.route import apply as apply_mod
from packages.spine.route.apply import _seal_word, commit_action
from packages.spine.statespec.model import (
    Aud, Base, CardState, Overlay, Protect, Resolve)


TENANT = "00000000-0000-4000-8000-000000002245"
CARD = "00000000-0000-4000-8000-00000000c245"


class _FakeCursor:
    """Minimal cursor double answering `_real_state`, `assert_session_tenant`,
    and the waiting-alarm lock/read queries while recording every SQL write."""

    def __init__(self, state: CardState):
        self.state = state
        self.writes: list[tuple[str, object]] = []
        self._result = None
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        if (
            norm == "SELECT spine.current_tenant()"
            or norm.startswith("SELECT current_setting('app.tenant_id'")
        ):
            self._result = (TENANT,)
        elif norm.startswith("SELECT base, resolve, protect, overlay"):
            s = self.state
            self._result = (
                s.base.value,
                s.resolve.value,
                s.protect.value,
                s.overlay.value,
                s.prior_terminal.value if s.prior_terminal else None,
                s.stale_pending,
            )
        elif norm.startswith("SELECT audience_idx, status FROM spine.audiences"):
            self._result = [(i, a.value) for i, a in enumerate(self.state.audiences)]
        elif norm.startswith("SELECT state, audience_idx FROM spine.notices"):
            self._result = [(n.state.value, n.audience) for n in self.state.notices]
        elif norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self._result = (self.state.stale_pending,)
        elif norm.startswith("SELECT pg_try_advisory_xact_lock_shared"):
            self._result = (True,)
        elif norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow"):
            self._result = (False,)
        else:
            self.writes.append((norm, params))
            self.rowcount = 1
            self._result = None

    def fetchone(self):
        return self._result

    def fetchall(self):
        return list(self._result) if self._result is not None else []


class _FakeConn:
    def __init__(self, state: CardState):
        self.cur = _FakeCursor(state)

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return self.cur


class TestSealWordContract(unittest.TestCase):
    def test_simultaneous_literal_and_rides_conflicting_raises_value_error(self):
        with self.assertRaises(ValueError):
            _seal_word("operator_ratify", "claim.ratified", "claim.reratified")

    def test_simultaneous_literal_and_rides_identical_raises_value_error(self):
        with self.assertRaises(ValueError):
            _seal_word("routing_success", "route.resolved", "route.resolved")

    def test_internal_action_rejects_literal_rides_or_both(self):
        for literal, rides in (
            ("route.resolved", None),
            (None, "route.resolved"),
            ("route.resolved", "route.resolved"),
            ("", None),
            (None, ""),
        ):
            with self.subTest(literal=literal, rides=rides):
                with self.assertRaises(ValueError):
                    _seal_word("resolve_ack", literal, rides)

    def test_unknown_empty_or_non_string_literal_or_rides_raises_value_error(self):
        for literal, rides in (
            ("", None),
            (None, ""),
            ("route.exception", None),
            (None, "route.exception"),
            (123, None),
            (None, 123),
            (["route.resolved"], None),
            (None, ["route.resolved"]),
            (False, None),
            (None, False),
        ):
            with self.subTest(literal=literal, rides=rides):
                with self.assertRaises(ValueError):
                    _seal_word("routing_success", literal, rides)

    def test_multi_literal_action_without_literal_or_rides_raises_value_error(self):
        with self.assertRaises(ValueError):
            _seal_word("operator_ratify", None, None)

    def test_valid_seal_word_modes_succeed(self):
        self.assertEqual(_seal_word("routing_success", None, None), "route.resolved")
        self.assertEqual(
            _seal_word("routing_success", "route.resolved", None), "route.resolved")
        self.assertEqual(
            _seal_word("operator_ratify", "claim.ratified", None), "claim.ratified")
        self.assertEqual(
            _seal_word("operator_ratify", "claim.reratified", None), "claim.reratified")
        self.assertIsNone(_seal_word("audience_added", None, "impact.assessed"))
        self.assertIsNone(_seal_word("resolve_ack", None, None))


class TestCommitActionPreWriteValidation(unittest.TestCase):
    def _assert_rejected_before_write(
        self,
        state: CardState,
        action_name: str,
        payload,
        *,
        exc_type=ValueError,
        literal=None,
        rides=None,
    ):
        conn = _FakeConn(state)
        with mock.patch.object(
            apply_mod, "_write", wraps=apply_mod._write
        ) as write_spy:
            with self.assertRaises(exc_type):
                commit_action(
                    conn,
                    TENANT,
                    CARD,
                    action_name,
                    payload,
                    literal=literal,
                    rides=rides,
                )
            write_spy.assert_not_called()
        self.assertEqual(
            conn.cur.writes,
            [],
            f"SQL writes executed on rejected {action_name!r}: {conn.cur.writes!r}",
        )

    def test_simultaneous_literal_and_rides_aborts_before_write(self):
        self._assert_rejected_before_write(
            CardState(base=Base.TRIAGE_REVIEW),
            "operator_ratify",
            {"_actor": {"type": "human", "ref": "dean-rivera"}},
            literal="claim.ratified",
            rides="claim.reratified",
        )
        self._assert_rejected_before_write(
            CardState(base=Base.TRIAGED),
            "routing_success",
            {"_actor": {"type": "system_job", "ref": "route.resolve"}},
            literal="route.resolved",
            rides="route.resolved",
        )

    def test_non_dict_payload_direct_or_callable_aborts_before_write(self):
        bad_payloads = [
            None,
            lambda _before: None,
            lambda _before: ["not", "a", "dict"],
            lambda _before: "string-payload",
            lambda _before: 42,
            lambda _before: (lambda: {"_actor": {"type": "system_job", "ref": "r"}}),
            [],
            "plain-string",
            42,
            True,
            3.14,
        ]
        # Test both a standard action (`routing_success`) and a holdable action
        # (`early_not_campus`, which exercises `_payload_before_the_try`).
        for state, action_name in (
            (CardState(base=Base.TRIAGED), "routing_success"),
            (CardState(base=Base.TRIAGED), "early_not_campus"),
        ):
            for bad in bad_payloads:
                with self.subTest(action=action_name, payload=repr(bad)):
                    self._assert_rejected_before_write(state, action_name, bad)

    def test_human_act_literals_reject_missing_or_invalid_actor_before_write(self):
        human_actions = [
            (CardState(base=Base.TRIAGED), "early_not_campus", None),
            (CardState(base=Base.ACTIVE), "late_not_campus", None),
            (CardState(base=Base.TRIAGE_REVIEW), "operator_ratify", "claim.ratified"),
            (CardState(base=Base.TRIAGED), "operator_ratify", "claim.reratified"),
            (
                CardState(base=Base.ACTIVE, overlay=Overlay.ENGAGED),
                "overlay_contact_attempted",
                None,
            ),
            (
                CardState(base=Base.ACTIVE, overlay=Overlay.CONTACT_ATTEMPTED),
                "overlay_handoff_confirmed",
                None,
            ),
            (CardState(base=Base.RESOLVED), "reopen_for_correction", None),
            (
                CardState(base=Base.ACTIVE, resolve=Resolve.WORK_DONE),
                "resolve_verified",
                None,
            ),
            (
                CardState(base=Base.ACTIVE, resolve=Resolve.WORK_DONE),
                "resolve_reopen",
                None,
            ),
        ]
        bad_payloads = [
            {"reason": "omitted actor"},
            {"_actor": None},
            {"_actor": {}},
            {"_actor": []},
            {"_actor": ""},
            {"_actor": "human"},
            {"_actor": 123},
            {"_actor": ["type", "ref"]},
            {"_actor": {"type": "human", "ref": ""}},
            {"_actor": {"type": "human", "ref": "   \t\n"}},
            {"_actor": {"type": "human", "ref": "\u200b\u200d\ufeff"}},
            {"_actor": {"type": "human", "ref": None}},
            {"_actor": {"type": "human", "ref": 123}},
            {"_actor": {"type": "human", "ref": "dean-rivera", "extra": "x"}},
            {"_actor": {"type": "human"}},
            {"_actor": {"ref": "dean-rivera"}},
            {"_actor": {"type": "operator", "ref": "dean-rivera"}},
            {"_actor": {"type": "HUMAN", "ref": "dean-rivera"}},
            {"_actor": {"type": "", "ref": "dean-rivera"}},
            {"_actor": {"type": None, "ref": "dean-rivera"}},
            {"_actor": {"type": "system_job", "ref": "   "}},
        ]
        for state, action_name, lit in human_actions:
            for payload in bad_payloads:
                with self.subTest(action=action_name, literal=lit, payload=payload):
                    self._assert_rejected_before_write(
                        state, action_name, payload, literal=lit
                    )

    def test_non_human_literal_rejects_malformed_actor_before_write(self):
        state = CardState(base=Base.TRIAGED)
        bad_payloads = [
            {"_actor": None},
            {"_actor": {}},
            {"_actor": []},
            {"_actor": ""},
            {"_actor": "system_job"},
            {"_actor": 123},
            {"_actor": ["type", "ref"]},
            {"_actor": {"type": "system_job", "ref": "route.resolve", "extra": 1}},
            {"_actor": {"type": "system_job"}},
            {"_actor": {"ref": "route.resolve"}},
            {"_actor": {"type": "bot", "ref": "route.resolve"}},
            {"_actor": {"type": "operator", "ref": "dean-rivera"}},
            {"_actor": {"type": None, "ref": "route.resolve"}},
            {"_actor": {"type": 1, "ref": "route.resolve"}},
            {"_actor": {"type": "system_job", "ref": None}},
            {"_actor": {"type": "system_job", "ref": 123}},
            {"_actor": {"type": "system_job", "ref": True}},
            {"_actor": {"type": "system_job", "ref": ""}},
            {"_actor": {"type": "system_job", "ref": "   "}},
            {"_actor": {"type": "system_job", "ref": "\u200b"}},
            {"_actor": {"type": "human", "ref": "   "}},
        ]
        for payload in bad_payloads:
            with self.subTest(payload=payload):
                self._assert_rejected_before_write(state, "routing_success", payload)

    def test_non_strict_json_or_pg_unwritable_payload_aborts_before_write(self):
        state = CardState(base=Base.TRIAGED)
        actor = {"type": "system_job", "ref": "route.resolve"}

        circular = {"_actor": actor}
        circular["self"] = circular

        value_error_cases = [
            {"score": float("nan"), "_actor": actor},
            {"score": float("inf"), "_actor": actor},
            {"score": float("-inf"), "_actor": actor},
            {"nested": [{"score": float("nan")}], "_actor": actor},
            circular,
            {"note": "bad\x00value", "_actor": actor},
            {"bad\x00key": "ok", "_actor": actor},
            {"_actor": {"type": "system_job", "ref": "route\x00resolve"}},
            {"note": "lone-\ud800-surrogate", "_actor": actor},
            {"nested": ["\udfff"], "_actor": actor},
            {1: "non-string-top-key", "_actor": actor},
            {"nested": {2: "non-string-nested-key"}, "_actor": actor},
        ]
        for payload in value_error_cases:
            with self.subTest(payload=repr(payload)):
                self._assert_rejected_before_write(
                    state, "routing_success", payload, exc_type=ValueError
                )

        type_error_cases = [
            {"fn": lambda x: x, "_actor": actor},
            {"obj": object(), "_actor": actor},
            {"items": {1, 2}, "_actor": actor},
            {"raw": b"bytes", "_actor": actor},
        ]
        for payload in type_error_cases:
            with self.subTest(payload=repr(payload)):
                self._assert_rejected_before_write(
                    state, "routing_success", payload, exc_type=(ValueError, TypeError)
                )

    def test_valid_literal_callable_rides_internal_and_ruling_p5_paths_succeed(self):
        # 1. Human-act literal with valid human _actor (direct dict)
        conn = _FakeConn(CardState(base=Base.TRIAGED))
        after = commit_action(
            conn,
            TENANT,
            CARD,
            "early_not_campus",
            {
                "disposition": "not_campus",
                "_actor": {"type": "human", "ref": "dean-rivera"},
            },
        )
        self.assertEqual(after.base, Base.CLOSED_NOT_CAMPUS)
        self.assertEqual(len(conn.cur.writes), 2)
        self.assertIn("INSERT INTO spine.event_staging", conn.cur.writes[1][0])
        self.assertEqual(
            json.loads(conn.cur.writes[1][1][3])["_actor"],
            {"type": "human", "ref": "dean-rivera"},
        )

        # 2. Callable payload on holdable action returning valid dict
        conn = _FakeConn(CardState(base=Base.TRIAGED))
        after = commit_action(
            conn,
            TENANT,
            CARD,
            "early_not_campus",
            lambda before: {
                "from": before.base.value,
                "_actor": {"type": "human", "ref": "dean-rivera"},
            },
        )
        self.assertEqual(after.base, Base.CLOSED_NOT_CAMPUS)
        self.assertEqual(len(conn.cur.writes), 2)

        # 3. Non-human literal with explicit system_job, ai_run, or omitted _actor
        for payload in (
            {"owner_ref": "seat-a", "_actor": {"type": "system_job", "ref": "route.resolve"}},
            {"owner_ref": "seat-a", "_actor": {"type": "ai_run", "ref": "run-1"}},
            {"owner_ref": "seat-a"},
        ):
            with self.subTest(payload=payload):
                conn = _FakeConn(CardState(base=Base.TRIAGED))
                after = commit_action(conn, TENANT, CARD, "routing_success", payload)
                self.assertEqual(after.base, Base.ACTIVE)
                self.assertEqual(len(conn.cur.writes), 2)

        # 4. Founder Rulings P-5 & 126/EM-1: explicit system_job on
        #    redirect.contact_attempted (in HUMAN_ACT_LITERALS) is valid
        conn = _FakeConn(CardState(base=Base.ACTIVE, overlay=Overlay.ENGAGED))
        after = commit_action(
            conn,
            TENANT,
            CARD,
            "overlay_contact_attempted",
            {
                "variant": "worker",
                "_actor": {"type": "system_job", "ref": "emergency_handoff_worker"},
            },
        )
        self.assertEqual(after.overlay, Overlay.CONTACT_ATTEMPTED)
        self.assertEqual(len(conn.cur.writes), 2)

        # 5. Valid literal-only on multi-literal action
        conn = _FakeConn(CardState(base=Base.TRIAGE_REVIEW))
        after = commit_action(
            conn,
            TENANT,
            CARD,
            "operator_ratify",
            {"_actor": {"type": "human", "ref": "dean-rivera"}},
            literal="claim.ratified",
        )
        self.assertEqual(after.base, Base.TRIAGED)
        self.assertEqual(len(conn.cur.writes), 2)
        self.assertEqual(conn.cur.writes[1][1][2], "claim.ratified")

        # 6. Valid rides-only (audience_added): card + audience written, 0 staging rows
        conn = _FakeConn(
            CardState(
                base=Base.ACTIVE,
                protect=Protect.PROTECT_COMPLETE,
                audiences=(Aud.SERVED,),
            )
        )
        after = commit_action(
            conn,
            TENANT,
            CARD,
            "audience_added",
            None,
            rides="impact.assessed",
        )
        self.assertEqual(after.protect, Protect.GUIDING)
        self.assertEqual(len(after.audiences), 2)
        self.assertEqual(len(conn.cur.writes), 2)  # UPDATE cards + INSERT audiences
        self.assertFalse(
            any("event_staging" in sql for sql, _params in conn.cur.writes)
        )

        # 7. Internal action: card written, 0 staging rows
        conn = _FakeConn(
            CardState(base=Base.ACTIVE, resolve=Resolve.OWNER_ASSIGNED)
        )
        after = commit_action(conn, TENANT, CARD, "resolve_ack", None)
        self.assertEqual(after.resolve, Resolve.ACKNOWLEDGED)
        self.assertEqual(len(conn.cur.writes), 1)
        self.assertFalse(
            any("event_staging" in sql for sql, _params in conn.cur.writes)
        )


if __name__ == "__main__":
    unittest.main()
