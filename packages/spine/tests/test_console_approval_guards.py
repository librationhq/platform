"""ZERO-DB CONTRACT WITNESSES — Console Approval Guards (#493 and #636).

Written RED-first before the production changes in `packages/spine/roles.py`,
`packages/spine/notify/compose.py`, `packages/spine/console/notice_read.py`,
and `packages/spine/api/console_api.py`.

Kill table (each failure mode driven through the public entry point):
  - FM-493-1: stale `words_sha256` after instruction added -> 409, nothing written.
  - FM-493-2: stale `words_sha256` after instruction cleared -> 409, nothing written.
  - FM-493-3: malformed `words_sha256` (wrong length, non-hex, blank) -> 422 before DB.
  - FM-493-4: fresh `words_sha256` (lower or upper hex) -> 200, sealed.
  - FM-493-5: `rendering_artifact` stays before `lock_notice_parent` (preserving
              `test_A_FAILED_CEREMONY_SEALS_NO_APPROVAL`'s pre-lock seam without
              deadlocking), while `render_body` re-verifies the words INSIDE
              `conn.transaction()` AFTER `lock_notice_parent` so a concurrent
              `/instruction` edit is refused on digest mismatch and never seals
              stale words.
  - FM-493-6: legacy callers sending `{"reason": ...}` alone still succeed (200);
              smuggling `approver_ref` is still 422 (`extra="forbid"`).
  - FM-493-7: `NoticeWords.words_sha256` equals `words_digest(body)` when body is present
              and is `None` when body is `None`.
  - FM-636-1: seat with no `approver` role (`r-okafor`, `shield-officer`, `shield-backup`,
              ungranted seat) -> 403, nothing written.
  - FM-636-2: zoned `approver` for another building (`bldg-cedar`) on `asset-opener-aspen-w`
              (in `bldg-aspen` -> `zone-north`) -> 403, nothing written.
  - FM-636-3: zoned `approver` on unzoned space, confession (`seeds=None`), or multi-seed
              notice with an uncovered seed -> 403 (fail closed), nothing written.
  - FM-636-4: authorized zoned `approver` (`ops-lead` with `bldg-aspen`) on
              `asset-opener-aspen-w` -> 200.
  - FM-636-5: authorized campus-wide `approver` (`dean-rivera`, `zone=None`) -> 200.
  - FM-636-6: cyclic graph edges terminate safely without infinite loop.
  - FM-636-7: missing/cross-tenant notice -> flat 404 before role/state checks.
"""
from __future__ import annotations

import ast
import contextlib
import datetime as dt
import hashlib
import json
import os
import pathlib
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import roles  # noqa: E402
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.session import (  # noqa: E402
    WitnessedOperator, require_operator)
from packages.spine.console import notice_read  # noqa: E402
from packages.spine.notify import compose, confession  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000000001"
CARD = "00000000-0000-4000-8000-00000000c001"
NOTICE = "00000000-0000-4000-8000-00000000b001"
APPROVAL = "00000000-0000-4000-8000-00000000a001"
SNAPSHOT = "00000000-0000-4000-8000-00000000d001"
SNAPSHOT_2 = "00000000-0000-4000-8000-00000000d002"

OLD_BODY = (
    "Campus notice about Aspen west door opener. This is degrading someone's day, "
    "and it will get worse if it waits. Open the link in this message for what is "
    "known. — Meridian Ridge University"
)
NEW_BODY = (
    "Campus notice about Aspen west door opener. This is degrading someone's day, "
    "and it will get worse if it waits. Use the east entrance until the opener is "
    "fixed. Open the link in this message for what is known. — Meridian Ridge University"
)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _seat(handle: str) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id="00000000-0000-4000-8000-00000000e001",
        handle=handle,
        display_name=f"Seat {handle}",
        tenant_id=TENANT,
        campus="Meridian Ridge University",
    )


def _graph_cursor(edges: list[tuple[str, str, str]], *,
                  granted_zones: list[str | None],
                  snapshot_row: tuple | None,
                  active: bool = True,
                  snapshots_by_id: dict[str, tuple] | None = None):
    """Fake psycopg cursor answering `may_approve_notice`'s exact queries.

    Evaluates the query's actual predicates (`graph.edges`, `o.active`,
    `r.role = 'approver'`, `tenant_id = %s`, `'contains'`, `'part_of'`,
    `'located_in'`, and `snapshot_id = %s`) so dropping any guard kills
    the test instead of passing a permissive mock.
    """
    cur = MagicMock()
    last_rows: list[tuple] = []

    def execute(sql, params=None):
        nonlocal last_rows
        q = " ".join(sql.split())
        if "FROM spine.operator_roles" in q:
            assert "r.tenant_id = %s" in q and "o.tenant_id = %s" in q, q
            assert "r.role = 'approver'" in q, q
            if "o.active" in q and not active:
                last_rows = []
            else:
                last_rows = [(z,) for z in granted_zones]
        elif "FROM spine.impact_snapshots" in q:
            assert "tenant_id = %s" in q and "card_id = %s" in q, q
            if "snapshot_id = %s" in q:
                assert "ORDER BY" not in q, q
                sid = params[-1]
                row = (snapshots_by_id or {}).get(sid, snapshot_row)
                last_rows = [row] if row is not None else []
            else:
                last_rows = [snapshot_row] if snapshot_row is not None else []
        elif "FROM graph.edges" in q:
            assert "tenant_id = %s" in q and "release_id = %s" in q, q
            # params = (tenant_id, release_id, frontier, frontier)
            frontier = set(params[2])
            allows_contains = "'contains'" in q
            allows_part_of = "'part_of'" in q
            allows_located_in = "'located_in'" in q
            found = []
            for edge_type, src, dst in edges:
                if edge_type == "contains" and allows_contains and dst in frontier:
                    found.append((src,))
                elif edge_type == "part_of" and allows_part_of and src in frontier:
                    found.append((dst,))
                elif edge_type == "located_in" and allows_located_in and src in frontier:
                    found.append((dst,))
            last_rows = found
        else:
            raise AssertionError(f"unexpected SQL in graph cursor: {q}")

    cur.execute.side_effect = execute
    cur.fetchall.side_effect = lambda: list(last_rows)
    cur.fetchone.side_effect = lambda: (last_rows[0] if last_rows else None)
    conn = MagicMock()
    conn.cursor.return_value.__enter__.return_value = cur
    return conn, cur


