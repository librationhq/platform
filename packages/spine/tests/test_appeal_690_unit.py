"""Zero-DB unit witnesses for #690: an anchored emergency in `appeal.open_appeal`
takes `spine.cards ... FOR NO KEY UPDATE` only while `overlay = 'none'` (where
`_CAN_ENGAGE` can still change), never on a card whose overlay is already
`engaged`, `contact_attempted`, or `handoff_confirmed`.

Drives the public entry `packages.spine.appeal.open_appeal` against an
in-process fake psycopg connection/cursor that records every SQL statement and
simulates row locks and concurrent committed transitions between statements.
All identities and UUIDs are fictional.
"""
from __future__ import annotations

import ast
import pathlib
import sys
import unittest
from unittest import mock

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import appeal  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.tripwire import TRIPWIRE_VERSION, tripwire_hit  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000006901"
CARD_ID = "00000000-0000-4000-8000-000000006902"
REPORT_ID = "00000000-0000-4000-8000-000000006903"
FIRST_APPEAL_ID = "00000000-0000-4000-8000-000000006904"
NEW_APPEAL_ID = "00000000-0000-4000-8000-000000006905"
BORN_CARD_ID = "00000000-0000-4000-8000-000000006906"
BORN_REPORT_ID = "00000000-0000-4000-8000-000000006907"

ALARM = "There is smoke in the fictional north hall."
OTHER_ALARM = "There is a fire in the fictional west annex."
CALM = "Nobody told me the fictional north hall light was fixed."
HOLDER = "ops-lead"

TERMINALS = frozenset({
    "resolved", "closed_unverified", "closed_not_campus", "merged",
})


class _Tx:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class _FakeCursor:
    """Minimal psycopg cursor modelling `open_appeal`'s SQL surface."""

    def __init__(self, conn: _FakeConn):
        self.connection = conn
        self._one = None
        self._all: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        conn = self.connection
        conn.queries.append((sql, params))
        norm = " ".join(sql.split())

        if norm == "SELECT spine.current_tenant()":
            self._one = (conn.tenant_id,)
            return

        if "FROM spine.reports" in norm and "verification_tier" in norm:
            self._one = (conn.card_id, "unverified")
            return

        if "pg_advisory_xact_lock" in norm:
            self._one = (None,)
            return

        if "FROM spine.cards" in norm and norm.startswith("SELECT"):
            if "FOR NO KEY UPDATE" in norm:
                conn.card_row_locks.append(norm)
                if conn.on_card_lock is not None:
                    conn.on_card_lock(conn)
                if conn.card_lock_raises is not None:
                    raise conn.card_lock_raises
                can_engage = (
                    conn.overlay == "none" and conn.base not in TERMINALS
                )
                held_now = conn.overlay in ("engaged", "contact_attempted")
                self._one = (can_engage, held_now)
                return
            if "FOR SHARE" in norm:
                conn.card_share_locks.append(norm)
                if conn.on_card_share_lock is not None:
                    conn.on_card_share_lock(conn)
                if conn.card_share_lock_raises is not None:
                    raise conn.card_share_lock_raises
                held_now = conn.overlay in ("engaged", "contact_attempted")
                self._one = (held_now,)
                return
            held_now = conn.overlay in ("engaged", "contact_attempted")
            self._one = (conn.overlay, held_now)
            return

        if "UPDATE spine.cards SET overlay = 'engaged'" in norm:
            conn.card_updates.append(norm)
            if conn.overlay == "none" and conn.base not in TERMINALS:
                conn.overlay = "engaged"
            return

        if "INSERT INTO spine.cards" in norm:
            conn.card_inserts.append((norm, params))
            self._one = (BORN_CARD_ID,)
            return

        if "FROM spine.appeals a JOIN spine.cards c" in norm:
            if "FOR SHARE OF a" in norm:
                conn.appeal_share_locks.append(norm)
                if conn.on_appeal_share_lock is not None:
                    conn.on_appeal_share_lock(conn)
            self._all = list(conn.open_appeals)
            return

        if "FROM spine.appeals a WHERE" in norm and "LIMIT 1" in norm:
            # Identity leg (calm appeal)
            self._one = None
            return

        if "SELECT concerns->'emergency' FROM spine.appeals" in norm:
            self._one = (conn.folded_emergency,)
            return

        if "INSERT INTO spine.appeals" in norm:
            conn.appeal_inserts.append((norm, params))
            given_id = params[0] if params else None
            self._one = (given_id or NEW_APPEAL_ID,)
            return

        if "INSERT INTO spine.event_staging" in norm:
            conn.staged.append((norm, params))
            self._one = None
            return

        raise AssertionError(f"Unexpected SQL in fake cursor: {norm}")

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._all)


