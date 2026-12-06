"""Pure-Python (no-DB) unit tests for atomic single-snapshot `read_send_posture` (#1188).

Drives `packages.spine.console.posture.read_send_posture` through its public
entry point against an in-memory snapshot cursor/connection that:
- executes one snapshot per `cur.execute` call (matching PostgreSQL READ COMMITTED);
- forbids opening a transaction (`.transaction()`, `BEGIN`, `SET TRANSACTION`);
- validates psycopg3 pyformat parameter binding (`%(t)s`) on every query;
- evaluates the query clauses against the statement's snapshot and runs
  interleaved mutations after the N-th statement (`_Between`-style).
"""
from __future__ import annotations

import pathlib
import re
import sys
import unittest
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg._queries import PostgresQuery  # noqa: E402
from psycopg.adapt import Transformer  # noqa: E402

from packages.spine.console import posture as posture_mod  # noqa: E402
from packages.spine.console.posture import (  # noqa: E402
    _CAMPUS_EPISODE,
    _EPISODE,
    _FENCE,
    read_send_posture,
)

T0 = datetime(2026, 8, 13, 9, 0, tzinfo=timezone.utc)
CAMPUS_A = "00000000-0000-4000-8000-000000000011"
CAMPUS_B = "00000000-0000-4000-8000-000000000022"
MISSING_CAMPUS = "00000000-0000-4000-8000-000000000099"

FREEZE_ONE = "freeze one: a burst main in Cadwell Commons"
LIFT_ONE = "freeze one is over: the main is capped"
FREEZE_TWO = "freeze two: a gas smell in the north stair"


@dataclass(frozen=True)
class _EpisodeRow:
    episode_id: str
    scope: str
    tenant_id: str | None
    action: str
    actor_ref: str | None
    reason: str | None
    at: datetime | None
    episode_seq: int


class _SnapshotStore:
    """In-memory state of the four tables read by `read_send_posture`."""

    def __init__(self, *, global_frozen: bool | None = False) -> None:
        self.global_frozen: bool | None = global_frozen
        self.tenant_freeze: dict[str, bool] = {}
        self.tenants_last_beat: dict[str, datetime | None] = {}
        self.episodes: list[_EpisodeRow] = []
        self._seq = 0

    def seed_tenant(self, tenant_id: str, *, last_beat_at: datetime | None = None) -> None:
        self.tenants_last_beat[tenant_id] = last_beat_at

    def set_beat(self, tenant_id: str, last_beat_at: datetime | None) -> None:
        self.tenants_last_beat[tenant_id] = last_beat_at

    def set_freeze(
        self,
        *,
        actor_ref: str | None,
        reason: str | None,
        frozen: bool,
        tenant_id: str | None,
        at: datetime | None,
    ) -> str:
        self._seq += 1
        ep_id = str(uuid.UUID(int=self._seq))
        action = "frozen" if frozen else "unfrozen"
        if tenant_id is None:
            self.global_frozen = frozen
            scope = "global"
        else:
            self.tenant_freeze[tenant_id] = frozen
            scope = "tenant"
        self.episodes.append(
            _EpisodeRow(
                episode_id=ep_id,
                scope=scope,
                tenant_id=tenant_id,
                action=action,
                actor_ref=actor_ref,
                reason=reason,
                at=at,
                episode_seq=self._seq,
            )
        )
        return ep_id

    def snapshot(self) -> tuple[bool | None, dict[str, bool], dict[str, datetime | None], list[_EpisodeRow]]:
        return (
            self.global_frozen,
            dict(self.tenant_freeze),
            dict(self.tenants_last_beat),
            list(self.episodes),
        )


def _normalize_sql(sql: str) -> str:
    return " ".join(sql.split())


def _split_top_level_csv(expr_list: str) -> list[str]:
    """Split a SELECT target list on top-level commas (outside parentheses/quotes)."""
    parts, buf, depth, in_sq = [], [], 0, False
    i = 0
    while i < len(expr_list):
        ch = expr_list[i]
        if in_sq:
            buf.append(ch)
            if ch == "'" and i + 1 < len(expr_list) and expr_list[i + 1] == "'":
                buf.append(expr_list[i + 1])
                i += 1
            elif ch == "'":
                in_sq = False
        elif ch == "'":
            in_sq = True
            buf.append(ch)
        elif ch == "(":
            depth += 1
            buf.append(ch)
        elif ch == ")":
            depth -= 1
            buf.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
        i += 1
    if buf:
        parts.append("".join(buf).strip())
    return parts


