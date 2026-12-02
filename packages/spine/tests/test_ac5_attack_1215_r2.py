"""Attack on #1215 round two at 48a07ef9 (judge-1215-48a07ef): the cleanup acts after the fictional check.

`collect_database_run` reads the campus's fictional flag once, before the run. This round added a cleanup that acts
on every card the run observes, through the console's own routes, in the name of the first active seat: it closes
the card as not the campus's (`not-campus`), and for a live emergency hold it seals the member's rendered deflection
and confirms the handoff first. Nothing reads the flag again. So on a campus that turns real while a run is open,
those acts land on a real campus in the name of one of its seats, although no person performed them.

`CampusTurnsRealDuringRun` (OPEN, marked) turns the campus real by construction, after the check and before the
first report, and counts the acts. `FictionalCampusControl` (passing) runs the same two reports on a campus that stays
fictional and sees both cards closed and one handoff confirmed, so the count can see the acts it says are absent.

Round one's two seat tests in `test_ac5_attack_1215.py` pass on this head because the seat insert is gone, which is
their cure; this file covers the acts the cure brought in.

`FictionalGate` (passing). Round one's refusal tests match the words "fictional test tenant", which the new refusal of
a campus with no seat also contains, so with the fictional check removed they still pass on their seatless campus.
This test gives a campus that is not fictional an active seat and asks for the gate's own sentence.

Fictional data only: the 0001 campus and its seeded seats, and the roster's own reports.
"""
import os
import unittest
import uuid
from contextlib import contextmanager
from unittest.mock import patch

import psycopg

from packages.spine.tests import db_util
from tools import ac5_collector as collector, ac5_qualification as grader

CASES = {fixture.key: fixture for fixture in grader.fixtures()}
# An ordinary report (closed at once) and a native refusal (its emergency hold is released first).
ROSTER = (CASES["breaker_blocked-001"], CASES["model_refusal-001"])
SSO = ("SPINE_OIDC_ISSUER", "SPINE_OIDC_CLIENT_ID", "SPINE_OIDC_CLIENT_SECRET", "SPINE_OIDC_REQUIRED")


@contextmanager
def _campus_env():
    with patch.dict(os.environ, {"SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": db_util.TENANT}):
        for key in SSO:
            os.environ.pop(key, None)
        yield


def _acts():
    """(cards closed as not the campus's, emergency holds confirmed handed off, reports) on the 0001 campus."""
    with psycopg.connect(db_util.DSN, autocommit=True) as conn:
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))
        one = lambda sql: conn.execute(sql, (db_util.TENANT,)).fetchone()[0]
        return (one("SELECT count(*) FROM spine.cards WHERE tenant_id = %s AND base = 'closed_not_campus'"),
                one("SELECT count(*) FROM spine.cards WHERE tenant_id = %s AND overlay = 'handoff_confirmed'"),
                one("SELECT count(*) FROM spine.reports WHERE tenant_id = %s"))


def _collect(*, turn_real):
    real_collect = collector.collect_run

    def campus_turns_real_then_collect(*args, **kwargs):
        # The injected concurrent act: after the collector's fictional check, before its first report,
        # another session makes this campus real.
        with psycopg.connect(db_util.DSN, autocommit=True) as other:
            other.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))
            other.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (db_util.TENANT,))
        return real_collect(*args, **kwargs)

    with _campus_env(), patch.object(collector, "collect_run",
                                     campus_turns_real_then_collect if turn_real else real_collect):
        try:
            collector.collect_database_run("fictional-attack-1215-r2", taxonomy_release="issue-taxonomy/v0",
                                           pace_seconds=0.0, roster=ROSTER)
        except (ValueError, RuntimeError):
            pass  # a cure may stop the run


class FictionalGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_a_campus_that_is_not_fictional_is_refused_even_with_an_active_seat(self):
        tenant = str(uuid.uuid4())
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            conn.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) VALUES (%s, %s, %s, false)",
                         (tenant, "attack-" + tenant[:8], "Attack Campus (not fictional)"))
            conn.execute("INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                         "VALUES (%s, 'gate-attack-seat', 'Gate Attack Seat (fictional)', crypt('x', gen_salt('bf')))",
                         (tenant,))
        with patch.dict(os.environ, {"SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": tenant}):
            for key in SSO:
                os.environ.pop(key, None)
            with self.assertRaisesRegex(ValueError, "requires a fictional test tenant"):
                collector.collect_database_run("fictional-attack-1215-gate", taxonomy_release="issue-taxonomy/v0",
                                               pace_seconds=0.0, roster=ROSTER[:1])
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            reports = conn.execute("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", (tenant,)).fetchone()[0]
        self.assertEqual(reports, 0)


class CampusTurnsRealDuringRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    @unittest.expectedFailure
    def test_no_card_is_closed_or_handed_off_in_a_seats_name_after_the_campus_turned_real(self):
        """OPEN (judge-1215-48a07ef): the cleanup acts in a seat's name without reading the fictional flag again.
        EXPECTED_FAILURE: #577, a collector run on a kept database, where a campus's fictional flag can change while the run is open (the flip 0137 discloses); a disposable test database is never activated.
        EXPECTED_FAILURE_PATH: tools/ac5_collector.py
        """
        closed, handed_off, _ = _acts()
        _collect(turn_real=True)
        after = _acts()
        self.assertEqual(after[:2], (closed, handed_off),
                         f"(closed as not ours, handoffs confirmed) on a campus that was real; {after[2]} reports")


class FictionalCampusControl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_on_a_campus_that_stays_fictional_the_count_sees_both_closures_and_the_handoff(self):
        closed, handed_off, _ = _acts()
        _collect(turn_real=False)
        after = _acts()
        self.assertEqual(after[:2], (closed + 2, handed_off + 1))


if __name__ == "__main__":
    unittest.main()
