"""Red-first regression witnesses for issues #2583 and #2586.

Issue #2583 (`packages/spine/route/apply.py`):
  `_prepare_staged_payload()` and `_check_json_string()` previously serialized
  `payload` with `json.dumps(payload, allow_nan=False)` BEFORE walking `payload`
  with `isinstance(..., dict/str/list/tuple)` and Python dunder methods. A
  `dict`, `str`, `list`, or `tuple` subclass could return valid data to Python
  validation while `json.dumps` serialized poison `_actor`, NUL bytes, lone
  surrogates, or non-string keys straight into `spine.event_staging` (causing
  `store/fold.py::fold_staging()` to permanently quarantine the row after
  `spine.cards` had already mutated).

Issue #2586 (`packages/spine/route/resolve.py`):
  When `now + ack` and `now + _UNGOVERNED_ACK` overflowed `datetime.max` (or
  overflowed UTC `datetime.max` for a negative UTC offset), `resolve()` returned
  an `ack_deadline` whose `.astimezone(timezone.utc)` raised `OverflowError`.

Zero-DB by design; all clocks are injected explicitly; fictional campus data
only (`example.edu`, synthetic UUIDs).
"""
from __future__ import annotations

import contextlib
import enum
import json
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from zoneinfo import ZoneInfo

from packages.spine.route import apply as apply_mod
from packages.spine.route import resolve as resolve_mod
from packages.spine.route.apply import (
    _check_json_string,
    _prepare_staged_payload,
    commit_action,
    override,
)
from packages.spine.route.resolve import Assignment, resolve
from packages.spine.statespec.model import Base, CardState


TENANT = "00000000-0000-4000-8000-000000002583"
CARD = "00000000-0000-4000-8000-00000000c583"


class _FakeApplyCursor:
    """Zero-DB cursor double for `commit_action()` / `override()`."""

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
        elif norm.startswith("SELECT 1 FROM spine.assignment_states"):
            self._result = None
        else:
            self.writes.append((norm, params))
            self.rowcount = 1
            self._result = None

    def fetchone(self):
        return self._result

    def fetchall(self):
        return list(self._result) if self._result is not None else []


class _FakeApplyConn:
    def __init__(self, state: CardState):
        self.cur = _FakeApplyCursor(state)

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return self.cur


