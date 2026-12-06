"""Zero-DB unit tests for #1188: single-snapshot `read_send_posture`.

Drives `packages.spine.console.posture.read_send_posture` through its public
entry point against a faithful in-memory MVCC snapshot simulator and real
psycopg3 query compilation. Fails RED before the cure (4 autocommit statements
taking separate snapshots) and passes GREEN once `read_send_posture` reads all
fields from one SQL statement (one PostgreSQL MVCC snapshot).
"""
from __future__ import annotations

import copy
import pathlib
import re
import sys
import unittest
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg._queries import PostgresQuery  # noqa: E402
from psycopg.adapt import Transformer  # noqa: E402
from pydantic import ValidationError  # noqa: E402

from packages.spine.console import posture as posture_mod  # noqa: E402
from packages.spine.console.posture import SendPosture, read_send_posture  # noqa: E402

T_CAMPUS = "00000000-0000-4000-8000-000000000011"
T_OTHER = "00000000-0000-4000-8000-000000000022"
T_MISSING = "00000000-0000-4000-8000-000000000099"

BASE_TIME = datetime(2026, 8, 13, 9, 30, tzinfo=timezone.utc)

FREEZE_ONE = "freeze one: a burst main in Cadwell Commons"
LIFT_ONE = "freeze one is over: the main is capped"
FREEZE_TWO = "freeze two: a gas smell in the north stair"


@dataclass(frozen=True)
class _Episode:
    episode_id: str
    episode_seq: int
    scope: str
    tenant_id: str | None
    action: str
    actor_ref: str
    reason: str
    at: datetime


class _World:
    """In-memory PostgreSQL tables backing `read_send_posture`."""

    def __init__(self) -> None:
        self.send_policy: dict[str, dict[str, bool]] = {
            "global_send_freeze": {"frozen": False},
        }
        self.tenant_send_freeze: dict[str, bool] = {}
        self.tenants: dict[str, datetime | None] = {
            T_CAMPUS: None,
            T_OTHER: None,
        }
        self.episodes: list[_Episode] = []
        self._seq = 0

    def snapshot(self) -> _World:
        return copy.deepcopy(self)

    def set_freeze(
        self,
        *,
        actor_ref: str,
        reason: str,
        frozen: bool,
        tenant_id: str | None,
        at: datetime,
    ) -> str:
        self._seq += 1
        ep_id = f"00000000-0000-4000-8000-{self._seq:012d}"
        if tenant_id is None:
            self.send_policy["global_send_freeze"] = {"frozen": frozen}
            scope = "global"
        else:
            self.tenant_send_freeze[tenant_id] = frozen
            scope = "tenant"
        self.episodes.append(
            _Episode(
                episode_id=ep_id,
                episode_seq=self._seq,
                scope=scope,
                tenant_id=tenant_id,
                action="frozen" if frozen else "unfrozen",
                actor_ref=actor_ref,
                reason=reason,
                at=at,
            )
        )
        return ep_id

    def eval_fence(self, tenant_id: str) -> tuple[bool, bool]:
        pol = self.send_policy.get("global_send_freeze")
        frozen_globally = True if pol is None else bool(pol["frozen"])
        frozen_for_campus = bool(self.tenant_send_freeze.get(tenant_id, False))
        return frozen_globally, frozen_for_campus

    def eval_beat(self, tenant_id: str) -> tuple[datetime | None] | None:
        if tenant_id not in self.tenants:
            return None
        return (self.tenants[tenant_id],)

    def eval_campus_episode(
        self, tenant_id: str, action: str
    ) -> tuple[str] | None:
        matches = [
            e
            for e in self.episodes
            if e.scope == "tenant"
            and e.tenant_id == tenant_id
            and e.action == action
        ]
        if not matches:
            return None
        best = max(matches, key=lambda e: e.episode_seq)
        return (best.episode_id,)

    def eval_shown_episode(
        self, tenant_id: str, scope: str
    ) -> tuple[str, str, datetime] | None:
        matches = [
            e
            for e in self.episodes
            if e.scope == scope
            and e.action == "frozen"
            and (scope == "global" or e.tenant_id == tenant_id)
        ]
        if not matches:
            return None
        best = max(matches, key=lambda e: (e.at, e.episode_seq))
        return (best.actor_ref, best.reason, best.at)


