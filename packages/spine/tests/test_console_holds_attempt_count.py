"""Unit tests for CardHolds.attempt_count and read_holds's monotonic counter
(issue #941 Round 2, D1). No database required."""
from __future__ import annotations

import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.console.holds import CardHolds, read_holds  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000000001"
CARD = "eeeeeeee-0000-4000-8000-000000000001"


class _FakeCursor:
    def __init__(self, *, overlay: str, attempts: int):
        self._overlay = overlay
        self._attempts = attempts
        self.queries: list[tuple[str, tuple]] = []
        self._next = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=()):
        self.queries.append((sql, tuple(params) if isinstance(params, (list, tuple)) else (params,)))
        if "FROM spine.cards" in sql:
            self._next = (self._overlay, "active")
        elif "FROM spine.audiences" in sql:
            self._next = []
        elif "FROM spine.notices" in sql:
            self._next = []
        elif "FROM spine.escalation_tasks" in sql:
            self._next = []
        elif "SELECT EXISTS" in sql:
            self._next = (False,)
        elif "SELECT COUNT(*)" in sql and "redirect.contact_attempted" in sql:
            self._next = (self._attempts,)
        else:
            raise AssertionError(f"unexpected SQL in read_holds: {sql}")

    def fetchone(self):
        return self._next

    def fetchall(self):
        return self._next


class _FakeConn:
    def __init__(self, cur: _FakeCursor):
        self._cur = cur

    def cursor(self):
        return self._cur


class CardHoldsAttemptCountTest(unittest.TestCase):
    def test_card_holds_defaults_attempt_count_to_zero(self):
        h = CardHolds(
            card_id=CARD,
            overlay="engaged",
            unserved=[],
            in_flight=[],
            open_tasks=[],
        )
        self.assertEqual(h.attempt_count, 0)

    def test_read_holds_returns_monotonic_attempt_count_from_event_staging(self):
        for expected in (0, 1, 2, 5):
            cur = _FakeCursor(overlay="contact_attempted", attempts=expected)
            conn = _FakeConn(cur)
            with (
                mock.patch("packages.spine.console.holds.assert_session_tenant"),
                mock.patch("packages.spine.console.holds.rest_holds", return_value=[]),
                mock.patch("packages.spine.console.holds.active_correction_holds", return_value=[]),
                mock.patch("packages.spine.console.holds.holds_rows", return_value=[]),
                mock.patch("packages.spine.console.holds.sms_only", return_value=True),
                mock.patch("packages.spine.console.holds.waiting_alarm_holds", return_value=False),
            ):
                got = read_holds(conn, tenant_id=TENANT, card_id=CARD)
            self.assertEqual(got.attempt_count, expected)
            count_queries = [
                (sql, params) for sql, params in cur.queries
                if "SELECT COUNT(*)" in sql and "spine.event_staging" in sql
                and "redirect.contact_attempted" in sql
            ]
            self.assertEqual(len(count_queries), 1)
            self.assertEqual(count_queries[0][1], (TENANT, CARD))


if __name__ == "__main__":
    unittest.main()
