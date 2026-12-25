"""The rolling-window cap sends exactly the statements that were compared.

The stand-ins of the other modules answer whatever text the check sends them,
so a wrong statement (a seal source left out, a quarantined seal counted, an
edge of the window moved by a second) looks right to them. Here the text and
its values are held whole, with no database. Fictional data only.
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import aggregate_cap as agg  # noqa: E402
from packages.spine.tests.cap_statements import (  # noqa: E402
    one_space, present_source2, present_thaw)

TENANT = "11111111-1111-4111-8111-111111111111"
NOTICE = "22222222-2222-4222-8222-222222222222"
NOW = datetime(2026, 8, 25, 14, 0, tzinfo=timezone.utc)


class _Database:
    """Answers the small reads; keeps the two statements and their values."""

    def __init__(self):
        self.kept = []

    def execute(self, sql, params=None):
        self.sql = one_space(sql)
        if "event_staging" in self.sql or "delivery_projections" in self.sql:
            self.kept.append((self.sql, params))

    def fetchone(self):
        if "clock_timestamp()" in self.sql:
            return (NOW,)
        if "aggregate_cap_hold" in self.sql:
            return None
        if "FROM spine.notices n" in self.sql:
            return (None, "dean-rivera", {}, 0, [])
        return (TENANT,)

    def fetchall(self):
        return []


class AggregateCapStatementTest(unittest.TestCase):
    maxDiff = None

    def test_the_text_and_the_values_are_the_ones_that_were_compared(self):
        values = {
            "t": TENANT, "n": NOTICE,
            "cutoff": NOW - timedelta(seconds=3600), "now": NOW,
            "counted_states": list(agg.DELIVERY_COUNTED_STATES),
            "wire_states": list(agg.DELIVERY_WIRE_STATES),
            "wire_sealed_states": list(
                agg.DELIVERY_WIRE_SEALED_ATTEMPTED_STATES),
            "wire_attempted_states": list(
                agg.DELIVERY_WIRE_ATTEMPTED_FALLBACK_STATES),
        }
        for bound in (True, False):
            for thaw in (True, False):
                with self.subTest(bound=bound, thaw=thaw):
                    database = _Database()
                    agg.check_windowed_aggregate_cap(
                        database, tenant_id=TENANT, notice_id=NOTICE, cap=150,
                        window_seconds=3600,
                        window_clock=NOW if bound else None, thaw_only=thaw)
                    sent = [kept for kept in database.kept
                            if "spine.event_staging" in kept[0]]
                    wanted = ([present_thaw(bound)] if thaw else []) + [
                        present_source2(bound)]
                    self.assertEqual([sql for sql, _ in sent], wanted)
                    for _, params in sent:
                        self.assertEqual(params, values)


if __name__ == "__main__":
    unittest.main()