class ApprovalRightScopeTests(unittest.TestCase):
    """#636: `roles.may_approve_notice` resolves zones via graph ancestors and fails closed."""

    EDGES = [
        ("contains", "campus-meridian", "zone-north"),
        ("contains", "zone-north", "bldg-aspen"),
        ("contains", "zone-north", "bldg-cedar"),
        ("contains", "bldg-aspen", "floor-aspen-2"),
        ("contains", "floor-aspen-2", "space-aspen-lobby"),
        ("part_of", "entr-aspen-west", "bldg-aspen"),
        ("located_in", "asset-opener-aspen-w", "entr-aspen-west"),
    ]

    def _ask(self, *, granted_zones, snapshot_row, edges=None, handle="seat",
             active=True, snapshot_id=None, snapshots_by_id=None):
        conn, _ = _graph_cursor(
            self.EDGES if edges is None else edges,
            granted_zones=granted_zones,
            snapshot_row=snapshot_row,
            active=active,
            snapshots_by_id=snapshots_by_id,
        )
        with patch.object(roles, "assert_session_tenant") as guard:
            kwargs = {} if snapshot_id is None else {"snapshot_id": snapshot_id}
            ans = roles.may_approve_notice(
                conn, tenant_id=TENANT, handle=handle,
                card_id=CARD, harm_correction=False, **kwargs,
            )
        self.assertTrue(guard.called, "tenancy guard was not called")
        return ans

    def test_roles_reads_quarantined_graph_edges_never_spine_graph_edges(self):
        """§6.1 quarantine (0031/0033): `roles.py` must traverse `graph.edges`
        and must never reference base table `spine.graph_edges`."""
        source = pathlib.Path(roles.__file__).read_text(encoding="utf-8")
        self.assertIn("FROM graph.edges", source)
        self.assertNotIn("spine.graph_edges", source)

    def test_inactive_approver_seat_is_refused(self):
        self.assertFalse(
            self._ask(
                granted_zones=[None],
                snapshot_row=("meridian-ridge-graph/v0", ["asset-opener-aspen-w"]),
                handle="dean-rivera",
                active=False,
            ),
            "inactive seat with approver grant was allowed",
        )

    def test_snapshot_id_pins_exact_snapshot_without_rereading_newest(self):
        self.assertFalse(
            self._ask(
                granted_zones=["bldg-aspen"],
                snapshot_row=("meridian-ridge-graph/v0", ["asset-opener-aspen-w"]),
                snapshot_id=SNAPSHOT_2,
                snapshots_by_id={
                    SNAPSHOT: ("meridian-ridge-graph/v0", ["asset-opener-aspen-w"]),
                    SNAPSHOT_2: ("meridian-ridge-graph/v0", ["bldg-cedar"]),
                },
                handle="aspen-only",
            ),
            "pinned out-of-zone snapshot was allowed",
        )
        self.assertTrue(
            self._ask(
                granted_zones=["bldg-aspen"],
                snapshot_row=("meridian-ridge-graph/v0", ["bldg-cedar"]),
                snapshot_id=SNAPSHOT,
                snapshots_by_id={
                    SNAPSHOT: ("meridian-ridge-graph/v0", ["asset-opener-aspen-w"]),
                    SNAPSHOT_2: ("meridian-ridge-graph/v0", ["bldg-cedar"]),
                },
                handle="aspen-only",
            ),
            "pinned in-zone snapshot was refused",
        )

    def test_campus_wide_approver_allowed_everywhere_including_unzoned_and_confession(self):
        for snap in (
            ("meridian-ridge-graph/v0", ["asset-opener-aspen-w"]),
            ("living-loop/v1", ["space-loop-hall"]),
            ("meridian-ridge-graph/v0", None),
            None,
        ):
            self.assertTrue(
                self._ask(granted_zones=[None], snapshot_row=snap, handle="dean-rivera"),
                f"campus-wide approver refused for {snap!r}",
            )

    def test_no_approver_role_is_refused(self):
        for handle in ("r-okafor", "shield-officer", "shield-backup", "walk-second-look"):
            self.assertFalse(
                self._ask(
                    granted_zones=[],
                    snapshot_row=("meridian-ridge-graph/v0", ["asset-opener-aspen-w"]),
                    handle=handle,
                ),
                f"{handle} with no approver role was allowed",
            )

    def test_zoned_approver_allowed_via_located_in_part_of_contains_ancestors(self):
        self.assertTrue(
            self._ask(
                granted_zones=["bldg-aspen"],
                snapshot_row=("meridian-ridge-graph/v0", ["asset-opener-aspen-w"]),
                handle="ops-lead",
            )
        )
        self.assertTrue(
            self._ask(
                granted_zones=["zone-north"],
                snapshot_row=("meridian-ridge-graph/v0", ["space-aspen-lobby"]),
                handle="ops-lead",
            )
        )

    def test_wrong_zone_approver_is_refused(self):
        self.assertFalse(
            self._ask(
                granted_zones=["bldg-cedar"],
                snapshot_row=("meridian-ridge-graph/v0", ["asset-opener-aspen-w"]),
                handle="cedar-approver",
            )
        )

    def test_zoned_approver_fails_closed_on_unzoned_confession_or_partial_multi_seed(self):
        # Unzoned space (e.g. living-loop/v1)
        self.assertFalse(
            self._ask(
                granted_zones=["bldg-aspen", "zone-north"],
                snapshot_row=("living-loop/v1", ["space-loop-hall"]),
                edges=[],
                handle="ops-lead",
            )
        )
        # Confession (seeds is None)
        self.assertFalse(
            self._ask(
                granted_zones=["bldg-aspen", "zone-north"],
                snapshot_row=("meridian-ridge-graph/v0", None),
                handle="ops-lead",
            )
        )
        # Multi-seed where only one seed is in approver's zone
        self.assertFalse(
            self._ask(
                granted_zones=["bldg-aspen"],
                snapshot_row=("meridian-ridge-graph/v0",
                              ["asset-opener-aspen-w", "bldg-cedar"]),
                handle="aspen-only",
            )
        )

    def test_cyclic_graph_edges_terminate_safely(self):
        cyclic = [("contains", "node-a", "node-b"), ("contains", "node-b", "node-a")]
        self.assertFalse(
            self._ask(
                granted_zones=["bldg-cedar"],
                snapshot_row=("cyclic/v0", ["node-a"]),
                edges=cyclic,
                handle="cedar-only",
            )
        )


