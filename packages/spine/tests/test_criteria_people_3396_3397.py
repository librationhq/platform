"""Fail-first zero-DB unit tests for #3397 [P0] and #3396 [P1] in criteria/people.py.

Classified ``--no-database`` by ``road/suite.py`` (imports no ``db_util``).

Covers:
  - #3397 [P0] (`criteria/people.py::seal_assessment`):
      1. Cross-tenant `@property tenant_id` TOCTOU via `Audience` subclass
         rejected before any transaction or SQL.
      2. 3-way `people` & `release_id` split-brain via flipping `@property`
         rejected before any transaction or SQL.
      3. Post-validation in-place `seeds` list mutation defeated by immediate
         immutable tuple snapshotting.
      4. Metaclass `__eq__` bypass on `type(seeds)` check defeated by strict
         pointer identity (`is`).
      5. Post-validation in-place mutation of nested `thresholds` lists defeated
         by single pre-transaction serialization.
      6. `closed=True`/`closed=1`/`broken=True` connection guards, `NaN`/`Inf`
         and subclass thresholds, and `HostileRepr` safety.
  - #3396 [P1] (`criteria/people.py`):
      1. `resolve_people()`: `FlipDatetime.__le__` inverted window and
         `FlipDelta` staleness suppression rejected with `TypeError`;
         `FlipTzInfo` neutralized via single UTC re-materialization; exact
         `Expansion` enforced.
      2. `union_declared_dependencies()`: `str` subclass overriding `__ne__`
         to bypass `ontology_release` pinning rejected with `ValueError` before
         SQL; exact `Expansion` and `Audience` enforced.
      3. `_as_of_utc()`: duck-type returning `""` and `datetime` subclass
         flipping `tzinfo` rejected with `ValueError` (zero `HostileRepr`).
      4. `dedupe()` / `dedupe_recipients()`: `str` subclass on `member_ref`
         overriding `.lower()` to suppress `possible_member_ref_case_mismatch`
         rejected with `ValueError`; exact `Audience`/`Recipient`/`bool`
         enforced.

Fictional data only (`example.edu`, dialable fictional numbers).
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone, tzinfo
from types import SimpleNamespace

from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402
from packages.spine.criteria.expand import Expansion, Reached  # noqa: E402
from packages.spine.criteria import people as people_mod  # noqa: E402
from packages.spine.criteria.people import (  # noqa: E402
    NO_DOUBT_EXPANSION_CEILING,
    NO_MAGNITUDE_SEEDS,
    Audience,
    Person,
    Recipient,
    _as_of_utc,
    _canonical_card_id,
    _canonical_tenant_id,
    assert_active_card,
    dedupe,
    dedupe_recipients,
    parse_relation_law,
    resolve_people,
    seal_assessment,
    union_declared_dependencies,
)

T_A = "00000000-0000-4000-8000-000000003397"
T_B = "00000000-0000-4000-8000-000000003398"
CARD_1 = "11111111-2222-4333-8444-555555553397"
SNAP_1 = "22222222-3333-4444-8555-666666663397"
NOW = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
W0 = NOW - timedelta(hours=2)
W1 = NOW + timedelta(hours=2)
FRESH = timedelta(hours=1)


# ── Hostile / Smuggling Helpers ──────────────────────────────────────────────

class _HostileRepr:
    """Raises AssertionError if __repr__ or __str__ is ever invoked."""

    def __repr__(self) -> str:
        raise AssertionError("HostileRepr.__repr__ must never be invoked")

    def __str__(self) -> str:
        raise AssertionError("HostileRepr.__str__ must never be invoked")


class _HostileReprStr(str):
    def __repr__(self) -> str:
        raise AssertionError("HostileReprStr.__repr__ must never be invoked")


class _MetaclassEqList(type):
    """Metaclass whose __eq__ claims equality with list and tuple."""

    def __eq__(cls, other: object) -> bool:
        if other is list or other is tuple:
            return True
        return super().__eq__(other)

    def __hash__(cls) -> int:
        return super().__hash__()


class _FakeListViaMeta(metaclass=_MetaclassEqList):
    def __init__(self, items):
        self._items = list(items)

    def __bool__(self) -> bool:
        return bool(self._items)

    def __iter__(self):
        return iter(self._items)


class _FlipDatetime(datetime):
    """datetime subclass whose __le__ lies about an inverted window."""

    def __le__(self, other: object) -> bool:
        return False

    def __ge__(self, other: object) -> bool:
        return False


class _FlipDelta(timedelta):
    """timedelta subclass that passes <= 0 and hides 10-year staleness."""

    def __le__(self, other: object) -> bool:
        return False

    def __lt__(self, other: object) -> bool:
        return False

    def __gt__(self, other: object) -> bool:
        return True

    def __ge__(self, other: object) -> bool:
        return True


class _FlipTzInfo(tzinfo):
    """tzinfo subclass whose utcoffset() flips across calls."""

    def __init__(self, offsets):
        self._offsets = list(offsets)
        self.calls = 0

    def utcoffset(self, dt):
        idx = min(self.calls, len(self._offsets) - 1)
        self.calls += 1
        return self._offsets[idx]

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _EvilOntologyStr(str):
    """str subclass whose __ne__ always returns False to bypass ontology pinning."""

    def __ne__(self, other: object) -> bool:
        return False

    def __eq__(self, other: object) -> bool:
        return True

    __hash__ = str.__hash__


class _EvilLowerStr(str):
    """str subclass overriding .lower() to suppress case-mismatch detection."""

    def __new__(cls, raw: str, fake_lower: str):
        obj = super().__new__(cls, raw)
        obj._fake_lower = fake_lower
        return obj

    def lower(self) -> str:
        return self._fake_lower


class _DuckAsOf:
    """Non-datetime duck-type with astimezone() returning empty ISO string."""

    tzinfo = timezone.utc

    def astimezone(self, _tz):
        return SimpleNamespace(isoformat=lambda: "")


class _FlipTzDatetime(datetime):
    """datetime subclass whose @property tzinfo flips UTC -> None."""

    def __new__(cls, *args, **kwargs):
        obj = super().__new__(cls, *args, **kwargs)
        obj._tz_reads = 0
        return obj

    @property
    def tzinfo(self):
        self._tz_reads += 1
        return timezone.utc if self._tz_reads == 1 else None


class _FlipBool:
    """Object whose __bool__ flips True -> False across reads."""

    def __init__(self):
        self._calls = 0

    def __bool__(self) -> bool:
        self._calls += 1
        return self._calls == 1


class _TenantSwapStr(str):
    def __new__(cls, wire_val: str = T_B, spoof_val: str = T_A):
        obj = super().__new__(cls, wire_val)
        obj._spoof = spoof_val
        return obj

    def __str__(self) -> str:
        return self._spoof


class _EvilUUID(uuid.UUID):
    def __init__(self, real_val: str = T_B, spoof_val: str = T_A):
        super().__init__(real_val)
        self.__dict__["_spoof"] = spoof_val

    def __str__(self) -> str:
        return self.__dict__["_spoof"]


class _EvilDict(dict):
    pass


class _EvilList(list):
    pass


class _EvilInt(int):
    pass


def _make_cross_tenant_audience(base: Audience) -> Audience:
    """#3397 F1a: @property tenant_id flips T_A (calls 1-2) -> T_B (call 3+)."""
    reads = [0]

    class _CrossTenantAudience(Audience):
        @property
        def tenant_id(self) -> str:
            reads[0] += 1
            return T_A if reads[0] <= 2 else T_B

        @tenant_id.setter
        def tenant_id(self, _val: str) -> None:
            pass

    return _CrossTenantAudience(
        recipients=base.recipients,
        people=base.people,
        card_id=base.card_id,
        release_id=base.release_id,
        ontology_release=base.ontology_release,
        freshness_threshold_seconds=base.freshness_threshold_seconds,
        rules_applied=base.rules_applied,
        thresholds=dict(base.thresholds),
    )


