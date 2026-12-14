"""Zero-DB unit tests for issue #2831: `open_appeals()` card-less appeal support.

Verifies that `packages.spine.appeal.open_appeals()` uses a LEFT JOIN on
`spine.cards`, matches `event_staging` with `IS NOT DISTINCT FROM` when
`a.card_id IS NULL`, null-safes `c.overlay` with `COALESCE(c.overlay, 'none')`
in both SELECT and ORDER BY, and returns `card_id: None` cleanly without
dropping card-less open appeals.
"""
import unittest
from datetime import datetime, timezone

from packages.spine import appeal


class _FakeCursor:
    def __init__(self, rows):
        self._rows = rows
        self.executed = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self.executed.append((sql, params))

    def fetchone(self):
        # Satisfies `assert_session_tenant(cur, tenant_id)` check.
        return ("00000000-0000-4000-8000-000000000001",)

    def fetchall(self):
        return list(self._rows)


class _FakeConn:
    def __init__(self, rows):
        self.cur = _FakeCursor(rows)

    def cursor(self):
        return self.cur


class OpenAppealsCardlessTests(unittest.TestCase):
    TENANT_ID = "00000000-0000-4000-8000-000000000001"
    APPEAL_ID = "aaaaaaaa-0000-4000-8000-000000000099"
    OPENED_AT = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)

    def test_open_appeals_sql_left_joins_cards_and_handles_null_card_id(self):
        row = (
            self.APPEAL_ID,
            None,  # card_id IS NULL
            "opened",
            None,  # held_by
            {"uncovered_claim": {"description": "Fictional card-less question."}},
            self.OPENED_AT,
            None,  # simulates NULL overlay if driver returned NULL before COALESCE
            False,  # contested
            False,  # shield
            True,   # emergency hit
        )
        conn = _FakeConn([row])
        result = appeal.open_appeals(conn, tenant_id=self.TENANT_ID, seat="dean-rivera")

        # Locate the main SELECT over spine.appeals
        queries = [sql for sql, _ in conn.cur.executed if "FROM spine.appeals" in sql]
        self.assertEqual(len(queries), 1)
        sql = " ".join(queries[0].split())

        self.assertIn(
            "FROM spine.appeals a LEFT JOIN spine.cards c "
            "ON c.tenant_id = a.tenant_id AND c.card_id = a.card_id",
            sql,
        )
        self.assertIn("o.card_id IS NOT DISTINCT FROM a.card_id", sql)
        self.assertIn("COALESCE(c.overlay, 'none')", sql)
        self.assertIn(
            "ORDER BY COALESCE(c.overlay, 'none') NOT IN ('engaged', 'contact_attempted')",
            sql,
        )

        # Returned item preserves card_id=None, defaults overlay='none', preserves emergency & this_seat
        self.assertEqual(len(result), 1)
        item = result[0]
        self.assertEqual(item["appeal_id"], self.APPEAL_ID)
        self.assertIsNone(item["card_id"])
        self.assertEqual(item["overlay"], "none")
        self.assertTrue(item["emergency"])
        self.assertEqual(item["this_seat"]["may_take_over"], True)
        self.assertEqual(item["this_seat"]["may_answer"], False)


if __name__ == "__main__":
    unittest.main()
