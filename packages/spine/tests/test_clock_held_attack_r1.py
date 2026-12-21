"""#884 / #887, the attacker's round one: the campus's quiet hours on the two
nights its clock changes.

The quiet window is a statement about the campus's own clock: `[start, end)`
in its local time (`notify/cascade.py::_in_quiet_hours`), and a held notice is
released at `_next_window_end`. Both read the local wall time alone.

* Spring forward (14 March 2027, Los Angeles: 01:59:59 PST, then 03:00:00
  PDT). A window that ends at 02:30 is over at 03:00 PDT, the first instant
  the clock reads 02:30 or later, and the planner sends a notice composed at
  03:05 at once. A notice composed at 01:55 PST is held until
  `_next_window_end` builds 02:30 on that date, a local time that does not
  exist, and converts it with the offset from before the change: 03:30 PDT.
  For half an hour the quiet hours are over, later notices go out, and she
  is still held.
* Fall back (1 November 2026: 01:59:59 PDT, then 01:00:00 PST). A window
  that starts at 01:30 begins at 01:30 PDT, and a notice composed at 01:45
  PDT is held for the morning. Thirty minutes later the clock reads 01:15
  PST, before the window's start, and a notice composed then is sent at
  once, in the middle of a night whose quiet hours began half an hour ago.

OPEN, not blocking: `notify/cascade.py` is not touched by #887, and the
change neither makes this reachable nor hides it (its `_quiet_over` helper
agrees with the planner minute for minute, on both nights). Both need a
configured window whose end (02:01-02:59) or start (01:01-01:59) falls in
the hour the change skips or repeats. Every clock here is passed in; nothing
reads the machine's.
"""
import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import release_deferred, run_send  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "attack-r1-clock-change/v1"
#: when the fixture's rows are mirrored and the notices drafted (a past
#: instant, so no mirrored row claims freshness from the future).
DRAFTED = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
CAMPUS_TZ = "America/Los_Angeles"