class StaleWordsAndLockOrderTests(unittest.TestCase):
    """#493: `words_digest`, `NoticeWords.words_sha256`, and locked check in `record_approval`."""

    def _run_record_approval(self, *, body: str, expected_words_sha256: str | None = None,
                             enforce_approval_right: bool = False,
                             may_approve: bool = True,
                             locked_body: str | None = None):
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [
            (CARD, 0, "draft", False, None),
            (SNAPSHOT,),
            ("unserved",),
            (APPROVAL,),
        ]
        cur.rowcount = 1
        locked = SimpleNamespace(
            card_id=CARD, audience_idx=0, harm_correction=False,
            state="draft", approval_id=None, base="active", protect="guiding",
        )
        events: list[str] = []
        render_calls = 0

        def fake_lock(*args, **kwargs):
            events.append("lock_notice_parent")
            return locked

        def fake_render(*args, **kwargs):
            nonlocal render_calls
            render_calls += 1
            events.append("rendering_artifact")
            current = body if render_calls == 1 else (locked_body or body)
            return {"rendered_body": current, "instruction": None}

        def fake_render_body(*args, **kwargs):
            events.append("render_body")
            return body if locked_body is None else locked_body

        with (
            patch.object(compose, "assert_session_tenant"),
            patch.object(compose, "lock_notice_parent", side_effect=fake_lock),
            patch.object(compose, "rendering_artifact", side_effect=fake_render),
            patch.object(compose, "render_body", side_effect=fake_render_body),
            patch.object(compose, "artifact_hash", return_value=b"\x01" * 32),
            patch.object(compose, "snapshot_commitment", return_value=b"\x02" * 32),
            patch.object(roles, "may_approve_notice", return_value=may_approve),
        ):
            out = compose.record_approval(
                conn,
                tenant_id=TENANT,
                notice_id=NOTICE,
                approver_ref="dean-rivera",
                reason="reviewed and approved",
                expected_words_sha256=expected_words_sha256,
                enforce_approval_right=enforce_approval_right,
            )
        return out, cur, conn, events

    def test_words_digest_is_lowercase_sha256_of_utf8_body(self):
        self.assertEqual(compose.words_digest(OLD_BODY), _sha(OLD_BODY))
        self.assertNotEqual(compose.words_digest(OLD_BODY), compose.words_digest(NEW_BODY))

    def test_rendering_artifact_runs_before_lock_notice_parent_for_pre_lock_ceremony_race(self):
        """`rendering_artifact` runs BEFORE `lock_notice_parent` (matching
        `test_A_FAILED_CEREMONY_SEALS_NO_APPROVAL`'s pre-lock seam without
        self-deadlocking), then rebuilds `rendering_artifact` unconditionally
        AFTER `lock_notice_parent` so all locked content and words are fresh."""
        out, _cur, conn, events = self._run_record_approval(
            body=NEW_BODY, expected_words_sha256=_sha(NEW_BODY),
        )
        self.assertEqual(out, APPROVAL)
        self.assertEqual(
            events,
            ["rendering_artifact", "lock_notice_parent", "rendering_artifact"],
        )
        self.assertTrue(conn.transaction.called)

        # Pre-lock racing withdrawal during `rendering_artifact` fails cleanly
        # at `lock_notice_parent` with "moved out of draft" and seals nothing.
        conn2 = MagicMock()
        cur2 = conn2.cursor.return_value.__enter__.return_value
        cur2.fetchone.side_effect = [
            (CARD, 0, "draft", False, None),
            (SNAPSHOT,),
        ]
        race_events: list[str] = []

        def steal_before_lock(*args, **kwargs):
            race_events.append("rendering_artifact")
            return {"rendered_body": OLD_BODY}

        def locked_withdrawn(*args, **kwargs):
            race_events.append("lock_notice_parent")
            return SimpleNamespace(
                card_id=CARD, audience_idx=0, harm_correction=False,
                state="withdrawn", approval_id=None, base="active",
                protect="guiding",
            )

        with (
            patch.object(compose, "assert_session_tenant"),
            patch.object(compose, "rendering_artifact", side_effect=steal_before_lock),
            patch.object(compose, "lock_notice_parent", side_effect=locked_withdrawn),
            patch.object(compose, "render_body") as rb_mock,
        ):
            with self.assertRaises(ValueError) as caught:
                compose.record_approval(
                    conn2, tenant_id=TENANT, notice_id=NOTICE,
                    approver_ref="dean-rivera", reason="a reason",
                )
        self.assertIn("moved out of draft", str(caught.exception))
        self.assertEqual(race_events, ["rendering_artifact", "lock_notice_parent"])
        rb_mock.assert_not_called()

    def test_concurrent_instruction_edit_between_artifact_and_lock_is_refused_and_never_seals_stale(self):
        """A concurrent `/instruction` edit between pre-lock `rendering_artifact`
        and `lock_notice_parent` is caught by `render_body` under the lock:
        (a) with `expected_words_sha256` matching the old body -> refused
        with ValueError and nothing written; (b) with no expected digest ->
        refreshes the artifact under the lock so stale words are never sealed."""
        # (a) Expected digest matches pre-lock OLD_BODY, but locked row now renders NEW_BODY.
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [
            (CARD, 0, "draft", False, None),
            (SNAPSHOT,),
            ("unserved",),
        ]
        locked = SimpleNamespace(
            card_id=CARD, audience_idx=0, harm_correction=False,
            state="draft", approval_id=None, base="active", protect="guiding",
        )
        with (
            patch.object(compose, "assert_session_tenant"),
            patch.object(
                compose, "rendering_artifact",
                side_effect=[{"rendered_body": OLD_BODY},
                             {"rendered_body": NEW_BODY}],
            ),
            patch.object(compose, "lock_notice_parent", return_value=locked),
        ):
            with self.assertRaises(ValueError) as caught:
                compose.record_approval(
                    conn, tenant_id=TENANT, notice_id=NOTICE,
                    approver_ref="dean-rivera", reason="reviewed old words",
                    expected_words_sha256=_sha(OLD_BODY),
                )
        self.assertIn("changed", str(caught.exception).lower())
        sqls = [c.args[0] for c in cur.execute.call_args_list]
        self.assertFalse(
            any(s.lstrip().upper().startswith(("INSERT", "UPDATE")) for s in sqls),
            f"a refused concurrent edit executed a write: {sqls}",
        )

        # (b) Legacy caller (no expected digest): pre-lock artifact had OLD_BODY,
        # locked row renders NEW_BODY -> refreshes artifact so NEW_BODY is sealed.
        out, cur2, _conn2, events = self._run_record_approval(
            body=OLD_BODY, locked_body=NEW_BODY,
        )
        self.assertEqual(out, APPROVAL)
        self.assertEqual(
            events,
            ["rendering_artifact", "lock_notice_parent", "rendering_artifact"],
        )
        [insert_call] = [
            c for c in cur2.execute.call_args_list
            if c.args[0].startswith("INSERT INTO spine.approvals ")
        ]
        sealed_artifact = json.loads(insert_call.args[1][5])
        self.assertEqual(sealed_artifact["rendered_body"], NEW_BODY)

    def test_concurrent_v1_instruction_edit_seals_updated_instruction_even_when_body_unchanged(self):
        """Round-3 Finding 1: on a `notice-templates/v1` notice whose
        `rendered_body` ignores `instruction`, a concurrent `/instruction` edit
        between pre-lock `rendering_artifact` and `lock_notice_parent` leaves
        `locked_body == pre_lock_artifact["rendered_body"]`. `record_approval`
        MUST still rebuild `rendering_artifact` under the lock so the sealed
        artifact carries the new `instruction` instead of stale `None` (which
        would brick send and `GET /n/{token}` with `ForeignSeal`)."""
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [
            (CARD, 0, "draft", False, None),
            (SNAPSHOT,),
            ("unserved",),
            (APPROVAL,),
        ]
        cur.rowcount = 1
        locked = SimpleNamespace(
            card_id=CARD, audience_idx=0, harm_correction=False,
            state="draft", approval_id=None, base="active", protect="guiding",
        )
        render_calls = 0

        def fake_render(*args, **kwargs):
            nonlocal render_calls
            render_calls += 1
            if render_calls == 1:
                return {"rendered_body": OLD_BODY, "instruction": None}
            # Concurrent `/instruction` edited `instruction` while v1
            # `rendered_body` stayed identical.
            return {"rendered_body": OLD_BODY, "instruction": "Use the east entrance."}

        with (
            patch.object(compose, "assert_session_tenant"),
            patch.object(compose, "lock_notice_parent", return_value=locked),
            patch.object(compose, "rendering_artifact", side_effect=fake_render),
            patch.object(compose, "render_body", return_value=OLD_BODY),
            patch.object(compose, "artifact_hash", return_value=b"\x01" * 32),
            patch.object(compose, "snapshot_commitment", return_value=b"\x02" * 32),
            patch.object(roles, "may_approve_notice", return_value=True),
        ):
            out = compose.record_approval(
                conn,
                tenant_id=TENANT,
                notice_id=NOTICE,
                approver_ref="dean-rivera",
                reason="reviewed v1 notice",
                expected_words_sha256=_sha(OLD_BODY),
                enforce_approval_right=True,
            )
        self.assertEqual(out, APPROVAL)
        self.assertEqual(render_calls, 2, "must rebuild rendering_artifact under lock")
        [insert_call] = [
            c for c in cur.execute.call_args_list
            if c.args[0].startswith("INSERT INTO spine.approvals ")
        ]
        sealed_artifact = json.loads(insert_call.args[1][5])
        self.assertEqual(sealed_artifact["instruction"], "Use the east entrance.")

    def test_matching_words_sha256_accepts_upper_or_lower_hex(self):
        for digest in (_sha(NEW_BODY), _sha(NEW_BODY).upper()):
            out, _cur, _conn, _events = self._run_record_approval(
                body=NEW_BODY, expected_words_sha256=digest,
            )
            self.assertEqual(out, APPROVAL)

    def test_stale_words_sha256_refuses_and_writes_nothing(self):
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [
            (CARD, 0, "draft", False, None),
            (SNAPSHOT,),
            ("unserved",),
        ]
        locked = SimpleNamespace(
            card_id=CARD, audience_idx=0, harm_correction=False,
            state="draft", approval_id=None, base="active", protect="guiding",
        )
        with (
            patch.object(compose, "assert_session_tenant"),
            patch.object(compose, "lock_notice_parent", return_value=locked),
            patch.object(compose, "rendering_artifact",
                         return_value={"rendered_body": NEW_BODY}),
            patch.object(compose, "render_body", return_value=NEW_BODY),
            patch.object(compose, "artifact_hash", return_value=b"\x01" * 32),
            patch.object(compose, "snapshot_commitment", return_value=b"\x02" * 32),
        ):
            with self.assertRaises(ValueError) as caught:
                compose.record_approval(
                    conn,
                    tenant_id=TENANT,
                    notice_id=NOTICE,
                    approver_ref="dean-rivera",
                    reason="reviewed and approved",
                    expected_words_sha256=_sha(OLD_BODY),
                )
        self.assertIn("changed", str(caught.exception).lower())
        sqls = [c.args[0] for c in cur.execute.call_args_list]
        self.assertFalse(
            any(s.lstrip().upper().startswith(("INSERT", "UPDATE")) for s in sqls),
            f"a refused stale approval executed a write: {sqls}",
        )

    def test_approval_right_refused_before_any_write(self):
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [(CARD, 0, "draft", False, None)]
        with (
            patch.object(compose, "assert_session_tenant"),
            patch.object(roles, "may_approve_notice", return_value=False),
        ):
            with self.assertRaises(compose.ApprovalRightRefused):
                compose.record_approval(
                    conn,
                    tenant_id=TENANT,
                    notice_id=NOTICE,
                    approver_ref="r-okafor",
                    reason="approving from the assignee's seat",
                    enforce_approval_right=True,
                )
        sqls = [c.args[0] for c in cur.execute.call_args_list]
        self.assertFalse(
            any(s.lstrip().upper().startswith(("INSERT", "UPDATE")) for s in sqls),
            f"an unauthorized seat executed a write: {sqls}",
        )

    def test_approval_right_checked_before_stale_words_and_state(self):
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [(CARD, 0, "approved", False, APPROVAL)]
        with (
            patch.object(compose, "assert_session_tenant"),
            patch.object(roles, "may_approve_notice", return_value=False),
        ):
            with self.assertRaises(compose.ApprovalRightRefused):
                compose.record_approval(
                    conn,
                    tenant_id=TENANT,
                    notice_id=NOTICE,
                    approver_ref="r-okafor",
                    reason="unauthorized on approved notice",
                    expected_words_sha256=_sha(OLD_BODY),
                    enforce_approval_right=True,
                )

    def test_record_approval_rejects_malformed_expected_words_sha256_before_db(self):
        for bad in ("", "   ", "abc", "g" * 64, _sha(OLD_BODY) + "0", 123):
            conn = MagicMock()
            with self.assertRaises(ValueError):
                compose.record_approval(
                    conn,
                    tenant_id=TENANT,
                    notice_id=NOTICE,
                    approver_ref="dean-rivera",
                    reason="reviewed",
                    expected_words_sha256=bad,  # type: ignore[arg-type]
                )
            conn.cursor.assert_not_called()

    def test_snapshot_toctou_between_early_check_and_bound_snapshot_is_refused(self):
        """Finding 2 (TOCTOU): SNAP1 is in-zone `bldg-aspen` during the early
        check; a concurrent reassessment inserts out-of-zone SNAP2 (`bldg-cedar`)
        before `NEWEST_SNAPSHOT` runs. `record_approval` must re-verify
        `roles.may_approve_notice` against the exact bound `snapshot_id`
        (SNAP2) under `lock_notice_parent` and refuse before sealing."""
        edges = ApprovalRightScopeTests.EDGES
        cur = MagicMock()
        last_rows: list[tuple] = []
        executed_sqls: list[str] = []

        def execute(sql, params=None):
            nonlocal last_rows
            q = " ".join(sql.split())
            executed_sqls.append(q)
            if "FROM spine.notices" in q:
                last_rows = [(CARD, 0, "draft", False, None)]
            elif "FROM spine.operator_roles" in q:
                last_rows = [("bldg-aspen",)]
            elif "SELECT snapshot_id, recipient_count FROM spine.impact_snapshots" in q:
                # Concurrent reassessment landed SNAP2 before NEWEST_SNAPSHOT.
                last_rows = [(SNAPSHOT_2, 12)]
            elif "SELECT graph_release_ref, seeds FROM spine.impact_snapshots" in q:
                if "snapshot_id = %s" in q:
                    sid = params[-1]
                    by_id = {
                        SNAPSHOT: ("meridian-ridge-graph/v0", ["asset-opener-aspen-w"]),
                        SNAPSHOT_2: ("meridian-ridge-graph/v0", ["bldg-cedar"]),
                    }
                    last_rows = [by_id[sid]]
                else:
                    # Early check saw SNAP1 (in-zone bldg-aspen).
                    last_rows = [("meridian-ridge-graph/v0", ["asset-opener-aspen-w"])]
            elif "FROM graph.edges" in q:
                frontier = set(params[2])
                found = []
                for edge_type, src, dst in edges:
                    if edge_type == "contains" and dst in frontier:
                        found.append((src,))
                    elif edge_type in ("part_of", "located_in") and src in frontier:
                        found.append((dst,))
                last_rows = found
            elif "FROM spine.audiences" in q:
                last_rows = [("unserved",)]
            else:
                raise AssertionError(f"unexpected SQL in TOCTOU harness: {q}")

        cur.execute.side_effect = execute
        cur.fetchall.side_effect = lambda: list(last_rows)
        cur.fetchone.side_effect = lambda: (last_rows[0] if last_rows else None)
        conn = MagicMock()
        conn.cursor.return_value.__enter__.return_value = cur

        locked = SimpleNamespace(
            card_id=CARD, audience_idx=0, harm_correction=False,
            state="draft", approval_id=None, base="active", protect="guiding",
        )
        with (
            patch.object(compose, "assert_session_tenant"),
            patch.object(roles, "assert_session_tenant"),
            patch.object(compose, "lock_notice_parent", return_value=locked),
            patch.object(compose, "rendering_artifact",
                         return_value={"rendered_body": NEW_BODY}),
            patch.object(compose, "render_body",
                         return_value=NEW_BODY) as render_body_mock,
            patch.object(compose, "artifact_hash", return_value=b"\x01" * 32),
            patch.object(compose, "snapshot_commitment", return_value=b"\x02" * 32),
        ):
            with self.assertRaises(compose.ApprovalRightRefused):
                compose.record_approval(
                    conn,
                    tenant_id=TENANT,
                    notice_id=NOTICE,
                    approver_ref="aspen-only",
                    reason="reviewed SNAP1 before SNAP2 landed",
                    enforce_approval_right=True,
                )
        render_body_mock.assert_not_called()
        self.assertFalse(
            any(s.lstrip().upper().startswith(("INSERT", "UPDATE"))
                for s in executed_sqls),
            f"TOCTOU refusal executed a write: {executed_sqls}",
        )

    def test_notice_words_carries_words_sha256_when_body_present_and_none_when_absent(self):
        conn = MagicMock()
        # Signed artifact with body
        row_signed = {
            "notice_id": NOTICE,
            "approver_ref": "dean-rivera",
            "artifact": {"rendered_body": NEW_BODY},
            "instruction": "Use the east entrance.",
        }
        w_signed = notice_read._words(conn, tenant_id=TENANT, row=row_signed)
        self.assertEqual(w_signed.words_sha256, _sha(NEW_BODY))

        # Unsigned draft with rendered body
        row_draft = {
            "notice_id": NOTICE,
            "approver_ref": None,
            "artifact": None,
            "instruction": None,
        }
        with patch.object(notice_read, "render_body", return_value=OLD_BODY):
            w_draft = notice_read._words(conn, tenant_id=TENANT, row=row_draft)
        self.assertEqual(w_draft.words_sha256, _sha(OLD_BODY))

        # Unwordable draft -> body is None, words_sha256 is None
        with patch.object(notice_read, "render_body",
                          side_effect=ValueError("unwordable")):
            w_bad = notice_read._words(conn, tenant_id=TENANT, row=row_draft)
        self.assertIsNone(w_bad.body)
        self.assertIsNone(w_bad.words_sha256)


