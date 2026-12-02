"""Probe of the #1188 mark (founder's answer M1 B), on pull request 1240: the change's new
`read_beat_alarm` in `console/posture.py`, the path that mark names, reads the alarm page's newest
attempt and the send freeze in separate statements, so one answer can be true of no single state.

Held open by construction: another seat's commits run between two of the read's statements (the
#1188 mark's own way, rebuilt here so this file stands alone). Fictional data only.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import page_delivery, paging  # noqa: E402
from packages.spine.console.posture import read_beat_alarm  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.stopped_beat_alarm_fixture import (  # noqa: E402
    FakeWire, SEAT, StoppedBeatAlarmFixture, tenant_id)


class _Between:
    """The reader's connection, unchanged, except that once its `after`-th statement has run,
    `act` runs on another connection."""

    def __init__(self, conn, *, after, act):
        self._conn, self._after, self._act, self.statements = conn, after, act, 0

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def cursor(self, *args, **kwargs):
        return _Cursor(self, self._conn.cursor(*args, **kwargs))


class _Cursor:
    def __init__(self, owner, cur):
        self._owner, self._cur = owner, cur

    def __enter__(self):
        self._cur.__enter__()
        return self

    def __exit__(self, *exc):
        return self._cur.__exit__(*exc)

    def __getattr__(self, name):
        return getattr(self._cur, name)

    def execute(self, query, params=None, **kwargs):
        self._cur.execute(query, params, **kwargs)
        self._owner.statements += 1
        if self._owner.statements == self._owner._after:
            self._owner._act()
        return self


class BeatAlarmReadIsOneState(StoppedBeatAlarmFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.open_conn()

    def test_the_alarm_line_is_true_of_one_state_when_a_delivery_commits_during_the_read(self):
        """The stop's page is owed. While the console reads the alarm, another seat's pass delivers
        it (the fake wire takes it) and then a campus freeze is thrown, both committing after the
        read's attempt statement and before its freeze statement. Before the act the true answer is
        "not sent yet"; after it, "handed to the wire". The read answers "held by the send freeze",
        which was never true of this page; the rail reads once at mount, so the line stays."""
        wrong = []
        statements = None
        for after in range(1, 8):
            self.campus(tenant_id(0xc0 + after))
            campus = self.tenant
            paging.page_stopped_beat(self.session(), tenant_id=campus,
                                     episode_id=f"00000000-0000-4000-8000-0000a1a0{0xc0 + after:04x}",
                                     reason="no_completed_beat_recorded", opened_at="2026-11-04T00:00:00+00:00")
            before = read_beat_alarm(self.session(), tenant_id=campus).delivery
            colleague = self.session()

            def act():
                page_delivery.beat(colleague, tenant_id=campus, wire=FakeWire())
                set_freeze(colleague, actor_ref=SEAT, reason="witness", frozen=True, tenant_id=campus)
            reader = _Between(self.session(), after=after, act=act)
            said = read_beat_alarm(reader, tenant_id=campus)
            statements = reader.statements
            if after > statements:
                break
            after_act = read_beat_alarm(self.session(), tenant_id=campus).delivery
            self.assertEqual((before, after_act), ("not_yet_delivered", "handed_to_wire"),
                             "the act did not land: this case proves nothing")
            if said.delivery not in (before, after_act):
                wrong.append(f"act after statement {after} of {statements}: the line said "
                             f"{said.delivery!r} ({said.hold_scope}); before it was {before!r}, after {after_act!r}")
        self.assertTrue(statements, "the read ran no statement")
        self.assertEqual(wrong, [], "\n  " + "\n  ".join(wrong))


if __name__ == "__main__":
    unittest.main()