def _make_split_brain_audience(
    base: Audience,
    fifty_people: tuple[Person, ...],
    one_person: tuple[Person, ...],
) -> Audience:
    """#3397 F1b: @property people returns 50 -> 0 -> 1; release_id flips to prose."""
    p_reads = [0]
    r_reads = [0]

    class _SplitBrainAudience(Audience):
        @property
        def people(self):
            p_reads[0] += 1
            if p_reads[0] in (1, 2):
                return fifty_people
            if p_reads[0] == 3:
                return ()
            return one_person

        @people.setter
        def people(self, _val) -> None:
            pass

        @property
        def release_id(self) -> str:
            r_reads[0] += 1
            if r_reads[0] <= 2:
                return "graph/v1"
            return "arbitrary free prose injected into impact.assessed"

        @release_id.setter
        def release_id(self, _val: str) -> None:
            pass

    return _SplitBrainAudience(
        recipients=base.recipients,
        tenant_id=base.tenant_id,
        card_id=base.card_id,
        ontology_release=base.ontology_release,
        freshness_threshold_seconds=base.freshness_threshold_seconds,
        rules_applied=base.rules_applied,
        thresholds=dict(base.thresholds),
    )


class _ExpansionSubclass(Expansion):
    pass


class _RecipientSubclass(Recipient):
    pass


class _PersonSubclass(Person):
    pass


# ── Recording Cursor / Conn ──────────────────────────────────────────────────

class _RecordingCursor:
    def __init__(self, conn: "_RecordingConn"):
        self._conn = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        q = " ".join(str(sql).split())
        self._conn.calls.append((q, params))
        self._rows = []
        if q == "SELECT spine.current_tenant()":
            self._rows = [(self._conn.session_tenant,)]
            return
        if q.startswith("SELECT base FROM spine.cards"):
            self._rows = [("triaged",)]
            return
        if q.startswith("INSERT INTO spine.impact_snapshots"):
            self._conn.snapshots.append(params)
            self._rows = [(SNAP_1,)]
            return
        if q.startswith("INSERT INTO spine.event_staging"):
            self._conn.events.append(params)
            return
        if q.startswith("SELECT pg_get_constraintdef"):
            self._rows = [("CHECK ((relation = ANY (ARRAY['residence'::text])))",)]
            return
        if q.startswith("SELECT min(mirrored_at)"):
            self._rows = [(NOW - timedelta(days=30),)]
            return
        if q.startswith("SELECT edge_type, expands, rule FROM graph.edge_expansion"):
            rel = params[0]
            if rel == "ontology/v0":
                self._rows = [(
                    "declared_depends_on",
                    "terminal",
                    {"expands": "terminal", "high_need_on_blocks": True},
                )]
            else:
                self._rows = [(
                    "declared_depends_on",
                    "terminal",
                    {"expands": "terminal", "high_need_on_blocks": False},
                )]
            return
        if self._conn.handler is not None:
            self._rows = list(self._conn.handler(q, params))

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _HostileBool:
    """Raises AssertionError if __bool__ or __eq__ is ever invoked."""

    def __bool__(self) -> bool:
        raise AssertionError("HostileBool.__bool__ must never be invoked")

    def __eq__(self, other: object) -> bool:
        raise AssertionError("HostileBool.__eq__ must never be invoked")


class _HostileReprUUID(uuid.UUID):
    def __repr__(self) -> str:
        raise AssertionError("HostileReprUUID.__repr__ must never be invoked")

    def __str__(self) -> str:
        raise AssertionError("HostileReprUUID.__str__ must never be invoked")


class _RaisingTzInfo(tzinfo):
    def utcoffset(self, dt):
        raise RuntimeError("hostile utcoffset boom")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BOOM"


class _RecordingConn:
    def __init__(
        self,
        *,
        session_tenant: str = T_A,
        handler=None,
        on_transaction=None,
        closed=False,
        broken=False,
        info=None,
    ):
        self.session_tenant = session_tenant
        self.handler = handler
        self.on_transaction = on_transaction
        self.closed = closed
        self.broken = broken
        self.info = info
        self.calls: list[tuple[str, object]] = []
        self.snapshots: list[tuple] = []
        self.events: list[tuple] = []
        self.tx_started = 0

    def cursor(self):
        return _RecordingCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        self.tx_started += 1
        if self.on_transaction is not None:
            self.on_transaction()
        yield