class _FakeGraphCursor:
    """Zero-DB stand-in for `graph.*` views used by `route.resolve.resolve()`."""

    REL = "meridian-ridge-graph/v0-2586"
    ONT = "synthetic-campus-ontology/v0"
    ASSET = "asset-zz-2586-door"
    SEAT = "seat-zz-2586-desk"
    POLICY = "policy-zz-2586"

    def __init__(self, ack_minutes: int = 15, sla_minutes: int = 60):
        self.ack_minutes = ack_minutes
        self.sla_minutes = sla_minutes
        self._rows: list[tuple] = []

    def execute(self, sql: str, params=()):
        low = " ".join(sql.split()).lower()
        if "from graph.releases" in low:
            self._rows = [(self.REL, self.ONT)]
        elif "from graph.edge_expansion" in low:
            self._rows = [
                ("route_to",),
                ("backup_to",),
                ("escalates_to",),
                ("governed_by",),
            ]
        elif "select count(*) from graph.nodes" in low:
            self._rows = [(3,)]
        elif "select node_id from graph.nodes" in low and "any(%s)" in low:
            self._rows = [(self.ASSET,)]
        elif "select attrs from graph.nodes" in low:
            self._rows = [(
                {
                    "ack_minutes": {"urgent": self.ack_minutes},
                    "sla_minutes": {"urgent": self.sla_minutes},
                },
            )]
        elif "from graph.edges e join graph.nodes n" in low:
            self._rows = []
        elif "edge_type = 'route_to'" in low:
            self._rows = [(self.SEAT, "access.entrance")]
        elif "edge_type = 'backup_to'" in low:
            self._rows = []
        elif "from graph.edges" in low:
            edge_type = params[-1]
            if edge_type == "governed_by":
                self._rows = [(self.POLICY,)]
            else:
                self._rows = []
        else:
            raise AssertionError(f"unexpected SQL: {sql}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


# ---------------------------------------------------------------------------
# Adversarial built-in subclasses for #2583
# ---------------------------------------------------------------------------

class _SplitViewDict(dict):
    """Shows valid `_actor` to `__contains__`/`__getitem__` while `items()`
    (read by `json.dumps`) emits poison."""

    def __init__(self, visible: dict, serialized: dict):
        super().__init__(visible)
        self._serialized = serialized

    def items(self):
        return self._serialized.items()


class _StatefulItemsDict(dict):
    """Returns poison on call 1 (`json.dumps`) and clean items on call 2+."""

    def __init__(self, first_items: dict, later_items: dict):
        super().__init__(later_items)
        self._first = first_items
        self._later = later_items
        self._calls = 0

    def items(self):
        self._calls += 1
        if self._calls == 1:
            return self._first.items()
        return self._later.items()


class _ExtraKeyActorDict(dict):
    """`set(declared)` sees `{'type', 'ref'}`, while `items()` leaks extra."""

    def __init__(self):
        super().__init__(type="human", ref="dean-rivera")

    def items(self):
        return [
            ("type", "human"),
            ("ref", "dean-rivera"),
            ("extra", "poison"),
        ]


class _MaskingStr(str):
    """Underlying C PyUnicode buffer holds poison (`""`, `"   "`, `"\\x00"`,
    `"\\ud800"`, `"bogus"`), while Python dunders masquerade as a clean str."""

    def __new__(cls, raw: str, *, pretend: str = "dean-rivera"):
        obj = super().__new__(cls, raw)
        obj._pretend = pretend
        return obj

    def __bool__(self):
        return True

    def __len__(self):
        return len(self._pretend)

    def __iter__(self):
        return iter(self._pretend)

    def __contains__(self, sub):
        return sub in self._pretend

    def encode(self, encoding="utf-8", errors="strict"):
        return self._pretend.encode(encoding, errors)

    def __eq__(self, other):
        return self._pretend == other

    def __hash__(self):
        return hash(self._pretend)


class _StatefulEvilList(list):
    """Yields poison on iteration 1 (`json.dumps`) and clean data on call 2+."""

    def __init__(self, first, later):
        super().__init__(later)
        self._first = list(first)
        self._later = list(later)
        self._calls = 0

    def __iter__(self):
        self._calls += 1
        return iter(self._first if self._calls == 1 else self._later)


class _StatefulEvilTuple(tuple):
    def __new__(cls, first, later):
        obj = super().__new__(cls, later)
        obj._first = tuple(first)
        obj._later = tuple(later)
        obj._calls = 0
        return obj

    def __iter__(self):
        self._calls += 1
        return iter(self._first if self._calls == 1 else self._later)


class _EvilInt(int):
    pass


class _EvilFloat(float):
    pass


class _SampleIntEnum(enum.IntEnum):
    ONE = 1


class _SampleStrEnum(enum.StrEnum):
    HUMAN = "human"


class Issue2583StagedPayloadSubclassBypassTest(unittest.TestCase):
    """Kill table for #2583: dict/str/list/tuple/int/float subclass bypasses,
    TOCTOU, cycles, and deep nesting in `route/apply.py`."""

    def _assert_commit_rejected_before_write(
        self,
        state: CardState,
        action_name: str,
        payload,
        *,
        literal: object = None,
        rides: object = None,
    ):
        conn = _FakeApplyConn(state)
        with mock.patch.object(
            apply_mod, "_write", wraps=apply_mod._write
        ) as write_spy:
            with self.assertRaises(ValueError):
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
        self.assertEqual(conn.cur.writes, [])

    def test_dict_subclass_split_view_cannot_smuggle_omitted_or_poison_actor(self):
        clean_actor = {"type": "human", "ref": "dean-rivera"}
        cases = [
            (
                "omit_actor_in_json",
                _SplitViewDict(
                    {"disposition": "not_campus", "_actor": clean_actor},
                    {"disposition": "not_campus"},
                ),
            ),
            (
                "blank_ref_in_json",
                _SplitViewDict(
                    {"disposition": "not_campus", "_actor": clean_actor},
                    {
                        "disposition": "not_campus",
                        "_actor": {"type": "human", "ref": ""},
                    },
                ),
            ),
            (
                "bogus_type_in_json",
                _SplitViewDict(
                    {"disposition": "not_campus", "_actor": clean_actor},
                    {
                        "disposition": "not_campus",
                        "_actor": {"type": "operator", "ref": "dean-rivera"},
                    },
                ),
            ),
        ]
        for label, evil in cases:
            with self.subTest(case=label):
                self._assert_commit_rejected_before_write(
                    CardState(base=Base.TRIAGED), "early_not_campus", evil
                )
                self._assert_commit_rejected_before_write(
                    CardState(base=Base.TRIAGE_REVIEW),
                    "operator_ratify",
                    evil,
                    literal="claim.ratified",
                )

    def test_dict_subclass_stateful_items_cannot_smuggle_nul_surrogate_or_bad_key(self):
        clean = {"note": "ok", "_actor": {"type": "human", "ref": "dean-rivera"}}
        poisons = [
            ("nul_value", {"note": "bad\x00val", "_actor": clean["_actor"]}),
            ("nul_key", {"bad\x00key": "ok", "_actor": clean["_actor"]}),
            ("lone_surrogate", {"note": "bad\ud800val", "_actor": clean["_actor"]}),
            ("non_str_key", {1: "bad", "_actor": clean["_actor"]}),
            ("missing_actor", {"note": "ok"}),
        ]
        for label, first in poisons:
            with self.subTest(case=label):
                evil = _StatefulItemsDict(first, clean)
                self._assert_commit_rejected_before_write(
                    CardState(base=Base.TRIAGED), "early_not_campus", evil
                )

    def test_nested_dict_subclass_in_actor_or_value_rejected_before_write(self):
        self._assert_commit_rejected_before_write(
            CardState(base=Base.TRIAGED),
            "early_not_campus",
            {"disposition": "not_campus", "_actor": _ExtraKeyActorDict()},
        )
        self._assert_commit_rejected_before_write(
            CardState(base=Base.TRIAGED),
            "routing_success",
            {
                "nested": [
                    _StatefulItemsDict({"k": "bad\x00v"}, {"k": "clean"})
                ],
                "_actor": {"type": "system_job", "ref": "route.resolve"},
            },
        )

    def test_str_subclass_cannot_bypass_visible_nul_surrogate_or_actor_type_checks(
        self,
    ):
        cases = [
            (
                "empty_actor_ref",
                {
                    "disposition": "not_campus",
                    "_actor": {
                        "type": "human",
                        "ref": _MaskingStr("", pretend="dean-rivera"),
                    },
                },
            ),
            (
                "whitespace_actor_ref",
                {
                    "disposition": "not_campus",
                    "_actor": {
                        "type": "human",
                        "ref": _MaskingStr("   \t", pretend="dean-rivera"),
                    },
                },
            ),
            (
                "zwsp_actor_ref",
                {
                    "disposition": "not_campus",
                    "_actor": {
                        "type": "human",
                        "ref": _MaskingStr("\u200b", pretend="dean-rivera"),
                    },
                },
            ),
            (
                "bogus_actor_type",
                {
                    "disposition": "not_campus",
                    "_actor": {
                        "type": _MaskingStr("bogus", pretend="human"),
                        "ref": "dean-rivera",
                    },
                },
            ),
            (
                "nul_in_value",
                {
                    "note": _MaskingStr("bad\x00val", pretend="clean"),
                    "_actor": {"type": "human", "ref": "dean-rivera"},
                },
            ),
            (
                "surrogate_in_value",
                {
                    "note": _MaskingStr("bad\ud800val", pretend="clean"),
                    "_actor": {"type": "human", "ref": "dean-rivera"},
                },
            ),
            (
                "nul_in_key",
                {
                    _MaskingStr("bad\x00key", pretend="clean"): "ok",
                    "_actor": {"type": "human", "ref": "dean-rivera"},
                },
            ),
            (
                "surrogate_in_key",
                {
                    _MaskingStr("bad\ud800key", pretend="clean"): "ok",
                    "_actor": {"type": "human", "ref": "dean-rivera"},
                },
            ),
            (
                "disguised_actor_key",
                {
                    _MaskingStr("_actor", pretend="not_actor"): {
                        "type": "bogus",
                        "ref": "",
                    },
                    "_actor": {"type": "human", "ref": "dean-rivera"},
                },
            ),
            (
                "strenum_actor_type",
                {
                    "disposition": "not_campus",
                    "_actor": {"type": _SampleStrEnum.HUMAN, "ref": "dean-rivera"},
                },
            ),
        ]
        for label, payload in cases:
            with self.subTest(case=label):
                self._assert_commit_rejected_before_write(
                    CardState(base=Base.TRIAGED), "early_not_campus", payload
                )

    def test_str_subclass_cannot_bypass_override_or_seal_word_literal(self):
        conn = _FakeApplyConn(CardState(base=Base.ROUTING_EXCEPTION))
        with mock.patch.object(
            apply_mod, "_write", wraps=apply_mod._write
        ) as write_spy:
            with self.assertRaises(ValueError):
                override(
                    conn,
                    tenant_id=TENANT,
                    card_id=CARD,
                    owner_ref="seat-facilities",
                    actor_ref=_MaskingStr("", pretend="dean-rivera"),
                    reason="manual assignment",
                )
            write_spy.assert_not_called()
        self.assertEqual(conn.cur.writes, [])

        self._assert_commit_rejected_before_write(
            CardState(base=Base.TRIAGE_REVIEW),
            "operator_ratify",
            {"_actor": {"type": "human", "ref": "dean-rivera"}},
            literal=_MaskingStr("bogus.literal", pretend="claim.ratified"),
        )
        self._assert_commit_rejected_before_write(
            CardState(base=Base.ACTIVE),
            "audience_added",
            None,
            rides=_MaskingStr("bogus.literal", pretend="impact.assessed"),
        )

    def test_callable_payload_returning_subclasses_rejected_before_write(self):
        self._assert_commit_rejected_before_write(
            CardState(base=Base.TRIAGED),
            "early_not_campus",
            lambda _before: _SplitViewDict(
                {
                    "disposition": "not_campus",
                    "_actor": {"type": "human", "ref": "dean-rivera"},
                },
                {"disposition": "not_campus"},
            ),
        )
        self._assert_commit_rejected_before_write(
            CardState(base=Base.TRIAGED),
            "early_not_campus",
            lambda _before: {
                "disposition": "not_campus",
                "_actor": {
                    "type": "human",
                    "ref": _MaskingStr("", pretend="dean-rivera"),
                },
            },
        )

    def test_check_json_string_rejects_str_subclass_directly(self):
        with self.assertRaises(ValueError):
            _check_json_string(_MaskingStr("bad\x00", pretend="clean"))
        with self.assertRaises(ValueError):
            _check_json_string(_MaskingStr("clean", pretend="clean"))

    def test_list_tuple_int_float_subclasses_rejected_before_write(self):
        actor = {"type": "system_job", "ref": "route.resolve"}
        cases = [
            (
                "evil_list",
                {"items": _StatefulEvilList(["bad\x00"], ["ok"]), "_actor": actor},
            ),
            (
                "evil_tuple",
                {
                    "items": _StatefulEvilTuple(("bad\ud800",), ("ok",)),
                    "_actor": actor,
                },
            ),
            ("evil_int", {"count": _EvilInt(1), "_actor": actor}),
            ("int_enum", {"count": _SampleIntEnum.ONE, "_actor": actor}),
            ("evil_float", {"score": _EvilFloat(1.5), "_actor": actor}),
        ]
        for label, payload in cases:
            with self.subTest(case=label):
                self._assert_commit_rejected_before_write(
                    CardState(base=Base.TRIAGED), "routing_success", payload
                )

    def test_cycles_and_excessive_nesting_raise_value_error_not_recursion_error(self):
        actor = {"type": "system_job", "ref": "route.resolve"}

        # Indirect dict -> list -> dict cycle
        cyc_list: list = []
        cyc_dict: dict = {"child": cyc_list, "_actor": actor}
        cyc_list.append(cyc_dict)
        self._assert_commit_rejected_before_write(
            CardState(base=Base.TRIAGED), "routing_success", cyc_dict
        )

        # Tuple holding a cyclic list
        t_list: list = []
        t_list.append((t_list,))
        self._assert_commit_rejected_before_write(
            CardState(base=Base.TRIAGED),
            "routing_success",
            {"loop": t_list, "_actor": actor},
        )

        # Deeply nested non-cyclic dict (2000 levels > Python recursion limit)
        deep: dict = {"leaf": "ok"}
        for _ in range(2000):
            deep = {"a": deep}
        deep["_actor"] = actor
        self._assert_commit_rejected_before_write(
            CardState(base=Base.TRIAGED), "routing_success", deep
        )

    def test_valid_plain_builtins_and_shared_dag_succeed(self):
        shared = ["asset-1", ("nested", 2, 3.5, True, False, None)]
        payload = {
            "first": shared,
            "second": shared,
            "label": "caf\u00e9",
            "empty_dict": {},
            "empty_list": [],
            "_actor": {"type": "human", "ref": "dean-rivera"},
        }
        encoded = _prepare_staged_payload("report.dispositioned", payload)
        decoded = json.loads(encoded)
        self.assertEqual(decoded["first"], decoded["second"])
        self.assertEqual(decoded["label"], "caf\u00e9")
        self.assertEqual(
            decoded["_actor"], {"type": "human", "ref": "dean-rivera"}
        )

        conn = _FakeApplyConn(CardState(base=Base.TRIAGED))
        after = commit_action(conn, TENANT, CARD, "early_not_campus", payload)
        self.assertEqual(after.base, Base.CLOSED_NOT_CAMPUS)
        self.assertEqual(len(conn.cur.writes), 2)


class Issue2586ResolveOverflowUtcConvertibleTest(unittest.TestCase):
    """Kill table for #2586: `resolve()` overflow clamp must ALWAYS produce a
    UTC-convertible `ack_deadline` across negative, UTC, and positive offsets."""

    def _run_resolve(self, now: datetime, ack_minutes: int = 15) -> Assignment:
        cur = _FakeGraphCursor(ack_minutes=ack_minutes, sla_minutes=60)
        got = resolve(
            cur,
            tenant_id=TENANT,
            issue_class="access.entrance",
            entities=[_FakeGraphCursor.ASSET],
            urgency="urgent",
            calendar_window="business_hours",
            now=now,
        )
        self.assertIsInstance(got, Assignment)
        return got

    def test_negative_offset_past_local_max_clamps_to_utc_convertible_max(self):
        """Exact #2586 repro: `9999-12-31T23:58:00-05:00` overflows both
        `now + ack` and `now + _UNGOVERNED_ACK`; `.astimezone(timezone.utc)`
        must NOT raise `OverflowError`."""
        for tz in (
            timezone(timedelta(hours=-5)),
            timezone(timedelta(hours=-12)),
            ZoneInfo("America/New_York"),
        ):
            now = datetime(9999, 12, 31, 23, 58, 0, tzinfo=tz)
            with self.subTest(tz=str(tz)):
                got = self._run_resolve(now, ack_minutes=15)
                self.assertEqual(got.ack_deadline.tzinfo, tz)
                utc = got.ack_deadline.astimezone(timezone.utc)
                self.assertEqual(
                    utc,
                    datetime(9999, 12, 31, 23, 59, 59, 999999, tzinfo=timezone.utc),
                )

    def test_negative_offset_valid_utc_overflowing_utc_max_clamps_and_stays_ge_now(
        self,
    ):
        """When `now` is UTC-convertible (e.g. `18:58:00-05:00` == `23:58:00Z`),
        `now + 15m` succeeds locally (`19:13:00-05:00`) yet exceeds UTC max!
        `resolve()` must clamp to `18:59:59.999999-05:00` (`23:59:59.999999Z`)
        so `.astimezone(timezone.utc)` succeeds AND `ack_deadline >= now`."""
        for tz, hour in (
            (timezone(timedelta(hours=-5)), 18),
            (timezone(timedelta(hours=-12)), 11),
            (ZoneInfo("America/New_York"), 18),
        ):
            now = datetime(9999, 12, 31, hour, 58, 0, tzinfo=tz)
            with self.subTest(tz=str(tz)):
                got = self._run_resolve(now, ack_minutes=15)
                self.assertEqual(got.ack_deadline.tzinfo, tz)
                utc = got.ack_deadline.astimezone(timezone.utc)
                self.assertEqual(
                    utc,
                    datetime(9999, 12, 31, 23, 59, 59, 999999, tzinfo=timezone.utc),
                )
                self.assertGreaterEqual(got.ack_deadline, now)

    def test_negative_offset_ack_overflows_utc_but_ungoverned_ack_fits(self):
        """`18:50:00-05:00` (`23:50:00Z`) + 15m overflows UTC, while +5m
        (`_UNGOVERNED_ACK`) fits at `18:55:00-05:00` (`23:55:00Z`)."""
        tz = timezone(timedelta(hours=-5))
        now = datetime(9999, 12, 31, 18, 50, 0, tzinfo=tz)
        got = self._run_resolve(now, ack_minutes=15)
        self.assertEqual(
            got.ack_deadline, datetime(9999, 12, 31, 18, 55, 0, tzinfo=tz)
        )
        self.assertEqual(
            got.ack_deadline.astimezone(timezone.utc),
            datetime(9999, 12, 31, 23, 55, 0, tzinfo=timezone.utc),
        )
        self.assertGreaterEqual(got.ack_deadline, now)

    def test_utc_zero_offset_overflow_clamps_and_stays_utc_convertible(self):
        now = datetime(9999, 12, 31, 23, 58, 0, tzinfo=timezone.utc)
        got = self._run_resolve(now, ack_minutes=15)
        self.assertEqual(
            got.ack_deadline,
            datetime(9999, 12, 31, 23, 59, 59, 999999, tzinfo=timezone.utc),
        )
        self.assertEqual(
            got.ack_deadline.astimezone(timezone.utc),
            datetime(9999, 12, 31, 23, 59, 59, 999999, tzinfo=timezone.utc),
        )
        self.assertGreaterEqual(got.ack_deadline, now)

    def test_positive_offsets_overflow_clamp_stays_utc_convertible_and_ge_now(self):
        """For `+05:00`, `+14:00`, and `Australia/Sydney` (+11:00), clamping to
        `datetime.max.replace(tzinfo=now.tzinfo)` must NOT overflow local time,
        must convert cleanly to UTC, and must stay `>= now`."""
        for tz, expected_utc_hour in (
            (timezone(timedelta(hours=5)), 18),
            (timezone(timedelta(hours=14)), 9),
            (ZoneInfo("Australia/Sydney"), 12),
        ):
            now = datetime(9999, 12, 31, 23, 58, 0, tzinfo=tz)
            with self.subTest(tz=str(tz)):
                got = self._run_resolve(now, ack_minutes=15)
                self.assertEqual(got.ack_deadline.tzinfo, tz)
                utc = got.ack_deadline.astimezone(timezone.utc)
                self.assertEqual(utc.year, 9999)
                self.assertEqual(utc.month, 12)
                self.assertEqual(utc.day, 31)
                self.assertEqual(utc.hour, expected_utc_hour)
                self.assertGreaterEqual(got.ack_deadline, now)

    def test_naive_datetime_overflow_clamps_to_datetime_max(self):
        now = datetime(9999, 12, 31, 23, 58, 0)
        got = self._run_resolve(now, ack_minutes=15)
        self.assertIsNone(got.ack_deadline.tzinfo)
        self.assertEqual(got.ack_deadline, datetime.max)
        self.assertGreaterEqual(got.ack_deadline, now)

    def test_year_one_positive_offset_does_not_clamp_to_year_9999(self):
        tz = timezone(timedelta(hours=5))
        now = datetime(1, 1, 1, 1, 0, 0, tzinfo=tz)
        got = self._run_resolve(now, ack_minutes=15)
        self.assertEqual(got.ack_deadline.year, 1)
        utc = got.ack_deadline.astimezone(timezone.utc)
        self.assertEqual(utc, datetime(1, 1, 1, 0, 0, 0, tzinfo=timezone.utc))
        self.assertGreaterEqual(got.ack_deadline, now)


if __name__ == "__main__":
    unittest.main()
