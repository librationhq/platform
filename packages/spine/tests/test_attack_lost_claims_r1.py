"""The reviewer's cases against "a dead worker's approved notice goes back in the queue" (226063ba).

Every pass is `worker.beat` on the shipped role `spine_app`, row-level security on, on the test database's own clock (one pass every
30 s); nothing sleeps. A dead worker is one whose session is cut at the server right after its claim. Freeze, lift and approval go
through the console's own doors. Fictional data only.
"""
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from datetime import datetime, timezone  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_wired_worker as ww  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1


class _Provider(ww.Scripted):
    """The provider's side: which notice's text reached which phone, in their order."""

    def __init__(self, conn):
        super().__init__()
        self.conn, self.got = conn, []

    def send(self, *, endpoint, body, client_ref):
        notice = self.conn.execute("SELECT notice_id::text FROM spine.delivery_projections WHERE delivery_id::text = %s",
                                   (client_ref,)).fetchone()[0]
        self.got.append((endpoint, notice))
        return super().send(endpoint=endpoint, body=body, client_ref=client_ref)


class _Base(ww._Wired):
    def setUp(self):
        db_util.start_db()
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.addCleanup(db_util.reset_clock)
        self.ontology = wc.open_release(self.conn)
        wc.set_roster(self.client)
        db_util.step_clock(0, self.conn)
        offset = 12 - datetime.now(timezone.utc).hour       # it is noon on this campus
        self.conn.execute("UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                          (f"Etc/GMT{-offset:+d}" if offset else "UTC", T1))
        self.wire = _Provider(self.conn)

    def wait(self, seconds):
        db_util.step_clock(seconds, self.conn)

    def notice(self, *names, endpoints=None, **kw):
        notice, phones = self.approved(
            {self.letters(n): {"endpoint": endpoints[i]} if endpoints else {} for i, n in enumerate(names)}, **kw)
        worker._arm_approved(self.conn, tenant_id=T1)
        return notice, list(phones.values())

    def console(self, path, **body):
        wc.sign_in(self.client)
        r = self.client.post("/api/console" + path, json=body)
        self.assertEqual(r.status_code, 200, r.text)

    def freeze(self):
        self.console("/send-posture/freeze", reason="a fictional stop")

    def lift(self):
        episode = self.conn.execute("SELECT episode_id::text FROM spine.send_freeze_episodes ORDER BY episode_seq DESC LIMIT 1").fetchone()[0]
        self.console("/send-posture/freeze/lift", reason="go on", freeze_episode=episode)

    def one_pass(self, name="the worker"):
        conn = psycopg.connect(make_conninfo(db_util.DSN, options="-c role=spine_app"), autocommit=True)
        try:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            self.out = worker.beat(conn, tenant_id=T1, adapter=self.wire, now=wc.NOW, claimant=name,
                                   send_clock=self.conn.execute("SELECT now()").fetchone()[0],
                                   send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=ww.VirtualClock()))
            return True
        except psycopg.OperationalError:
            return False
        finally:
            conn.close()
            self.wait(30)

    def the_worker_dies_after_its_claim(self):
        real = send_mod.prepare_proceed_to_wire

        def cut(c, **kw):
            self.conn.execute("SELECT pg_terminate_backend(%s, 5000)", (c.info.backend_pid,))
            return real(c, **kw)
        with mock.patch.object(send_mod, "prepare_proceed_to_wire", cut):
            self.assertFalse(self.one_pass("the dead one"))

    def item(self, notice):
        return self.conn.execute("SELECT state, payload_ref - 'notice_id' FROM spine.outbox WHERE payload_ref->>'notice_id' = %s",
                                 (notice,)).fetchone()


class TheLastWordOnThePhone(_Base):
    """BLOCKING. Two critical notices to the same people: "shelter now", and later "it is over". What stands last on a phone is what
    its owner acts on. In the order of approval the last word is the true one."""

    def read_on_the_phone(self, warning, over, phone):
        name = {warning: "shelter now", over: "it is over"}
        return [name[n] for e, n in self.wire.got if e == phone]

    def test_after_a_FREEZE_the_warning_does_not_arrive_AFTER_the_all_clear(self):
        """The campus is frozen for ten minutes. The all-clear is approved, and ten seconds later the freeze is lifted so that it
        goes out. Nobody and nothing has failed."""
        self.freeze()
        warning, phones = self.notice("ada", "bea", urgency="critical")
        for _ in range(20):
            self.one_pass()
        self.wait(-10)
        over, _ = self.notice("cal", "dov", urgency="critical", endpoints=phones)
        self.wait(10)
        self.assertEqual(self.wire.got, [])
        self.lift()
        for _ in range(8):
            self.one_pass()
        for phone in phones:
            self.assertEqual(self.read_on_the_phone(warning, over, phone), ["shelter now", "it is over"])

    def test_what_was_approved_DURING_a_freeze_goes_out_in_the_order_it_was_approved(self):
        """Three critical notices to the same people, three minutes apart, all of them long before the lift. Each newcomer is tried
        before those that were refused a moment ago, and stays before them: the whole rank goes out newest first."""
        self.freeze()
        notices, phones = [], None
        for name in ("ada", "bea", "cyn"):
            notice, got = self.notice(name, urgency="critical", endpoints=phones)
            notices.append(notice)
            phones = got
            for _ in range(6):
                self.one_pass()
        self.lift()
        for _ in range(4):
            self.one_pass()
        words = dict(zip(notices, ("the warning", "the correction", "it is over")))
        self.assertEqual([words[n] for _, n in self.wire.got], ["the warning", "the correction", "it is over"])

    def test_after_an_OUTAGE_the_lost_warning_does_not_arrive_AFTER_the_all_clear(self):
        """The worker dies with the warning claimed, and it takes ten minutes until one runs again; the all-clear is approved
        meanwhile. On main only the all-clear arrives."""
        warning, phones = self.notice("ada", "bea", urgency="critical")
        self.the_worker_dies_after_its_claim()
        self.wait(540)
        over, _ = self.notice("cal", "dov", urgency="critical", endpoints=phones)
        self.wait(60)
        for _ in range(20):
            self.one_pass()
        for phone in phones:
            self.assertEqual(self.read_on_the_phone(warning, over, phone)[-1:], ["it is over"])


class TheLongerWaitUnderTheCap(_Base):
    """The day's cap of people after a freeze: the notice that has waited longest has its people told, as on main."""

    def test_after_a_FREEZE_the_one_approved_TEN_MINUTES_ago_is_not_HELD_for_the_one_of_TEN_SECONDS_ago(self):
        self.conn.execute("UPDATE spine.send_policy SET value = %s, version = version + 1 WHERE policy_key = 'blast_radius_cap'",
                          (Jsonb({"cap": 4, "window_seconds": 86400}),))
        self.freeze()
        first, its_people = self.notice("ada", "bea", "cyn", urgency="critical")
        for _ in range(20):
            self.one_pass()
        self.wait(-10)
        second, _ = self.notice("dov", "eli", urgency="critical")
        self.wait(10)
        self.lift()
        for _ in range(20):
            self.one_pass()
        self.assertEqual(sorted(e for e, n in self.wire.got if n == first), sorted(its_people),
                         f"the older one reads {self.item(first)}, the younger one {self.item(second)}")


if __name__ == "__main__":
    unittest.main()