def _recipient(
    member_ref: str = "member-3397-1",
    entity_ref: str = "space-3397-a",
    *,
    as_of=None,
    membership_ref: str = "00000000-0000-4000-8000-000000009901",
    under_doubt=False,
    stale=False,
    high_need=False,
    declared=False,
) -> Recipient:
    return Recipient(
        member_ref=member_ref,
        entity_ref=entity_ref,
        entity_path=(("space-3397-seed", "contains", entity_ref),),
        relation="residence",
        source="member.declaration" if declared else "sis.housing",
        as_of=NOW - timedelta(minutes=10) if as_of is None else as_of,
        stale=stale,
        high_need=high_need,
        declared=declared,
        under_doubt=under_doubt,
        membership_ref=membership_ref,
    )


def _audience(recipients: tuple[Recipient, ...] | None = None, **kw) -> Audience:
    recs = (_recipient(),) if recipients is None else recipients
    kw.setdefault("tenant_id", T_A)
    kw.setdefault("card_id", CARD_1)
    kw.setdefault("release_id", "graph/v1")
    kw.setdefault("ontology_release", "ontology/v0")
    kw.setdefault("freshness_threshold_seconds", 3600)
    kw.setdefault("rules_applied", (("contains", "fwd"),))
    kw.setdefault(
        "thresholds",
        {"depth_bound": 3, "doubt_expansion": {"doubt": False, "relations": None}},
    )
    return dedupe(Audience(recipients=recs, **kw))


def _reg(**extra) -> dict:
    base = {
        "magnitude_seeds": NO_MAGNITUDE_SEEDS,
        "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
    }
    base.update(extra)
    return base


def _expansion(node: str = "space-3396-a", *, ontology_release: str = "ontology/v0") -> Expansion:
    return Expansion(
        reached=(Reached(node=node, depth=1, path=((node, "contains", node),)),),
        truncated_at_depth=False,
        release_id="graph/v1",
        ontology_release=ontology_release,
        rules_applied=(("contains", "fwd"),),
        thresholds={"depth_bound": 3, "doubt_expansion": {"doubt": False, "relations": None}},
    )


# ── Issue #3397 [P0]: seal_assessment hardening ──────────────────────────────

