"""ATTACK, ROUND ONE, ON ISSUE 493: the approval binds the artifact she read.

The change serves, beside a draft's words, `reviewed_digest`: the digest of
what an approval would seal. The approval refuses a digest that is not the
artifact it derives under its locks. The comparison is sound. What it compares
WITH is the question here: the case room's read builds the words she is shown
and the digest she sends back in separate statements on an autocommit
connection, so a line committed between them is served as a digest of words
the read never showed her. Her hold then signs that line under her name.

The fault: `packages/spine/console/notice_read.py`, `read_notices`, the
notice loop (`words=_words(...)` and then `reviewed_digest=reviewed_digest(
...)`, about lines 529-533), read on the route's autocommit connection
(`packages/spine/api/console_api.py`, `console_card_notices`). The words, the
instruction and the count are read in earlier statements than the digest, so
nothing makes the digest the digest of what the read shows.

The state is held open by construction: an injected wait at the one
derivation the read and the approval share (`compose.signing_artifact`), the
first time the read calls it. The dispatcher's line is typed through the
public route while the read waits. Nothing here sleeps.

All data is fictional (the seeded sandbox seats of 0092, a synthetic campus).
"""
import contextlib
import os
import pathlib
import sys
import threading
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console import notice_read  # noqa: E402
from packages.spine.notify import compose  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "approval-binds-attack-graph/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
#: The seeded sandbox password and seat (migration 0092, fictional).
PW = "meridian-sandbox"
SEAT = "dean-rivera"
#: The dispatcher's typed line, fictional.
LINE = "Use the east entrance until the opener is fixed."


class TheReadServesTheWordsItDigests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (attack "
                "fixture)','2026-08-12','the attack campus') "
                "ON CONFLICT DO NOTHING", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"attack"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,"
                "'space-attack-493','space','Cadwell Commons','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T1, RELEASE, ontology))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    def _drafted(self, people=3):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i in range(people):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-attack-493',"
                    "'residence',%s,'sis.housing',%s,%s)",
                    (T1, f"at-{card[:8]}-{i}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=["space-attack-493"],
                                   owner_ref="ops-lead", now=NOW)
        return card, drafted["notice_id"]

    def _client(self):
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        c = TestClient(app)
        self.addCleanup(c.close)
        r = c.post("/api/console/session/login",
                   json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return c

    def _sealed(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT rendering_hash, artifact FROM spine.approvals "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
            return [(bytes(h).hex(), a) for h, a in cur.fetchall()]

    def test_a_line_committed_DURING_HER_READ_is_never_signed_unseen(self):
        """**THE READ DURING A WRITE.** Her case room reads the draft. While
        the read is between the words it shows and the digest it serves, the
        dispatcher's line commits. She holds to sign with exactly what her
        read served. Either the approval is refused (409, nothing written),
        or what it seals is the body and the count her read showed her. A line her screen never showed must never be sealed under her
        name: that is the whole of issue 493."""
        card, notice = self._drafted()
        approver, dispatcher = self._client(), self._client()

        reached, go = threading.Event(), threading.Event()
        armed = [True]
        real = compose.signing_artifact

        def held(*args, **kwargs):
            # the first call is the read's (nothing else runs yet); every
            # later one, the approval's included, passes straight through
            if armed[0]:
                armed[0] = False
                reached.set()
                go.wait(30)
            return real(*args, **kwargs)

        out = {}

        def read():
            try:
                out["value"] = approver.get(
                    f"/api/console/cards/{card}/notices")
            except Exception as exc:  # surfaced by the KeyError on "value"
                out["error"] = exc

        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(
                compose, "signing_artifact", held))
            if hasattr(notice_read, "signing_artifact"):
                stack.enter_context(mock.patch.object(
                    notice_read, "signing_artifact", held))
            t = threading.Thread(target=read)
            t.start()
            # until the read waits at the seam, or ends without one (a read
            # that no longer splits its words from its digest)
            while not reached.is_set() and t.is_alive():
                reached.wait(.01)
            typed = dispatcher.post(
                f"/api/console/notices/{notice}/instruction",
                json={"line": LINE})
            self.assertEqual(typed.status_code, 200, typed.text)
            go.set()
            t.join(30)
        self.assertFalse(t.is_alive(), "the read did not finish")
        self.assertEqual(out["value"].status_code, 200, out["value"].text)
        [shown] = [n for n in out["value"].json()["notices"]
                   if n["notice_id"] == notice]
        self.assertRegex(str(shown["reviewed_digest"]), r"^[0-9a-f]{64}$")

        signed = approver.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "as I read it",
                  "reviewed_digest": shown["reviewed_digest"]})
        if signed.status_code != 200:
            self.assertEqual(signed.status_code, 409, signed.text)
            self.assertEqual(self._sealed(card), [],
                             "a refused approval wrote an approvals row")
            return
        [(rendering_hash, artifact)] = self._sealed(card)
        self.assertEqual(rendering_hash, shown["reviewed_digest"])
        # what her sign panel shows: the body in the draft well and the
        # count in its terms
        self.assertEqual(
            (artifact["rendered_body"], artifact["recipient_count"]),
            (shown["words"]["body"], shown["recipient_count"]),
            "her approval sealed words her case room never showed her: the "
            "read served the digest of a line it did not show")


if __name__ == "__main__":
    unittest.main()