class _FakeCursor:
    def __init__(self, conn: _FakeConn) -> None:
        self._conn = conn
        self._row = None

    def __enter__(self) -> _FakeCursor:
        return self

    def __exit__(self, *exc) -> bool:
        return False

    def execute(self, query: str, params=None) -> _FakeCursor:
        sql = " ".join(query.split())
        self._conn.executed.append((sql, params))
        if self._conn._in_rr_tx:
            if self._conn._pinned is None:
                self._conn._pinned = self._conn.world.snapshot()
            snap = self._conn._pinned
        else:
            snap = self._conn.world.snapshot()

        upper = sql.upper()
        if upper.startswith("SET TRANSACTION") or upper.startswith("SET LOCAL TRANSACTION"):
            if "REPEATABLE READ" in upper:
                self._conn._in_rr_tx = True
            self._row = None
        elif upper.startswith("WITH FENCE AS"):
            t = params["t"]
            fg, fc = snap.eval_fence(t)
            beat = snap.eval_beat(t)
            last_beat_at = beat[0] if beat else None
            cep = snap.eval_campus_episode(t, "frozen" if fc else "unfrozen")
            campus_episode = cep[0] if cep else None
            if fg or fc:
                scope = "global" if fg else "tenant"
                ep = snap.eval_shown_episode(t, scope)
                actor_ref, reason, at = ep if ep else (None, None, None)
            else:
                actor_ref, reason, at = None, None, None
            self._row = (
                fg,
                fc,
                last_beat_at,
                campus_episode,
                actor_ref,
                reason,
                at,
            )
        elif "FROZEN_GLOBALLY" in upper and "FROZEN_FOR_CAMPUS" in upper:
            self._row = snap.eval_fence(params["t"])
        elif "LAST_BEAT_AT" in upper and "SPINE.TENANTS" in upper:
            self._row = snap.eval_beat(params["t"])
        elif "EPISODE_ID::TEXT" in upper and "SPINE.SEND_FREEZE_EPISODES" in upper:
            self._row = snap.eval_campus_episode(params["t"], params["a"])
        elif "ACTOR_REF, REASON, AT" in upper and "SPINE.SEND_FREEZE_EPISODES" in upper:
            self._row = snap.eval_shown_episode(params["t"], params["s"])
        else:
            raise AssertionError(f"unexpected SQL executed by read_send_posture: {sql}")

        self._conn.statements += 1
        if self._conn.after and self._conn.statements == self._conn.after:
            self._conn.act()
        return self

    def fetchone(self):
        return self._row


class _FakeConn:
    """Autocommit connection simulator with per-statement snapshot interleaving.

    Deliberately does NOT implement `.transaction()` when `forbid_tx=True` so
    tests can prove `read_send_posture` opens no transaction (safe even inside
    a caller's already-open READ COMMITTED transaction).
    """

    def __init__(
        self,
        world: _World,
        *,
        after: int = 0,
        act=None,
        forbid_tx: bool = False,
    ) -> None:
        self.world = world
        self.after = after
        self.act = act or (lambda: None)
        self.forbid_tx = forbid_tx
        self.statements = 0
        self.executed: list[tuple[str, dict | None]] = []
        self._in_rr_tx = False
        self._pinned: _World | None = None

    def cursor(self) -> _FakeCursor:
        return _FakeCursor(self)

    def transaction(self):
        if self.forbid_tx:
            raise AssertionError(
                "read_send_posture opened a transaction; a single SQL "
                "statement takes one MVCC snapshot without opening a "
                "transaction or breaking callers already inside one"
            )
        conn = self

        class _Tx:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                conn._in_rr_tx = False
                conn._pinned = None
                return False

        return _Tx()


class _FixedRowConn:
    """Stub connection that returns one canned tuple to test Python edge guards."""

    def __init__(self, row: tuple) -> None:
        self._row = row
        self.calls = 0

    def cursor(self):
        parent = self

        class _Cur:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, query, params=None):
                parent.calls += 1
                return self

            def fetchone(self):
                return parent._row

        return _Cur()