class TestIssue3397SealAssessment(unittest.TestCase):
    def test_cross_tenant_property_toctou_rejected_before_tx(self):
        """#3397 F1a: Audience subclass flipping tenant_id T_A -> T_B must be refused."""
        base = _audience()
        evil = _make_cross_tenant_audience(base)
        conn = _RecordingConn(session_tenant=T_A)
        with self.assertRaises(ValueError):
            seal_assessment(
                conn,
                audience=evil,
                criteria_version="criteria/v1",
                registry_thresholds=_reg(),
            )
        self.assertEqual(conn.tx_started, 0)
        self.assertEqual(conn.calls, [])
        self.assertEqual(conn.snapshots, [])
        self.assertEqual(conn.events, [])

    def test_3way_people_and_release_id_split_brain_rejected_before_tx(self):
        """#3397 F1b: Audience subclass splitting people (50/0/1) & release_id refused."""
        fifty_recs = tuple(_recipient(f"member-{i:03d}") for i in range(50))
        base = _audience(fifty_recs)
        evil = _make_split_brain_audience(base, base.people, (base.people[0],))
        conn = _RecordingConn(session_tenant=T_A)
        with self.assertRaises(ValueError):
            seal_assessment(
                conn,
                audience=evil,
                criteria_version="criteria/v1",
                registry_thresholds=_reg(),
            )
        self.assertEqual(conn.tx_started, 0)
        self.assertEqual(conn.calls, [])
        self.assertEqual(conn.snapshots, [])

    def test_post_validation_seeds_in_place_mutation_defeated(self):
        """#3397 F1c: mutating seeds list after validation must NOT alter sealed seeds."""
        aud = _audience()
        seeds = ["space-3397-a"]

        def _mutate_seeds():
            seeds[:] = ["arbitrary free prose\x00with NUL bytes"]

        conn = _RecordingConn(session_tenant=T_A, on_transaction=_mutate_seeds)
        sid = seal_assessment(
            conn,
            audience=aud,
            criteria_version="criteria/v1",
            registry_thresholds=_reg(),
            seeds=seeds,
        )
        self.assertEqual(sid, SNAP_1)
        self.assertEqual(len(conn.snapshots), 1)
        sealed_seeds = conn.snapshots[0][9]
        self.assertEqual(sealed_seeds, ["space-3397-a"])
        # Confirm our callback actually mutated caller's list (proving test is falsifiable).
        self.assertEqual(seeds, ["arbitrary free prose\x00with NUL bytes"])

    def test_seeds_metaclass_eq_bypass_rejected(self):
        """Metaclass __eq__ spoofing list/tuple must NOT bypass seeds type check."""
        aud = _audience()
        fake_seeds = _FakeListViaMeta(["space-3397-a"])
        # Verify the metaclass really does defeat `type(x) in (list, tuple)`:
        self.assertIn(type(fake_seeds), (list, tuple))
        conn = _RecordingConn(session_tenant=T_A)
        with self.assertRaises(ValueError):
            seal_assessment(
                conn,
                audience=aud,
                criteria_version="criteria/v1",
                registry_thresholds=_reg(),
                seeds=fake_seeds,
            )
        self.assertEqual(conn.tx_started, 0)
        self.assertEqual(conn.calls, [])

    def test_post_validation_thresholds_list_mutation_defeated(self):
        """Mutating a nested list inside registry_thresholds after validation cannot poison JSON."""
        aud = _audience()
        nested = ["token-v1"]

        def _mutate_nested():
            nested[:] = ["free prose with spaces \x00 injected post-check"]

        conn = _RecordingConn(session_tenant=T_A, on_transaction=_mutate_nested)
        seal_assessment(
            conn,
            audience=aud,
            criteria_version="criteria/v1",
            registry_thresholds=_reg(extra_tokens=nested),
        )
        sealed_thresholds = json.loads(conn.snapshots[0][5])
        self.assertEqual(sealed_thresholds["extra_tokens"], ["token-v1"])

    def test_tenant_swap_str_and_evil_uuid_on_audience_rejected(self):
        base = _audience()
        from dataclasses import replace

        for bad_t in (_TenantSwapStr(T_B, T_A), _EvilUUID(T_B, T_A)):
            with self.subTest(bad_t=type(bad_t).__name__):
                conn = _RecordingConn(session_tenant=T_A)
                with self.assertRaises(ValueError):
                    seal_assessment(
                        conn,
                        audience=replace(base, tenant_id=bad_t),
                        criteria_version="criteria/v1",
                        registry_thresholds=_reg(),
                    )
                self.assertEqual(conn.snapshots, [])
                self.assertEqual(conn.events, [])

    def test_closed_and_broken_connection_rejected_before_tx(self):
        aud = _audience()
        for kwargs in (
            {"closed": True},
            {"closed": 1},
            {"broken": True},
            {"broken": 1},
        ):
            with self.subTest(**kwargs):
                conn = _RecordingConn(session_tenant=T_A, **kwargs)
                with self.assertRaises(ValueError):
                    seal_assessment(
                        conn,
                        audience=aud,
                        criteria_version="criteria/v1",
                        registry_thresholds=_reg(),
                    )
                self.assertEqual(conn.tx_started, 0)
                self.assertEqual(conn.calls, [])

    def test_thresholds_nan_inf_subclasses_and_mixed_keys_rejected_as_value_error(self):
        aud = _audience()
        conn = _RecordingConn(session_tenant=T_A)
        bad_extras = [
            ("nan", {"extra": float("nan")}),
            ("inf", {"extra": float("inf")}),
            ("ninf", {"extra": float("-inf")}),
            ("evil_str", {"extra": _EvilOntologyStr("v1")}),
            ("evil_dict", {"extra": _EvilDict(a="v1")}),
            ("evil_list", {"extra": _EvilList(["v1"])}),
            ("evil_int", {"extra": _EvilInt(1)}),
            ("non_str_key", {1: "v1"}),
            ("evil_key", {_EvilOntologyStr("extra"): "v1"}),
            ("hostile_val", {"extra": _HostileRepr()}),
            ("hostile_key", {_HostileRepr(): "v1"}),
            ("nested_hostile_key", {"extra": {_HostileRepr(): "v1"}}),
        ]
        for label, extra in bad_extras:
            with self.subTest(case=label):
                reg = _reg()
                reg.update(extra)
                with self.assertRaises(ValueError):
                    seal_assessment(
                        conn,
                        audience=aud,
                        criteria_version="criteria/v1",
                        registry_thresholds=reg,
                    )
        self.assertEqual(conn.tx_started, 0)

    def test_hostile_repr_never_invoked_across_seal_inputs(self):
        base = _audience()
        conn = _RecordingConn(session_tenant=T_A)
        with self.assertRaises(ValueError):
            seal_assessment(
                conn,
                audience=_HostileRepr(),
                criteria_version="criteria/v1",
                registry_thresholds=_reg(),
            )
        with self.assertRaises(ValueError):
            seal_assessment(
                conn,
                audience=base,
                criteria_version=_HostileReprStr("bad version"),
                registry_thresholds=_reg(),
            )
        with self.assertRaises(ValueError):
            seal_assessment(
                conn,
                audience=base,
                criteria_version="criteria/v1",
                registry_thresholds=_reg(),
                seeds=_HostileRepr(),
            )
        self.assertEqual(conn.tx_started, 0)

    def test_positive_control_lawful_seal_succeeds(self):
        aud = _audience((_recipient("member-a"), _recipient("member-b")))
        conn = _RecordingConn(session_tenant=T_A)
        sid = seal_assessment(
            conn,
            audience=aud,
            criteria_version="criteria/v1",
            registry_thresholds=_reg(),
            seeds=["space-3397-a"],
        )
        self.assertEqual(sid, SNAP_1)
        self.assertEqual(len(conn.snapshots), 1)
        self.assertEqual(len(conn.events), 1)
        snap = conn.snapshots[0]
        evt_payload = json.loads(conn.events[0][2])
        self.assertEqual(snap[0], T_A)
        self.assertEqual(snap[1], CARD_1)
        self.assertEqual(snap[3], "graph/v1")
        self.assertEqual(snap[6], 2)
        self.assertEqual(len(json.loads(snap[7])), 2)
        self.assertEqual(evt_payload["recipient_count"], 2)
        self.assertEqual(evt_payload["graph_release_ref"], "graph/v1")
        self.assertEqual(snap[9], ["space-3397-a"])


# ── Issue #3396 [P1]: subclass & duck-type smuggling ─────────────────────────

