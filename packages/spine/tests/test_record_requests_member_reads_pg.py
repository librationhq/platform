"""The shield seats' list reads its groups' members in one statement, and loads
whatever its length.

`GET /api/console/record-requests`, signed in as the shield officer, on
PostgreSQL as the shipped role `spine_app` (row security forced). The list
statement already carries each head's grouped count, so a head whose count is 0
is not asked for its members. Ways it can fail, each witnessed here:

1. The member statement runs once for each head, or names heads that have no
   members.
2. The answer is wrong: a group is lost, answered members past `FOLDED_LISTED`
   appear or waiting ones are cut, an answered head loses its group or sinks
   with a waiting member, the order moves, or the answered head past
   `LIST_LIMIT` appears.
3. A request that joins a group between the list statement and the member reads
   makes the count and the members disagree inside one load.
4. A long list does not load, leaves out what waits, or its access record does
   not name what it served.

Fictional campus and words only.
"""
from __future__ import annotations

import hashlib
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import record_requests as rr  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
OFFICER = "shield-officer"
PW = "meridian-sandbox"
ROUTE = "/api/console/record-requests"


class _ListDoor(unittest.TestCase):
    """The officer's list over HTTP as `spine_app`; no tests of its own."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        app_dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": app_dsn,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": "test-session-secret-member-reads"})
        env.start()
        cls.addClassCleanup(env.stop)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.filer = psycopg.connect(app_dsn, autocommit=True)
        cls.addClassCleanup(cls.filer.close)
        for conn in (cls.owner, cls.filer):
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        r = cls.client.post("/api/console/session/login",
                            json={"handle": OFFICER, "password": PW})
        assert r.status_code == 200, r.text

    def setUp(self):
        self.assertEqual(
            self.filer.execute(
                "SELECT current_user, rolsuper, rolbypassrls FROM pg_roles "
                "WHERE rolname = current_user").fetchone(),
            ("spine_app", False, False))

    def _load(self, after_list=None):
        """One GET: (its body, the heads of each member statement it ran).
        `after_list` runs once, when the list statement has returned."""
        member_reads, lists = [], []
        execute = psycopg.Cursor.execute

        def spy(cur, query, params=None, **kw):
            out = execute(cur, query, params, **kw)
            if query == rr._MEMBERS:
                member_reads.append([str(head) for head in params[1]])
            elif query == rr._LIST:
                lists.append(cur.connection.info.parameter_status("is_superuser"))
                if after_list is not None:
                    after_list()
            return out

        with mock.patch.object(psycopg.Cursor, "execute", spy):
            r = self.client.get(ROUTE)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(lists, ["off"], "one list statement, not a superuser's")
        return r.json(), member_reads

    def _insert(self, rows):
        """`rows`: (request id, words, created_at, head or None)."""
        with self.owner.cursor() as cur:
            cur.executemany(
                "INSERT INTO spine.record_requests (tenant_id, request_id, "
                "token_hash, words, words_key, tripwire, created_at, "
                "folded_into, seal_salt) "
                "VALUES (%s, %s, %s, %s, %s, false, %s, %s, %s)",
                [(T1, rid, hashlib.sha256(b"t" + rid.encode()).digest(), words,
                  hashlib.sha256(words.encode()).digest(), at, head,
                  hashlib.sha256(b"s" + rid.encode()).digest())
                 for rid, words, at, head in rows])

    def _answer(self, ids):
        self.owner.execute(
            "UPDATE spine.record_requests SET final_class = 'not_proved', "
            "final_by = %s, final_at = now() WHERE tenant_id = %s "
            "AND request_id = ANY(%s::uuid[])", (OFFICER, T1, ids))


class MemberReadsTest(_ListDoor):

    def _expected(self, row, *, answered=False):
        rid, words, at, _head = row
        return {
            "request_id": rid, "reference": rr.ref(rid),
            "seal_ref": rr.seal_ref(hashlib.sha256(b"s" + rid.encode()).digest(),
                                    T1, rid),
            "created_at": at.isoformat(),
            "state": "answered" if answered else "waiting",
            "routed_to": "shield_officer", "escalated": False,
            "passed_by": None, "pass_reason": None,
            "interim_class": None, "interim_by": None,
            "final_class": "not_proved" if answered else None,
            "final_by": OFFICER if answered else None,
            "words": words, "words_removed": False, "tripwire": False,
            "flood": None}

    def test_members_are_read_only_for_heads_that_have_them(self):
        (now,) = self.owner.execute("SELECT now()").fetchone()
        heads = [(str(uuid.uuid4()), f"Fictional ask {i} for member@example.edu.",
                  now - timedelta(hours=i + 1), None)
                 for i in range(rr.LIST_LIMIT + 1)]
        # head index -> members: waiting ones past the cap, one, two under an
        # answered head, answered ones past the cap, and one under the head the
        # list leaves out
        sizes = {3: rr.FOLDED_LISTED + 3, 90: 1, 150: 2,
                 170: rr.FOLDED_LISTED + 3, rr.LIST_LIMIT: 1}
        answered = {150, 170}
        members = {i: [(str(uuid.uuid4()), heads[i][1],
                        heads[i][2] + timedelta(seconds=k + 1), heads[i][0])
                       for k in range(n)] for i, n in sizes.items()}
        # the head left out: what waits comes first, so it is an answered one
        # with an answered member, the oldest
        answered.add(rr.LIST_LIMIT)
        settled = {170, rr.LIST_LIMIT}   # nothing in these groups waits
        self._insert(heads)
        for rows in members.values():
            self._insert(rows)
        self._answer([heads[i][0] for i in answered]
                     + [m[0] for i in settled for m in members[i]])

        order = [i for i in range(rr.LIST_LIMIT + 1) if i not in settled]
        order += sorted(settled)
        order = order[:rr.LIST_LIMIT]
        expected = [
            {**self._expected(heads[i], answered=i in answered),
             "folded_count": sizes.get(i, 0),
             "folded": [self._expected(m, answered=i in settled)
                        for m in members.get(i, [])[
                            :rr.FOLDED_LISTED if i in settled else None]]}
            for i in order]

        clock = "SELECT clock_timestamp()"
        (before,) = self.owner.execute(clock).fetchone()
        body, member_reads = self._load()
        (after,) = self.owner.execute(clock).fetchone()

        half = timedelta(seconds=30)  # the list rounds to the nearest minute
        for item in body["requests"]:
            for one in (item, *item["folded"]):
                at = datetime.fromisoformat(one["created_at"])
                age = timedelta(minutes=one.pop("age_minutes"))
                self.assertTrue(before - at - half <= age <= after - at + half)
        self.assertEqual(body, {
            "requests": expected, "floods": [], "second_seat": True,
            "waiting": (len(heads) - len(answered)
                        + sum(n for i, n in sizes.items() if i not in settled)),
            "reference_is": body["reference_is"]})
        self.assertEqual(
            member_reads, [[heads[i][0] for i in order if i in sizes]],
            "one member statement, for the heads that have members")


class LongListTest(_ListDoor):

    def test_a_long_list_loads_with_all_that_waits_and_is_recorded(self):
        (now,) = self.owner.execute("SELECT now()").fetchone()
        heads = [(str(uuid.uuid4()), f"Fictional ask {i} for member@example.edu.",
                  now - timedelta(hours=i + 1), None)
                 for i in range(rr.LIST_LIMIT)]
        members = [[(str(uuid.uuid4()), words, at + timedelta(seconds=k + 1), rid)
                    for k in range(rr.FOLDED_LISTED)]
                   for rid, words, at, _none in heads]
        self._insert(heads)
        self._insert([m for group in members for m in group])
        # the newest ten of each group wait, behind older ones that do not
        self._answer([h[0] for h in heads]
                     + [m[0] for group in members for m in group[:-10]])
        waiting = {m[0] for group in members for m in group[-10:]}

        body, _ = self._load()

        listed = {one["request_id"]: one for item in body["requests"]
                  for one in (item, *item["folded"])}
        self.assertEqual(len(listed), rr.LISTED_MOST)
        self.assertEqual({rid for rid, one in listed.items()
                          if one["final_class"] is None}, waiting)
        self.assertEqual(body["waiting"], len(waiting))
        [(subjects,)] = self.owner.execute(
            "SELECT payload->'subjects'->'record_request' "
            "FROM spine.event_staging WHERE tenant_id = %s "
            "AND payload->>'route' = %s", (T1, f"GET {ROUTE}")).fetchall()
        self.assertEqual(subjects, sorted(one["seal_ref"]
                                          for one in listed.values()))


class GroupedMidLoadTest(_ListDoor):

    def _file(self, words):
        return rr.file_request(self.filer, tenant_id=T1, words=words,
                               tripwire=False)[1]

    def test_a_request_grouped_during_a_load_shows_whole_in_the_next(self):
        lone_words = "Fictional ask, first of its words."
        pair_words = "Fictional ask, already grouped once."
        lone, pair = self._file(lone_words), self._file(pair_words)
        first = self._file(pair_words)
        joined = []

        def join():
            joined.extend((self._file(lone_words), self._file(pair_words)))
            self.assertEqual(self.owner.execute(
                "SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s "
                "AND folded_into = ANY(%s::uuid[])",
                (T1, [lone, pair])).fetchone()[0], 3, "committed, and grouped")

        def groups(body):
            return {i["request_id"]: (i["folded_count"],
                                      [m["request_id"] for m in i["folded"]])
                    for i in body["requests"]}

        during, _ = self._load(after_list=join)
        after, _ = self._load()

        # `pair` is the witness that a member read made after the commit still
        # answers from the list statement's snapshot
        self.assertEqual(groups(during), {lone: (0, []), pair: (1, [first])})
        self.assertEqual(groups(after), {lone: (1, [joined[0]]),
                                         pair: (2, [first, joined[1]])})


if __name__ == "__main__":
    unittest.main()