class _SnapshotCursor:
    def __init__(self, conn: _SnapshotConn) -> None:
        self._conn = conn
        self._rows: list[tuple] = []
        self._idx = 0

    def __enter__(self) -> _SnapshotCursor:
        return self

    def __exit__(self, *exc) -> bool:
        return False

    def execute(self, query: str, params=None) -> _SnapshotCursor:
        upper = query.upper()
        for forbidden in ("BEGIN", "COMMIT", "ROLLBACK", "SET TRANSACTION"):
            if re.search(rf"\b{forbidden}\b", upper):
                raise AssertionError(f"read_send_posture must not issue {forbidden}: {query!r}")

        # Validate psycopg3 pyformat parameter placeholders and binding.
        PostgresQuery(Transformer()).convert(query, params)

        self._conn.executions.append((query, dict(params or {})))
        self._conn.statements += 1
        self._rows = self._eval_query(query, params or {})
        self._idx = 0

        if self._conn.after and self._conn.statements == self._conn.after and self._conn.act is not None:
            self._conn.act()
        return self

    def fetchone(self):
        if self._idx >= len(self._rows):
            return None
        row = self._rows[self._idx]
        self._idx += 1
        return row

    def _eval_query(self, query: str, params: dict) -> list[tuple]:
        snap = self._conn.store.snapshot()
        norm = _normalize_sql(query)

        # Single atomic CTE query path.
        if norm.upper().startswith("WITH FENCE AS"):
            return [self._eval_unified(query, norm, params, snap)]

        # Legacy 4-statement paths (used to reproduce the before-fix split).
        if norm == _normalize_sql(f"SELECT {_FENCE}"):
            return [self._eval_fence(params["t"], snap)]
        if "FROM spine.tenants" in norm and "last_beat_at" in norm:
            return self._eval_beat_rows(norm, params, snap)
        if norm == _normalize_sql(_CAMPUS_EPISODE):
            return self._eval_campus_episode_rows(params["t"], params["a"], snap)
        if norm == _normalize_sql(_EPISODE):
            return self._eval_shown_episode_rows(params["t"], params["s"], snap)
        raise AssertionError(f"unexpected SQL executed by read_send_posture: {query!r}")

    @staticmethod
    def _eval_fence(tenant_id: str, snap) -> tuple[bool, bool]:
        global_frozen, tenant_freeze, _, _ = snap
        frozen_globally = True if global_frozen is None else global_frozen
        frozen_for_campus = tenant_freeze.get(tenant_id, False)
        return (frozen_globally, frozen_for_campus)

    @staticmethod
    def _eval_beat_rows(norm: str, params: dict, snap) -> list[tuple]:
        _, _, beats, _ = snap
        if "WHERE" not in norm or "tenant_id = %(t)s" not in norm:
            return [(v,) for v in beats.values()]
        tid = params["t"]
        return [(beats[tid],)] if tid in beats else []

    @staticmethod
    def _eval_campus_episode_rows(tenant_id: str, action: str, snap) -> list[tuple]:
        _, _, _, episodes = snap
        matches = [
            e
            for e in episodes
            if e.scope == "tenant" and e.tenant_id == tenant_id and e.action == action
        ]
        matches.sort(key=lambda e: e.episode_seq, reverse=True)
        return [(matches[0].episode_id,)] if matches else []

    @staticmethod
    def _eval_shown_episode_rows(tenant_id: str, scope: str, snap) -> list[tuple]:
        _, _, _, episodes = snap
        matches = [
            e
            for e in episodes
            if e.scope == scope
            and e.action == "frozen"
            and (scope == "global" or e.tenant_id == tenant_id)
        ]
        matches.sort(key=lambda e: (e.at, e.episode_seq), reverse=True)
        if not matches:
            return []
        top = matches[0]
        return [(top.actor_ref, top.reason, top.at)]

    def _eval_unified(self, raw_query: str, norm: str, params: dict, snap) -> tuple:
        if _FENCE not in raw_query:
            raise AssertionError("single-statement query must embed _FENCE verbatim")
        tid = params["t"]
        frozen_globally, frozen_for_campus = self._eval_fence(tid, snap)

        cte_prefix = re.match(
            r"WITH\s+fence\s+AS\s*\((.*?)\)\s*SELECT\s+(.*?)\s+FROM\s+fence\b(.*)$",
            norm,
            re.IGNORECASE,
        )
        if not cte_prefix:
            raise AssertionError(f"unexpected CTE structure: {norm!r}")
        fence_sql, select_list, joins_sql = cte_prefix.groups()
        if _normalize_sql(_FENCE) not in fence_sql:
            raise AssertionError("CTE `fence` must embed `_FENCE` verbatim")

        # Evaluate scalar subquery for last_beat_at (must be tenant-scoped).
        beat_match = re.search(
            r"\(\s*SELECT\s+t\.last_beat_at\s+FROM\s+spine\.tenants\s+t\s+(.*?)\)\s+AS\s+last_beat_at",
            select_list,
            re.IGNORECASE,
        )
        if not beat_match:
            raise AssertionError("missing last_beat_at scalar subquery")
        if "t.tenant_id = %(t)s" not in beat_match.group(1):
            raise AssertionError("last_beat_at subquery must scope t.tenant_id = %(t)s")
        _, _, beats, _ = snap
        last_beat_at = beats.get(tid)

        # Evaluate LEFT JOIN LATERAL (...) ce ON true.
        ce_match = re.search(
            r"LEFT\s+JOIN\s+LATERAL\s*\((.*?)\)\s*ce\s+ON\s+true",
            joins_sql,
            re.IGNORECASE,
        )
        if not ce_match:
            raise AssertionError("missing `ce` LEFT JOIN LATERAL")
        ce_sql = ce_match.group(1)
        for required in (
            "scope = 'tenant'",
            "tenant_id = %(t)s",
            "CASE WHEN fence.frozen_for_campus THEN 'frozen' ELSE 'unfrozen' END",
            "ORDER BY episode_seq DESC LIMIT 1",
        ):
            if required not in ce_sql:
                raise AssertionError(f"`ce` lateral missing clause {required!r}: {ce_sql!r}")
        ce_rows = self._eval_campus_episode_rows(
            tid, "frozen" if frozen_for_campus else "unfrozen", snap
        )
        campus_episode = ce_rows[0][0] if ce_rows else None

        # Evaluate LEFT JOIN LATERAL (...) ep ON true.
        ep_match = re.search(
            r"LEFT\s+JOIN\s+LATERAL\s*\((.*?)\)\s*ep\s+ON\s+true",
            joins_sql,
            re.IGNORECASE,
        )
        if not ep_match:
            raise AssertionError("missing `ep` LEFT JOIN LATERAL")
        ep_sql = ep_match.group(1)
        for required in (
            "scope = CASE WHEN fence.frozen_globally THEN 'global' ELSE 'tenant' END",
            "action = 'frozen'",
            "ORDER BY at DESC, episode_seq DESC LIMIT 1",
        ):
            if required not in ep_sql:
                raise AssertionError(f"`ep` lateral missing clause {required!r}: {ep_sql!r}")
        if (
            "(fence.frozen_globally OR fence.frozen_for_campus)" not in ep_sql
            and "NOT (NOT fence.frozen_globally AND NOT fence.frozen_for_campus)" not in ep_sql
        ):
            raise AssertionError(f"`ep` lateral missing non-open guard: {ep_sql!r}")
        if "fence.frozen_globally OR tenant_id = %(t)s" not in ep_sql:
            raise AssertionError(f"`ep` lateral missing tenant guard: {ep_sql!r}")

        ep_found = None
        actor_ref = None
        reason = None
        at = None
        if frozen_globally or frozen_for_campus:
            scope = "global" if frozen_globally else "tenant"
            ep_rows = self._eval_shown_episode_rows(tid, scope, snap)
            if ep_rows:
                ep_found = True
                actor_ref, reason, at = ep_rows[0]

        col_values = {
            "fence.frozen_globally": frozen_globally,
            "fence.frozen_for_campus": frozen_for_campus,
            "last_beat_at": last_beat_at,
            "campus_episode": campus_episode,
            "ce.episode_id": campus_episode,
            "episode_found": ep_found,
            "ep.found": ep_found,
            "ep.actor_ref": actor_ref,
            "ep.reason": reason,
            "ep.at": at,
        }
        out = []
        for col in _split_top_level_csv(select_list):
            alias_match = re.search(r"\bAS\s+([A-Za-z_][A-Za-z0-9_]*)\s*$", col, re.IGNORECASE)
            key = alias_match.group(1) if alias_match else col.strip()
            if key not in col_values:
                key = col.strip()
            if key not in col_values:
                raise AssertionError(f"unrecognized SELECT column {col!r}")
            out.append(col_values[key])
        return tuple(out)