class TestIssue3396SubclassAndDuckTypeSmuggling(unittest.TestCase):
    def test_resolve_people_rejects_flip_datetime_inverted_window(self):
        """#3396 F2a-1: FlipDatetime.__le__ cannot smuggle an inverted window."""
        w_start = _FlipDatetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
        w_end = _FlipDatetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)
        conn = _RecordingConn(session_tenant=T_A)
        with conn.cursor() as cur:
            with self.assertRaises(TypeError):
                resolve_people(
                    cur,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    expansion=_expansion(),
                    window_start=w_start,
                    window_end=w_end,
                    now=NOW,
                    freshness_threshold=FRESH,
                )
        self.assertEqual(conn.calls, [])

    def test_resolve_people_neutralizes_flip_tzinfo_clock(self):
        """#3396 F2a-tz: FlipTzInfo returning None fails; flipping offset is snapshotted once."""
        # Case 1: utcoffset returns None -> TypeError
        bad_tz = _FlipTzInfo([None])
        bad_now = datetime(2026, 12, 16, 12, 0, tzinfo=bad_tz)
        conn1 = _RecordingConn(session_tenant=T_A)
        with conn1.cursor() as cur:
            with self.assertRaises(TypeError):
                resolve_people(
                    cur,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    expansion=_expansion(),
                    window_start=W0,
                    window_end=W1,
                    now=bad_now,
                    freshness_threshold=FRESH,
                )
        self.assertEqual(conn1.calls, [])

        # Case 2: FlipTzInfo tries to flip offset after validation -> called only once!
        flip_tz = _FlipTzInfo([timedelta(0), timedelta(hours=100)])
        dt_start = datetime(2026, 12, 16, 10, 0, tzinfo=flip_tz)
        conn2 = _RecordingConn(session_tenant=T_A)
        with conn2.cursor() as cur:
            resolve_people(
                cur,
                tenant_id=T_A,
                card_id=CARD_1,
                expansion=_expansion(),
                window_start=dt_start,
                window_end=W1,
                now=NOW,
                freshness_threshold=FRESH,
            )
        self.assertEqual(flip_tz.calls, 1)

    def test_resolve_people_rejects_flip_delta_freshness_threshold(self):
        """#3396 F2a-2: FlipDelta(seconds=3600) must not silence 10-year staleness."""
        ten_years_old = NOW - timedelta(days=3650)

        def _handler(q, params):
            if q.startswith("SELECT entity_ref, member_ref"):
                return [(
                    "space-3396-a",
                    "member-old",
                    "residence",
                    "sis.housing",
                    ten_years_old,
                    ten_years_old,
                    "00000000-0000-4000-8000-000000009910",
                )]
            return []

        conn = _RecordingConn(session_tenant=T_A, handler=_handler)
        with conn.cursor() as cur:
            with self.assertRaises(TypeError):
                resolve_people(
                    cur,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    expansion=_expansion(),
                    window_start=W0,
                    window_end=W1,
                    now=NOW,
                    freshness_threshold=_FlipDelta(seconds=3600),
                )
        self.assertEqual(conn.calls, [])

    def test_resolve_people_rejects_expansion_subclass_and_duck_type(self):
        sub = _ExpansionSubclass(
            reached=(Reached(node="space-3396-a", depth=1, path=()),),
            truncated_at_depth=False,
        )
        duck = SimpleNamespace(
            reached=(SimpleNamespace(node="space-3396-a", path=(), under_doubt=False),),
            truncated_at_depth=False,
            unfollowed=(),
            unknown_seeds=(),
            included_without_named_relation=(),
            release_id="graph/v1",
            ontology_release="ontology/v0",
            rules_applied=(),
            thresholds={},
        )
        for bad_exp in (sub, duck):
            with self.subTest(exp=type(bad_exp).__name__):
                conn = _RecordingConn(session_tenant=T_A)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        resolve_people(
                            cur,
                            tenant_id=T_A,
                            card_id=CARD_1,
                            expansion=bad_exp,
                            window_start=W0,
                            window_end=W1,
                            now=NOW,
                            freshness_threshold=FRESH,
                        )
                self.assertEqual(conn.calls, [])

    def test_union_declared_dependencies_rejects_ontology_str_subclass_pin_bypass(self):
        """#3396 F2b: EvilOntologyStr.__ne__ -> False must NOT bypass ontology pin."""
        evil_ont = _EvilOntologyStr("ontology/evil-downgraded")
        exp = _expansion(ontology_release="ontology/v0")
        aud = Audience(recipients=(), tenant_id=T_A, card_id=CARD_1, ontology_release="ontology/v0")
        conn = _RecordingConn(session_tenant=T_A)
        with conn.cursor() as cur:
            with self.assertRaises(ValueError):
                union_declared_dependencies(
                    cur,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    expansion=exp,
                    audience=aud,
                    ontology_release=evil_ont,
                )
        self.assertEqual(conn.calls, [])

    def test_union_declared_dependencies_rejects_expansion_and_audience_subclasses(self):
        exp = _expansion(ontology_release="ontology/v0")
        aud = Audience(recipients=(), tenant_id=T_A, card_id=CARD_1, ontology_release="ontology/v0")
        sub_exp = _ExpansionSubclass(
            reached=exp.reached,
            truncated_at_depth=False,
            ontology_release="ontology/v0",
        )

        class _AudSub(Audience):
            pass

        sub_aud = _AudSub(recipients=(), tenant_id=T_A, card_id=CARD_1, ontology_release="ontology/v0")
        for e, a in ((sub_exp, aud), (exp, sub_aud)):
            conn = _RecordingConn(session_tenant=T_A)
            with conn.cursor() as cur:
                with self.assertRaises(ValueError):
                    union_declared_dependencies(
                        cur,
                        tenant_id=T_A,
                        card_id=CARD_1,
                        expansion=e,
                        audience=a,
                        ontology_release="ontology/v0",
                    )
            self.assertEqual(conn.calls, [])

    def test_as_of_utc_rejects_duck_type_flipping_tzinfo_and_hostile_repr(self):
        """#3396 F2c: duck-type returning '', flipping tzinfo subclass, and HostileRepr refused."""
        for bad_as_of in (
            _DuckAsOf(),
            _FlipTzDatetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc),
            _HostileRepr(),
            datetime(2026, 12, 16, 12, 0, tzinfo=_FlipTzInfo([None])),
            datetime(2026, 12, 16, 12, 0, tzinfo=_FlipTzInfo([timedelta(days=2)])),
        ):
            with self.subTest(as_of=type(bad_as_of).__name__):
                r = _recipient(as_of=bad_as_of)
                with self.assertRaises(ValueError) as caught:
                    _as_of_utc(r)
                self.assertIn("as_of", str(caught.exception))

        # Positive control: aware UTC and non-UTC datetimes normalize identically.
        plus530 = timezone(timedelta(hours=5, minutes=30))
        dt_utc = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
        dt_ist = dt_utc.astimezone(plus530)
        self.assertEqual(_as_of_utc(_recipient(as_of=dt_utc)), "2026-12-16T12:00:00+00:00")
        self.assertEqual(_as_of_utc(_recipient(as_of=dt_ist)), "2026-12-16T12:00:00+00:00")

    def test_dedupe_rejects_member_ref_str_subclass_suppressing_case_mismatch(self):
        """#3396 F2d: str subclass overriding .lower() must not hide case mismatch."""
        evil_ref = _EvilLowerStr("ab1234", fake_lower="not-a-collision")
        aud = Audience(
            recipients=(_recipient("AB1234"), _recipient(evil_ref)),
            tenant_id=T_A,
            card_id=CARD_1,
        )
        with self.assertRaises(ValueError):
            dedupe(aud)
        with self.assertRaises(ValueError):
            dedupe_recipients((_recipient("AB1234"), _recipient(evil_ref)))

    def test_dedupe_rejects_audience_recipient_subclasses_and_flip_bool(self):
        class _AudSub(Audience):
            pass

        with self.assertRaises(ValueError):
            dedupe(_AudSub(recipients=(_recipient(),), tenant_id=T_A, card_id=CARD_1))
        with self.assertRaises(ValueError):
            dedupe_recipients((_RecipientSubclass(
                member_ref="m-1",
                entity_ref="s-1",
                entity_path=(),
                relation="residence",
                source="sis.housing",
                as_of=NOW,
            ),))
        with self.assertRaises(ValueError):
            dedupe_recipients((_recipient(under_doubt=_FlipBool()),))
        with self.assertRaises(ValueError):
            parse_relation_law(_EvilOntologyStr("CHECK ((relation = ANY (ARRAY['residence'::text])))"))

    def test_positive_control_lawful_resolve_union_and_dedupe(self):
        ten_years_old = NOW - timedelta(days=3650)

        def _resolve_handler(q, params):
            if q.startswith("SELECT entity_ref, member_ref"):
                return [(
                    "space-3396-a",
                    "AB1234",
                    "residence",
                    "sis.housing",
                    ten_years_old,
                    ten_years_old,
                    "00000000-0000-4000-8000-000000009911",
                )]
            if q.startswith("SELECT DISTINCT entity_ref FROM spine.memberships"):
                return [("space-3396-a",)]
            if q.startswith("SELECT DISTINCT relation FROM spine.memberships"):
                return [("residence",)]
            return []

        conn_r = _RecordingConn(session_tenant=T_A, handler=_resolve_handler)
        exp = _expansion(ontology_release="ontology/v0")
        with conn_r.cursor() as cur:
            aud = resolve_people(
                cur,
                tenant_id=T_A,
                card_id=CARD_1,
                expansion=exp,
                window_start=W0,
                window_end=W1,
                now=NOW,
                freshness_threshold=FRESH,
            )
        self.assertEqual(aud.stale_sources, ("sis.housing",))
        self.assertTrue(aud.recipients[0].stale)

        def _union_handler(q, params):
            if q.startswith("SELECT target_ref, member_ref"):
                return [(
                    "space-3396-a",
                    "ab1234",
                    "blocks my access",
                    NOW - timedelta(days=2),
                    "space",
                    "00000000-0000-4000-8000-000000009912",
                )]
            return []

        conn_u = _RecordingConn(session_tenant=T_A, handler=_union_handler)
        with conn_u.cursor() as cur:
            unioned = union_declared_dependencies(
                cur,
                tenant_id=T_A,
                card_id=CARD_1,
                expansion=exp,
                audience=aud,
                ontology_release="ontology/v0",
            )
        self.assertEqual(len(unioned.recipients), 2)
        self.assertTrue(unioned.recipients[1].high_need)
        deduped = dedupe(unioned)
        self.assertEqual(deduped.possible_member_ref_case_mismatch, ("AB1234", "ab1234"))