class Wire:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class _Campus:
    """A Los Angeles campus with the class's quiet window, two spaces with one
    resident each, and the old campus clock and window restored after."""

    QUIET: dict = {}

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT timezone FROM spine.tenants "
                        "WHERE tenant_id = %s", (T1,))
            old_tz = cur.fetchone()[0]
            cur.execute("SELECT value FROM spine.send_policy "
                        "WHERE policy_key = 'quiet_hours'")
            old_quiet = cur.fetchone()[0]

        def restore():
            with cls.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenants SET timezone = %s "
                            "WHERE tenant_id = %s", (old_tz, T1))
                cur.execute("UPDATE spine.send_policy SET value = %s "
                            "WHERE policy_key = 'quiet_hours'",
                            (json.dumps(old_quiet),))
        cls.addClassCleanup(restore)
        with cls.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", (CAMPUS_TZ, T1))
            cur.execute("UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'quiet_hours'",
                        (json.dumps(cls.QUIET),))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','fixture (#887 "
                "attack)','2026-08-06','the clock-change campus')",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"r1"}'))
            for sfx in ("first", "second"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, ontology, f"space-r1-{sfx}",
                     f"Clock Hall {sfx}"))

    def _notice(self, sfx, endpoint):
        """A routine notice to the one resident of `space-r1-<sfx>`, approved
        and armed in the outbox: (notice_id, outbox_id)."""
        space, ref = f"space-r1-{sfx}", f"r1-{sfx}-00"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)", (T1, ref, space, DRAFTED - timedelta(days=30),
                           DRAFTED - timedelta(hours=1), DRAFTED))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s,false)",
                (T1, ref, endpoint, DRAFTED - timedelta(hours=1), DRAFTED))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=DRAFTED, urgency="routine")
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Clock Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            return drafted["notice_id"], str(cur.fetchone()[0])

    def _set_db_clock(self, target: datetime) -> None:
        """Align PostgreSQL's test clock to `target` so notice expiry checks
        (`expiry > clock_timestamp()`) track the injected DST instant
        regardless of the host's calendar date."""
        if not getattr(self, "_clock_stepped", False):
            self._clock_stepped = True
            self.addCleanup(db_util.reset_clock, self.conn)
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            db_now = cur.fetchone()[0]
        db_util.step_clock((target - db_now).total_seconds(), self.conn)

    def _send(self, sfx, endpoint, clock):
        self._set_db_clock(clock)
        notice, outbox = self._notice(sfx, endpoint)
        wire = Wire()
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant=f"w-r1-{sfx}", adapter=wire, send_clock=clock)
        return notice, wire.sent, out

    def _row(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, deferred_until FROM "
                        "spine.delivery_projections WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1, rows)
        return rows[0]


class SpringForwardRelease(_Campus, unittest.TestCase):
    QUIET = {"start": "22:00", "end": "02:30"}
    #: 01:55 PST on 14 March 2027: inside the window.
    HELD_AT = datetime(2027, 3, 14, 9, 55, tzinfo=timezone.utc)
    #: 03:00 PDT: the first instant the campus clock reads 02:30 or later.
    OVER_AT = datetime(2027, 3, 14, 10, 0, tzinfo=timezone.utc)
    #: 03:05 PDT: after the window, by the planner's own reading.
    LATE_AT = datetime(2027, 3, 14, 10, 5, tzinfo=timezone.utc)

    def test_a_held_notice_goes_when_the_campus_clock_passes_the_window_end(self):
        """At 03:05 PDT the planner sends a fresh routine notice at once, so
        the window is over; the notice held since 01:55 PST must be due by
        then (cured #896: held routine notices release at the first instant
        the campus clock reads the window's end or later, on the spring-forward
        night as on every other).
        """
        held, sent, out = self._send("first", "+12015550142", self.HELD_AT)
        self.assertEqual((sent, out["deferred"]), ([], 1),
                         "the notice composed at 01:55 PST, inside the "
                         "window, was not held: the premise is gone")
        _, late_sent, _ = self._send("second", "+12015550143", self.LATE_AT)
        self.assertEqual(late_sent, ["+12015550143"],
                         "the planner held a routine notice at 03:05 PDT: "
                         "it does not read the window as over, the premise "
                         "is gone")
        released = Wire()
        self._set_db_clock(self.LATE_AT)
        release_deferred(self.conn, tenant_id=T1, adapter=released,
                         send_clock=self.LATE_AT)
        state, until = self._row(held)
        self.assertEqual(
            released.sent, ["+12015550142"],
            f"at 03:05 PDT, after a notice composed at 03:05 went out, the "
            f"notice held since 01:55 PST is still {state} until "
            f"{until.astimezone(timezone.utc).isoformat()}; the campus "
            f"clock passed the window's end (02:30) at "
            f"{self.OVER_AT.isoformat()}")


class FallBackLapse(_Campus, unittest.TestCase):
    QUIET = {"start": "01:30", "end": "07:00"}
    #: 01:45 PDT on 1 November 2026: the window began at 01:30 PDT.
    QUIET_AT = datetime(2026, 11, 1, 8, 45, tzinfo=timezone.utc)
    #: 01:15 PST, thirty minutes of real time later: the clock fell back.
    LAPSE_AT = datetime(2026, 11, 1, 9, 15, tzinfo=timezone.utc)

    def test_quiet_hours_once_begun_do_not_lapse_when_the_clock_falls_back(self):
        """The notice composed at 01:45 PDT is held: the campus's quiet hours
        have begun. A routine notice composed half an hour later, at 01:15
        PST, must be held too (cured #896: quiet hours once begun stay active
        through the fall-back repeated hour until they end).
        """
        quiet, sent, out = self._send("first", "+12015550144", self.QUIET_AT)
        self.assertEqual((sent, out["deferred"]), ([], 1),
                         "the notice composed at 01:45 PDT, after the "
                         "window's start, was not held: the premise is gone")
        lapse, lapse_sent, _ = self._send("second", "+12015550145",
                                          self.LAPSE_AT)
        self.assertEqual(
            lapse_sent, [],
            f"a routine notice composed at 01:15 PST "
            f"({self.LAPSE_AT.isoformat()}) was sent at once, thirty "
            f"minutes after the campus's quiet hours began at 01:30 PDT; "
            f"the notice composed at 01:45 PDT is still held until "
            f"{self._row(quiet)[1].astimezone(timezone.utc).isoformat()}")


if __name__ == "__main__":
    unittest.main()