class SendPostureSingleSnapshotTest(unittest.TestCase):
    def _episode_by_id(self, world: _World, ep_id: str | None) -> _Episode:
        self.assertIsNotNone(ep_id, "expected non-None campus_episode")
        found = [e for e in world.episodes if e.episode_id == ep_id]
        self.assertEqual(len(found), 1, f"no unique episode for {ep_id!r}")
        return found[0]

    # ── core #1188 race & single-statement contract ──────────────────────
    def test_interleaved_lift_and_rethrow_never_splits_campus_episode_from_shown_freeze(self):
        """Reproduces #1188 without PostgreSQL: colleague lifts freeze one and
        throws freeze two after every possible statement boundary. Fails RED
        when `read_send_posture` splits across autocommit statements."""
        world = _World()
        world.set_freeze(
            actor_ref="R.Okafor",
            reason=FREEZE_ONE,
            frozen=True,
            tenant_id=T_CAMPUS,
            at=BASE_TIME,
        )
        probe = _FakeConn(world)
        read_send_posture(probe, tenant_id=T_CAMPUS)
        self.assertGreater(probe.statements, 0)

        wrong: list[str] = []
        for after in range(1, probe.statements):
            w = _World()
            w.set_freeze(
                actor_ref="R.Okafor",
                reason=FREEZE_ONE,
                frozen=True,
                tenant_id=T_CAMPUS,
                at=BASE_TIME,
            )

            def colleague():
                w.set_freeze(
                    actor_ref="D.Rivera",
                    reason=LIFT_ONE,
                    frozen=False,
                    tenant_id=T_CAMPUS,
                    at=BASE_TIME + timedelta(seconds=1),
                )
                w.set_freeze(
                    actor_ref="D.Rivera",
                    reason=FREEZE_TWO,
                    frozen=True,
                    tenant_id=T_CAMPUS,
                    at=BASE_TIME + timedelta(seconds=2),
                )

            conn = _FakeConn(w, after=after, act=colleague, forbid_tx=True)
            p = read_send_posture(conn, tenant_id=T_CAMPUS)
            self.assertEqual(conn.statements, probe.statements)
            ep = self._episode_by_id(w, p.campus_episode)
            if p.frozen_for_campus and ep.action != "frozen":
                wrong.append(f"after {after}: keyed to {ep.action!r}")
            if p.scope == "tenant" and (ep.actor_ref, ep.reason) != (
                p.thrown_by,
                p.reason,
            ):
                wrong.append(
                    f"after {after}: shows {p.thrown_by!r}/{p.reason!r} "
                    f"but keyed to {ep.actor_ref!r}/{ep.reason!r}"
                )
        self.assertEqual(wrong, [])
        self.assertEqual(
            probe.statements,
            1,
            f"read_send_posture ran {probe.statements} statements; a single "
            "SQL statement guarantees one MVCC snapshot even inside an open "
            "READ COMMITTED caller transaction",
        )

    def test_interleaved_lift_alone_never_returns_frozen_with_unfrozen_key(self):
        """Colleague lifts freeze one mid-read (leaving campus OPEN). Under one
        snapshot, the answer is wholly before or wholly after the lift."""
        w = _World()
        w.set_freeze(
            actor_ref="R.Okafor",
            reason=FREEZE_ONE,
            frozen=True,
            tenant_id=T_CAMPUS,
            at=BASE_TIME,
        )

        def colleague():
            w.set_freeze(
                actor_ref="D.Rivera",
                reason=LIFT_ONE,
                frozen=False,
                tenant_id=T_CAMPUS,
                at=BASE_TIME + timedelta(seconds=1),
            )

        conn = _FakeConn(w, after=1, act=colleague, forbid_tx=True)
        p = read_send_posture(conn, tenant_id=T_CAMPUS)
        ep = self._episode_by_id(w, p.campus_episode)
        self.assertFalse(p.sends_open)
        self.assertTrue(p.frozen_for_campus)
        self.assertEqual(ep.action, "frozen")
        self.assertEqual((p.scope, p.thrown_by, p.reason), ("tenant", "R.Okafor", FREEZE_ONE))

    def test_opens_no_transaction_so_open_caller_transactions_never_fail(self):
        """`read_send_posture` executes one SELECT and never calls
        `conn.transaction()`, so it cannot fail with ActiveSqlTransaction or
        mutate transaction mode when called inside an open caller transaction."""
        w = _World()
        conn = _FakeConn(w, forbid_tx=True)
        p = read_send_posture(conn, tenant_id=T_CAMPUS)
        self.assertEqual(conn.statements, 1)
        self.assertTrue(p.sends_open)

    # ── SQL structure, compilation & mutation-killing invariants ─────────
    def test_posture_sql_compiles_with_psycopg3_and_single_tenant_param(self):
        """Real psycopg3 parameter compilation verifies the exact SQL template
        binds `%(t)s` cleanly to `$1` with no syntax or placeholder errors."""
        sql = posture_mod._POSTURE
        q = PostgresQuery(Transformer())
        q.convert(sql, {"t": T_CAMPUS})
        self.assertEqual(len(q.params), 1)
        rendered = q.query.decode("utf-8")
        self.assertGreaterEqual(rendered.count("$1"), 4)
        self.assertNotIn("%(", rendered)

    def test_posture_sql_preserves_fence_verbatim_and_all_ordering_and_tenant_laws(self):
        """Pins the load-bearing SQL predicates and ORDER BY clauses so
        mutations cannot silently weaken tenant scoping or ordering laws."""
        sql = posture_mod._POSTURE
        norm = " ".join(sql.split())

        # _FENCE is embedded verbatim in its own CTE; last_beat_at is never inside _FENCE.
        self.assertIn(posture_mod._FENCE, sql)
        self.assertNotIn("last_beat_at", posture_mod._FENCE)
        self.assertIn("WITH fence AS ( SELECT " + posture_mod._FENCE + " )", norm)

        # Fail-closed global default & fail-open campus default remain intact.
        self.assertIn("WHERE p.policy_key = 'global_send_freeze'), true)", posture_mod._FENCE)
        self.assertIn("WHERE f.tenant_id = %(t)s), false)", posture_mod._FENCE)

        # Heartbeat leg is a separate LEFT JOIN LATERAL with explicit tenant scope.
        self.assertRegex(
            norm,
            r"LEFT JOIN LATERAL \(\s*SELECT [a-z_.]*last_beat_at FROM spine\.tenants\b[^)]*"
            r"WHERE [a-z_.]*tenant_id = %\(t\)s[^)]*\) beat ON true",
        )

        # Campus episode leg: tenant scope, conditional action, episode_seq DESC ALONE (not at DESC).
        campus_match = re.search(
            r"LEFT JOIN LATERAL \((.*?)\) campus_ep ON true", norm
        )
        self.assertIsNotNone(campus_match, "missing campus_ep LATERAL leg")
        campus_sql = campus_match.group(1)
        self.assertIn("scope = 'tenant'", campus_sql)
        self.assertIn("tenant_id = %(t)s", campus_sql)
        self.assertIn("CASE WHEN fence.frozen_for_campus THEN 'frozen' ELSE 'unfrozen' END", campus_sql)
        self.assertIn("ORDER BY episode_seq DESC LIMIT 1", campus_sql)
        self.assertNotIn("at DESC", campus_sql)

        # Shown episode leg: open guard, global-wider-truth scope, action='frozen',
        # tenant predicate on tenant arm, and `ORDER BY at DESC, episode_seq DESC` in that exact order.
        shown_match = re.search(
            r"LEFT JOIN LATERAL \((.*?)\) shown_ep ON true", norm
        )
        self.assertIsNotNone(shown_match, "missing shown_ep LATERAL leg")
        shown_sql = shown_match.group(1)
        self.assertIn("(fence.frozen_globally OR fence.frozen_for_campus)", shown_sql)
        self.assertIn("CASE WHEN fence.frozen_globally THEN 'global' ELSE 'tenant' END", shown_sql)
        self.assertIn("action = 'frozen'", shown_sql)
        self.assertRegex(shown_sql, r"\(fence\.frozen_globally OR [a-z_.]*tenant_id = %\(t\)s\)")
        self.assertIn("ORDER BY at DESC, episode_seq DESC LIMIT 1", shown_sql)

        # Pin exact SELECT column order so SQL and Python tuple unpacking cannot drift.
        select_match = re.search(r"\) SELECT (.*?) FROM fence\b", norm)
        self.assertIsNotNone(select_match, "missing outer SELECT list")
        cols = [c.strip() for c in select_match.group(1).split(",")]
        self.assertEqual(
            cols,
            [
                "fence.frozen_globally",
                "fence.frozen_for_campus",
                "beat.last_beat_at",
                "campus_ep.campus_episode",
                "shown_ep.actor_ref",
                "shown_ep.reason",
                "shown_ep.at",
            ],
        )

    # ── behavioral matrix & boundary conditions ──────────────────────────
    def test_pristine_campus_is_open_with_no_beat_and_no_episodes(self):
        w = _World()
        p = read_send_posture(_FakeConn(w, forbid_tx=True), tenant_id=T_CAMPUS)
        self.assertEqual(
            p,
            SendPosture(
                sends_open=True,
                frozen_globally=False,
                frozen_for_campus=False,
                thrown_by=None,
                reason=None,
                at=None,
                scope=None,
                last_beat_at=None,
                campus_episode=None,
            ),
        )

    def test_missing_global_policy_row_fails_closed_as_frozen(self):
        w = _World()
        del w.send_policy["global_send_freeze"]
        p = read_send_posture(_FakeConn(w, forbid_tx=True), tenant_id=T_CAMPUS)
        self.assertFalse(p.sends_open)
        self.assertTrue(p.frozen_globally)
        self.assertFalse(p.frozen_for_campus)
        self.assertIsNone(p.scope)
        self.assertIsNone(p.thrown_by)
        self.assertIsNone(p.reason)
        self.assertIsNone(p.at)

    def test_missing_tenant_row_reads_none_heartbeat_without_error(self):
        w = _World()
        p = read_send_posture(_FakeConn(w, forbid_tx=True), tenant_id=T_MISSING)
        self.assertTrue(p.sends_open)
        self.assertIsNone(p.last_beat_at)
        self.assertIsNone(p.campus_episode)

    def test_lifted_campus_shows_no_episode_but_keys_to_lift_and_keeps_beat(self):
        w = _World()
        beat = BASE_TIME + timedelta(minutes=5)
        w.tenants[T_CAMPUS] = beat
        w.set_freeze(
            actor_ref="R.Okafor",
            reason=FREEZE_ONE,
            frozen=True,
            tenant_id=T_CAMPUS,
            at=BASE_TIME,
        )
        lift_id = w.set_freeze(
            actor_ref="R.Okafor",
            reason=LIFT_ONE,
            frozen=False,
            tenant_id=T_CAMPUS,
            at=BASE_TIME + timedelta(minutes=1),
        )
        p = read_send_posture(_FakeConn(w, forbid_tx=True), tenant_id=T_CAMPUS)
        self.assertTrue(p.sends_open)
        self.assertFalse(p.frozen_globally)
        self.assertFalse(p.frozen_for_campus)
        self.assertEqual(p.last_beat_at, beat)
        self.assertEqual(p.campus_episode, lift_id)
        self.assertIsNone(p.scope)
        self.assertIsNone(p.thrown_by)
        self.assertIsNone(p.reason)
        self.assertIsNone(p.at)

    def test_global_freeze_over_frozen_campus_shows_global_and_keys_campus_own_freeze(self):
        w = _World()
        campus_ep = w.set_freeze(
            actor_ref="R.Okafor",
            reason=FREEZE_ONE,
            frozen=True,
            tenant_id=T_CAMPUS,
            at=BASE_TIME,
        )
        global_at = BASE_TIME + timedelta(minutes=2)
        w.set_freeze(
            actor_ref="platform-ops",
            reason="carrier outage across every campus",
            frozen=True,
            tenant_id=None,
            at=global_at,
        )
        p = read_send_posture(_FakeConn(w, forbid_tx=True), tenant_id=T_CAMPUS)
        self.assertFalse(p.sends_open)
        self.assertTrue(p.frozen_globally)
        self.assertTrue(p.frozen_for_campus)
        self.assertEqual(p.scope, "global")
        self.assertEqual(p.thrown_by, "platform-ops")
        self.assertEqual(p.reason, "carrier outage across every campus")
        self.assertEqual(p.at, global_at)
        self.assertEqual(p.campus_episode, campus_ep)

    def test_global_freeze_over_open_campus_preserves_campus_lift_key(self):
        w = _World()
        w.set_freeze(
            actor_ref="R.Okafor",
            reason=FREEZE_ONE,
            frozen=True,
            tenant_id=T_CAMPUS,
            at=BASE_TIME,
        )
        lift_id = w.set_freeze(
            actor_ref="R.Okafor",
            reason=LIFT_ONE,
            frozen=False,
            tenant_id=T_CAMPUS,
            at=BASE_TIME + timedelta(minutes=1),
        )
        w.set_freeze(
            actor_ref="platform-ops",
            reason="platform incident",
            frozen=True,
            tenant_id=None,
            at=BASE_TIME + timedelta(minutes=2),
        )
        p = read_send_posture(_FakeConn(w, forbid_tx=True), tenant_id=T_CAMPUS)
        self.assertFalse(p.sends_open)
        self.assertTrue(p.frozen_globally)
        self.assertFalse(p.frozen_for_campus)
        self.assertEqual(p.scope, "global")
        self.assertEqual(p.thrown_by, "platform-ops")
        self.assertEqual(p.campus_episode, lift_id)

    def test_foreign_campus_freeze_and_beat_never_bleed_into_this_campus(self):
        w = _World()
        other_beat = BASE_TIME + timedelta(minutes=10)
        w.tenants[T_OTHER] = other_beat
        other_ep = w.set_freeze(
            actor_ref="D.Rivera",
            reason="neighbouring campus outage",
            frozen=True,
            tenant_id=T_OTHER,
            at=BASE_TIME,
        )
        mine = read_send_posture(_FakeConn(w, forbid_tx=True), tenant_id=T_CAMPUS)
        self.assertTrue(mine.sends_open)
        self.assertFalse(mine.frozen_for_campus)
        self.assertIsNone(mine.last_beat_at)
        self.assertIsNone(mine.campus_episode)
        self.assertIsNone(mine.thrown_by)

        theirs = read_send_posture(_FakeConn(w, forbid_tx=True), tenant_id=T_OTHER)
        self.assertFalse(theirs.sends_open)
        self.assertTrue(theirs.frozen_for_campus)
        self.assertEqual(theirs.last_beat_at, other_beat)
        self.assertEqual(theirs.campus_episode, other_ep)
        self.assertEqual(theirs.thrown_by, "D.Rivera")

    def test_tied_timestamps_break_by_episode_seq_desc(self):
        w = _World()
        w.set_freeze(
            actor_ref="R.Okafor",
            reason=FREEZE_ONE,
            frozen=True,
            tenant_id=T_CAMPUS,
            at=BASE_TIME,
        )
        w.set_freeze(
            actor_ref="R.Okafor",
            reason=LIFT_ONE,
            frozen=False,
            tenant_id=T_CAMPUS,
            at=BASE_TIME,
        )
        second_id = w.set_freeze(
            actor_ref="D.Rivera",
            reason=FREEZE_TWO,
            frozen=True,
            tenant_id=T_CAMPUS,
            at=BASE_TIME,
        )
        p = read_send_posture(_FakeConn(w, forbid_tx=True), tenant_id=T_CAMPUS)
        self.assertEqual(p.campus_episode, second_id)
        self.assertEqual((p.scope, p.thrown_by, p.reason), ("tenant", "D.Rivera", FREEZE_TWO))

    def test_unattributed_frozen_switch_leaves_scope_and_attribution_none(self):
        """Restored pre-0083 switch with no episode row must leave scope=None
        and thrown_by/reason/at=None."""
        w = _World()
        w.tenant_send_freeze[T_CAMPUS] = True
        p = read_send_posture(_FakeConn(w, forbid_tx=True), tenant_id=T_CAMPUS)
        self.assertFalse(p.sends_open)
        self.assertTrue(p.frozen_for_campus)
        self.assertIsNone(p.campus_episode)
        self.assertIsNone(p.scope)
        self.assertIsNone(p.thrown_by)
        self.assertIsNone(p.reason)
        self.assertIsNone(p.at)

    def test_open_posture_never_populates_attribution_even_if_row_carries_values(self):
        """Defensive Python guard: when sends_open is True, attribution fields
        remain None even if a broken cursor returned values."""
        conn = _FixedRowConn(
            (False, False, BASE_TIME, "ep-1", "R.Okafor", "stale", BASE_TIME)
        )
        p = read_send_posture(conn, tenant_id=T_CAMPUS)
        self.assertEqual(conn.calls, 1)
        self.assertTrue(p.sends_open)
        self.assertEqual(p.last_beat_at, BASE_TIME)
        self.assertEqual(p.campus_episode, "ep-1")
        self.assertIsNone(p.scope)
        self.assertIsNone(p.thrown_by)
        self.assertIsNone(p.reason)
        self.assertIsNone(p.at)

    def test_frozen_row_unpacks_all_seven_columns_distinctly(self):
        """Distinct values in every column kill any tuple-unpacking swap."""
        beat_at = BASE_TIME + timedelta(minutes=3)
        thrown_at = BASE_TIME + timedelta(minutes=7)
        conn = _FixedRowConn(
            (False, True, beat_at, "ep-campus-7", "R.Okafor", "pipe burst", thrown_at)
        )
        p = read_send_posture(conn, tenant_id=T_CAMPUS)
        self.assertEqual(conn.calls, 1)
        self.assertFalse(p.sends_open)
        self.assertFalse(p.frozen_globally)
        self.assertTrue(p.frozen_for_campus)
        self.assertEqual(p.last_beat_at, beat_at)
        self.assertEqual(p.campus_episode, "ep-campus-7")
        self.assertEqual(p.scope, "tenant")
        self.assertEqual(p.thrown_by, "R.Okafor")
        self.assertEqual(p.reason, "pipe burst")
        self.assertEqual(p.at, thrown_at)

    def test_earlier_clock_committing_last_still_wins_campus_episode_key(self):
        """A lift whose transaction started earlier (`at` smaller) but committed
        last (`episode_seq` larger) owns the campus switch position."""
        w = _World()
        w.set_freeze(
            actor_ref="R.Okafor",
            reason=FREEZE_ONE,
            frozen=True,
            tenant_id=T_CAMPUS,
            at=BASE_TIME,
        )
        w.set_freeze(
            actor_ref="D.Rivera",
            reason="colleague lift",
            frozen=False,
            tenant_id=T_CAMPUS,
            at=BASE_TIME + timedelta(seconds=10),
        )
        w.set_freeze(
            actor_ref="D.Rivera",
            reason=FREEZE_TWO,
            frozen=True,
            tenant_id=T_CAMPUS,
            at=BASE_TIME + timedelta(seconds=20),
        )
        late_commit_lift = w.set_freeze(
            actor_ref="R.Okafor",
            reason="lift that began earlier",
            frozen=False,
            tenant_id=T_CAMPUS,
            at=BASE_TIME + timedelta(seconds=5),
        )
        p = read_send_posture(_FakeConn(w, forbid_tx=True), tenant_id=T_CAMPUS)
        self.assertTrue(p.sends_open)
        self.assertEqual(p.campus_episode, late_commit_lift)
        self.assertIsNone(p.thrown_by)

    def test_send_posture_model_still_forbids_extra_fields(self):
        with self.assertRaises(ValidationError):
            SendPosture(
                sends_open=True,
                frozen_globally=False,
                frozen_for_campus=False,
                unexpected_field="nope",
            )


if __name__ == "__main__":
    unittest.main()