class ConsoleApproveRouteGuardTests(unittest.TestCase):
    """Public HTTP entry point `POST /api/console/notices/{id}/approve`."""

    def setUp(self):
        self._prev_tenant = os.environ.get("SPINE_TENANT_ID")
        os.environ["SPINE_TENANT_ID"] = TENANT
        self.client = TestClient(api_app.app)

    def tearDown(self):
        api_app.app.dependency_overrides.clear()
        self.client.close()
        if self._prev_tenant is None:
            os.environ.pop("SPINE_TENANT_ID", None)
        else:
            os.environ["SPINE_TENANT_ID"] = self._prev_tenant

    def _as(self, handle: str):
        api_app.app.dependency_overrides[require_operator] = lambda: _seat(handle)

    @contextlib.contextmanager
    def _fake_db(self, notice_exists: bool = True):
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.return_value = (1,) if notice_exists else None

        @contextlib.contextmanager
        def fake_conn():
            yield conn

        with patch.object(console_api, "_conn", fake_conn):
            yield conn

    def test_route_returns_403_when_seat_lacks_approval_right(self):
        self._as("r-okafor")
        with (
            self._fake_db(notice_exists=True),
            patch.object(
                console_api, "record_approval",
                side_effect=compose.ApprovalRightRefused(
                    "seat 'r-okafor' does not hold the approval right"
                ),
            ) as rec,
        ):
            r = self.client.post(
                f"/api/console/notices/{NOTICE}/approve",
                json={"reason": "approving from the assignee's seat",
                      "words_sha256": _sha(NEW_BODY)},
            )
        self.assertEqual(r.status_code, 403, r.text)
        self.assertIn("approval right", r.json()["detail"].lower())
        self.assertTrue(rec.call_args.kwargs.get("enforce_approval_right"))

    def test_route_returns_409_when_words_sha256_is_stale(self):
        self._as("dean-rivera")
        with (
            self._fake_db(notice_exists=True),
            patch.object(
                console_api, "record_approval",
                side_effect=ValueError(
                    "the notice words changed after they were reviewed"
                ),
            ) as rec,
        ):
            r = self.client.post(
                f"/api/console/notices/{NOTICE}/approve",
                json={"reason": "reviewed and approved",
                      "words_sha256": _sha(OLD_BODY)},
            )
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(rec.call_args.kwargs.get("expected_words_sha256"),
                         _sha(OLD_BODY))

    def test_route_returns_422_on_malformed_words_sha256_before_opening_db(self):
        self._as("dean-rivera")
        for bad in ("", "   ", "abc", "g" * 64, _sha(OLD_BODY) + "0"):
            with patch.object(console_api, "_conn") as db:
                r = self.client.post(
                    f"/api/console/notices/{NOTICE}/approve",
                    json={"reason": "reviewed and approved",
                          "words_sha256": bad},
                )
            self.assertEqual(r.status_code, 422, f"accepted bad digest {bad!r}: {r.text}")
            self.assertNotEqual(r.json()["detail"][0]["type"], "extra_forbidden")
            self.assertFalse(db.called, f"opened DB for malformed digest {bad!r}")

    def test_route_accepts_matching_words_sha256_and_refuses_omitted_422(self):
        self._as("dean-rivera")
        with (
            self._fake_db(notice_exists=True),
            patch.object(console_api, "record_approval", return_value=APPROVAL) as rec,
        ):
            r1 = self.client.post(
                f"/api/console/notices/{NOTICE}/approve",
                json={"reason": "reviewed", "words_sha256": _sha(NEW_BODY)},
            )
            self.assertEqual(r1.status_code, 200, r1.text)
            self.assertEqual(rec.call_args.kwargs.get("expected_words_sha256"),
                             _sha(NEW_BODY))

        with patch.object(console_api, "_conn") as db:
            r2 = self.client.post(
                f"/api/console/notices/{NOTICE}/approve",
                json={"reason": "omitted digest bypass attempt"},
            )
        self.assertEqual(r2.status_code, 422, f"accepted omitted words_sha256: {r2.text}")
        self.assertFalse(db.called, "opened DB when words_sha256 was omitted")

    def test_route_returns_422_on_explicit_null_words_sha256_before_opening_db(self):
        """Round-3 Finding 2: explicit `{"words_sha256": null}` and omitted
        `words_sha256` must BOTH be refused with 422 before opening DB."""
        self._as("dean-rivera")
        for payload in (
            {"reason": "reviewed and approved", "words_sha256": None},
            {"reason": "reviewed and approved"},
        ):
            with patch.object(console_api, "_conn") as db:
                r = self.client.post(
                    f"/api/console/notices/{NOTICE}/approve",
                    json=payload,
                )
            self.assertEqual(r.status_code, 422, f"accepted {payload!r}: {r.text}")
            self.assertFalse(db.called, f"opened DB for {payload!r}")

    def test_route_still_refuses_smuggled_approver_422_and_missing_notice_404(self):
        self._as("dean-rivera")
        r = self.client.post(
            f"/api/console/notices/{NOTICE}/approve",
            json={"reason": "ok", "words_sha256": _sha(NEW_BODY),
                  "approver_ref": "other-seat"},
        )
        self.assertEqual(r.status_code, 422, r.text)

        self._as("r-okafor")
        with self._fake_db(notice_exists=False):
            r404 = self.client.post(
                f"/api/console/notices/{NOTICE}/approve",
                json={"reason": "probe", "words_sha256": _sha(NEW_BODY)},
            )
        self.assertEqual(r404.status_code, 404, r404.text)
        self.assertIn("does not say which", r404.json()["detail"])