class _FakeConn:
    def __init__(
        self,
        *,
        overlay: str = "none",
        base: str = "received",
        open_appeals: list[tuple] | None = None,
        card_lock_raises: Exception | None = None,
        card_share_lock_raises: Exception | None = None,
        on_card_lock=None,
        on_card_share_lock=None,
        on_appeal_share_lock=None,
        folded_emergency=None,
    ):
        self.tenant_id = TENANT
        self.card_id = CARD_ID
        self.overlay = overlay
        self.base = base
        self.open_appeals = open_appeals or []
        self.card_lock_raises = card_lock_raises
        self.card_share_lock_raises = card_share_lock_raises
        self.on_card_lock = on_card_lock
        self.on_card_share_lock = on_card_share_lock
        self.on_appeal_share_lock = on_appeal_share_lock
        self.folded_emergency = folded_emergency

        self.queries: list[tuple[str, object]] = []
        self.card_row_locks: list[str] = []
        self.card_share_locks: list[str] = []
        self.appeal_share_locks: list[str] = []
        self.card_updates: list[str] = []
        self.card_inserts: list[tuple[str, object]] = []
        self.appeal_inserts: list[tuple[str, object]] = []
        self.staged: list[tuple[str, object]] = []

    def transaction(self):
        return _Tx()

    def cursor(self):
        return _FakeCursor(self)


def _existing_alarm_row(overlay: str, words: str = ALARM) -> tuple:
    return (
        FIRST_APPEAL_ID,
        CARD_ID,
        HOLDER,
        {"report_id": REPORT_ID, "description": words},
        overlay,
        f"reporter-of:{REPORT_ID}",
    )


