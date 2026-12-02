"""The reviewer's witnesses on #1177 at cdf21e4f: a console read whose access
seal refuses a campus id takes the whole read down with it.

`access.seal` (`packages/spine/access.py`, `stage`) runs the whole seal body
through `pii.non_fictional_pii`. The body carries two kinds of data value:
the served `member_ref`s (`_KINDS`), and the reading seat's handle. On any hit,
`stage` raises `Refused`. The console's person-data routes seal fail-closed
and catch nothing, so the read answers 500. The belt reads any bare ten-digit
run that starts 2 to 9 as a telephone number (the Q-39 ruling: "a bare run
starting 2-9 that is not a phone still over-refuses, fail-safe, as ruled").
The schema admits such a run as a member's campus id (0050, 0054 and 0069:
`^[!-~]{1,64}$`, or any text) and as a seat's handle (0092). That is a campus
whose student or staff numbers are ten digits long. Main serves all three
reads below.

- The unreached-people list (`GET /api/console/escalations`) answers 500 for
  the whole campus while one open task names such a member, so every
  unreached person is hidden from the console's daylight watcher.
- Closing that person's task (`POST .../resolve`) answers 500 and rolls back:
  the task cannot be closed, so the list stays down.
- A seat whose handle is a staff number gets 500 on her own queue.

The smallest cure, in `access.py`: file no `member_ref` under `_KINDS` (the
served `task_id` and `notice_id` already name each unreached person's record),
and run the belt over the served `subjects` only, not over the seat's handle
(the witnessed directory name).

The ten-digit ids are invented and are no dialable number: their exchange
digits are `000`. They are built at run time, so no ten-digit run stands in
this file: the fictional register reads every tracked file with the same
belt, and would refuse the file for the run alone. Fictional data only.
"""
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
SEAT, PW = "dean-rivera", "meridian-sandbox"
#: A campus's ten-digit student number, and a ten-digit staff number used as a
#: seat's handle: invented, exchange `000`, built so no run stands in the file.
STUDENT_NO = "2" + "0" * 7 + "42"
STAFF_NO = "3" + "0" * 6 + "117"
#: An unreached neighbour whose campus id is an ordinary token.
NEIGHBOUR = "sk-member-neighbour"
RELEASE = "sidekick-cases-graph/v1"
SPACE = "space-sk-1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)


class AConsoleReadIsNotRefusedForACampusId(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret-sk-1177"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
                "'2026-08-11','the reviewer''s fictional campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"sk"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,"
                "'space','Cedar Hall','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, ontology, SPACE))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s,%s,'Dean Rivera',"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                (T1, SEAT, PW))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s,%s,'Staff Seat Fictional',"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                (T1, STAFF_NO, PW))
        cls.tasks = cls._open_tasks()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    @classmethod
    def _open_tasks(cls):
        """Two unreached people on one notice: the real assess, approve and
        open path, with one undelivered email row each."""
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for member in (NEIGHBOUR, STUDENT_NO):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, member, SPACE, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(cls.conn, tenant_id=T1, card_id=card,
                                   entities=[SPACE], owner_ref="ops-lead",
                                   now=NOW)
        notice = drafted["notice_id"]
        record_approval(cls.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=SEAT, reason="the outage affects it")
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            for member, box in ((NEIGHBOUR, "neighbour"),
                                (STUDENT_NO, "student")):
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "accepted_at) VALUES (%s,%s,%s,'email',%s,'dispatched',"
                    "now() - interval '61 minutes')",
                    (T1, notice, member, f"{box}@example.edu"))
        opened = open_restore_reach_tasks(cls.conn, tenant_id=T1,
                                          notice_id=notice)
        return {t["member_ref"]: str(t["task_id"]) for t in opened}

    def _sign_in(self, handle):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def test_1_the_unreached_list_shows_everyone_when_one_campus_id_is_ten_digits(self):
        """BLOCKING (the reviewer, confirm round on cdf21e4f): one unreached
        member whose campus id is a ten-digit number takes the campus's whole
        unreached list down, her neighbour with it."""
        self.assertEqual(set(self.tasks), {NEIGHBOUR, STUDENT_NO})
        self._sign_in(SEAT)
        r = self.client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 200,
                         "the unreached-people list is refused for the whole "
                         "campus because one member's campus id is ten digits")
        served = {e["member_ref"] for e in r.json()["escalations"]}
        self.assertEqual(served, {NEIGHBOUR, STUDENT_NO})

    def test_2_her_task_can_be_closed(self):
        """BLOCKING: closing the task of that member rolls back, so the task
        stays open and the list stays down."""
        self._sign_in(SEAT)
        task = self.tasks[STUDENT_NO]
        r = self.client.post(f"/api/console/escalations/{task}/resolve",
                             json={"reason": "reached by phone"})
        self.assertEqual(r.status_code, 200,
                         "her task cannot be closed: the close rolls back")
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT resolved_at IS NOT NULL FROM "
                        "spine.restore_reach_tasks WHERE tenant_id = %s AND "
                        "task_id = %s", (T1, task))
            self.assertEqual(cur.fetchone(), (True,))

    def test_3_a_seat_whose_handle_is_a_staff_number_reads_her_queue(self):
        """BLOCKING: a seat whose handle is a ten-digit staff number is refused
        every person-data read; her own queue is one."""
        self._sign_in(STAFF_NO)
        r = self.client.get("/api/console/queue")
        self.assertEqual(r.status_code, 200,
                         "a seat whose handle is a staff number cannot read "
                         "her own queue")


if __name__ == "__main__":
    unittest.main()