class ConfessionApprovalRightTests(unittest.TestCase):
    """Round-3 Finding 3 (#636 on confession / harm_correction path)."""

    CORRECTION = "00000000-0000-4000-8000-00000000e001"
    FUTURE = dt.datetime(2099, 1, 1, 0, 0, tzinfo=dt.timezone.utc)

    def setUp(self):
        self._prev_tenant = os.environ.get("SPINE_TENANT_ID")
        os.environ["SPINE_TENANT_ID"] = TENANT
        self.client = TestClient(api_app.app, raise_server_exceptions=False)

    def tearDown(self):
        api_app.app.dependency_overrides.clear()
        self.client.close()
        if self._prev_tenant is None:
            os.environ.pop("SPINE_TENANT_ID", None)
        else:
            os.environ["SPINE_TENANT_ID"] = self._prev_tenant

    def test_compose_and_approve_confession_enforces_approval_right(self):
        """`confession.compose_and_approve_confession` MUST pass
        `enforce_approval_right=True` to `record_approval` and let
        `ApprovalRightRefused` propagate (rolling back the transaction)."""
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [
            (CARD, True),          # snapshot check
            (0,),                  # audience_idx
        ]
        with (
            patch.object(confession, "assert_session_tenant"),
            patch.object(confession, "_refuse_under_freeze"),
            patch.object(confession, "commit_action"),
            patch.object(confession, "compose_notice", return_value=NOTICE),
            patch.object(
                confession, "record_approval",
                side_effect=compose.ApprovalRightRefused(
                    "seat 'r-okafor' does not hold the approval right"
                ),
            ) as rec,
        ):
            with self.assertRaises(compose.ApprovalRightRefused):
                confession.compose_and_approve_confession(
                    conn,
                    tenant_id=TENANT,
                    card_id=CARD,
                    confession_snapshot_id=SNAPSHOT,
                    approver_ref="r-okafor",
                    reason="harm found",
                    authorizer={"operator_id": "op-1", "handle": "r-okafor"},
                    expiry=self.FUTURE,
                )
        self.assertTrue(
            rec.call_args.kwargs.get("enforce_approval_right"),
            "compose_and_approve_confession did not pass enforce_approval_right=True",
        )

    def test_authorize_confession_refuses_non_approver_before_minting_snapshot(self):
        """A non-approver (`r-okafor`, `shield-officer`) or zoned-only approver
        (`ops-lead`) who issued `correction.issued` MUST be refused with
        `ApprovalRightRefused` BEFORE `mint_correction_audience` seals an
        irreversible snapshot."""
        for handle in ("r-okafor", "shield-officer", "ops-lead"):
            conn = MagicMock()
            cur = conn.cursor.return_value.__enter__.return_value
            cur.fetchone.side_effect = [
                ("correction.issued", "human", handle,
                 {"harmed_recipients": ["member-a"],
                  "corrects_notice_id": NOTICE,
                  "reason": "the stair was dark"},
                 CARD),
                ("active", "guiding"),
            ]
            cur.fetchall.return_value = []  # no prior confession notices
            with (
                patch.object(confession, "assert_session_tenant"),
                patch.object(confession, "_refuse_under_freeze"),
                patch.object(roles, "holds", return_value=False) as holds_mock,
                patch.object(confession, "mint_correction_audience", return_value=SNAPSHOT) as mint_mock,
                patch.object(confession, "compose_and_approve_confession", return_value=NOTICE) as comp_mock,
            ):
                with self.assertRaises(compose.ApprovalRightRefused):
                    confession._authorize_under_the_lease(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        correction_event_id=self.CORRECTION,
                        expiry=self.FUTURE,
                        authorizer={"operator_id": "op-1", "handle": handle},
                        urgency="urgent",
                    )
            holds_mock.assert_called_once_with(
                conn, tenant_id=TENANT, handle=handle, role="approver", zone=None,
            )
            mint_mock.assert_not_called()
            comp_mock.assert_not_called()

    def test_console_confessions_route_returns_403_on_approval_right_refused(self):
        """`POST /api/console/cards/{card_id}/confessions` maps
        `ApprovalRightRefused` to HTTP 403 (never 500 or 409)."""
        api_app.app.dependency_overrides[require_operator] = lambda: _seat("r-okafor")
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.return_value = (1,)

        @contextlib.contextmanager
        def fake_conn():
            yield conn

        with (
            patch.object(console_api, "_conn", fake_conn),
            patch.object(
                console_api, "authorize_confession_send",
                side_effect=compose.ApprovalRightRefused(
                    "seat 'r-okafor' does not hold the approval right"
                ),
            ),
        ):
            r = self.client.post(
                f"/api/console/cards/{CARD}/confessions",
                json={
                    "correction_event_id": self.CORRECTION,
                    "expiry": self.FUTURE.isoformat(),
                },
            )
        self.assertEqual(r.status_code, 403, r.text)
        self.assertIn("approval right", r.json()["detail"].lower())

    def test_every_production_record_approval_call_enforces_approval_right(self):
        """Static guard: every non-test call to `record_approval(...)` under
        `packages/spine/` MUST explicitly pass `enforce_approval_right=True`."""
        spine_root = pathlib.Path(__file__).resolve().parents[1]
        found = 0
        for py in sorted(spine_root.rglob("*.py")):
            if "tests" in py.parts:
                continue
            tree = ast.parse(py.read_text(encoding="utf-8"), filename=str(py))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                fn = node.func
                name = fn.id if isinstance(fn, ast.Name) else (
                    fn.attr if isinstance(fn, ast.Attribute) else None
                )
                if name != "record_approval":
                    continue
                found += 1
                enforced = [
                    kw for kw in node.keywords
                    if kw.arg == "enforce_approval_right"
                    and isinstance(kw.value, ast.Constant)
                    and kw.value.value is True
                ]
                self.assertEqual(
                    len(enforced), 1,
                    f"{py.relative_to(spine_root)}:{node.lineno} calls "
                    "record_approval without enforce_approval_right=True",
                )
        self.assertGreaterEqual(
            found, 2,
            "expected at least console_api.py and confession.py callers",
        )


if __name__ == "__main__":
    unittest.main()