class Appeal690LockUnit(unittest.TestCase):
    """Witnesses for #690 through `appeal.open_appeal`."""

    def setUp(self):
        self.assertTrue(tripwire_hit(ALARM), "fixture: alarm missed wire")
        self.assertTrue(tripwire_hit(OTHER_ALARM), "fixture: alarm missed wire")
        self.assertFalse(tripwire_hit(CALM), "fixture: calm tripped wire")

    def _call(
        self,
        conn: _FakeConn,
        *,
        words: str = ALARM,
        report_id: str | None = REPORT_ID,
        by: str | None = None,
        seen_count: int = 2,
        recorded_hit: bool | None = True,
    ):
        born_calls = []

        def fake_born(c, tenant_id, **kwargs):
            born_calls.append(kwargs)
            return {"card_id": BORN_CARD_ID, "report_id": BORN_REPORT_ID}

        with (
            mock.patch.object(
                damper, "record_content_key", return_value=seen_count
            ),
            mock.patch.object(
                appeal, "_recorded_appeal_hit", return_value=recorded_hit
            ),
            mock.patch.object(appeal, "_route", return_value=HOLDER),
            mock.patch.object(appeal, "start_appeal_clock"),
            mock.patch.object(appeal, "_born_emergency", side_effect=fake_born),
        ):
            out = appeal.open_appeal(
                conn,
                tenant_id=TENANT,
                by=by,
                words=words,
                report_id=report_id,
            )
        return out, born_calls

    def test_already_held_overlays_never_lock_card_row_on_repeat_fold(self):
        """#690: repeat alarm on `engaged`, `contact_attempted`, or
        `handoff_confirmed` folds without taking `FOR NO KEY UPDATE` on
        `spine.cards`, even when another session holds `FOR UPDATE` on the
        card row (simulated here by raising `LockNotAvailable` on lock)."""
        for overlay in ("engaged", "contact_attempted", "handoff_confirmed"):
            with self.subTest(overlay=overlay):
                conn = _FakeConn(
                    overlay=overlay,
                    base="received",
                    open_appeals=[_existing_alarm_row(overlay)],
                    card_lock_raises=psycopg.errors.LockNotAvailable(
                        "simulated sweep FOR UPDATE lock"
                    ),
                    card_share_lock_raises=psycopg.errors.LockNotAvailable(
                        "simulated sweep FOR UPDATE lock"
                    ),
                )
                out, born = self._call(conn, seen_count=2)
                self.assertEqual(
                    (out["appeal_id"], out["card_id"], out["held_by"],
                     out["collapsed"]),
                    (FIRST_APPEAL_ID, CARD_ID, HOLDER, True),
                )
                self.assertEqual(conn.card_row_locks, [],
                                 f"took FOR NO KEY UPDATE on overlay={overlay}")
                self.assertEqual(conn.card_share_locks, [],
                                 f"took FOR SHARE on fold overlay={overlay}")
                self.assertEqual(conn.card_updates, [])
                self.assertEqual(conn.appeal_inserts, [])
                self.assertEqual(born, [])

    def test_live_hold_non_repeat_verifies_held_now_with_for_share_and_never_updates_card(self):  # noqa: E501
        """W-1 + #690 + DD-009: a different emergency on a live hold (`engaged`
        or `contact_attempted`) never takes `FOR NO KEY UPDATE` and never runs
        `UPDATE spine.cards`, but re-verifies `_HELD_NOW` under `FOR SHARE`
        (compatible with `answer_appeal`'s `FOR SHARE`, serializing against
        `confirm_handoff`'s `FOR NO KEY UPDATE`) before skipping
        `_born_emergency`."""
        for overlay in ("engaged", "contact_attempted"):
            with self.subTest(overlay=overlay):
                conn = _FakeConn(
                    overlay=overlay,
                    base="received",
                    open_appeals=[_existing_alarm_row(overlay, ALARM)],
                    card_lock_raises=psycopg.errors.LockNotAvailable(
                        "FOR NO KEY UPDATE must not be taken"
                    ),
                )
                out, born = self._call(conn, words=OTHER_ALARM, seen_count=1)
                self.assertFalse(out["collapsed"])
                self.assertEqual(conn.card_row_locks, [])
                self.assertEqual(len(conn.card_share_locks), 1)
                self.assertEqual(conn.card_updates, [])
                self.assertEqual(born, [])
                self.assertEqual(len(conn.appeal_inserts), 1)

    def test_in_flight_confirm_handoff_waited_via_for_share_and_births_emergency(self):  # noqa: E501
        """Finding 1 / Scenario 1 (P0): card is `contact_attempted` while
        `confirm_handoff` holds `FOR NO KEY UPDATE` with uncommitted
        `overlay = 'handoff_confirmed'`. A new emergency (`same is None`) reads
        unlocked `held_now=True`, then takes `FOR SHARE` on `spine.cards` which
        waits for `confirm_handoff` to commit, re-reads `held_now=False`, and
        calls `_born_emergency`."""
        def confirm_handoff_commits(c: _FakeConn):
            c.overlay = "handoff_confirmed"

        conn = _FakeConn(
            overlay="contact_attempted",
            base="received",
            card_lock_raises=psycopg.errors.LockNotAvailable(
                "FOR NO KEY UPDATE must not be taken"
            ),
            on_card_share_lock=confirm_handoff_commits,
        )
        out, born = self._call(conn, words=OTHER_ALARM, seen_count=1)
        self.assertFalse(out["collapsed"])
        self.assertEqual(conn.card_row_locks, [])
        self.assertEqual(len(conn.card_share_locks), 1)
        self.assertEqual(conn.card_updates, [])
        self.assertEqual(len(born), 1)
        self.assertEqual(
            out["emergency"],
            {"card_id": BORN_CARD_ID, "report_id": BORN_REPORT_ID},
        )

    def test_lock_gap_during_same_words_wait_rechecks_held_now_and_births_emergency(self):  # noqa: E501
        """Finding 1 / Scenario 2 (P0): card is `engaged` or `contact_attempted`
        with open alarm appeal A1. While `_same_words` waits on `FOR SHARE OF a`
        behind `answer_appeal`, A1 becomes `answered` (so `_same_words` returns
        `None`) AND `confirm_handoff` commits `overlay = 'handoff_confirmed'`.
        `open_appeal` re-reads `_HELD_NOW` under `FOR SHARE` (compatible with
        `answer_appeal`'s `FOR SHARE`, zero deadlock), sees `held_now=False`,
        and calls `_born_emergency`."""
        for overlay in ("engaged", "contact_attempted"):
            with self.subTest(overlay=overlay):
                def answer_and_release_commit(c: _FakeConn):
                    # A1 was answered (drops out of open_appeals) and hold released
                    c.open_appeals = []
                    c.overlay = "handoff_confirmed"

                conn = _FakeConn(
                    overlay=overlay,
                    base="received",
                    open_appeals=[_existing_alarm_row(overlay, ALARM)],
                    card_lock_raises=psycopg.errors.LockNotAvailable(
                        "FOR NO KEY UPDATE must not be taken after appeal lock"
                    ),
                    on_appeal_share_lock=answer_and_release_commit,
                )
                out, born = self._call(conn, words=ALARM, seen_count=2)
                self.assertFalse(out["collapsed"])
                self.assertEqual(conn.card_row_locks, [])
                self.assertEqual(len(conn.appeal_share_locks), 1)
                self.assertEqual(len(conn.card_share_locks), 1)
                self.assertEqual(conn.card_updates, [])
                self.assertEqual(len(born), 1)
                self.assertEqual(
                    out["emergency"],
                    {"card_id": BORN_CARD_ID, "report_id": BORN_REPORT_ID},
                )

    def test_released_hold_non_repeat_births_emergency_without_card_row_lock(self):  # noqa: E501
        """DD-009 + #690: a new emergency on `handoff_confirmed` sees
        `can_engage=False, held_now=False` without taking `FOR NO KEY UPDATE`
        or `FOR SHARE` and births an emergency card via `_born_emergency`."""
        conn = _FakeConn(
            overlay="handoff_confirmed",
            base="received",
            card_lock_raises=psycopg.errors.LockNotAvailable(
                "simulated row lock"
            ),
            card_share_lock_raises=psycopg.errors.LockNotAvailable(
                "simulated row lock"
            ),
        )
        out, born = self._call(conn, words=OTHER_ALARM, seen_count=1)
        self.assertFalse(out["collapsed"])
        self.assertEqual(conn.card_row_locks, [])
        self.assertEqual(conn.card_share_locks, [])
        self.assertEqual(conn.card_updates, [])
        self.assertEqual(len(born), 1)
        self.assertEqual(
            out["emergency"],
            {"card_id": BORN_CARD_ID, "report_id": BORN_REPORT_ID},
        )

    def test_unheld_open_card_still_locks_and_engages(self):
        """#669 preserved: when `overlay == 'none'` and base is open,
        `open_appeal` takes `FOR NO KEY UPDATE` before `_same_words`, does not
        fold, and engages the card via the `_CAN_ENGAGE` CAS."""
        conn = _FakeConn(
            overlay="none",
            base="received",
            open_appeals=[_existing_alarm_row("none")],
        )
        out, born = self._call(conn, seen_count=2)
        self.assertFalse(out["collapsed"])
        self.assertEqual(len(conn.card_row_locks), 1)
        self.assertEqual(len(conn.card_updates), 1)
        self.assertEqual(conn.overlay, "engaged")
        self.assertEqual(born, [])
        self.assertEqual(len(conn.appeal_inserts), 1)

    def test_unheld_closed_card_still_locks_to_serialize_with_reopen(self):
        """C-2/C-3 preserved: when `overlay == 'none'` and base is a terminal
        (`closed_not_campus`), `open_appeal` STILL takes `FOR NO KEY UPDATE`
        before `_same_words` so a concurrent reopen serializes cleanly."""
        conn = _FakeConn(
            overlay="none",
            base="closed_not_campus",
            open_appeals=[_existing_alarm_row("none")],
        )
        out, born = self._call(conn, seen_count=2)
        self.assertTrue(out["collapsed"])
        self.assertEqual(out["appeal_id"], FIRST_APPEAL_ID)
        self.assertEqual(len(conn.card_row_locks), 1)
        self.assertEqual(conn.card_updates, [])
        self.assertEqual(born, [])
        # Lock order invariant: card row lock strictly precedes appeal share
        lock_idx = next(
            i for i, (q, _) in enumerate(conn.queries)
            if "FOR NO KEY UPDATE" in q
        )
        share_idx = next(
            i for i, (q, _) in enumerate(conn.queries)
            if "FOR SHARE OF a" in q
        )
        self.assertLess(lock_idx, share_idx,
                        "card row lock must precede appeal FOR SHARE lock")

    def test_concurrent_reopen_during_lock_wait_re_reads_and_engages(self):
        """C-2 race: unlocked read sees `('none', 'closed_not_campus')`; while
        waiting on `FOR NO KEY UPDATE`, a concurrent reopen commits
        `base = 'reopened_for_correction'`; `open_appeal` sees `can_engage=True`
        under the lock and engages the card."""
        def concurrent_reopen(c: _FakeConn):
            c.base = "reopened_for_correction"

        conn = _FakeConn(
            overlay="none",
            base="closed_not_campus",
            open_appeals=[_existing_alarm_row("none")],
            on_card_lock=concurrent_reopen,
        )
        out, born = self._call(conn, seen_count=2)
        self.assertFalse(out["collapsed"])
        self.assertEqual(len(conn.card_row_locks), 1)
        self.assertEqual(conn.overlay, "engaged")
        self.assertEqual(len(conn.card_updates), 1)
        self.assertEqual(born, [])

    def test_concurrent_engage_during_lock_wait_re_reads_and_folds(self):
        """Concurrent `none -> engaged` race: unlocked read sees `'none'`;
        before `FOR NO KEY UPDATE` acquires the lock, another transaction
        commits `overlay = 'engaged'`; `open_appeal` re-reads fresh
        `(can_engage=False, held_now=True)` under the lock, so a repeat folds
        and a non-repeat births no duplicate emergency card."""
        def concurrent_engage(c: _FakeConn):
            c.overlay = "engaged"

        conn = _FakeConn(
            overlay="none",
            base="received",
            open_appeals=[_existing_alarm_row("engaged")],
            on_card_lock=concurrent_engage,
        )
        out, born = self._call(conn, seen_count=2)
        self.assertTrue(out["collapsed"])
        self.assertEqual(out["appeal_id"], FIRST_APPEAL_ID)
        self.assertEqual(len(conn.card_row_locks), 1)
        self.assertEqual(conn.card_updates, [])
        self.assertEqual(born, [])

        # Non-repeat in the same race: refreshed `held_now=True` suppresses
        # `_born_emergency`, `can_engage=False` suppresses card UPDATE, and
        # because `FOR NO KEY UPDATE` was already taken, no extra `FOR SHARE`
        # is issued.
        conn2 = _FakeConn(
            overlay="none",
            base="received",
            on_card_lock=concurrent_engage,
            card_share_lock_raises=psycopg.errors.LockNotAvailable(
                "should not issue redundant FOR SHARE when card already locked"
            ),
        )
        out2, born2 = self._call(conn2, words=OTHER_ALARM, seen_count=1)
        self.assertFalse(out2["collapsed"])
        self.assertEqual(len(conn2.card_row_locks), 1)
        self.assertEqual(conn2.card_share_locks, [])
        self.assertEqual(conn2.card_updates, [])
        self.assertEqual(born2, [])

    def test_concurrent_close_during_lock_wait_births_emergency(self):
        """W-5 race: unlocked read sees `('none', 'received')`; while waiting
        on `FOR NO KEY UPDATE`, a concurrent close commits `closed_not_campus`;
        `open_appeal` re-reads `(False, False)` and births an emergency card."""
        def concurrent_close(c: _FakeConn):
            c.base = "closed_not_campus"

        conn = _FakeConn(
            overlay="none",
            base="received",
            on_card_lock=concurrent_close,
        )
        out, born = self._call(conn, seen_count=1)
        self.assertFalse(out["collapsed"])
        self.assertEqual(len(conn.card_row_locks), 1)
        self.assertEqual(conn.card_updates, [])
        self.assertEqual(len(born), 1)
        self.assertEqual(
            out["emergency"],
            {"card_id": BORN_CARD_ID, "report_id": BORN_REPORT_ID},
        )

    def test_lock_not_available_on_unheld_card_propagates_without_writing(self):
        """When `overlay == 'none'` and `FOR NO KEY UPDATE` raises
        `LockNotAvailable`, the error propagates cleanly and writes nothing."""
        conn = _FakeConn(
            overlay="none",
            base="received",
            card_lock_raises=psycopg.errors.LockNotAvailable("lock timeout"),
        )
        with self.assertRaises(psycopg.errors.LockNotAvailable):
            self._call(conn, seen_count=1)
        self.assertEqual(len(conn.card_row_locks), 1)
        self.assertEqual(conn.card_updates, [])
        self.assertEqual(conn.appeal_inserts, [])
        self.assertEqual(conn.staged, [])

    def test_calm_and_unanchored_appeals_never_lock_card_row(self):
        """Neither a calm anchored appeal nor an un-anchored emergency takes
        `FOR NO KEY UPDATE` on `spine.cards`."""
        calm_conn = _FakeConn(
            overlay="none",
            base="received",
            card_lock_raises=psycopg.errors.LockNotAvailable("should not lock"),
        )
        out_calm, _ = self._call(calm_conn, words=CALM, seen_count=1)
        self.assertFalse(out_calm["collapsed"])
        self.assertEqual(calm_conn.card_row_locks, [])

        unanchored_conn = _FakeConn(
            overlay="none",
            base="received",
            card_lock_raises=psycopg.errors.LockNotAvailable("should not lock"),
        )
        out_unanchored, _ = self._call(
            unanchored_conn,
            words=ALARM,
            report_id=None,
            by="fictional-member@example.edu",
            seen_count=1,
        )
        self.assertFalse(out_unanchored["collapsed"])
        self.assertEqual(unanchored_conn.card_row_locks, [])
        self.assertEqual(len(unanchored_conn.card_inserts), 1)

    def test_attack_690_expected_failure_removed_and_678_preserved(self):
        """Regression pin: `#690` is unmarked in
        `test_repeat_alarm_holds_attack.py` while `#678` stays marked."""
        path = (
            pathlib.Path(__file__).resolve().parent
            / "test_repeat_alarm_holds_attack.py"
        )
        tree = ast.parse(path.read_text())
        methods = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                methods[node.name] = node
        t690 = methods[
            "test_OPEN_her_alarm_on_a_held_card_and_the_campus_door_never_wait_on_its_row_lock"
        ]
        t678 = methods[
            "test_OPEN_her_new_alarm_after_her_hold_was_released_holds_her_again"
        ]
        self.assertEqual(t690.decorator_list, [], "#690 still expectedFailure")
        doc690 = ast.get_docstring(t690) or ""
        self.assertNotIn("EXPECTED_FAILURE", doc690)
        self.assertEqual(len(t678.decorator_list), 1, "#678 mark was altered")
        doc678 = ast.get_docstring(t678) or ""
        self.assertIn("EXPECTED_FAILURE: #678", doc678)
        self.assertTrue(TRIPWIRE_VERSION)


if __name__ == "__main__":
    unittest.main()
