"""The database is ALIVE but takes 40 s to open each connection. An operator must still be able to stop one wrong notice, and to
see the emergency hand-offs that wait for her.

`connect_bound` says a GET is not limited when "an act cannot be made without it", and names six. The console draws the withdraw
of a wrong notice from `GET /cards/{id}/notices`, and the claim of an emergency hand-off from `GET /emergency-handoffs`: the
notice's and the episode's id come from nowhere else. Both are given up on after 30 s, at every press, so the act behind them is
never offered, although the act itself would wait 130 s. Without the limit both are answered at the first press, late.

The slowness is held by construction, as in `test_attack_3905_slow_but_live_database`: whoever gives up sooner gets psycopg's own
`ConnectionTimeout`, whoever waits gets a real connection at once.
"""
import importlib
import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from psycopg.conninfo import conninfo_to_dict, timeout_from_conninfo

from packages.spine.notify.compose import record_approval
from packages.spine.notify.draft import assess_and_draft
from packages.spine.tests import db_util

OPENS_AFTER, PRESSES = 40, 5
TENANT, SPACE, RELEASE = db_util.TENANT, "space-atk-3903", "atk-3903-graph/v1"


class ActsBehindARead(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app = importlib.import_module("packages.spine.api.app").app

    def setUp(self):
        env = patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=TENANT, SPINE_SESSION_SECRET="fictional-secret")
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PGCONNECT_TIMEOUT", None)
        self.seat = TestClient(self.app, raise_server_exceptions=False)
        signed_in = self.seat.post("/api/console/session/login", json={"handle": "dean-rivera", "password": "meridian-sandbox"})
        self.assertEqual(signed_in.status_code, 200, signed_in.text)

    def _slow(self):
        real = psycopg.connect

        def connect(dsn, *args, **kw):
            waits = {name: kw.pop(name) for name in ("connect_timeout",) if name in kw}
            if timeout_from_conninfo(conninfo_to_dict(dsn, **waits)) < OPENS_AFTER:
                raise psycopg.errors.ConnectionTimeout("connection timeout expired")
            return real(dsn, *args, **kw)
        return patch.object(psycopg, "connect", connect)

    def _read(self, path):
        """The console reads a panel, and she reloads it until it is there, PRESSES times at most."""
        answers = []
        while len(answers) < PRESSES and (not answers or answers[-1].status_code != 200):
            answers.append(self.seat.get(path))
        return answers

    def _an_approved_notice_nobody_should_get(self):
        now = datetime.now(timezone.utc)
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
            ontology = conn.execute("SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1").fetchone()[0]
            conn.execute("INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) VALUES (%s,'graph','fixture','2026-08-06','fictional')", (RELEASE,))
            conn.execute("INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) VALUES (%s,%s,%s,'{\"source\":\"synthetic fixture\"}')",
                         (TENANT, RELEASE, ontology))
            conn.execute("INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, node_id, node_type, label, epistemic_class, provenance) "
                         "VALUES (%s,%s,%s,%s,'space','Fictional Hall','asserted_fact','{\"source_document\":\"plan.pdf\"}')", (TENANT, RELEASE, ontology, SPACE))
            conn.execute("INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                         "VALUES (%s,'atk-3903',%s,'residence',%s,'sis.housing',%s,%s)", (TENANT, SPACE, now - timedelta(days=30), now, now))
            conn.execute("INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
                         "VALUES (%s,'atk-3903','sms','+12015550142','sis.contacts',%s,%s)", (TENANT, now, now))
            card = str(conn.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s,'triaged') RETURNING card_id", (TENANT,)).fetchone()[0])
            drafted = assess_and_draft(conn, tenant_id=TENANT, card_id=card, entities=[SPACE], owner_ref="ops-lead", now=now)
            record_approval(conn, tenant_id=TENANT, notice_id=drafted["notice_id"], approver_ref="dean-rivera", reason="Fictional: the wrong building.")
        return card, str(drafted["notice_id"])

    def _state(self, notice):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
            return conn.execute("SELECT state FROM spine.notices WHERE notice_id=%s", (notice,)).fetchone()[0]

    def test_a_wrong_notice_can_be_withdrawn(self):
        card, notice = self._an_approved_notice_nobody_should_get()
        self.assertEqual(self._state(notice), "approved")
        with self._slow():
            answers = self._read(f"/api/console/cards/{card}/notices")
            offered = [n["notice_id"] for n in answers[-1].json()["notices"] if n["state"] == "approved"] if answers[-1].status_code == 200 else []
            for shown in offered:
                self.seat.post(f"/api/console/notices/{shown}/withdraw", json={"reason": "Fictional: the wrong building."})
        self.assertEqual(self._state(notice), "withdrawn",
                         f"the wrong notice still stands; the reads that draw its withdraw answered {[a.status_code for a in answers]}")

    def test_the_emergency_hand_offs_that_wait_for_her_are_shown(self):
        with self._slow():
            answers = self._read("/api/console/emergency-handoffs")
        self.assertEqual(answers[-1].status_code, 200, f"never shown; every press answered {[a.status_code for a in answers]}")


if __name__ == "__main__":
    unittest.main()