class _SnapshotConn:
    def __init__(self, store: _SnapshotStore, *, after: int = 0, act=None) -> None:
        self.store = store
        self.after = after
        self.act = act
        self.statements = 0
        self.executions: list[tuple[str, dict]] = []

    def transaction(self):
        raise AssertionError("read_send_posture must open no transaction")

    def begin(self):
        raise AssertionError("read_send_posture must open no transaction")

    def cursor(self) -> _SnapshotCursor:
        return _SnapshotCursor(self)


class ReadSendPostureSnapshotTest(unittest.TestCase):
    def _frozen_store(self) -> tuple[_SnapshotStore, str]:
        store = _SnapshotStore(global_frozen=False)
        store.seed_tenant(CAMPUS_A, last_beat_at=T0)
        ep1 = store.set_freeze(
            actor_ref="R.Okafor",
            reason=FREEZE_ONE,
            frozen=True,
            tenant_id=CAMPUS_A,
            at=T0 + timedelta(minutes=1),
        )
        return store, ep1

    def test_single_statement_and_module_constants_preserved(self):
        self.assertTrue(hasattr(posture_mod, "_FENCE"))
        self.assertTrue(hasattr(posture_mod, "_EPISODE"))
        self.assertTrue(hasattr(posture_mod, "_CAMPUS_EPISODE"))

        store, _ = self._frozen_store()
        conn = _SnapshotConn(store)
        p = read_send_posture(conn, tenant_id=CAMPUS_A)

        self.assertEqual(
            len(conn.executions),
            1,
            f"read_send_posture must execute ONE SQL statement, ran {len(conn.executions)}",
        )
        sql, params = conn.executions[0]
        self.assertEqual(params, {"t": CAMPUS_A})
        self.assertIn(_FENCE, sql)
        self.assertFalse(p.sends_open)

    def test_concurrent_lift_and_refreeze_cannot_split_campus_episode_from_shown_episode(self):
        store, ep1 = self._frozen_store()
        probe = _SnapshotConn(store)
        read_send_posture(probe, tenant_id=CAMPUS_A)
        self.assertGreater(probe.statements, 0)

        # Probe every inter-statement injection point (non-empty before fix -> exposes #1188 split;
        # empty once single-statement!).
        wrong = []
        for after in range(1, probe.statements):
            s_i, _ = self._frozen_store()

            def colleague(st=s_i):
                st.set_freeze(
                    actor_ref="D.Rivera",
                    reason=LIFT_ONE,
                    frozen=False,
                    tenant_id=CAMPUS_A,
                    at=T0 + timedelta(minutes=2),
                )
                st.set_freeze(
                    actor_ref="D.Rivera",
                    reason=FREEZE_TWO,
                    frozen=True,
                    tenant_id=CAMPUS_A,
                    at=T0 + timedelta(minutes=3),
                )

            between = _SnapshotConn(s_i, after=after, act=colleague)
            p = read_send_posture(between, tenant_id=CAMPUS_A)
            ep = next(e for e in s_i.episodes if e.episode_id == p.campus_episode)
            if p.frozen_for_campus and ep.action != "frozen":
                wrong.append(f"after {after}: campus_episode action={ep.action!r}")
            if p.scope == "tenant" and (ep.actor_ref, ep.reason) != (p.thrown_by, p.reason):
                wrong.append(
                    f"after {after}: shows {p.thrown_by!r}/{p.reason!r} while "
                    f"campus_episode names {ep.actor_ref!r}/{ep.reason!r}"
                )
        self.assertEqual(wrong, [], "\n" + "\n".join(wrong))
        self.assertEqual(
            probe.statements,
            1,
            f"expected 1 atomic statement (zero inter-statement window), got {probe.statements}",
        )

        # Even if a colleague acts immediately after statement 1 completes,
        # the returned SendPosture comes wholly from the pre-act snapshot,
        # and the next read sees the post-act snapshot wholly.
        def colleague_after():
            store.set_freeze(
                actor_ref="D.Rivera",
                reason=LIFT_ONE,
                frozen=False,
                tenant_id=CAMPUS_A,
                at=T0 + timedelta(minutes=2),
            )
            store.set_freeze(
                actor_ref="D.Rivera",
                reason=FREEZE_TWO,
                frozen=True,
                tenant_id=CAMPUS_A,
                at=T0 + timedelta(minutes=3),
            )

        after_conn = _SnapshotConn(store, after=1, act=colleague_after)
        first = read_send_posture(after_conn, tenant_id=CAMPUS_A)
        self.assertEqual(first.campus_episode, ep1)
        self.assertEqual((first.thrown_by, first.reason), ("R.Okafor", FREEZE_ONE))

        second = read_send_posture(_SnapshotConn(store), tenant_id=CAMPUS_A)
        self.assertNotEqual(second.campus_episode, ep1)
        self.assertEqual((second.thrown_by, second.reason), ("D.Rivera", FREEZE_TWO))

    def test_concurrent_heartbeat_and_switch_move_stay_in_one_snapshot(self):
        store = _SnapshotStore(global_frozen=False)
        store.seed_tenant(CAMPUS_A, last_beat_at=T0)
        ep_freeze = store.set_freeze(
            actor_ref="R.Okafor",
            reason=FREEZE_ONE,
            frozen=True,
            tenant_id=CAMPUS_A,
            at=T0 + timedelta(minutes=1),
        )
        t_new_beat = T0 + timedelta(minutes=5)

        def colleague_moves_everything():
            store.set_beat(CAMPUS_A, t_new_beat)
            store.set_freeze(
                actor_ref="D.Rivera",
                reason=LIFT_ONE,
                frozen=False,
                tenant_id=CAMPUS_A,
                at=T0 + timedelta(minutes=2),
            )
            store.set_freeze(
                actor_ref="D.Rivera",
                reason=FREEZE_TWO,
                frozen=True,
                tenant_id=CAMPUS_A,
                at=T0 + timedelta(minutes=3),
            )

        conn = _SnapshotConn(store, after=1, act=colleague_moves_everything)
        p = read_send_posture(conn, tenant_id=CAMPUS_A)
        self.assertEqual(p.last_beat_at, T0)
        self.assertEqual(p.campus_episode, ep_freeze)
        self.assertEqual((p.thrown_by, p.reason), ("R.Okafor", FREEZE_ONE))
        self.assertEqual(conn.statements, 1)

    def test_all_posture_combinations_and_ordering_laws(self):
        store = _SnapshotStore(global_frozen=False)
        store.seed_tenant(CAMPUS_A, last_beat_at=None)

        # 1. Open, never thrown, no heartbeat.
        p0 = read_send_posture(_SnapshotConn(store), tenant_id=CAMPUS_A)
        self.assertTrue(p0.sends_open)
        self.assertFalse(p0.frozen_globally)
        self.assertFalse(p0.frozen_for_campus)
        self.assertIsNone(p0.last_beat_at)
        self.assertIsNone(p0.campus_episode)
        self.assertIsNone(p0.thrown_by)
        self.assertIsNone(p0.reason)
        self.assertIsNone(p0.at)
        self.assertIsNone(p0.scope)

        # 2. Campus frozen with tied `at`: higher episode_seq wins.
        t_tie = T0 + timedelta(minutes=10)
        t_beat = T0 + timedelta(minutes=12)
        store.set_beat(CAMPUS_A, t_beat)
        store.set_freeze(
            actor_ref="R.Okafor", reason=FREEZE_ONE, frozen=True, tenant_id=CAMPUS_A, at=t_tie
        )
        store.set_freeze(
            actor_ref="R.Okafor", reason=LIFT_ONE, frozen=False, tenant_id=CAMPUS_A, at=t_tie
        )
        ep_tie_win = store.set_freeze(
            actor_ref="D.Rivera", reason=FREEZE_TWO, frozen=True, tenant_id=CAMPUS_A, at=t_tie
        )
        p_campus = read_send_posture(_SnapshotConn(store), tenant_id=CAMPUS_A)
        self.assertFalse(p_campus.sends_open)
        self.assertFalse(p_campus.frozen_globally)
        self.assertTrue(p_campus.frozen_for_campus)
        self.assertEqual(p_campus.last_beat_at, t_beat)
        self.assertEqual(p_campus.campus_episode, ep_tie_win)
        self.assertEqual(p_campus.scope, "tenant")
        self.assertEqual(p_campus.thrown_by, "D.Rivera")
        self.assertEqual(p_campus.reason, FREEZE_TWO)
        self.assertEqual(p_campus.at, t_tie)

        # 3. Both global AND campus frozen: shows global episode, keeps campus's own campus_episode.
        t_glob = T0 + timedelta(minutes=20)
        store.set_freeze(
            actor_ref="platform-ops",
            reason="carrier outage",
            frozen=True,
            tenant_id=None,
            at=t_glob,
        )
        p_both = read_send_posture(_SnapshotConn(store), tenant_id=CAMPUS_A)
        self.assertFalse(p_both.sends_open)
        self.assertTrue(p_both.frozen_globally)
        self.assertTrue(p_both.frozen_for_campus)
        self.assertEqual(p_both.campus_episode, ep_tie_win)
        self.assertEqual(p_both.scope, "global")
        self.assertEqual(p_both.thrown_by, "platform-ops")
        self.assertEqual(p_both.reason, "carrier outage")
        self.assertEqual(p_both.at, t_glob)

        # 4. Global frozen, campus lifted (even with commit-order `at` inversion on lift).
        # B lifts at later `at` (seq N), then A lifts at earlier `at` (seq N+1):
        # campus_episode orders by episode_seq DESC so A's lift wins.
        store.set_freeze(
            actor_ref="D.Rivera",
            reason="colleague lift",
            frozen=False,
            tenant_id=CAMPUS_A,
            at=T0 + timedelta(minutes=25),
        )
        ep_last_commit_lift = store.set_freeze(
            actor_ref="R.Okafor",
            reason="lift that began first",
            frozen=False,
            tenant_id=CAMPUS_A,
            at=T0 + timedelta(minutes=21),
        )
        p_global_only = read_send_posture(_SnapshotConn(store), tenant_id=CAMPUS_A)
        self.assertFalse(p_global_only.sends_open)
        self.assertTrue(p_global_only.frozen_globally)
        self.assertFalse(p_global_only.frozen_for_campus)
        self.assertEqual(p_global_only.campus_episode, ep_last_commit_lift)
        self.assertEqual(p_global_only.scope, "global")
        self.assertEqual(p_global_only.thrown_by, "platform-ops")

        # 5. Global lifted too -> sends_open=True, shown episode fields are all None, campus_episode kept.
        store.set_freeze(
            actor_ref="platform-ops",
            reason="carrier restored",
            frozen=False,
            tenant_id=None,
            at=T0 + timedelta(minutes=30),
        )
        p_open_again = read_send_posture(_SnapshotConn(store), tenant_id=CAMPUS_A)
        self.assertTrue(p_open_again.sends_open)
        self.assertEqual(p_open_again.campus_episode, ep_last_commit_lift)
        self.assertIsNone(p_open_again.scope)
        self.assertIsNone(p_open_again.thrown_by)
        self.assertIsNone(p_open_again.reason)
        self.assertIsNone(p_open_again.at)

    def test_fail_closed_defaults_missing_tenant_and_unattributed_freeze(self):
        # Missing global_send_freeze row -> fail-closed frozen_globally=True, no episode -> scope=None.
        store = _SnapshotStore(global_frozen=None)
        p_missing_global = read_send_posture(_SnapshotConn(store), tenant_id=MISSING_CAMPUS)
        self.assertFalse(p_missing_global.sends_open)
        self.assertTrue(p_missing_global.frozen_globally)
        self.assertFalse(p_missing_global.frozen_for_campus)
        self.assertIsNone(p_missing_global.last_beat_at)
        self.assertIsNone(p_missing_global.campus_episode)
        self.assertIsNone(p_missing_global.scope)
        self.assertIsNone(p_missing_global.thrown_by)
        self.assertIsNone(p_missing_global.reason)
        self.assertIsNone(p_missing_global.at)

        # Missing spine.tenants row when global is open -> row still returned, last_beat_at=None.
        store2 = _SnapshotStore(global_frozen=False)
        store2.tenant_freeze[MISSING_CAMPUS] = True  # pre-0083 freeze with no episode row
        p_unattributed = read_send_posture(_SnapshotConn(store2), tenant_id=MISSING_CAMPUS)
        self.assertFalse(p_unattributed.sends_open)
        self.assertFalse(p_unattributed.frozen_globally)
        self.assertTrue(p_unattributed.frozen_for_campus)
        self.assertIsNone(p_unattributed.last_beat_at)
        self.assertIsNone(p_unattributed.campus_episode)
        self.assertIsNone(p_unattributed.scope)
        self.assertIsNone(p_unattributed.thrown_by)
        self.assertIsNone(p_unattributed.reason)
        self.assertIsNone(p_unattributed.at)

    def test_neighbouring_campus_state_never_leaks(self):
        store = _SnapshotStore(global_frozen=False)
        store.seed_tenant(CAMPUS_A, last_beat_at=None)
        store.seed_tenant(CAMPUS_B, last_beat_at=T0 + timedelta(minutes=1))
        store.set_freeze(
            actor_ref="D.Rivera",
            reason="neighbour outage",
            frozen=True,
            tenant_id=CAMPUS_B,
            at=T0 + timedelta(minutes=2),
        )
        p_a = read_send_posture(_SnapshotConn(store), tenant_id=CAMPUS_A)
        self.assertTrue(p_a.sends_open)
        self.assertFalse(p_a.frozen_for_campus)
        self.assertIsNone(p_a.last_beat_at)
        self.assertIsNone(p_a.campus_episode)
        self.assertIsNone(p_a.thrown_by)

        p_b = read_send_posture(_SnapshotConn(store), tenant_id=CAMPUS_B)
        self.assertFalse(p_b.sends_open)
        self.assertTrue(p_b.frozen_for_campus)
        self.assertEqual(p_b.last_beat_at, T0 + timedelta(minutes=1))
        self.assertEqual(p_b.thrown_by, "D.Rivera")
        self.assertEqual(p_b.reason, "neighbour outage")

    def test_episode_row_presence_does_not_conflate_null_field_with_absent_row(self):
        # Even if a matched episode row hypothetically had NULL actor_ref/reason/at,
        # presence is tracked explicitly so `scope` is still reported when frozen.
        store = _SnapshotStore(global_frozen=False)
        store.seed_tenant(CAMPUS_A, last_beat_at=None)
        ep_id = store.set_freeze(
            actor_ref=None,
            reason=None,
            frozen=True,
            tenant_id=CAMPUS_A,
            at=T0,
        )
        p = read_send_posture(_SnapshotConn(store), tenant_id=CAMPUS_A)
        self.assertFalse(p.sends_open)
        self.assertEqual(p.campus_episode, ep_id)
        self.assertEqual(p.scope, "tenant")
        self.assertIsNone(p.thrown_by)
        self.assertIsNone(p.reason)
        self.assertEqual(p.at, T0)


if __name__ == "__main__":
    unittest.main()