# ── Attacker Round 1 Cures (4 P1 + 5 P2) ─────────────────────────────────────

class TestAttackerRound1Cures(unittest.TestCase):
    def test_p1_1_conn_closed_broken_and_tx_status_fail_closed(self):
        """P1-1: HostileBool/EvilInt on closed/broken and INERROR/UNKNOWN/ACTIVE fail closed."""
        aud = _audience()
        for kwargs in (
            {"closed": _HostileBool()},
            {"closed": _EvilInt(1)},
            {"closed": _EvilInt(0)},
            {"closed": "no"},
            {"broken": _HostileBool()},
            {"broken": _EvilInt(1)},
            {"broken": _EvilInt(0)},
            {"info": SimpleNamespace(transaction_status=TransactionStatus.INERROR)},
            {"info": SimpleNamespace(transaction_status=TransactionStatus.UNKNOWN)},
            {"info": SimpleNamespace(transaction_status=TransactionStatus.ACTIVE)},
        ):
            with self.subTest(**{k: type(v).__name__ for k, v in kwargs.items()}):
                conn = _RecordingConn(session_tenant=T_A, **kwargs)
                with self.assertRaises(ValueError):
                    seal_assessment(
                        conn,
                        audience=aud,
                        criteria_version="criteria/v1",
                        registry_thresholds=_reg(),
                    )
                self.assertEqual(conn.tx_started, 0)
                self.assertEqual(conn.calls, [])

        # Positive controls: exact 0 / False and IDLE / INTRANS succeed.
        for st in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            conn_ok = _RecordingConn(
                session_tenant=T_A,
                closed=0,
                broken=0,
                info=SimpleNamespace(transaction_status=st),
            )
            sid = seal_assessment(
                conn_ok,
                audience=aud,
                criteria_version="criteria/v1",
                registry_thresholds=_reg(),
            )
            self.assertEqual(sid, SNAP_1)

    def test_p1_2_hostile_repr_never_crashes_uuid_or_tenancy_guards(self):
        """P1-2: HostileRepr / subclass on tenant_id/card_id raises ValueError cleanly."""
        exp = _expansion()
        aud = Audience(recipients=(), tenant_id=T_A, card_id=CARD_1, ontology_release="ontology/v0")
        for bad in (_HostileRepr(), _HostileReprStr(T_A), _HostileReprUUID(T_A)):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(ValueError):
                    _canonical_tenant_id(bad)
                with self.assertRaises(ValueError):
                    _canonical_card_id(bad)
                conn = _RecordingConn(session_tenant=T_A)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        assert_active_card(cur, bad, CARD_1)
                    with self.assertRaises(ValueError):
                        assert_active_card(cur, T_A, bad)
                    with self.assertRaises(ValueError):
                        resolve_people(
                            cur,
                            tenant_id=bad,
                            card_id=CARD_1,
                            expansion=exp,
                            window_start=W0,
                            window_end=W1,
                            now=NOW,
                            freshness_threshold=FRESH,
                        )
                    with self.assertRaises(ValueError):
                        resolve_people(
                            cur,
                            tenant_id=T_A,
                            card_id=bad,
                            expansion=exp,
                            window_start=W0,
                            window_end=W1,
                            now=NOW,
                            freshness_threshold=FRESH,
                        )
                    with self.assertRaises(ValueError):
                        union_declared_dependencies(
                            cur,
                            tenant_id=bad,
                            card_id=CARD_1,
                            expansion=exp,
                            audience=aud,
                            ontology_release="ontology/v0",
                        )
                    with self.assertRaises(ValueError):
                        union_declared_dependencies(
                            cur,
                            tenant_id=T_A,
                            card_id=bad,
                            expansion=exp,
                            audience=aud,
                            ontology_release="ontology/v0",
                        )

    def test_p1_3_uninitialized_object_new_dataclasses_raise_value_error(self):
        """P1-3: object.__new__ / stripped __dict__ raises ValueError, never AttributeError."""
        bare_aud = object.__new__(Audience)
        bare_person = object.__new__(Person)
        bare_recip = object.__new__(Recipient)
        bare_exp = object.__new__(Expansion)
        bare_reached = object.__new__(Reached)

        conn = _RecordingConn(session_tenant=T_A)
        with self.assertRaises(ValueError):
            seal_assessment(
                conn,
                audience=bare_aud,
                criteria_version="criteria/v1",
                registry_thresholds=_reg(),
            )
        base_aud = _audience()
        from dataclasses import replace

        with self.assertRaises(ValueError):
            seal_assessment(
                conn,
                audience=replace(base_aud, people=(bare_person,)),
                criteria_version="criteria/v1",
                registry_thresholds=_reg(),
            )
        with self.assertRaises(ValueError):
            seal_assessment(
                conn,
                audience=replace(base_aud, recipients=(bare_recip,)),
                criteria_version="criteria/v1",
                registry_thresholds=_reg(),
            )
        with self.assertRaises(ValueError):
            dedupe(bare_aud)
        with self.assertRaises(ValueError):
            dedupe_recipients((bare_recip,))
        with self.assertRaises(ValueError):
            _as_of_utc(bare_recip)
        with conn.cursor() as cur:
            with self.assertRaises(ValueError):
                resolve_people(
                    cur,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    expansion=bare_exp,
                    window_start=W0,
                    window_end=W1,
                    now=NOW,
                    freshness_threshold=FRESH,
                )
            with self.assertRaises(ValueError):
                resolve_people(
                    cur,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    expansion=Expansion(reached=(bare_reached,), truncated_at_depth=False),
                    window_start=W0,
                    window_end=W1,
                    now=NOW,
                    freshness_threshold=FRESH,
                )
            with self.assertRaises(ValueError):
                union_declared_dependencies(
                    cur,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    expansion=bare_exp,
                    audience=base_aud,
                    ontology_release="ontology/v0",
                )
            with self.assertRaises(ValueError):
                union_declared_dependencies(
                    cur,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    expansion=_expansion(),
                    audience=bare_aud,
                    ontology_release="ontology/v0",
                )

    def test_p1_4_as_of_and_placed_at_normalized_to_utc_and_raising_utcoffset_caught(self):
        """P1-4: FlipTzInfo on as_of/placed_at called once; RuntimeError in utcoffset caught."""
        # 1. resolve_people stores UTC as_of so _as_of_utc never re-invokes FlipTzInfo.
        flip_as_of_tz = _FlipTzInfo([timedelta(0), None])
        row_as_of = datetime(2026, 12, 16, 11, 30, tzinfo=flip_as_of_tz)

        def _res_handler(q, params):
            if q.startswith("SELECT entity_ref, member_ref"):
                return [(
                    "space-3396-a",
                    "member-tz",
                    "residence",
                    "sis.housing",
                    row_as_of,
                    NOW - timedelta(days=1),
                    "00000000-0000-4000-8000-000000009921",
                )]
            if q.startswith("SELECT DISTINCT entity_ref FROM spine.memberships"):
                return [("space-3396-a",)]
            if q.startswith("SELECT DISTINCT relation FROM spine.memberships"):
                return [("residence",)]
            return []

        conn_r = _RecordingConn(session_tenant=T_A, handler=_res_handler)
        with conn_r.cursor() as cur:
            aud = resolve_people(
                cur,
                tenant_id=T_A,
                card_id=CARD_1,
                expansion=_expansion(),
                window_start=W0,
                window_end=W1,
                now=NOW,
                freshness_threshold=FRESH,
            )
        self.assertIs(aud.recipients[0].as_of.tzinfo, timezone.utc)
        self.assertEqual(_as_of_utc(aud.recipients[0]), "2026-12-16T11:30:00+00:00")
        self.assertEqual(flip_as_of_tz.calls, 1)

        # 2. union_declared_dependencies normalizes placed_at to UTC and rejects naive placed_at.
        flip_placed_tz = _FlipTzInfo([timedelta(hours=2), None])
        row_placed = datetime(2026, 12, 16, 10, 0, tzinfo=flip_placed_tz)

        def _union_handler(q, params):
            if q.startswith("SELECT target_ref, member_ref"):
                return [(
                    "space-3396-a",
                    "member-decl",
                    "blocks access",
                    row_placed,
                    "space",
                    "00000000-0000-4000-8000-000000009922",
                )]
            return []

        conn_u = _RecordingConn(session_tenant=T_A, handler=_union_handler)
        with conn_u.cursor() as cur:
            unioned = union_declared_dependencies(
                cur,
                tenant_id=T_A,
                card_id=CARD_1,
                expansion=_expansion(),
                audience=aud,
                ontology_release="ontology/v0",
            )
        self.assertIs(unioned.recipients[-1].as_of.tzinfo, timezone.utc)
        self.assertEqual(_as_of_utc(unioned.recipients[-1]), "2026-12-16T08:00:00+00:00")
        self.assertEqual(flip_placed_tz.calls, 1)

        naive_placed = datetime(2026, 12, 16, 10, 0)

        def _naive_union_handler(q, params):
            if q.startswith("SELECT target_ref, member_ref"):
                return [(
                    "space-3396-a",
                    "member-decl",
                    "blocks access",
                    naive_placed,
                    "space",
                    "00000000-0000-4000-8000-000000009923",
                )]
            return []

        conn_naive = _RecordingConn(session_tenant=T_A, handler=_naive_union_handler)
        with conn_naive.cursor() as cur:
            with self.assertRaises(ValueError):
                union_declared_dependencies(
                    cur,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    expansion=_expansion(),
                    audience=aud,
                    ontology_release="ontology/v0",
                )

        # 3. RuntimeError raised inside tzinfo.utcoffset() is caught cleanly.
        boom_dt = datetime(2026, 12, 16, 12, 0, tzinfo=_RaisingTzInfo())
        with self.assertRaises(ValueError):
            _as_of_utc(_recipient(as_of=boom_dt))
        conn_boom = _RecordingConn(session_tenant=T_A)
        with conn_boom.cursor() as cur:
            with self.assertRaises(TypeError):
                resolve_people(
                    cur,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    expansion=_expansion(),
                    window_start=W0,
                    window_end=W1,
                    now=boom_dt,
                    freshness_threshold=FRESH,
                )

    def test_p2_1_seal_assessment_rejects_bad_person_member_ref(self):
        """P2-1: Person.member_ref must be a visible exact str (no HostileRepr/blank)."""
        from dataclasses import replace

        base = _audience()
        conn = _RecordingConn(session_tenant=T_A)
        for bad_ref in (_HostileRepr(), _HostileReprStr("m1"), "", "   ", "\u200b"):
            with self.subTest(bad_ref=type(bad_ref).__name__):
                bad_person = replace(base.people[0], member_ref=bad_ref)
                with self.assertRaises(ValueError):
                    seal_assessment(
                        conn,
                        audience=replace(base, people=(bad_person,)),
                        criteria_version="criteria/v1",
                        registry_thresholds=_reg(),
                    )
        self.assertEqual(conn.tx_started, 0)

    def test_p2_2_dedupe_rejects_whitespace_and_invisible_ids(self):
        """P2-2: dedupe rejects whitespace-only / invisible card_id and tenant_id."""
        for blank in ("   ", "\t\n", "\u200b", "\u00a0"):
            with self.subTest(blank=repr(blank)):
                with self.assertRaises(ValueError):
                    dedupe(Audience(recipients=(_recipient(),), tenant_id=blank, card_id=CARD_1))
                with self.assertRaises(ValueError):
                    dedupe(Audience(recipients=(_recipient(),), tenant_id=T_A, card_id=blank))

    def test_p2_3_snapshot_recipients_validates_entity_path_against_hostile_repr(self):
        """P2-3: _snapshot_recipients rejects HostileRepr on entity_path and edge elements."""
        for bad_path in (
            _HostileRepr(),
            ((_HostileRepr(), "contains", "space-a"),),
            (("space-a", _HostileRepr(), "space-b"),),
            (("space-a", "contains", _HostileRepr()),),
        ):
            r = Recipient(
                member_ref="member-1",
                entity_ref="space-a",
                entity_path=bad_path,
                relation="residence",
                source="sis.housing",
                as_of=NOW,
                membership_ref="00000000-0000-4000-8000-000000009931",
            )
            with self.assertRaises(ValueError):
                dedupe_recipients((r,))
            with self.assertRaises(ValueError):
                dedupe(Audience(recipients=(r,), tenant_id=T_A, card_id=CARD_1))

    def test_p2_4_resolve_people_deep_copies_expansion_thresholds(self):
        """P2-4: mutating nested lists inside expansion.thresholds cannot mutate audience.thresholds."""
        nested_rel = ["below"]
        exp = Expansion(
            reached=(Reached(node="space-3396-a", depth=1, path=(("space-3396-a", "contains", "space-3396-a"),)),),
            truncated_at_depth=False,
            release_id="graph/v1",
            ontology_release="ontology/v0",
            rules_applied=(("contains", "fwd"),),
            thresholds={"depth_bound": 3, "doubt_expansion": {"doubt": True, "relations": nested_rel}},
        )
        conn = _RecordingConn(session_tenant=T_A)
        with conn.cursor() as cur:
            aud = resolve_people(
                cur,
                tenant_id=T_A,
                card_id=CARD_1,
                expansion=exp,
                window_start=W0,
                window_end=W1,
                now=NOW,
                freshness_threshold=FRESH,
            )
        nested_rel.append("tampered post-resolve prose")
        self.assertEqual(aud.thresholds["doubt_expansion"]["relations"], ["below"])

    def test_p2_5_union_declared_dependencies_requires_exact_dict_rules(self):
        """P2-5: non-dict or dict-subclass return from expansion_rules is refused."""
        aud = Audience(recipients=(), tenant_id=T_A, card_id=CARD_1, ontology_release="ontology/v0")
        for bad_rules in (_EvilDict(declared_depends_on={"high_need_on_blocks": True}), ["not-a-dict"], None):
            with self.subTest(rules=type(bad_rules).__name__):
                conn = _RecordingConn(session_tenant=T_A)
                with mock.patch.object(people_mod, "expansion_rules", return_value=bad_rules):
                    with conn.cursor() as cur:
                        with self.assertRaises(ValueError):
                            union_declared_dependencies(
                                cur,
                                tenant_id=T_A,
                                card_id=CARD_1,
                                expansion=_expansion(),
                                audience=aud,
                                ontology_release="ontology/v0",
                            )


if __name__ == "__main__":
    unittest.main()
